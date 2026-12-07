"""HQ-030 / PM-01-DEV-006: S5 читает общий реестр S4 (не память), доступ — как в #151; отчёт атомарен.

Только синтетика (SYN-*, @example.test). Пороги — D68: красный < 9, жёлтый 9–12 включительно, зелёный > 12.
"""
import os
import sqlite3
import uuid
from datetime import date

import pytest

from promise_ledger import Ledger, LedgerStore, Principal
from promise_ledger.store import Conflict
from test_hq030_s4_promise_ledger import TODAY
from tests.test_mos4_portfolio import http  # noqa: F401

CO = "SYN-S5-01"           # синтетика S5: runway 19,5 → зелёный по деньгам
FUND = Principal("analyst-link@example.test", (("fund_staff", "*"),))
FOUNDER = Principal("founder-link@example.test", (("founder", CO),))
PG_URL = os.environ.get("HQ018_PG_URL", "")


@pytest.fixture
def shared_ledger(tmp_path):
    import app as appmod
    old = appmod.app.extensions["promise_ledger"]
    led = Ledger(LedgerStore("sqlite:///" + str(tmp_path / "s5link.db")), today=lambda: date(2026, 12, 7))
    appmod.app.extensions["promise_ledger"] = led
    yield led
    appmod.app.extensions["promise_ledger"] = old


def _overdue(led):
    p = led.create_promise(FOUNDER, CO, {"text": "синтетическое обещание", "due": "2026-10-01",
                                         "date_made": "2026-09-01"})
    return p["promise_id"]


@pytest.mark.auth_enforced
def test_s5_reads_shared_ledger_and_confirmed_status_flips_color(http, shared_ledger):
    client, anon = http
    owner = client("link-owner@example.test", [("owner", "*")])
    assert anon.get("/s5/today/" + CO).status_code == 401

    # пустой реестр: источник — ledger, обещаний нет, неизвестные признаки не нужны
    empty = owner.get("/s5/today/" + CO).get_json()
    assert empty["promises_source"] == "ledger" and empty["color"] == "GREEN"

    pid = _overdue(shared_ledger)
    shared_ledger.review(FUND, CO)                      # кандидат MISS, статус не меняется (правило 4)
    row = owner.get("/s5/today/" + CO).get_json()
    assert row["color"] == "GREEN"                      # кандидат не считается MISS
    assert row["unknown_signals"][0]["fields"] == ["thesis_bearing", "missing_from_update"]
    assert row["risk_absence_proven"] is False

    shared_ledger.propose(FUND, pid, {"status_candidate": "MISS", "evidence": "синт. акт"})
    shared_ledger.confirm(Principal("analyst-2-link@example.test", (("fund_staff", "*"),)), pid)
    row = owner.get("/s5/today/" + CO).get_json()
    assert row["color"] == "YELLOW" and row["sent"] is False
    assert any(d["code"] == "slip_or_miss" for d in row["drivers"])


@pytest.mark.auth_enforced
def test_s5_ledger_scope_foreign_company_and_roles(http, shared_ledger):
    client, _ = http
    _overdue(shared_ledger)
    inv = client("link-inv@example.test", [("investor", "SYN-S5-02")])
    assert inv.get("/s5/today/" + CO).status_code == 403            # чужая компания
    assert [r["company_id"] for r in inv.get("/s5/today").get_json()["companies"]] == ["SYN-S5-02"]
    for role in ("founder", "expert"):
        c = client("link-%s@example.test" % role, [(role, CO)])
        assert c.get("/s5/today/" + CO).status_code == 403
        assert c.get("/s5/today").status_code == 403


# ------------------------------------------------------ отчёт: одна транзакция
def _event(eid):
    return {"event_id": eid, "kind": "REPORT", "company_id": "SYN-ATOM", "ref_id": None, "body": "синт.",
            "period": "2026-Q4", "actor": "f@example.test", "actor_role": "founder", "at": "2026-12-07T00:00:00Z",
            "synthetic": True, "consent_ref": None}


def _promise(led, pid, eid, **over):
    row = led._build_promise(FOUNDER_ATOM, "SYN-ATOM", {"text": "синт.", "due": "2027-01-31"})
    row.update(promise_id=pid, update_ref=eid, **over)
    return row


FOUNDER_ATOM = Principal("f@example.test", (("founder", "SYN-ATOM"),))


def _stores(tmp_path):
    yield "sqlite", LedgerStore("sqlite:///" + str(tmp_path / "atom.db"))
    if PG_URL:
        yield "postgres", LedgerStore(PG_URL)


@pytest.mark.parametrize("failure", ["unique", "not_null"])
def test_report_rolls_back_on_second_insert_failure(tmp_path, failure):
    for name, store in _stores(tmp_path):
        led = Ledger(store, today=lambda: TODAY)
        eid, a, b = "REP-" + uuid.uuid4().hex[:10], "PRM-" + uuid.uuid4().hex[:10], "PRM-" + uuid.uuid4().hex[:10]
        first = _promise(led, a, eid)
        second = {**first} if failure == "unique" else _promise(led, b, eid, due=None)
        with pytest.raises((Conflict, sqlite3.IntegrityError, Exception)) as exc:
            store.append_report(_event(eid), [first, second])
        assert exc.type is not AssertionError, name
        assert store.event(eid) is None, name           # событие откатилось
        assert store.promise_latest(a) is None, name    # и первое обещание тоже


def test_report_commits_together(tmp_path):
    for name, store in _stores(tmp_path):
        led = Ledger(store, today=lambda: TODAY)
        eid, a = "REP-" + uuid.uuid4().hex[:10], "PRM-" + uuid.uuid4().hex[:10]
        ev, created = store.append_report(_event(eid), [_promise(led, a, eid)])
        assert ev["event_id"] == eid and created[0]["update_ref"] == eid, name
