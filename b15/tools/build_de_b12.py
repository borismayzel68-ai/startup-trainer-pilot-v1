"""Сборка 12: немецкая версия /de/ для главной и «Для кого» (/de/for/) из готовых EN-страниц + словарь i18n/de.tsv.
Запуск после auditfix_b12.py. Ссылки на страницы без DE ведут на EN-версию. Непереведённые строки печатаются (MISS)."""
import sys, os, re, html as H
sys.path.insert(0, os.path.dirname(__file__))
from i18n_lib import tokens, norm
from auditfix_b12_pages import DE_PAGES
root = sys.argv[1]; I = os.path.join(os.path.dirname(__file__), '..', 'i18n')
D = {}
for l in open(I + '/de.tsv', encoding='utf-8'):
    if '\t' in l: a, b = l.rstrip('\n').split('\t', 1); D[norm(a)] = b
LAT = re.compile('[A-Za-z]')
KEEP = {'RU', 'EN', 'DE', 'LSM', 'LICVERA', 'Nocvela', 'FlashDx-GBS', 'E0', 'E1', 'E2', 'E3', 'E4', 'Life Science Manager (LSM)', 'Life Science Manager', 'TRIZOS'}
miss = []
def tr(s):
    k = norm(H.unescape(s))
    if not k or not LAT.search(k) or k in KEEP: return None
    if k in D: return D[k]
    miss.append(k); return None
HOST = 'https://first.nocvela.ru'
def depath(u):
    if not u.startswith('/en'): return u
    rest = u[3:] or '/'
    path = rest.split('#')[0].split('?')[0]
    return '/de' + rest if path in DE_PAGES else u
ATTR = re.compile(r'(\s)([a-zA-Z_:][-a-zA-Z0-9_:.]*)(\s*=\s*)("([^"]*)"|\'([^\']*)\')')
def tag_de(raw, tag):
    def f(m):
        k = m.group(2).lower(); v = m.group(5) if m.group(5) is not None else m.group(6); nv = v
        if k == 'href' and v.startswith('/en'): nv = depath(v)
        elif k == 'href' and v.startswith(HOST + '/en'): nv = HOST + depath(v[len(HOST):])
        elif k == 'content' and v.startswith(HOST + '/en'): nv = HOST + depath(v[len(HOST):])
        elif k == 'src' and v == '/assets/en/site.js': nv = '/assets/de/site.js'
        elif k == 'lang' and v == 'en': nv = 'de'
        elif k in ('alt', 'aria-label', 'title', 'placeholder', 'content') and LAT.search(v) and not v.startswith(('http', '/')) and ' ' in v or (k in ('alt', 'aria-label', 'title') and LAT.search(v)):
            x = tr(v)
            if x is not None: nv = H.escape(x, quote=True)
        if nv == v: return m.group(0)
        return f'{m.group(1)}{m.group(2)}{m.group(3)}"{nv}"'
    return ATTR.sub(f, raw)
def build(ru_url):
    src = os.path.join(root, 'en' + ru_url, 'index.html'); t = open(src, encoding='utf-8').read()
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', t, flags=re.S)
    out = []; skip = None
    for kind, txt, tag, attrs in tokens(t):
        if kind == 'tag':
            if tag in ('script', 'style'): skip = tag
            out.append(tag_de(txt, tag))
        elif kind == 'raw':
            if skip and tag == skip: skip = None
            out.append(txt)
        else:
            if skip: out.append(txt); continue
            x = tr(txt)
            if x is None: out.append(txt)
            else:
                lead = re.match(r'\s*', txt).group(0); trail = re.search(r'\s*$', txt).group(0)
                out.append(lead + H.escape(x, quote=False) + trail)
    t = ''.join(out)
    # переключатель языков: RU · EN · DE (текущий)
    sw = ('<span class="langsw" role="group" aria-label="Sprache">'
          f'<a href="{ru_url}" hreflang="ru" lang="ru" data-lang="ru">RU</a>'
          f'<a href="/en{ru_url}" hreflang="en" lang="en" data-lang="en">EN</a>'
          f'<a href="/de{ru_url}" hreflang="de" lang="de" data-lang="de" aria-current="true">DE</a></span>')
    t = re.sub(r'<span class="langsw".*?</span>', sw, t, count=1, flags=re.S)
    # hreflang в head
    head, rest = t.split('</head>', 1)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', head)
    head = head.replace('<script src="/assets/lang.js">', f'<link rel="alternate" hreflang="ru" href="{HOST}{ru_url}"/><link rel="alternate" hreflang="en" href="{HOST}/en{ru_url}"/><link rel="alternate" hreflang="de" href="{HOST}/de{ru_url}"/><link rel="alternate" hreflang="x-default" href="{HOST}{ru_url}"/><script src="/assets/lang.js">', 1)
    t = head + '</head>' + rest
    t = re.sub(r'<html([^>]*) lang="en"', r'<html\1 lang="de"', t, count=1)
    dst = os.path.join(root, 'de' + ru_url, 'index.html'); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(t)
for u in DE_PAGES: build(u)
# DE site.js (меню, шаги)
js = open(os.path.join(root, 'assets/en/site.js'), encoding='utf-8').read()
for a, b in (("'Close menu'", "'Menü schließen'"), ("'Close'", "'Schließen'"), ("'Menu'", "'Menü'"), ("'Step '", "'Schritt '"), ("' of '", "' von '"), ("'1.2 · choice: '", "'1.2 · Auswahl: '")):
    js = js.replace(a, b)
os.makedirs(os.path.join(root, 'assets/de'), exist_ok=True); open(os.path.join(root, 'assets/de/site.js'), 'w', encoding='utf-8').write(js)
um = sorted(set(miss))
print('build_de_b12: pages', len(DE_PAGES), '; untranslated', len(um))
for m in um: print('  MISS', m[:120])
