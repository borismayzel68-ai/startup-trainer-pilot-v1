"""Статические проверки Шага 3 (пункты в, е). Без браузера: HTML читается как текст."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3] / "b15"
PREVIEW = ROOT / "preview"
PAGES = [p for p in PREVIEW.rglob("*.html") if '<footer class="site">' in p.read_text(encoding="utf-8")]

def test_pages_found():
    assert len(PAGES) >= 60

def test_every_footer_has_impressum_stub():
    bad = [str(p) for p in PAGES if 'id="nv-impressum"' not in p.read_text(encoding="utf-8")]
    assert not bad, bad

def test_stub_replaced_by_impressum_link_in_each_language():
    # заглушка из a2a007c заменена ссылкой на страницу Impressum (шаг 3b)
    for rel, href in (("index.html", "/impressum/"), ("en/index.html", "/en/impressum/"), ("de/index.html", "/de/impressum/")):
        t = (PREVIEW / rel).read_text(encoding="utf-8")
        assert 'href="%s"' % href in t and "ожидаются от владельца" not in t, rel

def test_no_invented_privacy_page():
    # страницы политики в дереве нет, ссылка на неё не добавлялась (открытый блокер)
    assert not list(PREVIEW.rglob("*privacy*")) and not list(PREVIEW.rglob("*datenschutz*"))

def test_demo_mark_and_empty_state_ru_en_de():
    for rel, mark in (("index.html", "Демо, синтетические данные"), ("en/index.html", "Demo, synthetic data"), ("de/index.html", "Demo, synthetische Daten")):
        t = (PREVIEW / rel).read_text(encoding="utf-8")
        assert t.count(mark) == 2 and 'id="nv-none"' in t and "invitation/?goal=request" in t, rel
    assert "Keine Karten für diese Filter" in (PREVIEW / "de/index.html").read_text(encoding="utf-8")

def test_patch_is_idempotent():
    r = subprocess.run([sys.executable, str(ROOT / "patches/step3_0312/apply_step3.py"), "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
