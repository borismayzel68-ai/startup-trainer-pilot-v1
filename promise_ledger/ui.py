"""S4-UI-MVP: минимальный HTML поверх существующего /s4/* API (HQ-030, порция B). Второго реестра и новых ролей нет.

Страницы только читают через Ledger под правами пользователя (Principal из сессии); все действия страница делает
запросами к JSON-API /s4/* (CSRF — заголовок X-CSRF-Token из base.html, как в auth.py). Наружу ничего не уходит:
release открывает вопрос только в кабинете основателя (Human Gate).

  GET /s4/ui                       список компаний пользователя
  GET /s4/ui/companies/<cid>       основатель: отчёт, обещания, вопросы; owner/fund_staff: просмотр, подтверждение,
                                   вопрос, release
"""
from __future__ import annotations

from flask import Blueprint, current_app, render_template

import auth

from .service import Forbidden, LedgerError, NotFound
from .blueprint import principal, ledger

bp = Blueprint("s4_ui", __name__, url_prefix="/s4/ui")
UI_ROLES = ("owner", "fund_staff", "founder")
_ERR = {
    401: ("Требуется вход", "Войдите, чтобы открыть эту страницу."),
    403: ("Нет доступа", "У вас нет прав на эту компанию."),
    404: ("Не найдено", "Такой компании или записи нет."),
    503: ("Реестр недоступен", "Реестр обещаний сейчас недоступен. Данные не показаны и не менялись."),
}


@bp.after_request
def _headers(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _error(status: int, detail: str = ""):
    title, text = _ERR.get(status, ("Ошибка", detail or "Запрос не выполнен."))
    return render_template("error.html", code=status, title=title, text=text, csrf_token=auth.csrf_token()), status


def _log(exc: Exception) -> None:
    current_app.logger.warning("s4_ui: ledger unavailable (%s)", type(exc).__name__)  # без данных и текста запроса


@bp.get("")
@auth.require_role(UI_ROLES)
def index():
    p = principal()
    if p is None:
        return _error(401)
    try:
        companies = sorted(set(p.founder_companies()) | set(ledger().readable_synthetic_companies(p)))
    except Exception as exc:
        _log(exc)
        return _error(503)
    return render_template("s4_ui.html", view="index", companies=companies, csrf_token=auth.csrf_token())


def _questions(events: list[dict]) -> list[dict]:
    released = {e["ref_id"] for e in events if e["kind"] == "RELEASE"}
    answers = {e["ref_id"]: e for e in events if e["kind"] == "ANSWER"}
    return [{**e, "released": e["event_id"] in released, "answer": answers.get(e["event_id"])}
            for e in events if e["kind"] == "QUESTION"]


@bp.get("/companies/<company_id>")
@auth.require_role(UI_ROLES)
def company(company_id):
    p = principal()
    if p is None:
        return _error(401)
    led = ledger()
    try:
        promises = led.promises(p, company_id)          # права проверяет сервис до чтения данных
        is_fund = p.is_fund_for(company_id)
        is_founder = p.is_founder_of(company_id) and not is_fund
        if not (is_fund or is_founder):
            raise Forbidden("company_forbidden")
        events = led.thread(p, company_id)
        for row in promises:
            row["history"] = led.promise(p, row["promise_id"])["history"]
    except Forbidden:
        return _error(403)
    except NotFound:
        return _error(404)
    except LedgerError as exc:
        return _error(400, str(exc))
    except Exception as exc:
        _log(exc)
        return _error(503)
    reports = [e for e in events if e["kind"] == "REPORT"]
    received = {e["ref_id"] for e in events if e["kind"] == "RECEIPT"}
    questions = _questions(events)
    if is_founder:  # основателю — только открытые ему вопросы (сервис уже скрыл неоткрытые)
        questions = [q for q in questions if q["released"]]
    can_report = is_founder or any(r == "owner" for r in p.roles_for(company_id))
    return render_template(
        "s4_ui.html", view="company", company_id=company_id, me=p.email, is_fund=is_fund, is_founder=is_founder,
        can_report=can_report, promises=promises, reports=reports, received=received, questions=questions,
        csrf_token=auth.csrf_token(),
    )
