"""Дефект «потеря текста message на /submit/ (submit2)»: текст из [name=message] должен попасть в тело POST.
Оригинальные contact.js + lead.js исполняются в Node VM, DOM — заглушка, fetch подменён (сети нет). Синтетика."""
import json, pathlib, shutil, subprocess, pytest
ROOT = pathlib.Path(__file__).resolve().parents[3] / "b15"
H = pathlib.Path(__file__).with_name("submit2_harness.js")
U = "SYN-FREE-TEXT-submit2-7Q4"
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="нет node")

def run(root, consent):
    p = subprocess.run(["node", str(H), str(root), "1" if consent else "0", U], capture_output=True, text=True, timeout=30)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout.strip().splitlines()[-1])

def test_lead_js_copies_identical():
    assert (ROOT / "app/lead.js").read_bytes() == (ROOT / "preview/assets/lead.js").read_bytes()

@needs_node
@pytest.mark.parametrize("rel", ["preview/assets", "app"])
def test_free_text_reaches_post_body(rel):
    out = run(ROOT / rel, True)
    assert out["calls"] == 1 and out["method"] == "POST" and out["mode"] == "no-cors" and out["fields"] == 8
    m = out["message"]
    assert U in m  # регрессия: раньше текст терялся
    for k in ("[card_draft v1]", "consent_review=yes", "link=https://example.test/x", "consent_contact=yes", "Контакт: syn@example.test"):
        assert k in m, k
    assert out["source_page"] == "/submit/" and out["is_test"] == "no"

@needs_node
def test_no_pdconsent_no_fetch():
    assert run(ROOT / "preview/assets", False)["calls"] == 0
