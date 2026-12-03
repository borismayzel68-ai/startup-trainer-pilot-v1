"""Шаг 3c: Hinweis DE/RU на Impressum, читаемость дисклеймера паспорта. Статические проверки."""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3] / "b15"
P = ROOT / "preview"
HDE = "Die Inhalte dieser Seite dienen der allgemeinen Information. Sie sind weder Anlageberatung noch ein Angebot zum Erwerb von Wertpapieren noch medizinische, rechtliche oder regulatorische Beratung. Demo-Inhalte nutzen synthetische Daten und sind entsprechend gekennzeichnet. Es werden keine Patientendaten verarbeitet; bitte senden Sie keine Patientendaten. Für Richtigkeit, Vollständigkeit und Aktualität der von Entwicklern bereitgestellten Angaben übernehmen wir keine Gewähr; Angaben werden mit Nachweisstufe gekennzeichnet."
HRU = "Содержание страницы носит общий информационный характер. Это не инвестиционная рекомендация, не предложение ценных бумаг, не медицинская, юридическая или регуляторная консультация. Демо сделано на синтетических данных и помечено. Данные пациентов не обрабатываются, не присылайте их. За точность и полноту сведений от разработчиков мы не отвечаем; сведения помечаются уровнем доказательности."
def rd(rel): return (P / rel).read_text(encoding="utf-8")

def test_hinweis_exact_ru_de_draft_marked():
    de, ru = rd("de/impressum/index.html"), rd("impressum/index.html")
    assert de.count(HDE) == 1 and "Entwurf, vor Veröffentlichung juristisch zu prüfen" in de
    assert ru.count(HRU) == 1 and "черновик, проверит юрист" in ru

def test_hinweis_not_invented_in_en():
    en = rd("en/impressum/index.html")
    assert "nv-hinweis" not in en and HDE not in en and HRU not in en  # пробел: EN-текст не утверждён

def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def test_disclaimer_contrast_and_size():
    css = (P / "assets/app.css").read_text(encoding="utf-8")
    bg = re.search(r"--bg:(#[0-9a-fA-F]{6})", css).group(1)
    base = int(re.search(r"body\{margin:0;font:(\d+)px", css).group(1))
    for rel in ("mvp/lsm/project/index.html", "de/mvp/lsm/project/index.html"):
        t = rd(rel)
        rule = re.search(r'<style id="nv-disclaimer-css">#nv-disclaimer\{([^}]*)\}', t).group(1)
        col = re.search(r"color:(#[0-9a-fA-F]{6})", rule).group(1)
        size = int(re.search(r"font-size:(\d+)px", rule).group(1))
        assert contrast(col, bg) >= 4.5, (rel, contrast(col, bg))
        assert size >= base, (rel, size, base)
    assert contrast("#64748b", bg) < 4.8  # контроль формулы: прежний цвет .small был на грани

def test_idempotent():
    for s in ("apply_step3b.py", "apply_step3c.py"):
        r = subprocess.run([sys.executable, str(ROOT / "patches/step3_0312" / s), "--check"], capture_output=True, text=True)
        assert r.returncode == 0, (s, r.stdout)
