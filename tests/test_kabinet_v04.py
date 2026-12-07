"""KABINET v0.4 (#114): двусторонний обмен вопрос↔ответ. Только синтетика (VC-99x, @example.test).
Две отдельные сессии (две cookie-банки test_client) — это НЕ браузер; браузерный E2E см. docs/handoff/114_KABINET_V04.md."""
import hashlib
import json
import pathlib
import threading

import pytest

from test_auth import BASE, appmod, env, make_client, rows  # noqa: F401

pytestmark = pytest.mark.auth_enforced
ROOT = pathlib.Path(__file__).resolve().parents[1]
P1, P2 = "VC-991", "VC-992"
API = "/api/cabinet/project/%s/questions"


def who(env, email, role, scope, tenant="org-a"):
    env.create_invite(email, role, scope, tenant_id=tenant)
    return make_client(env, email, [(role, scope)])


def post(c, path, body=None, csrf=True):
    return c.post(path, json=body or {}, base_url=BASE, headers={"X-CSRF-Token": getattr(c, "csrf", "x")} if csrf else {})


def get(c, path, **kw):
    return c.get(path, base_url=BASE, **kw)


@pytest.fixture
def pair(env):
    m, _ = who(env, "mgr@example.test", "fund_staff", "*")
    f, _ = who(env, "founder@example.test", "founder", P1)
    return m, f


def ask(m, text="Кому принадлежат права?", project=P1):
    r = post(m, API % project, {"text": text, "category": "Патенты / ИС"})
    assert r.status_code == 201, r.get_json()
    return r.get_json()["question"]


# ---------------------------------------------------------------- (1) полный цикл
def test_full_cycle_two_sessions(pair, env):
    m, f = pair
    q = ask(m)
    assert q["status"] == "waiting" and q["version"] == 1
    assert [x["id"] for x in get(f, API % P1).get_json()["questions"]] == [q["id"]]
    base = API % P1 + "/%d" % q["id"]
    r = post(f, base + "/answer", {"answer": "Права у ООО", "url": "https://example.test/doc.pdf", "label": "Устав",
                                  "expected_version": 1})
    assert r.status_code == 200 and r.get_json()["question"]["status"] == "review" and r.get_json()["question"]["version"] == 2
    r = post(m, base + "/clarify", {"note": "Приложите договор", "expected_version": 2})
    c = r.get_json()["question"]
    assert r.status_code == 200 and c["status"] == "waiting" and c["return_note"] == "Приложите договор" and c["version"] == 3
    r = post(f, base + "/answer", {"answer": "Договор по ссылке", "url": "https://example.test/d2", "label": "Договор",
                                  "expected_version": 3})
    assert r.get_json()["question"]["version"] == 4
    r = post(m, base + "/accept", {"expected_version": 4})
    a = r.get_json()["question"]
    assert r.status_code == 200 and a["status"] == "closed" and a["version"] == 5 and a["return_note"] == ""
    events = [h["event"] for h in a["history"]]
    assert events == ["Вопрос добавлен", "Ответ передан на проверку", "Запрошено уточнение",
                      "Ответ передан на проверку", "Ответ принят"]
    assert a["history"][-1]["resolved_note"] == "Приложите договор" or a["history"][2]["note"] == "Приложите договор"
    # принятие не делает документ «проверенным»: поле/флаг достоверности отсутствует
    assert "verified" not in a and a["url"] == "https://example.test/d2"
    # закрытый вопрос больше не принимает ответ
    r = post(f, base + "/answer", {"answer": "ещё", "expected_version": 5})
    assert r.status_code == 409 and r.get_json()["code"] == "bad_state"
    assert rows(env, action="change", result="allow")


def test_page_f5_server_state_both_sides(pair):
    m, f = pair
    q = ask(m, "Вопрос <script>alert(1)</script>")
    for c, kind in ((m, "manager"), (f, "founder")):
        pages = [get(c, "/cabinet/project/" + P1, headers={"Accept": "text/html"}) for _ in range(2)]  # «F5»
        assert pages[0].status_code == 200 and pages[0].headers["Cache-Control"] == "no-store"
        t = pages[0].get_data(as_text=True)
        assert '"kind": "%s"' % kind in t or '"kind":"%s"' % kind in t
        assert "<script>alert(1)</script>" not in t and "\\u003cscript\\u003ealert(1)" in t
        assert "role-founder" not in t and "role-manager" not in t  # учебный переключатель убран
        assert 'action="/auth/logout"' in t
    assert get(f, API % P1).get_json()["questions"][0]["id"] == q["id"]


# ---------------------------------------------------------------- (2) доступ
def test_anonymous(env):
    c = appmod.app.test_client()
    assert get(c, API % P1).status_code == 401
    assert post(c, API % P1, {"text": "x", "category": "Команда"}).status_code == 401
    r = get(c, "/cabinet/project/" + P1, headers={"Accept": "text/html"})
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]


def test_founder_cannot_manage_even_direct(pair, env):
    m, f = pair
    q = ask(m)
    base = API % P1 + "/%d" % q["id"]
    post(f, base + "/answer", {"answer": "a", "expected_version": 1})
    assert post(f, API % P1, {"text": "сам себе", "category": "Команда"}).status_code == 403
    assert post(f, base + "/clarify", {"note": "n", "expected_version": 2}).status_code == 403
    assert post(f, base + "/accept", {"expected_version": 2}).status_code == 403
    assert get(m, API % P1).get_json()["questions"][0]["status"] == "review"
    assert rows(env, action="change", result="deny")


def test_manager_cannot_answer_and_investor_denied(pair, env):
    m, f = pair
    q = ask(m)
    assert post(m, API % P1 + "/%d/answer" % q["id"], {"answer": "a", "expected_version": 1}).status_code == 403
    inv, _ = who(env, "inv@example.test", "investor", "*")
    assert get(inv, API % P1).status_code == 403
    assert post(inv, API % P1, {"text": "x", "category": "Команда"}).status_code == 403


def test_foreign_project_denied(pair, env):
    m, f = pair
    ask(m, project=P2)
    assert get(f, API % P2).status_code == 403
    assert post(f, API % P2 + "/1/answer", {"answer": "a", "expected_version": 1}).status_code == 403
    r = get(f, "/cabinet/project/" + P2, headers={"Accept": "text/html"})
    assert r.status_code == 403


def test_founder_star_scope_forbidden(env):
    env._run("INSERT INTO access_invites (tenant_id, email, role, scope, created_at) VALUES "
             "('org-a','fs@example.test','founder','*','2026-01-01')")
    f, _ = make_client(env, "fs@example.test", [("founder", "*")])
    assert get(f, API % P1).status_code == 403


def test_csrf_required(pair):
    m, f = pair
    r = post(m, API % P1, {"text": "x", "category": "Команда"}, csrf=False)
    assert r.status_code == 403 and r.get_json()["code"] == "csrf"
    assert get(m, API % P1).get_json()["questions"] == []


def test_tenant_isolation(env):
    ma, _ = who(env, "ma@example.test", "fund_staff", "*", tenant="org-a")
    mb, _ = who(env, "mb@example.test", "fund_staff", "*", tenant="org-b")
    qa = ask(ma)
    assert get(mb, API % P1).get_json()["questions"] == []           # тот же project_id, другая организация
    r = post(mb, API % P1 + "/%d/accept" % qa["id"], {"expected_version": 1})
    assert r.status_code == 404 and "Кому" not in r.get_data(as_text=True)
    ask(mb, "Вопрос B")
    assert [x["text"] for x in get(ma, API % P1).get_json()["questions"]] == ["Кому принадлежат права?"]


def test_env_only_grant_and_ambiguous_tenant_and_conflict(env):
    f, _ = make_client(env, "envonly@example.test", [("fund_staff", "*")])  # грант без приглашения
    r = get(f, API % P1)
    assert r.status_code == 403 and r.get_json()["code"] == "tenant_unconfirmed"
    env.create_invite("amb@example.test", "fund_staff", "*", tenant_id="org-a")
    env.create_invite("amb@example.test", "owner", "*", tenant_id="org-b")
    a, u = make_client(env, "amb@example.test", [("fund_staff", "*"), ("owner", "*")])
    assert get(a, API % P1).get_json()["code"] == "tenant_ambiguous"
    env.create_invite("both@example.test", "fund_staff", "*", tenant_id="org-a")
    env.create_invite("both@example.test", "founder", P1, tenant_id="org-a")
    b, _ = make_client(env, "both@example.test", [("fund_staff", "*"), ("founder", P1)])
    assert get(b, API % P1).get_json()["code"] == "role_conflict"


def test_revoked_invite_or_grant_denied(pair, env):
    m, f = pair
    ask(m)
    assert get(f, API % P1).status_code == 200
    inv = env.list_invites("founder@")[0]["id"]
    env.revoke_invite(inv)
    assert get(f, API % P1).get_json()["code"] == "tenant_unconfirmed"
    u = env.user_by_email("mgr@example.test")
    env.revoke(u["id"], "fund_staff", "*")
    assert get(m, API % P1).status_code == 403
    env.block_user(env.user_by_email("founder@example.test")["id"])
    assert get(f, API % P1).status_code == 403


# ---------------------------------------------------------------- (3) атомарность
def test_stale_version_409_returns_current_card(pair):
    m, f = pair
    q = ask(m)
    base = API % P1 + "/%d" % q["id"]
    assert post(f, base + "/answer", {"answer": "v1", "expected_version": 1}).status_code == 200
    r = post(f, base + "/answer", {"answer": "v1-again", "expected_version": 1})
    j = r.get_json()
    assert r.status_code == 409 and j["code"] == "version_conflict" and j["question"]["answer"] == "v1"
    # менеджер принимает конкретную версию: основатель переотправил → accept по старой версии отклонён
    post(f, base + "/answer", {"answer": "v2", "expected_version": 2})
    r = post(m, base + "/accept", {"expected_version": 2})
    assert r.status_code == 409 and r.get_json()["question"]["answer"] == "v2"
    assert post(m, base + "/accept", {"expected_version": 3}).status_code == 200


def test_concurrent_same_version_one_wins(pair):
    m, f = pair
    q = ask(m)
    path = API % P1 + "/%d/answer" % q["id"]
    out, gate = [], threading.Barrier(2)

    def go(text):
        gate.wait()
        out.append(post(f, path, {"answer": text, "expected_version": 1}).status_code)
    ts = [threading.Thread(target=go, args=(t,)) for t in ("A", "B")]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(out) == [200, 409]
    got = get(m, API % P1).get_json()["questions"][0]
    assert got["version"] == 2 and len(got["history"]) == 2


def test_expected_version_required_and_validation(pair):
    m, f = pair
    q = ask(m)
    base = API % P1 + "/%d" % q["id"]
    assert post(f, base + "/answer", {"answer": "a"}).status_code == 400
    assert post(f, base + "/answer", {"answer": "a", "expected_version": "1"}).status_code == 400
    for body in ({"answer": ""}, {"answer": "x" * 5001}, {"answer": "a", "url": "http://example.test/x"},
                 {"answer": "a", "url": "javascript:alert(1)"}, {"answer": "a", "url": "https://u:p@example.test/"},
                 {"answer": "a", "label": "L"}, {"answer": "a", "url": "https://" + "a" * 2000 + ".test"}):
        assert post(f, base + "/answer", dict(body, expected_version=1)).status_code == 400, body
    assert post(f, base + "/answer", {"answer": "ok", "expected_version": 1}).status_code == 200
    assert post(m, base + "/clarify", {"note": " ", "expected_version": 2}).status_code == 400
    assert post(m, API % P1, {"text": "", "category": "Команда"}).status_code == 400
    assert post(m, API % P1, {"text": "t", "category": "Левая"}).status_code == 400
    assert post(m, API % P1, {"text": "t", "category": "Команда", "due": "31.12.2026"}).status_code == 400
    assert post(m, API % P1 + "/abc/accept", {"expected_version": 1}).status_code == 404
    assert post(m, API % P1 + "/999/accept", {"expected_version": 1}).status_code == 404


def test_no_store_and_no_internal_fields(pair):
    m, f = pair
    ask(m)
    r = get(f, API % P1)
    assert r.headers["Cache-Control"] == "no-store"
    card = r.get_json()["questions"][0]
    assert "tenant_id" not in card and "created_by" not in card and "email" not in json.dumps(card)


# ---------------------------------------------------------------- хранилище и шаблон
def test_migration_and_sqlite_equivalent(env):
    sql = (ROOT / "db/migrations/009_cabinet_questions.sql").read_text(encoding="utf-8")
    down = (ROOT / "db/migrations/down/009_cabinet_questions.down.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS cabinet_questions" in sql and "DROP TABLE IF EXISTS cabinet_questions" in down
    assert "DROP" not in sql and "tenant_id      TEXT NOT NULL," in sql and "project_id     TEXT NOT NULL," in sql
    cols = {r[1] for r in env._run("PRAGMA table_info(cabinet_questions)", fetch=True)}
    assert {"id", "tenant_id", "project_id", "category", "due_date", "question_text", "created_by", "status",
            "answer_text", "evidence_url", "evidence_label", "return_note", "version", "created_at",
            "updated_at", "history_json"} <= cols
    for c in cols:
        assert c in sql


def test_reference_and_template():
    ref = (ROOT / "docs/design/kabinet_v0.3.6_reference.html").read_bytes()
    assert hashlib.sha256(ref).hexdigest() == "2328661a7a7f0ddc7e3b8c1f22a72b266db89d0f2275d9ad3503585ce4699c46"
    t = (ROOT / "templates/cabinet_project.html").read_text(encoding="utf-8")
    css = ref.decode().split("<style>")[1].split("</style>")[0]
    assert css in t                                   # дизайн эталона сохранён дословно
    assert "role-manager" not in t and "nocvela.kabinet.demo01" not in t
    assert "innerHTML=" in t and "esc(" in t
