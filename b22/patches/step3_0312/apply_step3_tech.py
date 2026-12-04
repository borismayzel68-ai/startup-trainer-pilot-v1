# -*- coding: utf-8 -*-
"""b22.1, дефекты страниц tech (04.12.2026): (1) убрать обозначение шкалы «E0–E4» с публичных страниц;
(2) добавить стандартный подвал <footer class="site"> («© 2026 Nocvela»), прежний текст прототипа остаётся.
Запуск из b22:  python3 patches/step3_0312/apply_step3_tech.py [--check]   Идемпотентен. Выполнять ПЕРВЫМ (до apply_step3.py)."""
import os, re, sys
B22 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ROOT = os.path.join(B22, 'site'); CHECK = '--check' in sys.argv
PAGES = {'tech/index.html': ('index.html', 'учёт доказательств по уровням E0–E4 и пробелов', 'учёт доказательств по уровням и пробелов'),
         'de/tech/index.html': ('de/index.html', 'Nachweise werden nach Stufen E0–E4 und Lücken erfasst', 'Nachweise werden nach Stufen und Lücken erfasst')}
STYLE = ('<style id="nv-tech-footer-css">'
         'footer.site{background:#160a02;color:#f6e2bd;padding:16px 0;font-size:14px;line-height:1.5}'
         'footer.site .wrap{max-width:1100px;margin:0 auto;padding:0 16px}'
         'footer.site nav{display:flex;flex-wrap:wrap;gap:8px 16px;margin:0 0 12px}'
         'footer.site a{color:#ffdfaa;text-decoration:underline}'
         'footer.site p{margin:0 0 8px;overflow-wrap:anywhere}'
         '</style>')
changed = []
for rel, (donor, old, new) in PAGES.items():
    p = os.path.join(ROOT, rel); s = open(p, encoding='utf-8').read(); t = s
    t = t.replace(old, new)
    if '<footer class="site">' not in t:
        d = open(os.path.join(ROOT, donor), encoding='utf-8').read()
        m = re.search(r'<footer class="site">.*?</footer>', d, flags=re.S)
        assert m, donor
        i = t.rindex('</body>')
        t = t[:i] + m.group(0) + '\n' + t[i:]
    if 'id="nv-tech-footer-css"' not in t:
        i = t.rindex('<footer class="site">')
        t = t[:i] + STYLE + '\n' + t[i:]
    if t != s:
        changed.append(rel)
        if not CHECK: open(p, 'w', encoding='utf-8').write(t)
print('changed:', len(changed))
for c in changed: print(' ', c)
sys.exit(1 if (CHECK and changed) else 0)
