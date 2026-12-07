"""HQ-030 порция A: полный HTTP-цикл S4 (create/propose/confirm) → S5 (list/detail) на новой синтетической компании.

Реальные сессии (AuthStore + session uid), CSRF-заголовок, разные пользователи. Только синтетика (SYN-*, @example.test).
Компании нет в s5_monitor.synthetic.COMPANIES: она появляется в S5 только из общего реестра.
"""
import sqlite3
from datetime import date

import pytest

from promise_ledger import Ledger, LedgerStore
from tests.test_mos4_portfolio import http  # noqa: F401

NEW, OTHER = "SYN-S4-NEW1", "SYN-S4-NEW2"


@pytest.fixture
def ledger(tmp_path):
    import app as appmod
    old = appmod.app.extensions["promise_ledger"]
    led = Ledger(LedgerStore("sqlite:///" + str(tmp_path / "cycle.db")), today=lambda: date(2026, 12, 7))
    appmod.app.extensions["promise_ledger"] = led
    yield led
    appmod.app.extensions["promise_ledger"] = old


def _csrf(c):
    with c.session_transaction() as s:
        s["csrf"] = "tok-" + "x" * 20
    return {"X-CSRF-Token": "tok-" + "x" * 20}


def _post(c, path, body=None):
    return c.post(path, json=body if body is not None else {}, headers=_csrf(c))


def _report(founder, company, text="синтетическое обещание"):
    r = _post(founder, f"/s4/companies/{company}/updates", {
        "period": "2026-Q3", "text": "синтетический отчёт",
        "promises": [{"text": text, "due": "2026-10-01", "date_made": "2026-09-01"}]})
    assert r.status_code == 201, r.get_json()
    return r.get_json()["promises"][0]["promise_id"]


def _row(resp_json, company):
    return next(r for r in resp_json["companies"] if r["company_id"] == company)


@pytest.mark.auth_enforced
def test_full_cycle_new_company_in_s5(http, ledger):
    client, anon = http
    founder = client("cyc-founder@example.test", [("founder", NEW)])
    analyst = client("cyc-analyst@example.test", [("fund_staff", "*")])
    owner = client("cyc-owner@example.test", [("owner", "*")])
    assert anon.get("/s5/today").status_code == 401

    pid = _report(founder, NEW)                                   # S4 create
    # до подтверждения: компания видна, цвет не выставлен, метрики/тезис не выдуманы
    body = owner.get("/s5/today").get_json()
    assert body["registry_status"] == "ok" and body["sent"] is False
    row = _row(body, NEW)
    assert row["state"] == "UNEVALUATED" and row["color"] is None and row["runway_months"] is None
    assert row["promises_source"] == "ledger" and row["risk_absence_proven"] is False
    assert row["assessment"]["complete"] is False
    assert "financial_or_thesis_data_absent" in row["assessment"]["gaps"]
    assert "thesis_bearing_unknown" in row["assessment"]["gaps"]
    assert row["promises_summary"]["total"] == 1 and row["promises_summary"]["fact"] == 0

    r = _post(founder, f"/s4/promises/{pid}/propose", {"status_candidate": "HIT", "evidence": "синт. акт"})
    assert r.status_code == 201                                   # S4 propose → CLAIM
    assert owner.get("/s5/today/" + NEW).get_json()["promises_summary"]["claim"] == 1

    assert _post(founder, f"/s4/promises/{pid}/confirm").status_code == 403   # основатель не подтверждает
    assert _post(owner, f"/s4/promises/{pid}/confirm", {"verified_by": "analyst"}).status_code == 400
    r = _post(analyst, f"/s4/promises/{pid}/confirm")                          # S4 confirm: другой аккаунт
    assert r.status_code == 201 and r.get_json()["evidence_status"] == "FACT"

    one = analyst.get("/s5/today/" + NEW).get_json()               # S5 detail
    assert one["promises_summary"] == {"total": 1, "by_status": {"HIT": 1}, "fact": 1, "claim": 0, "candidate_miss": 0}
    assert one["color"] is None and one["state"] == "UNEVALUATED"  # FACT не даёт цвет без финансовых данных
    assert one["sent"] is False and one["human_gate"] is True


@pytest.mark.auth_enforced
def test_self_confirm_by_fund_account_is_refused(http, ledger):
    client, _ = http
    founder = client("self-founder@example.test", [("founder", NEW)])
    analyst = client("self-analyst@example.test", [("fund_staff", "*")])
    pid = _report(founder, NEW)
    assert _post(analyst, f"/s4/promises/{pid}/propose",
                 {"status_candidate": "HIT", "evidence": "синт. акт"}).status_code == 201
    r = _post(analyst, f"/s4/promises/{pid}/confirm")
    assert r.status_code == 403 and r.get_json()["code"] == "same_account"
    assert ledger.store.promise_latest(pid)["evidence_status"] == "CLAIM"


@pytest.mark.auth_enforced
def test_candidate_miss_is_not_fact_in_s5(http, ledger):
    client, _ = http
    founder = client("miss-founder@example.test", [("founder", NEW)])
    analyst = client("miss-analyst@example.test", [("fund_staff", "*")])
    _report(founder, NEW)
    assert _post(analyst, f"/s4/companies/{NEW}/review").status_code == 200    # просрочка → кандидат MISS
    s = analyst.get("/s5/today/" + NEW).get_json()["promises_summary"]
    assert s["candidate_miss"] == 1 and s["fact"] == 0 and s["by_status"] == {"OPEN": 1}


@pytest.mark.auth_enforced
def test_foreign_scope_is_closed_and_ids_not_leaked(http, ledger):
    client, _ = http
    _report(client("sc-f1@example.test", [("founder", NEW)]), NEW)
    _report(client("sc-f2@example.test", [("founder", OTHER)]), OTHER)

    inv_other = client("sc-inv2@example.test", [("investor", OTHER)])
    resp = inv_other.get("/s5/today")
    assert [r["company_id"] for r in resp.get_json()["companies"]] == [OTHER]
    assert NEW not in resp.get_data(as_text=True)                  # чужой идентификатор не выводится
    assert inv_other.get("/s5/today/" + NEW).status_code == 403
    assert inv_other.get("/s5/today/SYN-S4-NOPE").status_code == 403   # неизвестное и чужое неразличимы

    inv_new = client("sc-inv1@example.test", [("investor", NEW)])
    assert [r["company_id"] for r in inv_new.get("/s5/today").get_json()["companies"]] == [NEW]

    inv_none = client("sc-inv0@example.test", [("investor", "SYN-S4-EMPTY")])
    assert inv_none.get("/s5/today").get_json()["companies"] == []

    both = client("sc-fund@example.test", [("fund_staff", "*")]).get("/s5/today").get_json()["companies"]
    assert {NEW, OTHER} <= {r["company_id"] for r in both}
    assert len([r for r in both if r["company_id"].startswith("SYN-S5-")]) == 6   # прежние шесть не потеряны
    for role in ("founder", "expert"):
        c = client("sc-%s@example.test" % role, [(role, NEW)])
        assert c.get("/s5/today").status_code == 403 and c.get("/s5/today/" + NEW).status_code == 403


@pytest.mark.auth_enforced
def test_unavailable_ledger_gives_no_false_confidence(http, ledger, monkeypatch):
    client, _ = http
    _report(client("un-f@example.test", [("founder", NEW)]), NEW)
    owner = client("un-owner@example.test", [("owner", "*")])
    healthy = _row(owner.get("/s5/today").get_json(), "SYN-S5-01")
    assert healthy["color"] == "GREEN" and healthy["assessment"]["complete"] is True   # реестр пуст, признаков нет

    def boom(*a, **k):
        raise sqlite3.OperationalError("secret-internal-detail")
    monkeypatch.setattr(ledger.store, "promises_for", boom)
    monkeypatch.setattr(ledger.store, "synthetic_company_ids", boom)

    resp = owner.get("/s5/today")
    assert resp.status_code == 200 and "secret-internal-detail" not in resp.get_data(as_text=True)
    body = resp.get_json()
    assert body["registry_status"] == "unavailable"
    assert NEW not in [r["company_id"] for r in body["companies"]]
    row = _row(body, "SYN-S5-01")                                  # раньше был GREEN
    assert row["color"] is None and row["state"] == "UNEVALUATED"
    assert row["promises_source"] == "ledger_unavailable" and "ledger_unavailable" in row["assessment"]["gaps"]
    # плохие новости по деньгам не прячутся: красный остаётся красным, с пометкой
    red = _row(body, "SYN-S5-03")
    assert red["color"] == "RED" and "ledger_unavailable" in red["assessment"]["gaps"]

    r = owner.get("/s5/today/" + NEW)
    assert r.status_code == 503 and "secret-internal-detail" not in r.get_data(as_text=True)
    assert r.get_json()["assessment"]["complete"] is False


def test_non_synthetic_company_not_listed(ledger):
    row = ledger.store.synthetic_company_ids()
    assert row == []
    ledger.store.append_event({
        "event_id": "REP-real", "kind": "REPORT", "company_id": "REAL-1", "ref_id": None, "body": "x",
        "period": "p", "actor": "a@example.test", "actor_role": "founder", "at": "2026-12-07T00:00:00Z",
        "synthetic": False, "consent_ref": "pdn:1"})
    ledger.store.append_event({
        "event_id": "REP-syn", "kind": "REPORT", "company_id": "SYN-X", "ref_id": None, "body": "x",
        "period": "p", "actor": "a@example.test", "actor_role": "founder", "at": "2026-12-07T00:00:00Z",
        "synthetic": True, "consent_ref": None})
    assert ledger.store.synthetic_company_ids() == ["SYN-X"]
    assert ledger.store.synthetic_company_ids({"REAL-1"}) == []
