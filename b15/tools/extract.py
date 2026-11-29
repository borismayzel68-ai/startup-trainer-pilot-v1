import sys, os, re, json, glob, html as H
sys.path.insert(0, os.path.dirname(__file__)); from i18n_lib import *
root = sys.argv[1]; seen = {}; order = []
def add(t, src):
    t = norm(H.unescape(t))
    if t and CYR.search(t) and t not in seen: seen[t] = src; order.append(t)
for p in pages(root):
    rel = os.path.relpath(p, root); skip = None
    for kind, txt, tag, attrs in tokens(open(p, encoding='utf-8').read()):
        if kind == 'tag':
            if tag in ('script', 'style'): skip = tag
            for k, v in (attrs or []):
                if v and k in ATTRS and CYR.search(v): add(v, rel)
                elif v and CYR.search(v) and k not in ('href',): add(v, rel + ' @' + k)
        elif kind == 'raw' and tag == skip: skip = None
        elif kind == 'text' and not skip: add(txt, rel)
for p in sorted(glob.glob(root + '/invitation/drafts/*.txt')):
    for line in open(p, encoding='utf-8').read().split('\n'): add(line, os.path.relpath(p, root))
js = {}
for p in sorted(glob.glob(root + '/assets/*.js')):
    js[os.path.basename(p)] = list(dict.fromkeys(js_strings(open(p, encoding='utf-8').read())))
json.dump({'html': [[t, seen[t]] for t in order], 'js': js}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(order), sum(len(t) for t in order), {k: len(v) for k, v in js.items()})
