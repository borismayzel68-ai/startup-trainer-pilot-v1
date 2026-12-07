"""KABINET v0.4 (#114): двусторонний обмен «вопрос менеджера ↔ ответ основателя» по проекту.
Менеджер = fund_staff/owner, основатель = founder (новых ролей нет). auth.py, формат AUTH_ALLOWLIST и схема
role_grants не менялись. Арендатор (tenant) берётся ТОЛЬКО из ровно одного действующего приглашения access_invites
(role_grants tenant_id не хранит): env-only грант, неоднозначная привязка, отозванное приглашение → отказ.
Все выборки и изменения ограничены tenant_id + project_id из доверенной серверной авторизации."""
from __future__ import annotations

import json
import re
from datetime import date
from urllib.parse import urlsplit

from flask import Blueprint, current_app, jsonify, render_template, request

import auth

bp = Blueprint("cabinet_project", __name__)

MANAGER_ROLES = ("fund_staff", "owner")
FOUNDER_ROLES = ("founder",)
ALL_ROLES = MANAGER_ROLES + FOUNDER_ROLES
CATEGORIES = ("Суть технологии", "Патенты / ИС", "Рынок и продажи", "Команда", "Общий вопрос")
PROJECT_RE = re.compile(r"^[A-Za-z0-9._-]{1,40}$")
LIMITS = {"question": 2000, "answer": 5000, "label": 200, "url": 2000, "note": 2000}
COLS = ("id", "project_id", "category", "due_date", "question_text", "status", "answer_text", "evidence_url",
        "evidence_label", "return_note", "history_json", "version", "created_at", "updated_at")


def _project(kwargs):
    pid = kwargs.get("project_id")
    return pid if pid and PROJECT_RE.match(pid) else None


def _json(payload, status=200):
    resp = jsonify(payload)
    resp.status_code = status
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _err(status, code, message, **extra):
    return _json({"error": message, "code": code, **extra}, status)


def _deny(user, why, status=403):
    auth.audit("view" if request.method == "GET" else "change", request.path, "deny",
               actor=user["email"] if user else None, detail="cabinet:" + why)
    return _err(status, why, "Доступ запрещён" if status == 403 else "Не найдено")


# ------------------------------------------------------------ авторизация и арендатор
def resolve(project_id, allowed_kinds):
    """→ (ctx, None) или (None, response). ctx = {kind, tenant, user_id, email, roles}.
    Правила: founder — только явный scope == project_id (не '*'); fund_staff/owner — scope '*' или project_id;
    одновременно founder и менеджер → отказ (конфликт ролей); tenant — из ровно одного действующего приглашения."""
    user = auth.current_user()
    if not user or not PROJECT_RE.match(project_id or ""):
        return None, _deny(user, "bad_project", 404)
    grants = set(user["grants"])
    founder = [("founder", s) for r, s in grants if r == "founder" and s == project_id]
    manager = [(r, s) for r, s in grants if r in MANAGER_ROLES and s in ("*", project_id)]
    if manager and any(r in FOUNDER_ROLES for r, _s in grants):
        return None, _deny(user, "role_conflict")  # founder с ЛЮБЫМ scope (в т.ч. '*') + менеджер
    if not founder and not manager:
        return None, _deny(user, "no_project_grant")
    kind = "founder" if founder else "manager"
    if kind not in allowed_kinds:
        return None, _deny(user, "role_not_allowed")
    # FIX-02: организация — только из приглашений, подтверждающих ДЕЙСТВУЮЩИЕ гранты пользователя (любой роли).
    # Полномочия в >1 организации → отказ, даже если проекту соответствует одна; грант без приглашения не подтверждён.
    bound = [(t, r, s) for t, r, s in auth.store().invites_with_tenant(user["email"]) if (r, s) in grants]
    if len({t for t, _r, _s in bound}) > 1:
        return None, _deny(user, "tenant_ambiguous")
    relevant = set(founder or manager)
    tenants = {t for t, r, s in bound if (r, s) in relevant}
    if not tenants:
        return None, _deny(user, "tenant_unconfirmed")
    return {"kind": kind, "tenant": tenants.pop(), "user_id": user["id"], "email": user["email"]}, None


# ------------------------------------------------------------------ хранилище
def _q(sql, params=(), *, fetch=False, rowcount=False, insert_id=False):
    st = auth.store()
    if st.pg:
        sql = sql.replace("?", "%s") + (" RETURNING id" if insert_id else "")
    with st._conn() as conn:
        cur = conn.execute(sql, params)
        if insert_id:  # ID именно этой вставки (FIX-02): PG — RETURNING, SQLite — lastrowid того же курсора
            return cur.fetchone()[0] if st.pg else cur.lastrowid
        if rowcount:
            return cur.rowcount
        return cur.fetchall() if fetch else None


def _card(row):
    d = dict(zip(COLS, row))
    return {"id": d["id"], "project_id": d["project_id"], "category": d["category"], "due": d["due_date"] or "",
            "text": d["question_text"], "status": d["status"], "answer": d["answer_text"], "url": d["evidence_url"],
            "label": d["evidence_label"], "return_note": d["return_note"], "version": d["version"],
            "history": json.loads(d["history_json"] or "[]"), "created": str(d["created_at"]),
            "changed": str(d["updated_at"])}


def _get(ctx, project_id, qid):
    rows = _q("SELECT " + ", ".join(COLS) + " FROM cabinet_questions WHERE id = ? AND tenant_id = ? AND project_id = ?",
              (qid, ctx["tenant"], project_id), fetch=True)
    return rows[0] if rows else None


def list_cards(ctx, project_id):
    rows = _q("SELECT " + ", ".join(COLS) + " FROM cabinet_questions WHERE tenant_id = ? AND project_id = ? "
              "ORDER BY id", (ctx["tenant"], project_id), fetch=True)
    return [_card(r) for r in rows]


def _valid_url(v):
    if not v:
        return True
    if len(v) > LIMITS["url"] or re.search(r"\s", v):
        return False
    try:
        u = urlsplit(v)
        return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password
    except ValueError:
        return False


def _body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _text(data, key, limit, required=False):
    v = data.get(key, "")
    if not isinstance(v, str):
        return None
    v = v.strip()
    if len(v) > limit or (required and not v):
        return None
    return v


def _expected(data):
    v = data.get("expected_version")
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 1 else None


def _transition(ctx, project_id, qid, allowed_status, new_status, fields, event, note=None, resolved=False):
    """Одно условное UPDATE по id+tenant+project+version+текущий статус; version повышается. 2xx — одному из двух
    одновременных запросов, второй получает 409 с актуальной карточкой."""
    data = _body()
    expected = _expected(data)
    if expected is None:
        return _err(400, "expected_version_required", "Укажите expected_version.")
    row = _get(ctx, project_id, qid)
    if row is None:
        return _deny({"email": ctx["email"]}, "not_found", 404)
    card = _card(row)
    if card["version"] != expected or card["status"] not in allowed_status:
        code = "version_conflict" if card["version"] != expected else "bad_state"
        return _err(409, code, "Вопрос изменился или находится в другом состоянии.", question=card)
    entry = {"event": event, "at": auth_now(), "by": ctx["kind"]}
    if note:
        entry["note"] = note
    if resolved and card["return_note"]:
        entry["resolved_note"] = card["return_note"]
    history = card["history"] + [entry]
    sets = {"status": new_status, "history_json": json.dumps(history, ensure_ascii=False), "updated_at": entry["at"]}
    sets.update(fields)
    marks = ", ".join("%s = ?" % k for k in sets) + ", version = version + 1"
    placeholders = ",".join("?" * len(allowed_status))
    n = _q("UPDATE cabinet_questions SET " + marks + " WHERE id = ? AND tenant_id = ? AND project_id = ? "
           "AND version = ? AND status IN (" + placeholders + ")",
           tuple(sets.values()) + (qid, ctx["tenant"], project_id, expected) + tuple(allowed_status), rowcount=True)
    fresh = _card(_get(ctx, project_id, qid))
    if n != 1:
        return _err(409, "version_conflict", "Вопрос уже изменён другим запросом.", question=fresh)
    auth.audit("change", request.path, "allow", actor=ctx["email"], detail="cabinet:%s q=%s v=%s" % (event, qid, fresh["version"]))
    return _json({"question": fresh})


def auth_now():
    from auth_store import utc_iso
    return utc_iso()


def _qid(raw):
    return int(raw) if raw.isdigit() and len(raw) < 12 else None


# ------------------------------------------------------------------ маршруты
@bp.get("/cabinet/project/<project_id>")
@auth.require_role(ALL_ROLES, scope=_project)
def page(project_id):
    ctx, resp = resolve(project_id, ("founder", "manager"))
    if resp:
        return resp  # браузеру JSON-отказ превращается в HTML-страницу (app.py, T-004)
    boot = {"project_id": project_id, "kind": ctx["kind"], "tenant": ctx["tenant"], "user": ctx["user_id"],
            "csrf": auth.csrf_token(), "questions": list_cards(ctx, project_id), "categories": list(CATEGORIES)}
    out = render_template("cabinet_project.html", boot=boot)
    r = current_app.make_response(out)
    r.headers["Cache-Control"] = "no-store"
    return r


@bp.get("/api/cabinet/project/<project_id>/questions")
@auth.require_role(ALL_ROLES, scope=_project)
def list_questions(project_id):
    ctx, resp = resolve(project_id, ("founder", "manager"))
    if resp:
        return resp
    return _json({"kind": ctx["kind"], "questions": list_cards(ctx, project_id)})


@bp.post("/api/cabinet/project/<project_id>/questions")
@auth.require_role(MANAGER_ROLES, scope=_project)
def create_question(project_id):
    ctx, resp = resolve(project_id, ("manager",))
    if resp:
        return resp
    data = _body()
    text = _text(data, "text", LIMITS["question"], required=True)
    category = data.get("category")
    due = data.get("due") or ""
    if text is None or category not in CATEGORIES or not isinstance(due, str):
        return _err(400, "invalid", "Проверьте текст вопроса и раздел.")
    if due:
        try:
            date.fromisoformat(due)
        except ValueError:
            return _err(400, "invalid_due", "Срок: дата в формате ГГГГ-ММ-ДД.")
    now = auth_now()
    hist = json.dumps([{"event": "Вопрос добавлен", "at": now, "by": "manager"}], ensure_ascii=False)
    new_id = _q("INSERT INTO cabinet_questions (tenant_id, project_id, category, due_date, question_text, created_by, "
                "status, history_json, version, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, 'waiting', ?, 1, ?, ?)",
                (ctx["tenant"], project_id, category, due or None, text, ctx["user_id"], hist, now, now), insert_id=True)
    card = _card(_get(ctx, project_id, new_id))
    auth.audit("change", request.path, "allow", actor=ctx["email"], detail="cabinet:create q=%s" % card["id"])
    return _json({"question": card}, 201)


def _gate(project_id, raw_qid, kinds):
    ctx, resp = resolve(project_id, kinds)
    if resp:
        return None, None, resp
    qid = _qid(raw_qid)
    if qid is None:
        return None, None, _deny({"email": ctx["email"]}, "not_found", 404)
    return ctx, qid, None


@bp.post("/api/cabinet/project/<project_id>/questions/<qid>/answer")
@auth.require_role(FOUNDER_ROLES, scope=_project)
def answer(project_id, qid):
    ctx, q, resp = _gate(project_id, qid, ("founder",))
    if resp:
        return resp
    data = _body()
    text = _text(data, "answer", LIMITS["answer"], required=True)
    label = _text(data, "label", LIMITS["label"])
    url = _text(data, "url", LIMITS["url"])
    if text is None or label is None or url is None:
        return _err(400, "invalid", "Введите ответ (до 5000 знаков).")
    if not _valid_url(url):
        return _err(400, "invalid_url", "Укажите действительную HTTPS-ссылку.")
    if label and not url:
        return _err(400, "label_without_url", "Добавьте ссылку или уберите название.")
    return _transition(ctx, project_id, q, ("waiting", "review"), "review",
                       {"answer_text": text, "evidence_url": url, "evidence_label": label},
                       "Ответ передан на проверку")


@bp.post("/api/cabinet/project/<project_id>/questions/<qid>/clarify")
@auth.require_role(MANAGER_ROLES, scope=_project)
def clarify(project_id, qid):
    ctx, q, resp = _gate(project_id, qid, ("manager",))
    if resp:
        return resp
    note = _text(_body(), "note", LIMITS["note"], required=True)
    if note is None:
        return _err(400, "invalid", "Укажите, что именно нужно уточнить.")
    return _transition(ctx, project_id, q, ("review",), "waiting", {"return_note": note},
                       "Запрошено уточнение", note=note)


@bp.post("/api/cabinet/project/<project_id>/questions/<qid>/accept")
@auth.require_role(MANAGER_ROLES, scope=_project)
def accept(project_id, qid):
    ctx, q, resp = _gate(project_id, qid, ("manager",))
    if resp:
        return resp
    # принятие закрывает вопрос; ответ при этом НЕ становится проверенным доказательством
    return _transition(ctx, project_id, q, ("review",), "closed", {"return_note": ""},
                       "Ответ принят", resolved=True)
