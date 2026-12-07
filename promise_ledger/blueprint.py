"""HTTP S4 v0.2. Личность и права — только из сессии (auth.current_user + гранты БД).

Маршруты (JSON, только синтетика до уведомления РКН; наружу ничего не отправляется):
  POST /s4/companies/<cid>/updates          отчёт основателя (+ обещания)        founder своей компании, owner
  GET  /s4/companies/<cid>/thread           отчёты, получения, вопросы, ответы   по доступу к компании
  POST /s4/updates/<uid>/receive            получение отчёта фондом              owner, fund_staff
  POST /s4/companies/<cid>/questions        внутренний вопрос фонда              owner, fund_staff
  POST /s4/questions/<qid>/release          открыть вопрос основателю (Human Gate, sent=false)
  GET  /s4/my/questions                     вопросы, открытые основателю         founder
  POST /s4/questions/<qid>/answer           ответ основателя                     founder своей компании
  GET  /s4/companies/<cid>/promises         реестр обещаний (текущие ревизии)
  POST /s4/companies/<cid>/promises         новое обещание                       founder своей, owner, fund_staff
  GET  /s4/promises/<pid>                   обещание + вся история ревизий
  POST /s4/promises/<pid>/propose           кандидат статуса (HIT/SLIP/MISS/DROPPED)
  POST /s4/promises/<pid>/confirm           подтверждение: другой пользователь, owner/fund_staff, с доказательством
  POST /s4/companies/<cid>/review           проход просрочек: только кандидат MISS
  GET  /s4/companies/<cid>/s5               тот же реестр в форме S5
HTML-интерфейс поверх этого API — promise_ledger/ui.py (/s4/ui).
"""
from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

import auth

from .service import Ledger, LedgerError, Principal, _reject_server_fields, s5_rows

bp = Blueprint("s4_ledger", __name__, url_prefix="/s4")
FUND = ("owner", "fund_staff")
READ = ("owner", "fund_staff", "investor", "founder")
WRITE = ("owner", "fund_staff", "founder")


def ledger() -> Ledger:
    return current_app.extensions["promise_ledger"]


def principal() -> Principal | None:
    """Только сервер: email и гранты из БД. При выключенном RBAC (старые тесты) без сессии — None → 401."""
    user = auth.current_user()
    if not user:
        return None
    return Principal(email=user["email"].strip().lower(), grants=tuple((r, s) for r, s in user["grants"]))


def _body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise LedgerError("json_required", "нужно JSON-тело")
    return data


def _run(fn, status=200):
    p = principal()
    if p is None:
        return jsonify({"error": "Требуется вход", "code": "unauthenticated"}), 401
    try:
        return jsonify(fn(p)), status
    except LedgerError as e:
        return jsonify({"error": str(e), "code": e.code}), e.status


@bp.after_request
def _headers(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.post("/companies/<company_id>/updates")
@auth.require_role(("owner", "founder"))
def submit_update(company_id):
    return _run(lambda p: ledger().submit_update(p, company_id, _body()), 201)


@bp.get("/companies/<company_id>/thread")
@auth.require_role(READ)
def thread(company_id):
    return _run(lambda p: {"company_id": company_id, "events": ledger().thread(p, company_id), "sent": False})


@bp.post("/updates/<update_id>/receive")
@auth.require_role(FUND)
def receive(update_id):
    return _run(lambda p: ledger().receive(p, update_id), 201)


@bp.post("/companies/<company_id>/questions")
@auth.require_role(FUND)
def ask(company_id):
    return _run(lambda p: ledger().ask(p, company_id, _body()), 201)


@bp.post("/questions/<question_id>/release")
@auth.require_role(FUND)
def release(question_id):
    return _run(lambda p: ledger().release(p, question_id), 201)


@bp.get("/my/questions")
@auth.require_role(("founder",))
def my_questions():
    return _run(lambda p: {"questions": ledger().founder_questions(p)})


@bp.post("/questions/<question_id>/answer")
@auth.require_role(("founder",))
def answer(question_id):
    return _run(lambda p: ledger().answer(p, question_id, _body()), 201)


@bp.get("/companies/<company_id>/promises")
@auth.require_role(READ)
def promises(company_id):
    return _run(lambda p: {"company_id": company_id, "promises": ledger().promises(p, company_id)})


@bp.post("/companies/<company_id>/promises")
@auth.require_role(WRITE)
def create_promise(company_id):
    return _run(lambda p: ledger().create_promise(p, company_id, _body()), 201)


@bp.get("/promises/<promise_id>")
@auth.require_role(READ)
def promise(promise_id):
    return _run(lambda p: ledger().promise(p, promise_id))


@bp.post("/promises/<promise_id>/propose")
@auth.require_role(WRITE)
def propose(promise_id):
    return _run(lambda p: ledger().propose(p, promise_id, _body()), 201)


@bp.post("/promises/<promise_id>/confirm")
@auth.require_role(FUND)
def confirm(promise_id):
    def go(p):
        body = request.get_json(silent=True)
        if isinstance(body, dict):
            _reject_server_fields(body)  # verified_by / confirmed_by от клиента — отказ, а не доверие
        return ledger().confirm(p, promise_id)
    return _run(go, 201)


@bp.post("/companies/<company_id>/review")
@auth.require_role(FUND)
def review(company_id):
    return _run(lambda p: {"reviewed": ledger().review(p, company_id)})


@bp.get("/companies/<company_id>/s5")
@auth.require_role(READ)
def s5(company_id):
    return _run(lambda p: {"company_id": company_id, "promises": s5_rows(ledger().promises(p, company_id))})


def consent_check_for(extensions):
    """Проверка consent_ref на журнале согласий 152-ФЗ (extensions — app.extensions)."""

    def consent_ok(ref: str, p, company_id: str) -> bool:
        """consent_ref = 'pdn:<id>' — действующая (не отозванная) строка журнала согласий,
        данная автором записи или пользователем с грантом founder на эту компанию."""
        pdn = extensions.get("pdn_store")
        if pdn is None or not ref.startswith("pdn:"):
            return False
        row = pdn.by_id(ref[4:])
        if not row or row.get("revoked_at"):
            return False
        email = (row.get("user_email") or "").strip().lower()
        if email == p.email:
            return True
        users = extensions.get("auth_store")
        user = users.user_by_email(email) if users is not None and email else None
        if not user:
            return False
        return any(r == "founder" and s == company_id for r, s in users.active_grants(user["id"]))

    return consent_ok


def init_ledger(app, database_url: str) -> None:
    """Хранилище — та же БД, что сессии и журнал согласий (SESSION_DATABASE_URL)."""
    from .store import LedgerStore

    app.extensions["promise_ledger"] = Ledger(LedgerStore(database_url),
                                              consent_check=consent_check_for(app.extensions))
    app.register_blueprint(bp)
    from .ui import bp as ui_bp
    app.register_blueprint(ui_bp)
