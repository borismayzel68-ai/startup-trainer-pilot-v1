# -*- coding: utf-8 -*-
"""Шаг 3b (03.12.2026): дисклеймер паспорта RU/DE + страницы Impressum (RU/DE/EN) + ссылка в подвале.
Запуск из b15:  python3 patches/step3_0312/apply_step3b.py [--check]   Идемпотентен. Выполнять ПОСЛЕ apply_step3.py.
Адрес оператора не выдуман: в странице пустой скрытый элемент id="nv-impressum-address". Политика конфиденциальности не создаётся."""
import os, re, sys
B15 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ROOT = os.path.join(B15, 'preview'); CHECK = '--check' in sys.argv
DISC = {'ru': 'Паспорт показывает, какие материалы предоставлены разработчиком, какие сведения подтверждены и какие требуют проверки; он помогает оценить готовность технологии, но не заменяет независимую экспертизу, клиническую валидацию или инвестиционный анализ.',
        'de': 'Der Dokumentenpass zeigt, welche Unterlagen vom Entwickler bereitgestellt wurden, welche Angaben bestätigt sind und welche noch geprüft werden müssen. Er hilft, die Marktreife einer Technologie einzuschätzen, ersetzt jedoch keine unabhängige Begutachtung, keine klinische Validierung und keine Investitionsanalyse.'}
DNOTE = {'de': ' (Entwurf der Übersetzung, vor Veröffentlichung juristisch zu prüfen)'}
NAME, MAIL = 'Boris Mayzel', 'hurob86@gmail.com'
IMP = {'ru': ('/impressum/', 'Impressum', 'Impressum: оператор сайта'), 'de': ('/de/impressum/', 'Impressum', 'Impressum'), 'en': ('/en/impressum/', 'Impressum', 'Impressum: site operator')}
LBL = {'ru': ('Оператор', 'Контакт, e-mail', 'Адрес оператора'), 'de': ('Betreiber', 'Kontakt, E-Mail', 'Anschrift des Betreibers'), 'en': ('Operator', 'Contact e-mail', 'Operator address')}
changed = []
def w(p, s, t):
    if t != s:
        changed.append(os.path.relpath(p, ROOT))
        if not CHECK: open(p, 'w', encoding='utf-8').write(t)
def lang_of(rel): return 'en' if rel.startswith('en/') else 'de' if rel.startswith('de/') else 'ru'
for d, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, ROOT).replace(os.sep, '/'); L = lang_of(rel)
        if rel.endswith('impressum/index.html'): continue
        s = open(p, encoding='utf-8').read(); t = s
        if 'id="nv-impressum"' in t and 'class="nv-imp-link"' not in t:
            url = IMP[L][0]
            t = re.sub(r'<p id="nv-impressum">.*?</p>', '<p id="nv-impressum"><a class="nv-imp-link" href="%s">Impressum</a></p>' % url, t, count=1, flags=re.S)
        if rel.endswith('mvp/lsm/project/index.html') and L in DISC and 'id="nv-disclaimer"' not in t:
            note = DNOTE.get(L, '')
            blk = '<div class="wrap page proj"><p class="small" id="nv-disclaimer">%s%s</p></div>' % (DISC[L], '<br><i class="nv-draft">%s</i>' % DNOTE[L].strip() if note else '')
            t = t.replace('</section>', '</section>\n' + blk, 1) if '<main' in t else t
        w(p, s, t)
# страницы Impressum: берём оболочку (шапка/подвал) со страницы паспорта того же языка
for L, base in (('ru', 'mvp/lsm/project/index.html'), ('de', 'de/mvp/lsm/project/index.html'), ('en', 'en/mvp/lsm/project/index.html')):
    src = open(os.path.join(ROOT, base), encoding='utf-8').read()
    pre = src[:src.index('<main')]; suf = src[src.index('</main>') + len('</main>'):]
    suf = suf[:suf.index('</footer>') + len('</footer>')] + '\n</body></html>\n'  # без CSS и скриптов паспорта
    for l2, (u, _, _) in IMP.items():
        pre = pre.replace('/' + ('' if l2 == 'ru' else l2 + '/') + 'mvp/lsm/project/', u)
    pre = re.sub(r'<title>.*?</title>', '<title>Impressum — Nocvela</title>', pre, count=1, flags=re.S)
    pre = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Impressum — Nocvela">', pre, count=1)
    a, b, c = LBL[L]
    main = ('<main id="main"><section class="rhero"><div class="wrap"><h1>Impressum</h1></div></section>'
            '<div class="wrap page"><p id="nv-imp-name"><b>%s:</b> %s</p><p id="nv-imp-mail"><b>%s:</b> <a href="mailto:%s">%s</a></p>'
            '<p id="nv-impressum-address" hidden><b>%s:</b> <span></span></p><!-- адрес оператора: добавить текст в span и убрать hidden; владелец данные не передал -->'
            '</div></main>') % (a, NAME, b, MAIL, MAIL, c)
    p = os.path.join(ROOT, u := IMP[L][0].strip('/'), 'index.html')
    new = pre + main + suf
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    if new != re.sub(r'\n?<!--nv-hinweis-->.*?<!--/nv-hinweis-->\n?', '', old, flags=re.S):  # блок Hinweis добавляет шаг 3c
        changed.append(os.path.relpath(p, ROOT))
        if not CHECK:
            os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(new)
print('changed:', len(changed))
for c in changed[:5]: print(' ', c)
sys.exit(1 if (CHECK and changed) else 0)
