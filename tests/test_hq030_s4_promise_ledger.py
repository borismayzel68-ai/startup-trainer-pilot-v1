"""HQ-030 / PM-01-DEV-006 · S4 v0.2: единый реестр обещаний S4/S5 и путь «отчёт → вопрос → ответ».

Требования Бориса 07.12.2026, пункты 1–10 (номер пункта — в имени теста). Только синтетика:
компании SYN-*, адреса @example.test. Пороги runway S5 не трогаются.
"""
import sqlite3
from datetime import date

import pytest

from promise_ledger import Ledger, LedgerError, LedgerStore, Principal, s5_rows
from promise_ledger.service import STATUSES
from promise_ledger.store import PROMISE_COLUMNS
from test_auth import BASE, appmod, env, make_client  # noqa: F401  (env — фикстура)

TODAY = date(2026, 12, 7)
CO_A, CO_B = "SYN-S4-01", "SYN-S4-02"
FOUNDER_A = Principal("founder-a@example.test", (("founder", CO_A),))
FOUNDER_B = Principal("founder-b@example.test", (("founder", CO_B),))
ANALYST_1 = Principal("analyst-1@example.test", (("fund_staff", "*"),))
ANALYST_2 = Principal("analyst-2@example.test", (("fund_staff", "*"),))
OWNER = Principal("owner@example.test", (("owner", "*"),))
INVESTOR = Principal("investor@example.test", (("investor", "*"),))
SPEC_FIELDS = ("promise_id company_id update_ref date_made text kpi base target due type status status_candidate "
               "evidence evidence_status entered_by confirmed_by confirmed_at forecast_at_promise outcome "
               "outcome_date slip_new_due slip_reason checkpoint_id consent_ref last_reviewed").split()


@pytest.fixture
def db_url(tmp_path):
    return "sqlite:///" + str(tmp_path / "ledger.db")


@pytest.fixture
def led(db_url):
    return Ledger(LedgerStore(db_url), consent_check=lambda ref, p, company_id: ref == "pdn:1", today=lambda: TODAY)


def new_promise(led, who=FOUNDER_A, company=CO_A, due="2027-03-31", **extra):
    return led.create_promise(who, company, {"text": "3 пилота в клиниках (СИНТЕТИКА)", "due": due,
                                             "kpi": "пилоты", "base": "0", "target": "3", **extra})


# ------------------------------------------------------------------ п.2 поля, п.3 статусы
def test_p2_all_spec_fields_present_in_one_table():
    assert set(SPEC_FIELDS) <= set(PROMISE_COLUMNS)


def test_p3_statuses_exact():
    assert STATUSES == ("OPEN", "HIT", "SLIP", "MISS", "DROPPED")


def test_p3_unknown_candidate_rejected(led):
    p = new_promise(led)
    with pytest.raises(LedgerError) as e:
        led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "DONE"})
    assert e.value.code == "status_candidate_invalid"


def test_p3_slip_needs_new_due_and_reason_dropped_needs_reason(led):
    p = new_promise(led)
    with pytest.raises(LedgerError):
        led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "SLIP", "slip_new_due": "2027-06-30"})
    with pytest.raises(LedgerError):
        led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "DROPPED"})
    r = led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "SLIP", "slip_new_due": "2027-06-30",
                                                 "slip_reason": "аудит перенесён органом", "evidence": "письмо"})
    assert r["status"] == "OPEN" and r["status_candidate"] == "SLIP" and r["slip_new_due"] == "2027-06-30"


# ------------------------------------------------------------------ п.1 append-only, один реестр
def test_p1_change_is_new_revision_old_kept(led):
    p = new_promise(led)
    led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "договор №1 (синт.)"})
    led.confirm(ANALYST_1, p["promise_id"])
    hist = led.store.promise_history(p["promise_id"])
    assert [h["rev"] for h in hist] == [1, 2, 3]
    assert [h["status"] for h in hist] == ["OPEN", "OPEN", "HIT"]
    assert hist[0] == {**p}  # первая ревизия не изменилась


def test_p1_update_and_delete_blocked_by_database(led, db_url):
    new_promise(led)
    led.submit_update(FOUNDER_A, CO_A, {"period": "2026-11", "text": "отчёт (синт.)"})
    conn = sqlite3.connect(db_url[len("sqlite:///"):])
    for sql in ("UPDATE promise_ledger SET status = 'HIT'", "DELETE FROM promise_ledger",
                "UPDATE s4_events SET body = 'x'", "DELETE FROM s4_events"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute(sql)
    conn.close()


def test_p1_s5_reads_same_ledger_no_second_store(led):
    """S5 читает тот же реестр: s5_rows — проекция, отдельной таблицы обещаний S5 нет."""
    import s5_monitor.engine as engine
    p = new_promise(led, due="2026-11-30")
    rows = s5_rows(led.promises(ANALYST_1, CO_A))
    assert rows[0]["promise_id"] == p["promise_id"]
    assert rows[0]["status"] == "OPEN" and rows[0]["status_candidate"] == "MISS"
    case = {"company_id": CO_A, "as_of": TODAY, "vertical": "medtech", "thesis": "синт.", "promises": rows,
            "metrics": {"cash": 46, "regular_burn": 3.5, "last_update": TODAY}}  # 13,1 мес > 12
    assert engine.evaluate(case)["color"] == "GREEN"  # кандидат MISS светофор не красит (п.4)
    led.propose(ANALYST_2, p["promise_id"], {"status_candidate": "MISS", "evidence": "нет договора к сроку"})
    led.confirm(ANALYST_1, p["promise_id"])
    case["promises"] = s5_rows(led.promises(ANALYST_1, CO_A))
    out = engine.evaluate(case)
    assert out["color"] == "YELLOW" and out["thresholds"] == {"runway_red_below": "9", "runway_yellow_upto": "12"}  # D68


# ------------------------------------------------------------------ п.4 просрочка = только кандидат MISS
def test_p4_overdue_without_confirmation_is_only_miss_candidate(led):
    p = new_promise(led, due="2026-11-30")
    view = led.promises(ANALYST_1, CO_A)[0]
    assert view["status"] == "OPEN" and view["status_candidate"] == "MISS" and view["overdue"]
    reviewed = led.review(ANALYST_1, CO_A)[0]
    assert reviewed["status"] == "OPEN" and reviewed["status_candidate"] == "MISS"
    assert reviewed["last_reviewed"] == TODAY.isoformat() and reviewed["evidence_status"] == "NONE"
    with pytest.raises(LedgerError) as e:  # без доказательства MISS не подтверждается
        led.confirm(ANALYST_2, p["promise_id"])
    assert e.value.code == "evidence_required"
    assert led.store.promise_latest(p["promise_id"])["status"] == "OPEN"


def test_p4_not_overdue_has_no_candidate(led):
    new_promise(led, due="2027-12-31")
    view = led.promises(ANALYST_1, CO_A)[0]
    assert view["status_candidate"] is None and not view["overdue"]


# ------------------------------------------------------------------ п.5 одна учётная запись
def test_p5_same_account_cannot_confirm(led):
    p = new_promise(led, who=ANALYST_1)
    led.propose(ANALYST_1, p["promise_id"], {"status_candidate": "HIT", "evidence": "акт (синт.)"})
    with pytest.raises(LedgerError) as e:
        led.confirm(ANALYST_1, p["promise_id"])
    assert e.value.code == "same_account" and e.value.status == 403
    assert led.confirm(ANALYST_2, p["promise_id"])["status"] == "HIT"


def test_p5_database_check_blocks_self_confirmed_fact(led, db_url):
    p = new_promise(led)
    row = {**p, "rev": 2, "status": "HIT", "evidence": "x", "evidence_status": "FACT",
           "confirmed_by": p["entered_by"], "confirmed_at": "2026-12-07T00:00:00Z"}
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        led.store.append_promise(row)


# ------------------------------------------------------------------ п.6 FACT и полномочия сервера
def test_p6_fact_only_after_confirmation_with_evidence(led):
    p = new_promise(led)
    r = led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "письмо РЗН (синт.)"})
    assert r["evidence_status"] == "CLAIM"
    c = led.confirm(ANALYST_1, p["promise_id"])
    assert c["evidence_status"] == "FACT" and c["confirmed_by"] == ANALYST_1.email and c["confirmed_at"]
    assert c["entered_by"] == FOUNDER_A.email


@pytest.mark.parametrize("who", [FOUNDER_A, INVESTOR], ids=["founder", "investor"])
def test_p6_founder_and_investor_cannot_confirm(led, who):
    p = new_promise(led)
    led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "акт"})
    with pytest.raises(LedgerError) as e:
        led.confirm(who, p["promise_id"])
    assert e.value.status == 403


def test_p6_fund_staff_scoped_to_other_company_cannot_confirm(led):
    p = new_promise(led)
    led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "акт"})
    with pytest.raises(LedgerError) as e:
        led.confirm(Principal("staff-b@example.test", (("fund_staff", CO_B),)), p["promise_id"])
    assert e.value.status == 404


@pytest.mark.parametrize("field", ["verified_by", "confirmed_by", "entered_by", "evidence_status", "status"])
def test_p6_client_identity_and_status_fields_rejected(led, field):
    with pytest.raises(LedgerError) as e:
        new_promise(led, **{field: "analyst"})
    assert e.value.code == "server_only_fields"
    p = new_promise(led)
    with pytest.raises(LedgerError):
        led.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "x", field: "owner"})


# ------------------------------------------------------------------ п.7 consent_ref
def test_p7_pilot_data_requires_valid_consent_ref(led):
    with pytest.raises(LedgerError) as e:
        new_promise(led, synthetic=False)
    assert e.value.code == "consent_ref_required"
    with pytest.raises(LedgerError) as e:
        new_promise(led, synthetic=False, consent_ref="pdn:999")
    assert e.value.code == "consent_ref_invalid"
    ok = new_promise(led, synthetic=False, consent_ref="pdn:1")
    assert ok["synthetic"] is False and ok["consent_ref"] == "pdn:1"
    with pytest.raises(LedgerError):
        led.submit_update(FOUNDER_A, CO_A, {"period": "2026-11", "text": "x", "synthetic": False})


def test_p7_database_check_blocks_pilot_row_without_consent(led):
    p = new_promise(led)
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        led.store.append_promise({**p, "promise_id": "PRM-raw", "synthetic": False, "consent_ref": None})


def test_review_investor_does_not_see_unreleased_internal_question(led):
    """Ревью-находка 1: внутренний вопрос фонда не виден инвестору и основателю до release."""
    q = led.ask(ANALYST_1, CO_A, {"text": "внутренний вопрос (синт.)"})
    assert [e["kind"] for e in led.thread(INVESTOR, CO_A)] == []
    assert [e["kind"] for e in led.thread(ANALYST_2, CO_A)] == ["QUESTION"]
    led.release(OWNER, q["event_id"])
    assert [e["kind"] for e in led.thread(INVESTOR, CO_A)] == ["QUESTION", "RELEASE"]


def test_review_bad_promise_in_report_writes_nothing(led):
    """Ревью-находка 2: ошибка во втором обещании — ни отчёта, ни обещаний в реестре."""
    with pytest.raises(LedgerError):
        led.submit_update(FOUNDER_A, CO_A, {"period": "2026-11", "text": "отчёт", "promises": [
            {"text": "ok", "due": "2027-01-31"}, {"text": "bad", "due": "2027-01-31", "date_made": "bad"}]})
    assert led.store.events_for(CO_A) == [] and led.store.promises_for(CO_A) == []


# ------------------------------------------------------------------ п.8 основатель — только своя компания
def test_p8_founder_only_own_company(led):
    pa = new_promise(led)
    with pytest.raises(LedgerError) as e:
        led.promises(FOUNDER_B, CO_A)
    assert e.value.status == 403
    with pytest.raises(LedgerError) as e:
        led.promise(FOUNDER_B, pa["promise_id"])
    assert e.value.status == 404
    with pytest.raises(LedgerError):
        led.propose(FOUNDER_B, pa["promise_id"], {"status_candidate": "HIT", "evidence": "x"})
    with pytest.raises(LedgerError):
        new_promise(led, who=FOUNDER_B, company=CO_A)
    with pytest.raises(LedgerError):
        led.submit_update(FOUNDER_B, CO_A, {"period": "2026-11", "text": "x"})
    with pytest.raises(LedgerError):
        led.thread(FOUNDER_B, CO_A)


def test_p8_founder_wildcard_scope_gives_nothing(led):
    new_promise(led)
    with pytest.raises(LedgerError):
        led.promises(Principal("f@example.test", (("founder", "*"),)), CO_A)


# ------------------------------------------------------------------ п.9 сквозной сценарий (сервис)
def test_p9_end_to_end_service(led):
    rep = led.submit_update(FOUNDER_A, CO_A, {"period": "2026-11", "text": "Отчёт за ноябрь (СИНТЕТИКА)",
                                              "promises": [{"text": "аудит CE MDR", "due": "2027-01-31"}]})
    assert rep["sent"] is False and rep["promises"][0]["update_ref"] == rep["update"]["event_id"]
    led.receive(ANALYST_1, rep["update"]["event_id"])
    with pytest.raises(LedgerError):
        led.receive(ANALYST_1, rep["update"]["event_id"])  # одно получение
    q = led.ask(ANALYST_1, CO_A, {"text": "Номер заявления в реестре РЗН?", "update_ref": rep["update"]["event_id"]})
    assert led.founder_questions(FOUNDER_A) == []
    assert all(e["kind"] != "QUESTION" for e in led.thread(FOUNDER_A, CO_A))
    with pytest.raises(LedgerError):
        led.answer(FOUNDER_A, q["event_id"], {"text": "рано"})
    assert led.release(OWNER, q["event_id"])["sent"] is False
    got = led.founder_questions(FOUNDER_A)
    assert [x["event_id"] for x in got] == [q["event_id"]] and got[0]["answer"] is None
    assert led.founder_questions(FOUNDER_B) == []
    with pytest.raises(LedgerError):
        led.answer(FOUNDER_B, q["event_id"], {"text": "чужой"})
    a = led.answer(FOUNDER_A, q["event_id"], {"text": "RZN-SYN-0001"})
    kinds = [e["kind"] for e in led.thread(ANALYST_2, CO_A)]
    assert kinds == ["REPORT", "RECEIPT", "QUESTION", "RELEASE", "ANSWER"]
    assert led.founder_questions(FOUNDER_A)[0]["answer"]["event_id"] == a["event_id"]
    with pytest.raises(LedgerError):
        led.answer(FOUNDER_A, q["event_id"], {"text": "второй ответ"})


# ------------------------------------------------------------------ п.10 независимые сессии (хранилище)
def test_p10_data_survives_new_store_instance(db_url):
    a = Ledger(LedgerStore(db_url), today=lambda: TODAY)
    p = new_promise(a)
    a.propose(FOUNDER_A, p["promise_id"], {"status_candidate": "HIT", "evidence": "акт"})
    del a
    b = Ledger(LedgerStore(db_url), today=lambda: TODAY)
    hist = b.store.promise_history(p["promise_id"])
    assert [h["rev"] for h in hist] == [1, 2] and hist[-1]["status_candidate"] == "HIT"
    assert b.confirm(ANALYST_1, p["promise_id"])["evidence_status"] == "FACT"


# ================================================================== HTTP с включённым RBAC
@pytest.fixture
def http(env, db_url):  # noqa: F811
    old = appmod.app.extensions["promise_ledger"]
    appmod.app.extensions["promise_ledger"] = Ledger(LedgerStore(db_url), today=lambda: TODAY)
    yield env
    appmod.app.extensions["promise_ledger"] = old


def _post(c, path, body=None):
    return c.post(path, json=body if body is not None else {}, base_url=BASE, headers={"X-CSRF-Token": c.csrf})


def _get(c, path):
    return c.get(path, base_url=BASE)


@pytest.mark.auth_enforced
def test_p9_end_to_end_http(http):
    founder, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
    other, _ = make_client(http, "founder-b@example.test", [("founder", CO_B)])
    staff, _ = make_client(http, "analyst-1@example.test", [("fund_staff", "*")])
    owner, _ = make_client(http, "owner@example.test", [("owner", "*")])

    r = _post(founder, f"/s4/companies/{CO_A}/updates",
              {"period": "2026-11", "text": "Отчёт (СИНТЕТИКА)", "promises": [{"text": "1 договор", "due": "2027-02-28"}]})
    assert r.status_code == 201, r.get_json()
    upd = r.get_json()["update"]["event_id"]
    assert _post(other, f"/s4/companies/{CO_A}/updates", {"period": "2026-11", "text": "x"}).status_code == 403
    assert _post(staff, f"/s4/updates/{upd}/receive").status_code == 201
    r = _post(staff, f"/s4/companies/{CO_A}/questions", {"text": "Сколько договоров подписано?", "update_ref": upd})
    assert r.status_code == 201
    qid = r.get_json()["event_id"]
    assert _get(founder, "/s4/my/questions").get_json()["questions"] == []
    assert _post(founder, f"/s4/questions/{qid}/answer", {"text": "x"}).status_code == 404
    assert _post(founder, f"/s4/questions/{qid}/release").status_code == 403
    r = _post(owner, f"/s4/questions/{qid}/release")
    assert r.status_code == 201 and r.get_json()["sent"] is False
    assert [q["event_id"] for q in _get(founder, "/s4/my/questions").get_json()["questions"]] == [qid]
    assert _get(other, "/s4/my/questions").get_json()["questions"] == []
    assert _post(other, f"/s4/questions/{qid}/answer", {"text": "x"}).status_code == 404
    assert _post(founder, f"/s4/questions/{qid}/answer", {"text": "Один договор (синт.)"}).status_code == 201
    kinds = [e["kind"] for e in _get(staff, f"/s4/companies/{CO_A}/thread").get_json()["events"]]
    assert kinds == ["REPORT", "RECEIPT", "QUESTION", "RELEASE", "ANSWER"]
    assert _get(other, f"/s4/companies/{CO_A}/thread").status_code == 403


@pytest.mark.auth_enforced
def test_p5_p6_http_confirm_uses_server_identity(http):
    a1, _ = make_client(http, "analyst-1@example.test", [("fund_staff", "*")])
    a2, _ = make_client(http, "analyst-2@example.test", [("fund_staff", "*")])
    founder, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
    pid = _post(a1, f"/s4/companies/{CO_A}/promises", {"text": "GLP-токсикология", "due": "2027-01-31"}).get_json()["promise_id"]
    assert _post(a1, f"/s4/promises/{pid}/propose", {"status_candidate": "HIT", "evidence": "отчёт CRO"}).status_code == 201
    r = _post(a1, f"/s4/promises/{pid}/confirm", {"verified_by": "analyst-2@example.test"})
    assert r.status_code == 400 and r.get_json()["code"] == "server_only_fields"
    assert _post(a1, f"/s4/promises/{pid}/confirm").get_json()["code"] == "same_account"
    assert _post(founder, f"/s4/promises/{pid}/confirm").status_code == 403
    r = _post(a2, f"/s4/promises/{pid}/confirm")
    assert r.status_code == 201
    body = r.get_json()
    assert body["status"] == "HIT" and body["evidence_status"] == "FACT" and body["confirmed_by"] == "analyst-2@example.test"


@pytest.mark.auth_enforced
def test_p10_http_independent_sessions_and_store_restart(http, db_url):
    founder, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
    pid = _post(founder, f"/s4/companies/{CO_A}/promises", {"text": "3 пилота", "due": "2026-11-30"}).get_json()["promise_id"]
    # «перезапуск»: новое хранилище на том же файле и новый клиент с новой сессией
    appmod.app.extensions["promise_ledger"] = Ledger(LedgerStore(db_url), today=lambda: TODAY)
    staff, _ = make_client(http, "analyst-1@example.test", [("fund_staff", "*")])
    rows = _get(staff, f"/s4/companies/{CO_A}/promises").get_json()["promises"]
    assert [r["promise_id"] for r in rows] == [pid]
    assert rows[0]["status"] == "OPEN" and rows[0]["status_candidate"] == "MISS"
    founder2, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
    assert _get(founder2, f"/s4/promises/{pid}").get_json()["history"][0]["entered_by"] == "founder-a@example.test"


@pytest.mark.auth_enforced
def test_p8_http_investor_scope_and_founder_isolation(http):
    founder, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
    inv_b, _ = make_client(http, "inv-b@example.test", [("investor", CO_B)])
    pid = _post(founder, f"/s4/companies/{CO_A}/promises", {"text": "x", "due": "2027-01-31"}).get_json()["promise_id"]
    assert _get(inv_b, f"/s4/companies/{CO_A}/promises").status_code == 403
    assert _get(inv_b, f"/s4/promises/{pid}").status_code == 404
    assert _post(inv_b, f"/s4/companies/{CO_B}/promises", {"text": "x", "due": "2027-01-31"}).status_code == 403


@pytest.mark.auth_enforced
def test_review_http_consent_must_belong_to_actor_or_company_founder(http):
    """Ревью-находка 3: чужое согласие (не автора и не основателя этой компании) не принимается."""
    from promise_ledger.blueprint import consent_check_for  # та же проверка, что ставит app.py
    pdn = appmod.app.extensions["pdn_store"]
    mine = pdn.record("founder-a@example.test", "v0-draft", "127.0.0.1", "s1_intake")
    alien = pdn.record("stranger@example.test", "v0-draft", "127.0.0.1", "s1_intake")
    led = appmod.app.extensions["promise_ledger"]
    saved = led.consent_check
    led.consent_check = consent_check_for(appmod.app.extensions)
    try:
        founder, _ = make_client(http, "founder-a@example.test", [("founder", CO_A)])
        staff, _ = make_client(http, "analyst-1@example.test", [("fund_staff", "*")])
        body = {"text": "пилот", "due": "2027-01-31", "synthetic": False}
        r = _post(founder, f"/s4/companies/{CO_A}/promises", {**body, "consent_ref": "pdn:%s" % alien["id"]})
        assert r.status_code == 400 and r.get_json()["code"] == "consent_ref_invalid"
        assert _post(founder, f"/s4/companies/{CO_A}/promises", {**body, "consent_ref": "pdn:%s" % mine["id"]}).status_code == 201
        assert _post(staff, f"/s4/companies/{CO_A}/promises", {**body, "consent_ref": "pdn:%s" % mine["id"]}).status_code == 201
        assert _post(staff, f"/s4/companies/{CO_B}/promises", {**body, "consent_ref": "pdn:%s" % mine["id"]}).status_code == 400
        pdn.revoke("founder-a@example.test")
        assert _post(founder, f"/s4/companies/{CO_A}/promises", {**body, "consent_ref": "pdn:%s" % mine["id"]}).status_code == 400
    finally:
        led.consent_check = saved


@pytest.mark.auth_enforced
def test_http_without_session_is_401_even_if_rbac_flag_off(http):
    appmod.app.config["AUTH_ENFORCED"] = False
    try:
        r = appmod.app.test_client().post(f"/s4/companies/{CO_A}/promises", json={"text": "x", "due": "2027-01-31"},
                                          base_url=BASE)
        assert r.status_code == 401
    finally:
        appmod.app.config["AUTH_ENFORCED"] = True


# ================================================================== Postgres (CI: HQ018_PG_URL)
PG_URL = __import__("os").environ.get("HQ018_PG_URL", "")


@pytest.mark.skipif(not PG_URL, reason="нет HQ018_PG_URL (в CI задан)")
def test_p1_p10_postgres_migration_append_only_and_restart():
    import pathlib
    import subprocess
    import sys
    import psycopg
    root = pathlib.Path(__file__).resolve().parent.parent
    for _ in range(2):  # миграции идемпотентны
        subprocess.run([sys.executable, str(root / "scripts" / "hq018_migrate.py")], check=True,
                       env={**__import__("os").environ, "SESSION_DATABASE_URL": PG_URL})
    company = "SYN-PG-" + __import__("uuid").uuid4().hex[:6]
    founder = Principal("founder-pg@example.test", (("founder", company),))
    a = Ledger(LedgerStore(PG_URL), today=lambda: TODAY)
    p = new_promise(a, who=founder, company=company, due="2026-11-30")
    a.propose(founder, p["promise_id"], {"status_candidate": "HIT", "evidence": "акт (синт.)"})
    with pytest.raises(LedgerError):
        a.confirm(Principal("founder-pg@example.test", (("fund_staff", "*"),)), p["promise_id"])
    b = Ledger(LedgerStore(PG_URL), today=lambda: TODAY)  # новое соединение = новая сессия
    c = b.confirm(ANALYST_1, p["promise_id"])
    assert c["status"] == "HIT" and c["evidence_status"] == "FACT" and c["rev"] == 3
    with psycopg.connect(PG_URL) as conn:
        for sql in ("UPDATE promise_ledger SET status = 'MISS' WHERE company_id = %s",
                    "DELETE FROM promise_ledger WHERE company_id = %s"):
            with pytest.raises(psycopg.errors.RaiseException):
                conn.execute(sql, (company,))
            conn.rollback()
        for table in ("promise_ledger", "s4_events"):
            with pytest.raises(psycopg.errors.RaiseException):
                conn.execute("TRUNCATE " + table)
            conn.rollback()
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute("INSERT INTO promise_ledger (promise_id, rev, action, company_id, date_made, text, due, status,"
                         " evidence_status, entered_by, confirmed_by, evidence, synthetic, recorded_at) VALUES "
                         "('PRM-x', 1, 'raw', %s, '2026-12-07', 't', '2027-01-01', 'HIT', 'FACT', 'a@x', 'a@x', 'e', 1,"
                         " 'now')", (company,))
