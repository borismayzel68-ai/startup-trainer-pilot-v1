"""Локальный сервер для браузерного E2E KABINET v0.4: синтетические пользователи/приглашения в памяти, сессионные cookie
подписываются тем же ключом приложения (публичного обхода OAuth НЕ добавляется: маршрутов входа не появляется).
Запуск: python scripts/cabinet_v04_e2e_server.py <port> <cookies.json>"""
import json, os, sys
os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["SESSION_DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SESSION_SECRET"] = "synthetic-e2e-secret"
os.environ["AUTH_ALLOWLIST"] = "mgr@example.test:fund_staff,founder@example.test:founder:VC-991"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as appmod  # noqa: E402
st = appmod.app.extensions["auth_store"]
out = {}
for email, role, scope in (("mgr@example.test", "fund_staff", "*"), ("founder@example.test", "founder", "VC-991")):
    st.create_invite(email, role, scope, tenant_id="org-e2e")
    u = st.upsert_user(email, "Synthetic")
    st.ensure_grant(u["id"], role, scope)
    ser = appmod.app.session_interface.get_signing_serializer(appmod.app)
    out[role] = ser.dumps({"uid": u["id"], "csrf": "csrf-" + role})
json.dump(out, open(sys.argv[2], "w"))
appmod.app.run("127.0.0.1", int(sys.argv[1]), threaded=True, use_reloader=False)
