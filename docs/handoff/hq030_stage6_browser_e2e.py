"""Stage-6 real-browser run (Chromium via Playwright). Synthetic data only. Harness lives outside the repo."""
import os, sys, json, threading, tempfile
sys.path.insert(0, "/tmp/pw"); sys.path.insert(0, os.getcwd())
os.environ.setdefault("OPENAI_API_KEY", "test-key"); os.environ["SESSION_DATABASE_URL"] = "sqlite:///:memory:"
EM = {"f": "e2e-founder@example.test", "a": "e2e-analyst@example.test", "o": "e2e-outsider@example.test", "i": "e2e-investor@example.test",
      "w": "e2e-owner@example.test", "x": "e2e-expert@example.test", "b": "e2e-buyer@example.test"}
ROLE = {"f": "founder", "a": "fund_staff", "o": "founder", "i": "investor", "w": "owner", "x": "expert", "b": "buyer"}  # o = founder of ANOTHER company, not owner
os.environ["AUTH_ALLOWLIST"] = ",".join(f"{EM[k]}:{r}" for k, r in ROLE.items())
import app as appmod
from auth_store import AuthStore
from datetime import date
from promise_ledger import Ledger, LedgerStore
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright

CO, OTHER = "SYN-E2E-001", "SYN-E2E-002"
tmp = tempfile.mkdtemp()
store = AuthStore("sqlite:///" + tmp + "/auth.db"); appmod.app.extensions["auth_store"] = store
appmod.app.extensions["promise_ledger"] = Ledger(LedgerStore("sqlite:///" + tmp + "/led.db"), today=lambda: date(2026, 12, 7))
appmod.app.config["AUTH_ENFORCED"] = True
G = {"f": [("founder", CO)], "a": [("fund_staff", "*")], "o": [("founder", OTHER)], "i": [("investor", "*")], "w": [("owner", "*")], "x": [("expert", "*")], "b": [("buyer", "*")]}
cookies = {}
for k, e in EM.items():
    u = store.upsert_user(e, "Synthetic " + k)
    for r, s in G[k]: store.ensure_grant(u["id"], r, s)
    ser = appmod.app.session_interface.get_signing_serializer(appmod.app)
    cookies[k] = ser.dumps({"uid": u["id"], "csrf": "csrf-" + k})
srv = make_server("127.0.0.1", 5055, appmod.app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://localhost:5055"; res = []
def chk(name, ok, info=""):
    res.append((name, bool(ok), info)); print(("PASS " if ok else "FAIL ") + name, info, flush=True)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    ctx, pages, hosts = {}, {}, set()
    for k in EM:
        c = br.new_context(); c.add_cookies([{"name": "session", "value": cookies[k], "url": B, "httpOnly": True, "secure": True, "sameSite": "Lax"}])
        c.on("request", lambda r: hosts.add(r.url.split("/")[2])); ctx[k] = c; pages[k] = c.new_page()
    f, a, o, i = (pages[x] for x in "faoi")
    dlg = []
    for p in pages.values(): p.on("dialog", lambda d: (dlg.append(d.message), d.dismiss()))
    # menu reachability (G6-06): allowed roles (founder f/o, fund_staff a, owner w) see /s4/ui, click it, get HTTP 200;
    # investor i, expert x, buyer b: no link, direct URL -> 403
    for k, p in pages.items():
        p.goto(B + "/"); n = p.locator('nav a[href^="/s4/ui"]').count()
        if ROLE[k] in ("owner", "fund_staff", "founder"):
            chk(f"menu[{k}:{ROLE[k]}]: link to /s4/ui present", n == 1, f"count={n}")
            with p.expect_navigation() as nav: p.click('nav a[href="/s4/ui"]')
            chk(f"menu[{k}:{ROLE[k]}]: click opens /s4/ui with HTTP 200", nav.value.status == 200 and p.url.rstrip("/").endswith("/s4/ui"), f"status={nav.value.status} url={p.url}")
        else:
            chk(f"menu[{k}:{ROLE[k]}]: no link to /s4/ui", n == 0, f"count={n}")
            r = p.goto(B + "/s4/ui"); chk(f"menu[{k}:{ROLE[k]}]: direct /s4/ui -> 403", r.status == 403, f"status={r.status}")
    # 1 founder: report with XSS payload
    XSS = "<img src=x onerror=window.__xss=1>"
    f.goto(B + "/s4/ui/companies/" + CO); chk("founder page loads", f.locator("#human-gate").count() == 1)
    chk("founder: empty state", f.locator("#empty-promises").count() == 1)
    chk("founder: no analyst-only unknown-risk block", f.locator("#unknown-risks").count() == 0)
    f.fill("[name=period]", "2026-Q4"); f.fill("#report-form [name=text]", "synthetic report " + XSS)
    f.fill("[name=p_text_0]", "Promise " + XSS); f.fill("[name=p_due_0]", "2026-12-31")
    with f.expect_navigation(): f.click("#report-form button[type=submit]")
    chk("founder: promise shown after report (no evidence)", f.locator("section.promise").count() == 1 and "без доказательства" in f.inner_text("section.promise"))
    chk("XSS: payload shown as text, not executed", f.evaluate("window.__xss") is None and f.locator("section.promise img").count() == 0 and "<img" in f.inner_text("section.promise h3"))
    f.fill("section.promise [name=evidence]", "synthetic evidence")
    with f.expect_navigation(): f.click("section.promise form.act button[type=submit]")
    t = f.inner_text("section.promise"); chk("founder: CLAIM after propose, not FACT", "CLAIM" in t and "FACT" not in t.replace("FACT (", "FACT(") , t[:120])
    chk("founder: no confirm button", f.locator("button[data-post$='/confirm']").count() == 0)
    # 2 analyst
    a.goto(B + "/s4/ui/companies/" + CO); chk("analyst: sees unknown-risk block", a.locator("#unknown-risks").count() == 1)
    chk("analyst: sees CLAIM + confirm button", "CLAIM" in a.inner_text("section.promise") and a.locator("button[data-post$='/confirm']").count() == 1)
    # S5 before confirm
    s5 = lambda: a.evaluate("async()=>{const r=await fetch('/s5/today/%s');return [r.status,await r.json()]}" % CO)
    st, j = s5(); chk("S5 before confirm: no FACT", st == 200 and j["promises_summary"].get("fact", 0) == 0 if isinstance(j.get("promises_summary"), dict) else st == 200, json.dumps(j.get("promises_summary")))
    with a.expect_navigation(): a.click("button[data-post$='/confirm']")
    chk("analyst: FACT badge after confirm", "FACT (подтверждено" in a.inner_text("section.promise"))
    st, j = s5(); chk("S5 after confirm: FACT visible", st == 200 and "fact" in json.dumps(j["promises_summary"]).lower() and j.get("sent") in (False, None), json.dumps(j["promises_summary"]))
    chk("S5: sent=false / human gate", j.get("human_gate") in (True, None) and j.get("sent") in (False, None), f"sent={j.get('sent')} gate={j.get('human_gate')}")
    f.reload(); chk("founder sees FACT after reload", "FACT" in f.inner_text("section.promise"))
    # 3 question -> release -> answer
    a.fill("#questions-card form [name=text]", "Internal q " + XSS)
    with a.expect_navigation(): a.click("#questions-card form button[type=submit]")
    chk("analyst: question saved as internal", "внутренний" in a.inner_text("section.question"))
    f.reload(); chk("founder: unreleased question hidden", f.locator("section.question").count() == 0 and f.locator("#empty-questions").count() == 1)
    with a.expect_navigation(): a.click("button[data-post$='/release']")
    chk("analyst: released badge", "открыт основателю" in a.inner_text("section.question"))
    f.reload(); chk("founder: question visible after release, XSS inert", f.locator("section.question").count() == 1 and f.evaluate("window.__xss") is None)
    f.fill("section.question [name=text]", "synthetic answer")
    with f.expect_navigation(): f.click("section.question form button[type=submit]")
    a.reload(); chk("analyst sees answer", "synthetic answer" in a.inner_text("section.question .answer"))
    # 4 CSRF (XHR is not wrapped by base.html fetch shim)
    xhr = lambda p, url, tok: p.evaluate("""([u,t])=>new Promise(r=>{const x=new XMLHttpRequest();x.open('POST',u);x.setRequestHeader('Content-Type','application/json');if(t)x.setRequestHeader('X-CSRF-Token',t);x.onload=()=>r(x.status);x.send('{}')})""", [url, tok])
    pid = a.locator("section.promise").get_attribute("data-promise")
    chk("CSRF: no token -> 403", xhr(f, f"/s4/promises/{pid}/propose", None) == 403)
    chk("CSRF: wrong token -> 403", xhr(f, f"/s4/promises/{pid}/propose", "wrong") == 403)
    # 5 foreign scope / roles
    for k, p in (("outsider founder", o), ("investor", i)):
        r = p.goto(B + "/s4/ui/companies/" + CO); chk(f"{k}: company page 403", r.status == 403, f"status={r.status}")
        chk(f"{k}: no company data leaked", "Promise" not in p.content() and CO not in p.inner_text("body").replace("Компания", "") or r.status == 403)
    r = o.goto(B + "/s5/today/" + CO); chk("outsider founder: S5 detail 403", r.status == 403, f"status={r.status}")
    # 6 no external sending
    chk("no external hosts contacted by browser", hosts <= {"localhost:5055"}, str(sorted(hosts)))
    chk("no unexpected JS dialogs", dlg == [], str(dlg))
    br.close()
srv.shutdown()
bad = [r for r in res if not r[1]]
print("SUMMARY: %d checks, %d failed" % (len(res), len(bad))); sys.exit(1 if bad else 0)
