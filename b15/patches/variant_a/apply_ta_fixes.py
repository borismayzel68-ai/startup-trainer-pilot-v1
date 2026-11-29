# -*- coding: utf-8 -*-
"""ТЗ PM от 29.11 (R1, CONTRA, Y7): копирует исходники app/*.js в preview/assets и пересчитывает ?v=sha8 во всех страницах.
Запуск из каталога b15:  python3 patches/variant_a/apply_ta_fixes.py [--check]   (идемпотентен; --check ничего не пишет)"""
import hashlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B15 = os.path.normpath(os.path.join(HERE, '..', '..'))
CHECK = '--check' in sys.argv
NAMES = ('lead', 'intake', 'contact')
changed = []
def put(path, data):
    old = open(path, 'rb').read() if os.path.exists(path) else None
    if old != data:
        changed.append(os.path.relpath(path, B15))
        if not CHECK: open(path, 'wb').write(data)
V = {}
for nm in NAMES:
    data = open(os.path.join(B15, 'app', nm + '.js'), 'rb').read()
    put(os.path.join(B15, 'preview', 'assets', nm + '.js'), data)
    V[nm] = hashlib.sha256(data).hexdigest()[:8]
for d, _, fs in os.walk(os.path.join(B15, 'preview')):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); s = open(p, encoding='utf-8').read(); t = s
        for nm in NAMES:
            t = re.sub(r'/assets/%s\.js\?v=[0-9a-f]{8}' % nm, '/assets/%s.js?v=%s' % (nm, V[nm]), t)
        if t != s: put(p, t.encode('utf-8'))
print('sha8:', V, '| изменено файлов:', len(set(changed)))
if CHECK and changed: print('РАСХОЖДЕНИЕ:', sorted(set(changed))[:5]); sys.exit(1)
