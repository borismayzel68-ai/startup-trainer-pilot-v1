"""GET /s5/today — экран «Сегодня» по шести синтетическим компаниям.

Только чтение. Черновики действий в ответе есть, отправки нет (Human Gate).
"""
from __future__ import annotations

from flask import Blueprint, current_app, jsonify

import auth
from portfolio.access import Actor, can_list, can_view
from portfolio.blueprint import actor_from_user

from promise_ledger.service import LedgerError, Principal, s5_rows
from promise_ledger.blueprint import principal

from .engine import RED, YELLOW, evaluate, evaluate_ledger_only, promises_summary
from .synthetic import COMPANIES

bp = Blueprint("s5_monitor", __name__, url_prefix="/s5")
READERS = ("owner", "fund_staff", "investor")
_ORDER = {RED: 0, YELLOW: 1, "GREEN": 2}


def _public(row: dict) -> dict:
    keep = ("company_id", "synthetic", "state", "color", "color_label", "runway_months",
            "thresholds", "threshold_note", "drivers", "draft_actions", "human_gate", "sent",
            "facts_rejected", "partial_exit_check", "promises_source", "unknown_signals",
            "risk_absence_proven", "assessment", "promises_summary")
    return {k: row[k] for k in keep if k in row}


@bp.after_request
def _noindex(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _actor():
    # Preserve the explicitly disabled authentication mode only in tests.
    if current_app.testing and not current_app.config.get("AUTH_ENFORCED", True):
        return Actor("owner")
    return actor_from_user(auth.current_user())


def _reader() -> Principal | None:
    p = principal()
    if p is None and current_app.testing and not current_app.config.get("AUTH_ENFORCED", True):
        p = Principal("s5-reader@example.test", (("owner", "*"),))
    return p


def _log_unavailable(exc: Exception) -> None:
    current_app.logger.warning("s5: ledger unavailable (%s)", type(exc).__name__)  # без текста запроса и данных


def _with_ledger(case: dict) -> dict:
    """Обещания — из общего реестра S4/S5 под правами текущего пользователя (подтверждённый статус и FACT).
    Реестра нет (ledger не подключён) — синтетический срез из памяти, с пометкой источника.
    Отказ по правам и сбой реестра различаются: ledger_denied / ledger_unavailable."""
    ledger = current_app.extensions.get("promise_ledger")
    if ledger is None:
        return {**case, "promises_source": "synthetic_fixture"}
    p = _reader()
    if p is None:
        return {**case, "promises": [], "promises_source": "ledger_denied"}
    try:
        rows = s5_rows(ledger.promises(p, case["company_id"]))
    except LedgerError:
        return {**case, "promises": [], "promises_source": "ledger_denied"}
    except Exception as exc:  # база недоступна: это не «обещаний нет»
        _log_unavailable(exc)
        return {**case, "promises": [], "promises_source": "ledger_unavailable"}
    return {**case, "promises": rows, "promises_source": "ledger"}


def _assessment(row: dict) -> dict:
    """Полнота оценки — отдельно от цвета. Цвет D68 не меняется; пробелы показываются явно."""
    gaps = []
    if row.get("promises_source") in ("ledger_denied", "ledger_unavailable"):
        gaps.append(row["promises_source"])
    for f in ("thesis_bearing", "missing_from_update"):
        if any(f in u["fields"] for u in row.get("unknown_signals") or []):
            gaps.append(f + "_unknown")
    if row.get("state") != "OK":
        gaps.append("financial_or_thesis_data_absent")
    return {"complete": not gaps, "gaps": gaps,
            "note": ("Оценка неполная: отсутствие риска не доказано" if gaps else "Все признаки оценки известны")}


def _finish(result: dict, prepared: dict) -> dict:
    source = prepared["promises_source"]
    result = {**result, "promises_source": source}
    if source in ("ledger_denied", "ledger_unavailable") and result.get("color") == "GREEN":
        # без реестра обещаний зелёный не выставляется: красный/жёлтый по деньгам остаются как есть
        result.update(state="UNEVALUATED", color=None, color_label=None, human_gate=True,
                      drivers=[{"code": source, "text": "реестр обещаний недоступен: зелёный не выставляется"}],
                      draft_actions=["Черновик запроса — не отправлен"])
    if source in ("ledger_denied", "ledger_unavailable") and result.get("color") in ("RED", "YELLOW"):
        result["drivers"] = [*result.get("drivers", []),
                             {"code": source, "text": "обещания не учтены: реестр недоступен"}]
    result["promises_summary"] = promises_summary(prepared.get("promises"))
    result["assessment"] = _assessment(result)
    return _public(result)


def _evaluated(case: dict) -> dict:
    prepared = _with_ledger(case)
    return _finish(evaluate(prepared), prepared)


def _ledger_only(ledger, p: Principal, company_id: str) -> dict:
    rows = s5_rows(ledger.promises(p, company_id))
    prepared = {"promises": rows, "promises_source": "ledger"}
    return _finish(evaluate_ledger_only(company_id, rows), prepared)


@bp.get("/today")
@auth.require_role(READERS)
def today():
    actor = _actor()
    if not can_list(actor):
        return jsonify({"error": "forbidden"}), 403
    rows = [_evaluated(c) for c in COMPANIES if can_view(actor, c["company_id"])]
    registry = "not_connected"
    ledger = current_app.extensions.get("promise_ledger")
    if ledger is not None:
        registry = "ok"
        p = _reader()
        known = {c["company_id"] for c in COMPANIES}
        if p is not None:
            try:
                # права до чтения: в базу идут только id из грантов; чужие id не появляются
                for cid in ledger.readable_synthetic_companies(p):
                    if cid not in known and can_view(actor, cid):
                        rows.append(_ledger_only(ledger, p, cid))
            except LedgerError:
                registry = "denied"
            except Exception as exc:
                _log_unavailable(exc)
                registry = "unavailable"
        else:
            registry = "denied"
    rows.sort(key=lambda r: _ORDER.get(r.get("color"), 9))
    return jsonify({"synthetic": True, "sent": False, "registry_status": registry, "companies": rows})


@bp.get("/today/<company_id>")
@auth.require_role(READERS)
def one(company_id):
    if not can_view(_actor(), company_id):  # права — до любого чтения реестра
        return jsonify({"error": "forbidden"}), 403
    case = next((c for c in COMPANIES if c["company_id"] == company_id), None)
    if case is not None:
        return jsonify(_evaluated(case))
    ledger = current_app.extensions.get("promise_ledger")
    p = _reader()
    if ledger is None or p is None:
        return jsonify({"error": "not found"}), 404
    try:
        if company_id not in ledger.readable_synthetic_companies(p):
            return jsonify({"error": "not found"}), 404
        return jsonify(_ledger_only(ledger, p, company_id))
    except LedgerError:
        return jsonify({"error": "not found"}), 404
    except Exception as exc:
        _log_unavailable(exc)
        return jsonify({"error": "ledger_unavailable", "assessment": {"complete": False, "gaps": ["ledger_unavailable"]}}), 503
