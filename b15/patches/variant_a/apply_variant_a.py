# -*- coding: utf-8 -*-
"""Вариант А, п. 5 («Мой план»: срок и стоимость следующего шага) — применение к уже собранному b15/preview.

Зачем отдельный скрипт: в архиве живой сборки 8595860f нет base_phase1/, form_patch/ и qa/, поэтому make_b15.sh целиком не запускается.
Правка источников лежит в app/rolecards.py и app/rolecards.js (их подхватит обычная сборка). Этот скрипт делает то же самое над
готовым preview/: (1) копирует app/rolecards.js, (2) заменяет раздел «Мой план» на трёх страницах (ru/en/de), (3) пересчитывает ?v=sha8 у rolecards.js.
Запуск из каталога b15:  python3 patches/variant_a/apply_variant_a.py [--check]
Идемпотентен. --check ничего не пишет и завершается с кодом 1, если preview отличается от результата.
"""
import hashlib, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B15 = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(B15, 'app'))
import rolecards as RC
CHECK = '--check' in sys.argv
PAGES = {'ru': ('mvp/kabinet/index.html', ''), 'en': ('en/mvp/kabinet/index.html', '/en'), 'de': ('de/mvp/kabinet/index.html', '/de')}
SEC = re.compile(r'<section class="rcards" id="nv-rcards" data-mode="kabinet"[^>]*>.*?</section>', re.S)
changed = []
def put(path, text):
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if old != text:
        changed.append(os.path.relpath(path, B15))
        if not CHECK: open(path, 'w', encoding='utf-8').write(text)
# 1. скрипт
src = os.path.join(B15, 'app', 'rolecards.js'); dst = os.path.join(B15, 'preview', 'assets', 'rolecards.js')
put(dst, open(src, encoding='utf-8').read())
# 2. раздел «Мой план» (старый раздел без data-est должен совпасть с новым без data-est — иначе страница изменилась не только нами)
for lang, (rel, pre) in PAGES.items():
    p = os.path.join(B15, 'preview', rel); t = open(p, encoding='utf-8').read(); m = SEC.search(t); assert m, 'нет раздела kabinet: ' + rel
    new = RC.section('kabinet', lang, pre)
    strip = lambda s: re.sub(r' data-est="[^"]*"', '', s)
    assert strip(m.group(0)) == strip(new), 'раздел %s отличается не только data-est' % rel
    put(p, t[:m.start()] + new + t[m.end():])
# 2b. Вариант А, «Заявка отправлена»: ссылки «куда дальше» в формах invitation/submit (RU/EN/DE) + lead.js, который их показывает
sys.modules.pop('build', None)
_NEXT = {'ru': ('Что дальше:', 'Вернуться на витрину', 'Открыть «Мой план»'), 'en': ('What next:', 'Back to the showcase', 'Open "My plan"'), 'de': ('Wie es weitergeht:', 'Zurück zur Vitrine', '„Mein Plan“ öffnen')}
import html as _h
def next_html(lang, pre):
    h, a, b = _NEXT[lang]
    return ('<p id="nv-next" hidden><b>%s</b> <a class="btn s" href="%s/#vitrina">%s</a> <a class="btn s" href="%s/mvp/kabinet/">%s</a></p>' % (_h.escape(h), pre, _h.escape(a), pre, _h.escape(b)))
put(os.path.join(B15, 'preview', 'assets', 'lead.js'), open(os.path.join(B15, 'app', 'lead.js'), encoding='utf-8').read())
for lang, pre in (('ru', ''), ('en', '/en'), ('de', '/de')):
    for pg in ('invitation', 'submit'):
        p = os.path.join(B15, 'preview', (lang + '/' if lang != 'ru' else '') + pg, 'index.html'); t = open(p, encoding='utf-8').read()
        t = re.sub(r'<p id="nv-next" hidden>.*?</p>', '', t, flags=re.S)                    # идемпотентность
        m = re.search(r'(<p class="ok" id="nv-ok" role="status" hidden></p>(?:<p id="nv-tolsm" hidden>.*?</p>)?)(</form>)', t, re.S); assert m, p
        put(p, t[:m.end(1)] + next_html(lang, pre) + t[m.start(2):])
# 3. версия ассета в ссылках: sha256[:8] содержимого, как в tools/b15_fold.py
data = open(src, 'rb').read() if CHECK else open(dst, 'rb').read()
V = {}
for nm in ('rolecards', 'lead'):
    V[nm] = hashlib.sha256(open(os.path.join(B15, 'app', nm + '.js'), 'rb').read()).hexdigest()[:8]
v = V['rolecards']; n = 0
for d, _, fs in os.walk(os.path.join(B15, 'preview')):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); s = open(p, encoding='utf-8').read()
        t = re.sub(r'/assets/rolecards\.js\?v=[0-9a-f]{8}', '/assets/rolecards.js?v=' + V['rolecards'], s)
        t = re.sub(r'/assets/lead\.js\?v=[0-9a-f]{8}', '/assets/lead.js?v=' + V['lead'], t)
        if t != s:
            n += 1; put(p, t)
print('rolecards.js sha8 =', v, '| страниц с обновлённой ссылкой:', n, '| изменено файлов:', len(set(changed)))
if CHECK and changed: print('РАСХОЖДЕНИЕ:', sorted(set(changed))[:5]); sys.exit(1)
