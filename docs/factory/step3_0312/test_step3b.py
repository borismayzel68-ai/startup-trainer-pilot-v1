"""Шаг 3b: дисклеймер паспорта RU/DE, страницы Impressum, ссылка в подвале. Статические проверки."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3] / "b15"
P = ROOT / "preview"
RU = "Паспорт показывает, какие материалы предоставлены разработчиком, какие сведения подтверждены и какие требуют проверки; он помогает оценить готовность технологии, но не заменяет независимую экспертизу, клиническую валидацию или инвестиционный анализ."
DE = "Der Dokumentenpass zeigt, welche Unterlagen vom Entwickler bereitgestellt wurden, welche Angaben bestätigt sind und welche noch geprüft werden müssen. Er hilft, die Marktreife einer Technologie einzuschätzen, ersetzt jedoch keine unabhängige Begutachtung, keine klinische Validierung und keine Investitionsanalyse."
def rd(rel): return (P / rel).read_text(encoding="utf-8")

def test_disclaimer_exact_ru_de_and_not_invented_en():
    assert rd("mvp/lsm/project/index.html").count(RU) == 1
    assert rd("de/mvp/lsm/project/index.html").count(DE) == 1
    assert 'id="nv-disclaimer"' not in rd("en/mvp/lsm/project/index.html")  # EN-текст владелец не утверждал

def test_de_disclaimer_marked_draft():
    assert "juristisch zu prüfen" in rd("de/mvp/lsm/project/index.html")

def test_impressum_pages():
    for rel in ("impressum/index.html", "de/impressum/index.html", "en/impressum/index.html"):
        t = rd(rel)
        assert "Boris Mayzel" in t and "hurob86@gmail.com" in t, rel
        assert 'id="nv-impressum-address" hidden' in t, rel
        import re
        assert not re.search(r'\d{4,5}\s+[A-ZА-Я]|straße|Straße|ул\.', re.sub(r'<!--.*?-->', '', t[t.index('<main'):t.index('</main>')])), rel  # адреса нет

def test_footer_link_on_all_public_pages():
    pages = [p for p in P.rglob("*.html") if '<footer class="site">' in p.read_text(encoding="utf-8")]
    assert len(pages) >= 70
    bad = [str(p) for p in pages if 'class="nv-imp-link"' not in p.read_text(encoding="utf-8")]
    assert not bad, bad
    assert 'href="/de/impressum/"' in rd("de/index.html") and 'href="/en/impressum/"' in rd("en/index.html") and 'href="/impressum/"' in rd("index.html")

def test_no_privacy_page_created():
    assert not list(P.rglob("*privacy*")) and not list(P.rglob("*datenschutz*"))

def test_step3b_idempotent():
    r = subprocess.run([sys.executable, str(ROOT / "patches/step3_0312/apply_step3b.py"), "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
