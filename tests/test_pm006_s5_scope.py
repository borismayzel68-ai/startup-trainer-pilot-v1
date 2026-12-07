"""PM-01-DEV-006: S5 must apply the same scope as portfolio."""
import pytest
from flask import Flask
import auth
from s5_monitor.blueprint import bp

@pytest.fixture
def client(monkeypatch):
    app = Flask(__name__)
    app.config.update(TESTING=True, AUTH_ENFORCED=True)
    app.register_blueprint(bp)
    monkeypatch.setattr(auth, "audit", lambda *a, **k: None)
    def make(grants):
        monkeypatch.setattr(auth, "current_user", lambda: {"email": "syn@example.test", "grants": grants} if grants else None)
        return app.test_client()
    return make

@pytest.mark.parametrize("role,scope,count", [
    ("owner", "*", 6), ("fund_staff", "*", 6),
    ("investor", "*", 6), ("investor", "SYN-S5-02", 1),
    ("investor", "SYN-OTHER", 0),
])
def test_pm006_list_scope(client, role, scope, count):
    response = client([(role, scope)]).get("/s5/today")
    assert response.status_code == 200
    rows = response.get_json()["companies"]
    assert len(rows) == count
    if count == 1:
        assert rows[0]["company_id"] == scope

def test_pm006_detail_scope(client):
    c = client([("investor", "SYN-S5-02")])
    assert c.get("/s5/today/SYN-S5-02").status_code == 200
    assert c.get("/s5/today/SYN-S5-01").status_code == 403
    assert c.get("/s5/today/SYN-UNKNOWN").status_code == 403

@pytest.mark.parametrize("role", ["founder", "fund_staff", "owner"])
def test_pm006_non_global_grants_denied(client, role):
    c = client([(role, "SYN-S5-02")])
    assert c.get("/s5/today").status_code == 403
    assert c.get("/s5/today/SYN-S5-02").status_code == 403


# --- B1: real AuthStore + session["uid"] (no monkeypatch of auth.current_user) ---
from tests.test_mos4_portfolio import http  # noqa: E402,F401  (existing portfolio fixture)


@pytest.mark.auth_enforced
def test_pm006_s5_real_authstore_session(http):
    client, anon = http
    assert anon.get("/s5/today").status_code == 401

    inv = client("s5inv@example.test", [("investor", "SYN-S5-02")])
    rows = inv.get("/s5/today").get_json()["companies"]
    assert [r["company_id"] for r in rows] == ["SYN-S5-02"]
    assert inv.get("/s5/today/SYN-S5-02").status_code == 200
    assert inv.get("/s5/today/SYN-S5-01").status_code == 403

    for role in ("founder", "expert"):
        c = client("s5%s@example.test" % role, [(role, "SYN-S5-02")])
        assert c.get("/s5/today").status_code == 403
        assert c.get("/s5/today/SYN-S5-02").status_code == 403


@pytest.mark.auth_enforced
def test_pm006_s5_real_authstore_revoke_and_block(http):
    import app as appmod
    client, _ = http
    store = appmod.app.extensions["auth_store"]

    c = client("s5rev@example.test", [("investor", "SYN-S5-02")])
    user = store.user_by_email("s5rev@example.test")
    assert c.get("/s5/today/SYN-S5-02").status_code == 200
    store.revoke(user["id"], "investor", "SYN-S5-02")  # revoked grant closes access at once
    assert c.get("/s5/today/SYN-S5-02").status_code == 403
    assert c.get("/s5/today").status_code == 403

    b = client("s5blk@example.test", [("investor", "SYN-S5-02")])
    buser = store.user_by_email("s5blk@example.test")
    assert b.get("/s5/today").status_code == 200
    store.block_user(buser["id"])
    assert b.get("/s5/today").status_code == 403
    assert b.get("/s5/today/SYN-S5-02").status_code == 403
    store.unblock_user(buser["id"])  # session is kept, access returns only after unblock
    assert b.get("/s5/today/SYN-S5-02").status_code == 200
