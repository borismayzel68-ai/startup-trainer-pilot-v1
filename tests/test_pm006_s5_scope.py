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
