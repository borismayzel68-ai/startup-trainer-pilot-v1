"""HQ-031 · светофор мониторинга портфеля. Считает код, не модель.

Читает срез в форме HQ-030 (s5_monitor.schema) и не пишет в базу. Пороги runway — единый стандарт S4/S5
(Д-68, решение владельца 07.12.2026): красный < 9 мес, жёлтый 9–12 включительно, зелёный > 12.
Логика цвета одна — portfolio/rag.py (runway_color); здесь второй копии порогов нет. Устаревший
default «красный < 6, жёлтый < 9» (комментарий к #16, CANON v1.8) снят.
Индивидуальные пороги инвестора сохраняются: ключи runway_red_below и runway_yellow_upto (прежний ключ
runway_yellow_below принимается как синоним верхней границы жёлтого), диапазон 6–18 мес.

FACT принимается только с verified_by аналитика или владельца (Д-41). Черновик действий
не отправляется: sent всегда False (Human Gate).
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any, Optional

from portfolio import rag
from portfolio.rag import InvalidThresholds

from .schema import FACT_ROLES, PROMISE_STATUSES

RED, YELLOW, GREEN = "RED", "YELLOW", "GREEN"
LABELS = {RED: "красный", YELLOW: "жёлтый", GREEN: "зелёный"}
VERTICALS = frozenset({"ls", "life_sciences", "medtech", "biotech", "healthtech"})
UPDATE_STALE_DAYS = 14
CASH_STALE_DAYS = 60


class Stop(ValueError):
    """Пустой вход: светофор не ставится."""


def _dec(value) -> Decimal:
    return Decimal(str(value))


def thresholds_of(raw: dict | None) -> rag.Thresholds:
    """Пороги инвестора или единый default 9/12. Проверка диапазона — в portfolio.rag.Thresholds."""
    raw = raw or {}
    yellow = raw.get("runway_yellow_upto", raw.get("runway_yellow_below", rag.RUNWAY_YELLOW_UPTO))
    return rag.Thresholds(red_below=raw.get("runway_red_below", rag.RUNWAY_RED_BELOW), yellow_upto=yellow)


def screen_facts(claims: list | None) -> tuple[list[dict], list[dict]]:
    """FACT без verified_by аналитика или владельца отклоняется и в факты не попадает."""
    accepted, rejected = [], []
    for claim in claims or []:
        if not isinstance(claim, dict):
            rejected.append({"label": "FACT", "reason": "не запись"})
            continue
        if claim.get("label") == "FACT":
            who = claim.get("verified_by")
            if not isinstance(who, str) or who.strip() not in FACT_ROLES:
                rejected.append({**claim, "reason": "FACT без verified_by аналитика или владельца"})
                continue
        accepted.append(claim)
    return accepted, rejected


def runway_months(metrics: dict, as_of: date) -> Optional[Decimal]:
    """(касса − известные обязательства) / регулярный расход, от даты кассы.

    Обещанные поступления и гранты до зачисления в расчёт не входят — аргументов под них нет.
    """
    if not isinstance(metrics, dict):
        return None
    cash, burn = metrics.get("cash"), metrics.get("regular_burn")
    if cash is None or burn is None:
        return None
    burn_d = _dec(burn)
    if burn_d <= 0:
        return None
    net = _dec(cash) - _dec(metrics.get("obligations") or 0)
    months = net / burn_d
    cash_date = metrics.get("cash_date")
    if isinstance(cash_date, date):
        months -= Decimal((as_of - cash_date).days) / Decimal(30)
    return months


def _promise_rows(promises) -> list[dict]:
    if not isinstance(promises, list):
        return []
    rows = []
    for row in promises:
        if isinstance(row, dict) and row.get("status") in PROMISE_STATUSES:
            rows.append(row)
    return rows


def _attach_hq042(case: dict, company_id: str) -> dict:
    """Закрытый #41: сверка с паспортом входа и флаг «новый раунд → проверка частичного выхода».

    Вопросы наружу не задаются. Правила частичного выхода в #41 не заданы — флаг несёт NEEDS_EVIDENCE.
    """
    from portfolio.access import Actor
    from portfolio_update import NEEDS_EVIDENCE, EntryPassport, PortfolioUpdates, reconcile

    actor = Actor("fund_staff")
    out: dict[str, Any] = {"sent": False}
    if case.get("new_round"):
        flag = PortfolioUpdates().mark_new_round(company_id, str(case["new_round"]), actor=actor)
        out["partial_exit_check"] = {
            "status": flag.status,
            "rules": flag.rules or NEEDS_EVIDENCE,
            "round_label": flag.round_label,
            "sent": False,
        }
    passport, update = case.get("entry_passport"), case.get("update")
    if isinstance(passport, dict) and isinstance(update, dict):
        diffs = reconcile(EntryPassport(company_id, passport), update, actor=actor)
        out["passport_diffs"] = [
            {"field": d.field, "kind": d.kind, "entry_value": d.entry_value, "update_value": d.update_value}
            for d in diffs
        ]
    return out


def evaluate(case: dict) -> dict:
    """Один прогон = одна компания на одну дату. Повтор на тех же данных даёт тот же цвет."""
    if not isinstance(case, dict):
        raise Stop("пустой вход")
    company_id = case.get("company_id")
    as_of = case.get("as_of")
    vertical = case.get("vertical")
    if not isinstance(company_id, str) or not company_id.strip() or not isinstance(as_of, date):
        raise Stop("нет шапки или даты среза")
    if vertical not in VERTICALS:
        raise Stop("компания вне LS")

    th = thresholds_of(case.get("thresholds"))
    accepted, rejected = screen_facts(case.get("claims"))
    promises = _promise_rows(case.get("promises"))
    thesis = case.get("thesis")
    has_thesis = isinstance(thesis, str) and bool(thesis.strip())
    # Признаки thesis_bearing / missing_from_update ledger не хранит. Неизвестный признак не равен «нет»:
    # он помечается явно, и отсутствие риска по нему не считается доказанным.
    unknown = unknown_signals(promises)
    base = {
        "company_id": company_id,
        "unknown_signals": unknown,
        "risk_absence_proven": not unknown,
        "synthetic": True,
        "thresholds": {
            "runway_red_below": format(th.red_below, "f"),
            "runway_yellow_upto": format(th.yellow_upto, "f"),
        },
        "threshold_note": (f"Порог: красный < {th.red_below} мес, жёлтый {th.red_below}–{th.yellow_upto} мес "
                           f"включительно, зелёный > {th.yellow_upto} мес"),
        "facts_accepted": accepted,
        "facts_rejected": rejected,
        "sent": False,
        "dispatched": False,
    }
    if not has_thesis and not promises:
        return {**base, "state": "HOLD", "color": None, "color_label": None, "runway_months": None,
                "drivers": [], "draft_actions": [], "human_gate": True, **_attach_hq042(case, company_id)}

    metrics = case.get("metrics") if isinstance(case.get("metrics"), dict) else {}
    runway = runway_months(metrics, as_of)
    red, yellow = [], []

    thesis_miss = [p for p in promises if p.get("status") == "MISS" and p.get("thesis_bearing")]
    if len(thesis_miss) >= 2:
        red.append({"code": "repeat_miss", "text": "повторный MISS по обещаниям тезиса"})
    slips = [p for p in promises if p.get("status") in ("SLIP", "MISS")]
    if not red and slips:
        yellow.append({"code": "slip_or_miss", "text": "существенный SLIP или MISS"})
    if any(p.get("missing_from_update") for p in promises):
        yellow.append({"code": "promise_missing", "text": "ОБЕЩАНИЕ_ПРОПАЛО"})
    if any(isinstance(e, dict) and e.get("negative") for e in (case.get("material_events") or [])):
        red.append({"code": "material_event", "text": "негативное существенное событие"})
    tranche = metrics.get("tranche_checkpoint") if isinstance(metrics, dict) else None
    if isinstance(tranche, dict) and tranche.get("passed") and not (tranche.get("evidence") or "").strip():
        red.append({"code": "deviation", "text": "контрольная точка транша без доказательства"})
    for claim in accepted:
        if claim.get("conflict") and claim.get("thesis"):
            red.append({"code": "thesis_conflict", "text": "конфликт по ключевому тезису"})
        elif claim.get("conflict"):
            yellow.append({"code": "conflict", "text": "конфликт не по ключевому тезису"})

    if runway is not None:
        rcolor, rtext = rag.runway_color(runway, th)
        if rcolor == rag.RED:
            red.append({"code": "runway", "text": rtext})
        elif rcolor == rag.YELLOW:
            yellow.append({"code": "runway", "text": rtext})

    last_update = metrics.get("last_update") if isinstance(metrics, dict) else None
    if last_update is None:
        yellow.append({"code": "stale_update", "text": "апдейт инвестору ни разу не был"})
    elif isinstance(last_update, date) and (as_of - last_update).days > UPDATE_STALE_DAYS:
        yellow.append({"code": "stale_update", "text": f"апдейт просрочен > {UPDATE_STALE_DAYS} дн."})
    cash_date = metrics.get("cash_date") if isinstance(metrics, dict) else None
    cash_stale = isinstance(cash_date, date) and (as_of - cash_date).days > CASH_STALE_DAYS

    if red:
        color = RED
    elif yellow or cash_stale:
        color = YELLOW
        if cash_stale and not any(d["code"] == "stale_cash" for d in yellow):
            yellow.append({"code": "stale_cash", "text": f"данные о деньгах старше {CASH_STALE_DAYS} дн."})
    elif runway is None:
        return {**base, "state": "UNEVALUATED", "color": None, "color_label": None, "runway_months": None,
                "drivers": yellow, "draft_actions": [], "human_gate": True, **_attach_hq042(case, company_id)}
    else:
        color = GREEN

    drivers = red + yellow if color == RED else yellow
    drafts = []
    if color != GREEN:
        drafts.append("Черновик запроса основателю — не отправлен")
    return {
        **base,
        "state": "OK",
        "color": color,
        "color_label": LABELS[color],
        "runway_months": format(runway.quantize(Decimal("0.1")), "f") if runway is not None else None,
        "drivers": drivers,
        "draft_actions": drafts,
        "human_gate": color == RED or bool(drafts),
        **_attach_hq042(case, company_id),
    }


def unknown_signals(promises: list[dict]) -> list[dict]:
    return [{"promise_id": p.get("promise_id"),
             "fields": [f for f in ("thesis_bearing", "missing_from_update") if p.get(f) is None]}
            for p in promises if p.get("thesis_bearing") is None or p.get("missing_from_update") is None]


def promises_summary(promises) -> dict:
    """Счётчики для экрана. Кандидат MISS считается отдельно и в «подтверждённые» не попадает."""
    rows = _promise_rows(promises)
    by_status: dict[str, int] = {}
    for p in rows:
        by_status[p["status"]] = by_status.get(p["status"], 0) + 1
    return {
        "total": len(rows),
        "by_status": by_status,
        "fact": sum(1 for p in rows if p.get("evidence_status") == "FACT"),
        "claim": sum(1 for p in rows if p.get("evidence_status") == "CLAIM"),
        "candidate_miss": sum(1 for p in rows if p.get("status_candidate") == "MISS" and p.get("status") != "MISS"),
    }


def evaluate_ledger_only(company_id: str, promises) -> dict:
    """Компания есть в общем реестре S4, но не в источнике финансов/тезиса S5.

    Финансовых метрик и тезиса у нас нет и мы их не выдумываем: цвет не ставится (UNEVALUATED).
    Отсутствие риска не доказано. Черновик действий — только для человека (Human Gate)."""
    if not isinstance(company_id, str) or not company_id.strip():
        raise Stop("нет company_id")
    rows = _promise_rows(promises)
    th = thresholds_of(None)
    unknown = unknown_signals(rows)
    return {
        "company_id": company_id,
        "synthetic": True,
        "state": "UNEVALUATED",
        "color": None,
        "color_label": None,
        "runway_months": None,
        "thresholds": {"runway_red_below": format(th.red_below, "f"), "runway_yellow_upto": format(th.yellow_upto, "f")},
        "threshold_note": (f"Порог: красный < {th.red_below} мес, жёлтый {th.red_below}–{th.yellow_upto} мес "
                           f"включительно, зелёный > {th.yellow_upto} мес"),
        "drivers": [{"code": "no_financial_source", "text": "нет данных о деньгах и тезисе: оценка не выставляется"}],
        "draft_actions": ["Черновик запроса данных основателю — не отправлен"],
        "human_gate": True,
        "sent": False,
        "dispatched": False,
        "facts_accepted": [],
        "facts_rejected": [],
        "unknown_signals": unknown,
        "risk_absence_proven": False,
    }
