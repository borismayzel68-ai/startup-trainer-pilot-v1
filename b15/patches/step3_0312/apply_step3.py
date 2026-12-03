# -*- coding: utf-8 -*-
"""Шаг 3 (03.12.2026): подвал с Impressum-заглушкой на всех публичных страницах + пометка «демо» на витрине.
Запуск из b15:  python3 patches/step3_0312/apply_step3.py [--check]   Идемпотентен. --check: код 1, если preview отличается.
Ничего не выдумывает: данные оператора — заглушка. Политики конфиденциальности в дереве нет, ссылка на неё НЕ добавляется."""
import os, re, sys
B15 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ROOT = os.path.join(B15, 'preview'); CHECK = '--check' in sys.argv
STUB = {'ru': ('Impressum', '[данные оператора ожидаются от владельца]'),
        'en': ('Impressum', '[operator details pending from the owner]'),
        'de': ('Impressum', '[Betreiberangaben stehen noch vom Inhaber aus]')}
DEMO = {'ru': 'Демо, синтетические данные.', 'en': 'Demo, synthetic data.', 'de': 'Demo, synthetische Daten.'}
changed = []
def lang_of(rel): return 'en' if rel.startswith('en/') else 'de' if rel.startswith('de/') else 'ru'
for d, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        s = open(p, encoding='utf-8').read(); t = s; L = lang_of(rel)
        if '<footer class="site">' in t and 'id="nv-impressum"' not in t:
            h, v = STUB[L]
            blk = '<p id="nv-impressum"><b>%s:</b> <span class="nv-stub">%s</span></p>' % (h, v)
            t = re.sub(r'(<footer class="site"><div class="wrap">.*?)(<p>© )', lambda m: m.group(1) + blk + m.group(2), t, count=1, flags=re.S)
        if 'id="nv-none"' in t and 'class="nv-demo"' not in t:
            t = re.sub(r'(<p id="nv-none" hidden>)', r'\1<b class="nv-demo">%s</b> ' % DEMO[L], t, count=1)
            t = re.sub(r'(<section class="sc" id="vitrina"><div class="wrap"><h2>[^<]*</h2>)', lambda m: m.group(1) + '<p class="nv-demo-note"><b>%s</b></p>' % DEMO[L], t, count=1)
        if t != s:
            changed.append(rel)
            if not CHECK: open(p, 'w', encoding='utf-8').write(t)
print('changed:', len(changed))
for c in changed[:5]: print(' ', c)
sys.exit(1 if (CHECK and changed) else 0)
