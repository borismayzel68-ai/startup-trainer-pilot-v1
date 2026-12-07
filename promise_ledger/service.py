"""S4 v0.2 · правила реестра обещаний (HQ-030 / PM-01-DEV-006). Код, не модель.

Кто действует — всегда Principal, собранный сервером из сессии (auth.current_user()). Поля entered_by,
confirmed_by, confirmed_at, verified_by, recorded_at из тела запроса не принимаются.

Правила v0.2 (требования Бориса 07.12.2026):
 1. Один реестр на S4 и S5, только дописывание (новая ревизия вместо правки).
 3. Статусы OPEN, HIT, SLIP, MISS, DROPPED.
 4. Просроченное обещание без подтверждения — только кандидат в MISS; статус остаётся прежним.
 5. Внёс и подтвердил одной учётной записью — отказ (и CHECK в таблице).
 6. FACT (evidence_status) — только при подтверждении с непустым доказательством пользователем, у которого
    сервер нашёл грант owner или fund_staff на эту компанию. Отдельной роли analyst в auth_store нет:
    аналитик фонда = fund_staff (решение исполнителя, обратимо; см. docs/handoff/hq030-s4-v02.md).
 7. Не синтетические (пилотные) данные — только с consent_ref на действующую запись журнала согласий.
 8. Основатель видит и пишет только свою компанию (scope гранта founder = id компании).
Ничего наружу не отправляется: «передача вопроса основателю» — только видимость в кабинете (sent=False).
"""
from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Callable, Iterable, Optional

from .store import Conflict, LedgerStore

STATUSES = ("OPEN", "HIT", "SLIP", "MISS", "DROPPED")
CANDIDATES = ("HIT", "SLIP", "MISS", "DROPPED")
FINAL = frozenset({"HIT", "MISS", "DROPPED"})
FUND_ROLES = frozenset({"owner", "fund_staff"})
CONFIRM_ROLES = FUND_ROLES  # owner / analyst (= fund_staff)
READ_ROLES = FUND_ROLES | {"investor"}
SERVER_ONLY_FIELDS = frozenset({"entered_by", "confirmed_by", "confirmed_at", "verified_by", "recorded_at",
                                "rev", "action", "evidence_status", "status", "last_reviewed"})
PROMISE_INPUT_FIELDS = ("text", "kpi", "base", "target", "due", "type", "forecast_at_promise", "checkpoint_id",
                        "update_ref", "date_made")
_COMPANY_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}$")
MAX_TEXT = 4000


class LedgerError(ValueError):
    def __init__(self, code: str, message: str = "", status: int = 400):
        super().__init__(message or code)
        self.code = code
        self.status = status


class Forbidden(LedgerError):
    def __init__(self, code: str = "forbidden", message: str = ""):
        super().__init__(code, message, 403)


class NotFound(LedgerError):
    def __init__(self, code: str = "not_found"):
        super().__init__(code, code, 404)


@dataclass(frozen=True)
class Principal:
    """Кто действует. Собирается только на сервере из сессии и грантов БД."""
    email: str
    grants: tuple = field(default_factory=tuple)  # ((role, scope), ...)

    def roles_for(self, company_id: str) -> set:
        return {r for r, s in self.grants if s == "*" or s == company_id}

    def founder_companies(self) -> set:
        return {s for r, s in self.grants if r == "founder" and s != "*"}

    def is_founder_of(self, company_id: str) -> bool:
        return company_id in self.founder_companies()

    def is_fund_for(self, company_id: str) -> bool:
        return bool({r for r, s in self.grants if r in FUND_ROLES and (s == "*" or s == company_id)})

    def can_read(self, company_id: str) -> bool:
        if self.is_founder_of(company_id):
            return True
        return bool({r for r, s in self.grants if r in READ_ROLES and (s == "*" or s == company_id)})

    def role_label(self, company_id: str) -> str:
        if self.is_fund_for(company_id):
            return "owner" if any(r == "owner" and s in ("*", company_id) for r, s in self.grants) else "fund_staff"
        if self.is_founder_of(company_id):
            return "founder"
        return "investor"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iso_date(value, name: str, required: bool = False) -> Optional[str]:
    if value in (None, ""):
        if required:
            raise LedgerError(f"{name}_required", f"нужна дата {name} (ГГГГ-ММ-ДД)")
        return None
    if not isinstance(value, str):
        raise LedgerError(f"{name}_invalid", f"{name}: нужна строка ГГГГ-ММ-ДД")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise LedgerError(f"{name}_invalid", f"{name}: нужна дата ГГГГ-ММ-ДД") from None


def _text(value, name: str, required: bool = False) -> Optional[str]:
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise LedgerError(f"{name}_required", f"поле {name} обязательно")
        return None
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        raise LedgerError(f"{name}_invalid", f"{name}: нужна строка")
    value = str(value).strip()
    if len(value) > MAX_TEXT:
        raise LedgerError(f"{name}_too_long", f"{name}: больше {MAX_TEXT} символов")
    return value


def check_company(company_id) -> str:
    if not isinstance(company_id, str) or not _COMPANY_RX.match(company_id):
        raise LedgerError("company_id_invalid", "нужен company_id")
    return company_id


def _reject_server_fields(payload: dict) -> None:
    sent = sorted(SERVER_ONLY_FIELDS & set(payload))
    if sent:
        raise LedgerError("server_only_fields", "эти поля ставит сервер: " + ", ".join(sent))


class Ledger:
    """Правила S4 v0.2 поверх LedgerStore.
    consent_check(ref, principal, company_id) -> bool: согласие действует и принадлежит автору записи
    или основателю этой компании."""

    def __init__(self, store: LedgerStore, consent_check: Callable[..., bool] | None = None,
                 today: Callable[[], date] | None = None):
        self.store = store
        self.consent_check = consent_check or (lambda ref, p, company_id: False)
        self.today = today or (lambda: datetime.now(timezone.utc).date())

    # ------------------------------------------------------------- согласие
    def _data_class(self, payload: dict, p: Principal, company_id: str) -> tuple[bool, Optional[str]]:
        """synthetic по умолчанию True. Пилотные данные (synthetic=false) — только с действующим consent_ref."""
        synthetic = payload.get("synthetic", True)
        if not isinstance(synthetic, bool):
            raise LedgerError("synthetic_invalid", "synthetic: true или false")
        consent_ref = _text(payload.get("consent_ref"), "consent_ref")
        if not synthetic:
            if not consent_ref:
                raise LedgerError("consent_ref_required", "для пилотных данных нужен consent_ref")
            if not self.consent_check(consent_ref, p, company_id):
                raise LedgerError("consent_ref_invalid", "consent_ref не найден или согласие отозвано")
        return synthetic, consent_ref

    # ------------------------------------------------------------- обещания
    def _require_writer(self, p: Principal, company_id: str) -> None:
        if not (p.is_fund_for(company_id) or p.is_founder_of(company_id)):
            raise Forbidden("company_forbidden", "нет доступа к компании")

    def create_promise(self, p: Principal, company_id: str, payload: dict, *,
                       inherited: tuple[bool, Optional[str]] | None = None) -> dict:
        return self._append(self._build_promise(p, company_id, payload, inherited=inherited))

    def _build_promise(self, p: Principal, company_id: str, payload: dict, *,
                       inherited: tuple[bool, Optional[str]] | None = None, check_ref: bool = True) -> dict:
        """Полная проверка и сборка строки без записи."""
        check_company(company_id)
        self._require_writer(p, company_id)
        if not isinstance(payload, dict):
            raise LedgerError("promise_invalid", "обещание — объект")
        _reject_server_fields(payload)
        synthetic, consent_ref = inherited if inherited is not None else self._data_class(payload, p, company_id)
        today = self.today().isoformat()
        row = {
            "promise_id": "PRM-" + uuid.uuid4().hex[:12],
            "rev": 1,
            "action": "create",
            "company_id": company_id,
            "update_ref": _text(payload.get("update_ref"), "update_ref"),
            "date_made": _iso_date(payload.get("date_made"), "date_made") or today,
            "text": _text(payload.get("text"), "text", required=True),
            "kpi": _text(payload.get("kpi"), "kpi"),
            "base": _text(payload.get("base"), "base"),
            "target": _text(payload.get("target"), "target"),
            "due": _iso_date(payload.get("due"), "due", required=True),
            "type": _text(payload.get("type"), "type"),
            "status": "OPEN",
            "status_candidate": None,
            "evidence": None,
            "evidence_status": "NONE",
            "entered_by": p.email,
            "confirmed_by": None,
            "confirmed_at": None,
            "forecast_at_promise": _text(payload.get("forecast_at_promise"), "forecast_at_promise"),
            "outcome": None, "outcome_date": None, "slip_new_due": None, "slip_reason": None,
            "checkpoint_id": _text(payload.get("checkpoint_id"), "checkpoint_id"),
            "consent_ref": consent_ref,
            "last_reviewed": None,
            "synthetic": synthetic,
            "recorded_at": _now_iso(),
        }
        if row["update_ref"] and check_ref:
            ev = self.store.event(row["update_ref"])
            if not ev or ev["kind"] != "REPORT" or ev["company_id"] != company_id:
                raise LedgerError("update_ref_invalid", "update_ref не найден у этой компании")
        return row

    def _append(self, row: dict) -> dict:
        try:
            return self.store.append_promise(row)
        except Conflict:
            raise LedgerError("concurrent_write", "обещание изменено параллельно, перечитайте", 409) from None

    def _latest_for(self, p: Principal, promise_id: str) -> dict:
        row = self.store.promise_latest(promise_id) if isinstance(promise_id, str) else None
        if row is None or not p.can_read(row["company_id"]):
            raise NotFound()  # чужое обещание не раскрываем
        return row

    def _next(self, prev: dict, **changes) -> dict:
        row = {**prev, **changes}
        row["rev"] = prev["rev"] + 1
        row["recorded_at"] = _now_iso()
        return row

    def propose(self, p: Principal, promise_id: str, payload: dict) -> dict:
        """Заявка на смену статуса: пишется status_candidate, статус не меняется до подтверждения."""
        prev = self._latest_for(p, promise_id)
        self._require_writer(p, prev["company_id"])
        if not isinstance(payload, dict):
            raise LedgerError("payload_invalid")
        _reject_server_fields(payload)
        if prev["status"] in FINAL:
            raise LedgerError("promise_final", f"статус {prev['status']} окончательный", 409)
        cand = payload.get("status_candidate")
        if cand not in CANDIDATES:
            raise LedgerError("status_candidate_invalid", "status_candidate: HIT, SLIP, MISS или DROPPED")
        evidence = _text(payload.get("evidence"), "evidence")
        slip_new_due = _iso_date(payload.get("slip_new_due"), "slip_new_due")
        slip_reason = _text(payload.get("slip_reason"), "slip_reason")
        outcome = _text(payload.get("outcome"), "outcome")
        if cand == "SLIP" and not (slip_new_due and slip_reason):
            raise LedgerError("slip_fields_required", "для SLIP нужны slip_new_due и slip_reason")
        if cand == "DROPPED" and not outcome:
            raise LedgerError("dropped_reason_required", "для DROPPED нужно outcome: кто снял и почему")
        return self._append(self._next(
            prev, action="propose", status_candidate=cand, evidence=evidence,
            evidence_status="CLAIM" if evidence else "NONE",
            entered_by=p.email, confirmed_by=None, confirmed_at=None,
            outcome=outcome, outcome_date=_iso_date(payload.get("outcome_date"), "outcome_date"),
            slip_new_due=slip_new_due if cand == "SLIP" else prev["slip_new_due"],
            slip_reason=slip_reason if cand == "SLIP" else prev["slip_reason"],
        ))

    def confirm(self, p: Principal, promise_id: str) -> dict:
        """Подтверждение кандидата. Полномочия — по грантам сервера, не по полям запроса."""
        prev = self._latest_for(p, promise_id)
        company = prev["company_id"]
        if not p.is_fund_for(company):
            raise Forbidden("confirm_forbidden", "подтверждает только owner или аналитик фонда (fund_staff)")
        cand = prev["status_candidate"]
        if cand is None:
            raise LedgerError("nothing_to_confirm", "нет кандидата на статус", 409)
        if prev["entered_by"].lower() == p.email.lower():
            raise Forbidden("same_account", "внёс и подтверждает одна учётная запись")
        if not prev["evidence"]:
            raise LedgerError("evidence_required", "без доказательства подтверждение и FACT невозможны")
        now = _now_iso()
        return self._append(self._next(
            prev, action="confirm", status=cand, status_candidate=None, evidence_status="FACT",
            confirmed_by=p.email, confirmed_at=now,
            outcome_date=prev["outcome_date"] or (self.today().isoformat() if cand in FINAL else None),
        ))

    def review(self, p: Principal, company_id: str) -> list[dict]:
        """Проход по просроченным: только кандидат MISS + last_reviewed. Статус не меняется."""
        check_company(company_id)
        if not p.is_fund_for(company_id):
            raise Forbidden("review_forbidden")
        today = self.today()
        out = []
        for row in self.store.promises_for(company_id):
            if row["status"] in FINAL:
                continue
            changes = {"action": "review", "last_reviewed": today.isoformat()}
            if row["status_candidate"] is None and is_overdue(row, today):
                changes.update(status_candidate="MISS", entered_by=p.email, evidence_status="NONE",
                               evidence=None, confirmed_by=None, confirmed_at=None)
            out.append(self._append(self._next(row, **changes)))
        return out

    def promises(self, p: Principal, company_id: str) -> list[dict]:
        check_company(company_id)
        if not p.can_read(company_id):
            raise Forbidden("company_forbidden")
        today = self.today()
        return [present(r, today) for r in self.store.promises_for(company_id)]

    def readable_synthetic_companies(self, p: Principal) -> list[str]:
        """Синтетические компании реестра, читаемые этим пользователем. Права считаются до чтения базы:
        в запрос попадают только id из грантов (или все — при гранте со scope «*»)."""
        reader = READ_ROLES | {"founder"}
        if any(r in reader and s == "*" and r != "founder" for r, s in p.grants):
            return self.store.synthetic_company_ids()
        return self.store.synthetic_company_ids({s for r, s in p.grants if r in reader and s != "*"})

    def promise(self, p: Principal, promise_id: str) -> dict:
        row = self._latest_for(p, promise_id)
        return {**present(row, self.today()), "history": self.store.promise_history(promise_id)}

    # ----------------------------------------------- отчёт → вопрос → ответ
    def _event(self, p: Principal, kind: str, company_id: str, *, ref_id=None, body=None, period=None,
               synthetic=True, consent_ref=None) -> dict:
        try:
            return self.store.append_event({
                "event_id": kind[:3] + "-" + uuid.uuid4().hex[:12], "kind": kind, "company_id": company_id,
                "ref_id": ref_id, "body": body, "period": period, "actor": p.email,
                "actor_role": p.role_label(company_id), "at": _now_iso(), "synthetic": synthetic,
                "consent_ref": consent_ref,
            })
        except Conflict:
            raise LedgerError("already_done", "это действие уже записано", 409) from None

    def submit_update(self, p: Principal, company_id: str, payload: dict) -> dict:
        """Отчёт основателя (или владельца за него). Обещания из отчёта ложатся в тот же реестр."""
        check_company(company_id)
        if not (p.is_founder_of(company_id) or any(r == "owner" for r in p.roles_for(company_id))):
            raise Forbidden("company_forbidden", "отчёт подаёт основатель своей компании")
        if not isinstance(payload, dict):
            raise LedgerError("payload_invalid")
        _reject_server_fields(payload)
        synthetic, consent_ref = self._data_class(payload, p, company_id)
        period = _text(payload.get("period"), "period", required=True)
        body = _text(payload.get("text"), "text", required=True)
        raw_promises = payload.get("promises") or []
        if not isinstance(raw_promises, list) or len(raw_promises) > 50:
            raise LedgerError("promises_invalid", "promises — список до 50 обещаний")
        # все строки собираются и проверяются до первой записи: отчёт не пишется наполовину
        rows = []
        for item in raw_promises:
            if not isinstance(item, dict):
                raise LedgerError("promise_invalid", "обещание — объект")
            if "update_ref" in item:
                raise LedgerError("update_ref_invalid", "update_ref обещаний отчёта ставит сервер")
            rows.append(self._build_promise(p, company_id, item, inherited=(synthetic, consent_ref)))
        event_id = "REP-" + uuid.uuid4().hex[:12]
        event = {"event_id": event_id, "kind": "REPORT", "company_id": company_id, "ref_id": None, "body": body,
                 "period": period, "actor": p.email, "actor_role": p.role_label(company_id), "at": _now_iso(),
                 "synthetic": synthetic, "consent_ref": consent_ref}
        try:  # отчёт и обещания — одна транзакция в хранилище
            ev, created = self.store.append_report(event, [{**row, "update_ref": event_id} for row in rows])
        except Conflict:
            raise LedgerError("concurrent_write", "отчёт не записан: конфликт, перечитайте", 409) from None
        return {"update": ev, "promises": created, "sent": False}

    def _event_for(self, p: Principal, event_id, kind: str) -> dict:
        ev = self.store.event(event_id) if isinstance(event_id, str) else None
        if ev is None or ev["kind"] != kind or not p.can_read(ev["company_id"]):
            raise NotFound()
        return ev

    def receive(self, p: Principal, update_id: str) -> dict:
        ev = self._event_for(p, update_id, "REPORT")
        if not p.is_fund_for(ev["company_id"]):
            raise Forbidden("receive_forbidden", "получение отмечает фонд")
        return self._event(p, "RECEIPT", ev["company_id"], ref_id=ev["event_id"], synthetic=ev["synthetic"],
                           consent_ref=ev["consent_ref"])

    def ask(self, p: Principal, company_id: str, payload: dict) -> dict:
        """Внутренний вопрос фонда: основатель его не видит до release."""
        check_company(company_id)
        if not p.is_fund_for(company_id):
            raise Forbidden("ask_forbidden", "вопрос задаёт фонд")
        if not isinstance(payload, dict):
            raise LedgerError("payload_invalid")
        _reject_server_fields(payload)
        text = _text(payload.get("text"), "text", required=True)
        ref = _text(payload.get("update_ref"), "update_ref")
        if ref:
            ev = self.store.event(ref)
            if not ev or ev["kind"] != "REPORT" or ev["company_id"] != company_id:
                raise LedgerError("update_ref_invalid", "update_ref не найден у этой компании")
        synthetic, consent_ref = self._data_class(payload, p, company_id)
        return self._event(p, "QUESTION", company_id, ref_id=ref, body=text, synthetic=synthetic,
                           consent_ref=consent_ref)

    def release(self, p: Principal, question_id: str) -> dict:
        """Human Gate: человек фонда открывает вопрос в кабинете основателя. Наружу ничего не уходит."""
        q = self._event_for(p, question_id, "QUESTION")
        if not p.is_fund_for(q["company_id"]):
            raise Forbidden("release_forbidden", "открывает вопрос основателю только фонд")
        ev = self._event(p, "RELEASE", q["company_id"], ref_id=q["event_id"], synthetic=q["synthetic"],
                         consent_ref=q["consent_ref"])
        return {**ev, "sent": False}

    def _released(self, question_id: str) -> bool:
        return bool(self.store.events_by_ref(question_id, "RELEASE"))

    def answer(self, p: Principal, question_id: str, payload: dict) -> dict:
        q = self.store.event(question_id) if isinstance(question_id, str) else None
        # основатель не узнаёт о неоткрытом вопросе: тот же 404, что и для несуществующего
        if q is None or q["kind"] != "QUESTION" or not p.is_founder_of(q["company_id"]) \
                or not self._released(q["event_id"]):
            raise NotFound()
        if not isinstance(payload, dict):
            raise LedgerError("payload_invalid")
        _reject_server_fields(payload)
        text = _text(payload.get("text"), "text", required=True)
        return self._event(p, "ANSWER", q["company_id"], ref_id=q["event_id"], body=text,
                           synthetic=q["synthetic"], consent_ref=q["consent_ref"])

    def thread(self, p: Principal, company_id: str) -> list[dict]:
        check_company(company_id)
        if not p.can_read(company_id):
            raise Forbidden("company_forbidden")
        events = self.store.events_for(company_id)
        if p.is_fund_for(company_id):
            return events
        # основатель и инвестор не видят внутренних вопросов фонда до release (Human Gate)
        released = {e["ref_id"] for e in events if e["kind"] == "RELEASE"}
        return [e for e in events if e["kind"] != "QUESTION" or e["event_id"] in released]

    def founder_questions(self, p: Principal) -> list[dict]:
        out = []
        for company in sorted(p.founder_companies()):
            events = self.store.events_for(company)
            released = {e["ref_id"] for e in events if e["kind"] == "RELEASE"}
            answers = {e["ref_id"]: e for e in events if e["kind"] == "ANSWER"}
            for e in events:
                if e["kind"] == "QUESTION" and e["event_id"] in released:
                    out.append({**e, "answer": answers.get(e["event_id"])})
        return out


def effective_due(row: dict) -> Optional[str]:
    if row.get("status") == "SLIP" and row.get("slip_new_due"):
        return row["slip_new_due"]
    return row.get("due")


def is_overdue(row: dict, today: date) -> bool:
    due = effective_due(row)
    return row.get("status") in ("OPEN", "SLIP") and bool(due) and date.fromisoformat(due) < today


def present(row: dict, today: date) -> dict:
    """Текущее состояние для экрана. Просрочка без подтверждения показывается как кандидат MISS."""
    out = dict(row)
    overdue = is_overdue(row, today)
    out["overdue"] = overdue
    if overdue and row.get("status_candidate") is None:
        out["status_candidate"] = "MISS"
        out["status_candidate_source"] = "overdue"
    return out


def s5_rows(rows: Iterable[dict]) -> list[dict]:
    """Чтение реестра в форме S5 (s5_monitor.schema.PROMISE_FIELDS). Второго хранилища нет.

    В S5 уходит только подтверждённый статус: кандидат MISS не считается MISS (правило 4)."""
    out = []
    for r in rows:
        out.append({
            "promise_id": r["promise_id"], "text": r["text"], "promised_on": r["date_made"],
            "owner": r["entered_by"], "due": effective_due(r), "status": r["status"],
            "evidence": r["evidence"] if r["evidence_status"] == "FACT" else None,
            "last_reviewed": r["last_reviewed"], "status_candidate": r.get("status_candidate"),
            "evidence_status": r["evidence_status"],
        })
    return out
