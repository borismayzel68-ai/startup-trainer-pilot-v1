"""KABINET-V04-FIX-02 (#114): ID созданного вопроса при конкурентном создании, однозначная привязка полномочий
к организации, регрессия FIX-01, межорганизационный доступ. Только синтетика (VC-99x, org-a/org-b, @example.test).
Каждый тест идёт на SQLite; на PostgreSQL — при KABINET_PG_URL=postgresql://... (иначе skip, как HQ-018)."""
import os
import threading

import pytest

from test_auth import BASE, CLIENT_ID, appmod, make_client  # noqa: F401
from auth_store import AuthStore
from cabinet_project import blueprint as bpmod

pytestmark = pytest.mark.auth_enforced
PG_URL = os.environ.get("KABINET_PG_URL", "")
P1, P2 = "VC-991", "VC-992"
API = "/api/cabinet/project/%s/questions"


@pytest.fixture(params=["sqlite", "postgres"])
def env(request, monkeypatch):
    if request.param == "postgres":
        if not PG_URL.startswith("postgresql://"):
            pytest.skip("KABINET_PG_URL не задан")
        store = AuthStore(PG_URL)
        store._run("TRUNCATE cabinet_questions, access_invites, role_grants, audit_log, users RESTART IDENTITY CASCADE")
    else:
        store = AuthStore("sqlite:///:memory:")
    monkeypatch.setenv("GOOGLE_CLIENT_ID", CLIENT_ID)
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "synthetic-secret")
    monkeypatch.setenv("AUTH_ALLOWLIST", "boris@example.test:owner")
    appmod.SESSIONS.clear()
    old = appmod.app.extensions["auth_store"]
    appmod.app.extensions["auth_store"] = store
    appmod.app.testing = True
    yield store
    appmod.app.extensions["auth_store"] = old


def user(env, email, grants, invites):
    """grants: [(role, scope)] в role_grants; invites: [(tenant, role, scope)] в access_invites (SQL напрямую,
    чтобы можно было задать founder:* как в test_founder_star_scope_forbidden)."""
    for t, r, s in invites:
        env._run("INSERT INTO access_invites (tenant_id, email, role, scope, created_at) VALUES (?, ?, ?, ?, ?)",
                 (t, email, r, s, "2026-01-01"))
    c, _ = make_client(env, email, grants)
    return c


def post(c, path, body):
    return c.post(path, json=body, base_url=BASE, headers={"X-CSRF-Token": c.csrf})


def get(c, path):
    return c.get(path, base_url=BASE)


def ask(c, text, project=P1):
    return post(c, API % project, {"text": text, "category": "Общий вопрос"})


def code(r):
    return r.status_code, (r.get_json() or {}).get("code")


# ------------------------------------------------- 1. конкурентное создание вопроса: ID своей строки
def test_concurrent_create_returns_own_id(env, monkeypatch):
    """Два одновременных создания одним менеджером (двойной клик / две вкладки). Барьер после INSERT
    гарантирует чередование INSERT A, INSERT B, затем чтение ID. До FIX-02 оба ответа получали max(id)."""
    m = user(env, "mgr@example.test", [("fund_staff", "*")], [("org-a", "fund_staff", "*")])
    real_q, gate = bpmod._q, threading.Barrier(2, timeout=5)

    def slow_q(sql, *a, **kw):
        out = real_q(sql, *a, **kw)
        if sql.lstrip().upper().startswith("INSERT INTO CABINET_QUESTIONS"):
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass
        return out
    monkeypatch.setattr(bpmod, "_q", slow_q)
    out = {}

    def go(text):
        r = ask(m, text)
        out[text] = (r.status_code, r.get_json()["question"])
    ts = [threading.Thread(target=go, args=(t,)) for t in ("Вопрос A", "Вопрос B")]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert {k: v[0] for k, v in out.items()} == {"Вопрос A": 201, "Вопрос B": 201}
    assert out["Вопрос A"][1]["text"] == "Вопрос A" and out["Вопрос B"][1]["text"] == "Вопрос B"
    assert out["Вопрос A"][1]["id"] != out["Вопрос B"][1]["id"]
    listed = {q["id"]: q["text"] for q in get(m, API % P1).get_json()["questions"]}
    assert listed == {v[1]["id"]: k for k, v in out.items()}


def test_parallel_create_many(env):
    """Нагрузочный вариант без барьера: 8 потоков, каждый получает свою карточку."""
    m = user(env, "mgr@example.test", [("fund_staff", "*")], [("org-a", "fund_staff", "*")])
    out = []

    def go(i):
        r = ask(m, "Q%d" % i)
        out.append((r.status_code, "Q%d" % i, r.get_json()["question"]))
    ts = [threading.Thread(target=go, args=(i,)) for i in range(8)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert all(s == 201 and q["text"] == t for s, t, q in out)
    assert len({q["id"] for _s, _t, q in out}) == 8


# ------------------------------------------------- 2. FIX-01 сохранён (org-a, VC-991)
def test_fix01_staff_star_no_conflict_allowed(env):
    m = user(env, "s1@example.test", [("fund_staff", "*")], [("org-a", "fund_staff", "*")])
    assert ask(m, "ok").status_code == 201


def test_fix01_staff_star_plus_founder_project_conflict(env):
    m = user(env, "s2@example.test", [("fund_staff", "*"), ("founder", P1)],
             [("org-a", "fund_staff", "*"), ("org-a", "founder", P1)])
    assert code(get(m, API % P1)) == (403, "role_conflict")


def test_fix01_staff_star_plus_founder_star_conflict(env):
    m = user(env, "s3@example.test", [("fund_staff", "*"), ("founder", "*")],
             [("org-a", "fund_staff", "*"), ("org-a", "founder", "*")])
    assert code(get(m, API % P1)) == (403, "role_conflict")


def test_fix01_founder_star_denied_founder_project_allowed(env):
    f_star = user(env, "f1@example.test", [("founder", "*")], [("org-a", "founder", "*")])
    assert get(f_star, API % P1).status_code == 403
    f = user(env, "f2@example.test", [("founder", P1)], [("org-a", "founder", P1)])
    r = get(f, API % P1)
    assert r.status_code == 200 and r.get_json()["kind"] == "founder"


# ------------------------------------------------- 3. однозначная привязка к организации
def test_authority_in_two_orgs_denied_even_if_only_one_matches_project(env):
    """fund_staff:* в org-a + fund_staff:VC-992 в org-b. До FIX-02 для VC-991 молча выбиралась org-a."""
    m = user(env, "two@example.test", [("fund_staff", "*"), ("fund_staff", P2)],
             [("org-a", "fund_staff", "*"), ("org-b", "fund_staff", P2)])
    assert code(get(m, API % P1)) == (403, "tenant_ambiguous")
    assert code(ask(m, "x")) == (403, "tenant_ambiguous")


def test_same_grant_invited_in_two_orgs_denied(env):
    f = user(env, "dup@example.test", [("founder", P1)], [("org-a", "founder", P1), ("org-b", "founder", P1)])
    assert code(get(f, API % P1)) == (403, "tenant_ambiguous")


def test_non_cabinet_role_in_other_org_also_ambiguous(env):
    """Полномочия пользователя (любая роль с грантом) в двух организациях — отказ до однозначного выбора."""
    m = user(env, "inv@example.test", [("fund_staff", "*"), ("investor", "*")],
             [("org-a", "fund_staff", "*"), ("org-b", "investor", "*")])
    assert code(get(m, API % P1)) == (403, "tenant_ambiguous")


def test_unbacked_grant_does_not_borrow_other_grants_org(env):
    """Грант fund_staff:* без приглашения + приглашённый fund_staff:VC-992 в org-a. Для VC-991 полномочия
    даёт только неподтверждённый грант → отказ (до FIX-02 тоже отказ; фиксируем)."""
    m = user(env, "env@example.test", [("fund_staff", "*"), ("fund_staff", P2)], [("org-a", "fund_staff", P2)])
    assert code(get(m, API % P1)) == (403, "tenant_unconfirmed")
    assert get(m, API % P2).status_code == 200


def test_invite_without_grant_in_other_org_ignored(env):
    """Неиспользованное приглашение (гранта нет) в org-b полномочий не даёт и привязку не ломает."""
    m = user(env, "pend@example.test", [("fund_staff", "*")],
             [("org-a", "fund_staff", "*"), ("org-b", "owner", "*")])
    assert get(m, API % P1).status_code == 200


# ------------------------------------------------- 4. межорганизационный доступ к объектам
def test_cross_org_objects_invisible_and_immutable(env):
    ma = user(env, "ma@example.test", [("fund_staff", "*")], [("org-a", "fund_staff", "*")])
    mb = user(env, "mb@example.test", [("fund_staff", "*")], [("org-b", "fund_staff", "*")])
    fa = user(env, "fa@example.test", [("founder", P1)], [("org-a", "founder", P1)])
    qb = ask(mb, "Вопрос org-b").get_json()["question"]
    assert get(ma, API % P1).get_json()["questions"] == []
    assert get(fa, API % P1).get_json()["questions"] == []
    base = API % P1 + "/%d" % qb["id"]
    for c, act, body in ((fa, "answer", {"answer": "чужое", "expected_version": 1}),
                         (ma, "clarify", {"note": "чужое", "expected_version": 1}),
                         (ma, "accept", {"expected_version": 1})):
        r = post(c, base + "/" + act, body)
        assert r.status_code == 404 and "question" not in r.get_json()
    got = get(mb, API % P1).get_json()["questions"]
    assert [(q["id"], q["status"], q["version"], q["answer"]) for q in got] == [(qb["id"], "waiting", 1, "")]
