"""HQ-030 порция B: S4-UI-MVP (HTML поверх /s4/*). Реальные сессии (AuthStore + session uid), разные пользователи.

Только синтетика. Браузерного прогона (JS-кнопки) здесь нет: действия страницы выполняются теми же запросами к /s4/*
с CSRF-заголовком, как это делает скрипт страницы; DOM-логика скрипта в браузере НЕ проверялась.
"""
import sqlite3
from datetime import date

import pytest

from promise_ledger import Ledger, LedgerStore
from tests.test_mos4_portfolio import http  # noqa: F401

CO, OTHER = "SYN-UI-001", "SYN-UI-002"


@pytest.fixture
def ledger(tmp_path):
    import app as appmod
    old = appmod.app.extensions["promise_ledger"]
    led = Ledger(LedgerStore("sqlite:///" + str(tmp_path / "ui.db")), today=lambda: date(2026, 12, 7))
    appmod.app.extensions["promise_ledger"] = led
    yield led
    appmod.app.extensions["promise_ledger"] = old


def _h(c):
    with c.session_transaction() as s:
        s["csrf"] = "ui-csrf-token-0123456789"
    return {"X-CSRF-Token": "ui-csrf-token-0123456789"}


def _api(c, path, body=None):
    return c.post(path, json=body if body is not None else {}, headers=_h(c))


def _page(c, cid=CO):
    r = c.get("/s4/ui/companies/" + cid)
    return r.status_code, r.get_data(as_text=True)


def _report(founder, company=CO, text="синтетическое обещание", due="2026-10-01"):
    r = _api(founder, f"/s4/companies/{company}/updates",
             {"period": "2026-Q3", "text": "синтетический отчёт",
              "promises": [{"text": text, "due": due, "date_made": "2026-09-01"}]})
    assert r.status_code == 201, r.get_json()
    return r.get_json()["promises"][0]["promise_id"], r.get_json()["update"]["event_id"]


@pytest.mark.auth_enforced
def test_ui_cycle_founder_and_analyst_different_sessions(http, ledger):
    client, anon = http
    founder = client("ui-founder@example.test", [("founder", CO)])
    analyst = client("ui-analyst@example.test", [("fund_staff", "*")])

    code, html = _page(founder)                                    # пустое состояние + форма отчёта
    assert code == 200 and 'id="empty-promises"' in html and 'id="report-form"' in html
    assert 'name="csrf-token" content="' in html and 'id="unknown-risks"' not in html
    assert 'id="empty-questions"' in html and "Открытых вопросов нет" in html

    pid, _ = _report(founder)
    _, html = _page(founder)
    assert "без доказательства" in html and "синтетическое обещание" in html
    assert "кандидат MISS (просрочка)" in html                      # просрочка видна как кандидат, не как факт
    assert "FACT" not in html.replace("FACT (подтверждено", "") and "Подтвердить" not in html

    assert _api(founder, f"/s4/promises/{pid}/propose",
                {"status_candidate": "HIT", "evidence": "синт. акт"}).status_code == 201
    _, html = _page(founder)
    assert "CLAIM — заявлено, не подтверждено" in html and "кандидат HIT" in html
    assert "Подтвердить (станет FACT)" not in html                  # основатель подтверждать не может

    _, ahtml = _page(analyst)                                      # аналитик: видит кнопку и предупреждение
    assert "Подтвердить (станет FACT)" in ahtml and 'id="unknown-risks"' in ahtml
    assert "CLAIM — заявлено, не подтверждено" in ahtml and 'id="report-card"' not in ahtml
    assert _api(founder, f"/s4/promises/{pid}/confirm").status_code == 403

    r = _api(analyst, f"/s4/promises/{pid}/confirm")
    assert r.status_code == 201
    _, html = _page(founder)
    assert "FACT (подтверждено ui-analyst@example.test)" in html and "История ревизий (3)" in html
    assert "CLAIM — заявлено" not in html
    _, ahtml = _page(analyst)
    assert "Подтвердить (станет FACT)" not in ahtml


@pytest.mark.auth_enforced
def test_ui_no_self_confirm_for_fund_account(http, ledger):
    client, _ = http
    founder = client("sc-founder@example.test", [("founder", CO)])
    analyst = client("sc-analyst@example.test", [("fund_staff", "*")])
    pid, _ = _report(founder)
    assert _api(analyst, f"/s4/promises/{pid}/propose",
                {"status_candidate": "HIT", "evidence": "синт. акт"}).status_code == 201
    _, html = _page(analyst)
    assert "Подтвердить нельзя" in html and "Подтвердить (станет FACT)" not in html
    r = _api(analyst, f"/s4/promises/{pid}/confirm")               # прямой запрос в обход UI — тоже отказ
    assert r.status_code == 403 and r.get_json()["code"] == "same_account"


@pytest.mark.auth_enforced
def test_ui_candidate_miss_shown_separately_from_fact(http, ledger):
    client, _ = http
    founder = client("miss-ui-f@example.test", [("founder", CO)])
    analyst = client("miss-ui-a@example.test", [("fund_staff", "*")])
    _report(founder)
    assert _api(analyst, f"/s4/companies/{CO}/review").status_code == 200
    _, html = _page(analyst)
    assert "кандидат MISS" in html and "не подтверждён" in html
    assert "<b>OPEN</b>" in html and "FACT (подтверждено" not in html
    assert "Подтвердить (станет FACT)" not in html                 # без доказательства подтверждать нечего


@pytest.mark.auth_enforced
def test_ui_escapes_user_text(http, ledger):
    client, _ = http
    founder = client("esc-f@example.test", [("founder", CO)])
    analyst = client("esc-a@example.test", [("fund_staff", "*")])
    evil = '<script>alert(1)</script>"><img src=x onerror=alert(2)>'
    pid, _ = _report(founder, text=evil)
    _api(founder, f"/s4/promises/{pid}/propose", {"status_candidate": "HIT", "evidence": evil})
    assert _api(analyst, f"/s4/companies/{CO}/questions", {"text": evil}).status_code == 201
    for c in (founder, analyst):
        _, html = _page(c)
        assert "<script>alert" not in html and "<img src=x" not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


@pytest.mark.auth_enforced
def test_ui_question_release_answer_human_gate(http, ledger):
    client, _ = http
    founder = client("q-f@example.test", [("founder", CO)])
    analyst = client("q-a@example.test", [("fund_staff", "*")])
    _report(founder)
    q = _api(analyst, f"/s4/companies/{CO}/questions", {"text": "Внутренний вопрос про бюджет"})
    qid = q.get_json()["event_id"]

    _, fh = _page(founder)                                          # до release основатель вопрос не видит
    assert "Внутренний вопрос про бюджет" not in fh and 'id="empty-questions"' in fh
    _, ah = _page(analyst)
    assert "внутренний, основатель не видит" in ah and "Открыть основателю в кабинете (без отправки)" in ah
    assert _api(founder, f"/s4/questions/{qid}/answer", {"text": "рано"}).status_code == 404

    r = _api(analyst, f"/s4/questions/{qid}/release")
    assert r.status_code == 201 and r.get_json()["sent"] is False
    _, fh = _page(founder)
    assert "Внутренний вопрос про бюджет" in fh and "<textarea" in fh and "Ответить" in fh

    assert _api(founder, f"/s4/questions/{qid}/answer", {"text": "Синтетический ответ"}).status_code == 201
    for c in (founder, analyst):
        _, html = _page(c)
        assert "Ответ: Синтетический ответ" in html
    assert "Ответить" not in _page(founder)[1]                      # повторный ответ не предлагается


@pytest.mark.auth_enforced
def test_ui_negative_access_errors_and_empty_states(http, ledger, monkeypatch):
    client, anon = http
    f1 = client("neg-f1@example.test", [("founder", CO)])
    f2 = client("neg-f2@example.test", [("founder", OTHER)])
    _report(f1)

    code, html = _page(f2, CO)                                      # чужая компания: 403 без данных и без id
    assert code == 403 and "Нет доступа" in html and "синтетическое обещание" not in html and CO not in html
    assert _page(client("neg-inv@example.test", [("investor", CO)]))[0] == 403
    assert _page(client("neg-exp@example.test", [("expert", CO)]))[0] == 403
    assert anon.get("/s4/ui").status_code in (401, 302)
    assert anon.get("/s4/ui/companies/" + CO).status_code in (401, 302)

    # пустое состояние своей компании без записей
    code, html = _page(f2, OTHER)
    assert code == 200 and 'id="empty-promises"' in html and 'id="empty-reports"' in html

    # список: основатель видит только своё
    idx = f1.get("/s4/ui").get_data(as_text=True)
    assert CO in idx and OTHER not in idx
    scoped = client("neg-fresh@example.test", [("fund_staff", "SYN-UI-EMPTY")]).get("/s4/ui").get_data(as_text=True)
    assert 'id="empty-companies"' in scoped and CO not in scoped    # пустое состояние; чужая компания не названа
    assert CO in client("neg-all@example.test", [("fund_staff", "*")]).get("/s4/ui").get_data(as_text=True)

    # без CSRF-заголовка действие отклоняется (стандарт auth.require_role)
    r = f1.post(f"/s4/companies/{CO}/updates", json={"period": "x", "text": "y"})
    assert r.status_code == 403 and r.get_json()["code"] == "csrf"

    # реестр недоступен: 503 без текста исключения и без данных
    def boom(*a, **k):
        raise sqlite3.OperationalError("secret-internal-detail")
    monkeypatch.setattr(ledger.store, "promises_for", boom)
    code, html = _page(f1)
    assert code == 503 and "Реестр недоступен" in html and "secret-internal-detail" not in html
