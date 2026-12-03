# -*- coding: utf-8 -*-
"""Шаг 3c (03.12.2026): Hinweis DE/RU на страницах Impressum + читаемость дисклеймера паспорта.
Запуск из b15:  python3 patches/step3_0312/apply_step3c.py [--check]   Идемпотентен. Выполнять ПОСЛЕ apply_step3b.py.
EN-перевод Hinweis владелец не утвердил, на /en/impressum/ его нет."""
import os, sys
B15 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ROOT = os.path.join(B15, 'preview'); CHECK = '--check' in sys.argv
HINT = {
 'de': ('Hinweis', 'Die Inhalte dieser Seite dienen der allgemeinen Information. Sie sind weder Anlageberatung noch ein Angebot zum Erwerb von Wertpapieren noch medizinische, rechtliche oder regulatorische Beratung. Demo-Inhalte nutzen synthetische Daten und sind entsprechend gekennzeichnet. Es werden keine Patientendaten verarbeitet; bitte senden Sie keine Patientendaten. Für Richtigkeit, Vollständigkeit und Aktualität der von Entwicklern bereitgestellten Angaben übernehmen wir keine Gewähr; Angaben werden mit Nachweisstufe gekennzeichnet.', 'Entwurf, vor Veröffentlichung juristisch zu prüfen'),
 'ru': ('Примечание', 'Содержание страницы носит общий информационный характер. Это не инвестиционная рекомендация, не предложение ценных бумаг, не медицинская, юридическая или регуляторная консультация. Демо сделано на синтетических данных и помечено. Данные пациентов не обрабатываются, не присылайте их. За точность и полноту сведений от разработчиков мы не отвечаем; сведения помечаются уровнем доказательности.', 'черновик, проверит юрист'),
}
PAGES = {'ru': 'impressum/index.html', 'de': 'de/impressum/index.html'}
# контраст: --mut на --bg из app.css (4.5:1 и более, WCAG AA); размер не меньше основного текста (body 16px)
CSS = '<style id="nv-disclaimer-css">#nv-disclaimer{font-size:16px;color:#4a5568;margin-top:22px}#nv-disclaimer .nv-draft{font-size:16px}</style>'
changed = []
def w(rel, t, s):
    if t != s:
        changed.append(rel)
        if not CHECK: open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(t)
for L, rel in PAGES.items():
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read(); t = s
    if 'id="nv-hinweis"' not in t:
        h, txt, note = HINT[L]
        blk = ('<!--nv-hinweis--><div class="wrap page"><p id="nv-hinweis"><b>%s:</b> %s <i class="nv-draft">(%s)</i></p></div><!--/nv-hinweis-->\n' % (h, txt, note))
        t = t.replace('</main>', blk + '</main>', 1)
    w(rel, t, s)
for rel in ('mvp/lsm/project/index.html', 'de/mvp/lsm/project/index.html'):
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read(); t = s
    if 'id="nv-disclaimer-css"' not in t:
        t = t.replace('<p class="small" id="nv-disclaimer">', CSS + '<p class="small" id="nv-disclaimer">', 1)
    w(rel, t, s)
print('changed:', len(changed))
for c in changed: print(' ', c)
sys.exit(1 if (CHECK and changed) else 0)
