"""b22.1: страницы tech и общая гигиена публичных HTML. Статически, синтетика."""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3] / "b22"
SITE = ROOT / "site"
HTML = sorted(SITE.rglob("*.html"))
BANNED = re.compile(r"\b(Artgen|Rounds|Inpart|ChatGPT|Claude|Gemini|Grok)\b|\bE[0-4]\b")

def test_html_found():
    assert len(HTML) >= 150

def test_tech_pages_have_standard_footer_with_impressum():
    for rel, href in (("tech/index.html", "/impressum/"), ("de/tech/index.html", "/de/impressum/")):
        t = (SITE / rel).read_text(encoding="utf-8")
        assert '<footer class="site">' in t and "© 2026 Nocvela" in t, rel
        assert 'id="nv-impressum"' in t and 'href="%s"' % href in t, rel
        assert "Prototyp" in t or "прототип" in t  # прежний текст прототипа сохранён

def test_no_banned_words_or_scale_labels():
    bad = [(str(p.relative_to(SITE)), m.group(0)) for p in HTML for m in [BANNED.search(p.read_text(encoding="utf-8"))] if m]
    assert not bad, bad

def test_every_footer_page_has_copyright():
    bad = [str(p.relative_to(SITE)) for p in HTML if "<footer" in (t := p.read_text(encoding="utf-8")) and "© 2026 Nocvela" not in t]
    assert not bad, bad

def test_tech_patch_idempotent():
    r = subprocess.run([sys.executable, str(ROOT / "patches/step3_0312/apply_step3_tech.py"), "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout

def test_tech_replacement_texts():
    assert "учёт доказательств по уровням и пробелов" in (SITE / "tech/index.html").read_text(encoding="utf-8")
    assert "Nachweise werden nach Stufen und Lücken erfasst" in (SITE / "de/tech/index.html").read_text(encoding="utf-8")
