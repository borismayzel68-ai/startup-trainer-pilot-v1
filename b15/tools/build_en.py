"""Сборка 12: EN-зеркало /en/ + переключатель RU/EN + hreflang + lang.js."""
import sys, os, re, glob, json, html as H, shutil
sys.path.insert(0, os.path.dirname(__file__)); from i18n_lib import *
root = sys.argv[1]; I = os.path.join(os.path.dirname(__file__), '..', 'i18n')
D = {}
for h in sorted(glob.glob(I + '/h0*.tsv')):
    e = h.replace('/h0', '/e0')
    ru = dict(l.rstrip('\n').split('\t', 1) for l in open(h, encoding='utf-8') if '\t' in l)
    en = dict(l.rstrip('\n').split('\t', 1) for l in open(e, encoding='utf-8') if '\t' in l)
    for k, v in ru.items(): D[norm(v)] = en[k]
for l in open(I + '/extra.tsv', encoding='utf-8'):
    if '\t' in l: a, b = l.rstrip('\n').split('\t', 1); D[norm(a)] = b
JS = {}
src = [l.rstrip('\n').split('\t', 2) for l in open(I + '/js_all.tsv', encoding='utf-8')]
ens = dict(l.rstrip('\n').split('\t', 1) for l in open(I + '/js_en.tsv', encoding='utf-8'))
for n, f, s in src: JS.setdefault(f, {})[s] = ens[n]
miss = set()
D['Какой рынок у вашей разработки в ЕАЭС?'] = 'What market does your development have in the EAEU?'
def tr(t):
    k = norm(H.unescape(t))
    if not k or not CYR.search(k): return None
    if k in D: return D[k]
    miss.add(k); return None
HOST = 'https://first.nocvela.ru'
SKIP = ('/assets', '/favicon', '/en/', '/en"', '//')
def enpath(u):
    if not u.startswith('/') or u.startswith(('/assets', '/favicon', '//')) or u == '/en' or u.startswith('/en/'): return u
    return '/en' + u
def twin_ru(rel):  # rel like 'for/funds/index.html'
    d = os.path.dirname(rel); return '/' + (d + '/' if d else '')
def langsw(ru_url, cur):
    a = lambda code, url: f'<a href="{url}" hreflang="{code}" lang="{code}" data-lang="{code}"' + (' aria-current="true"' if cur == code else '') + f'>{code.upper()}</a>'
    lab = 'Язык' if cur == 'ru' else 'Language'
    return f'<span class="langsw" role="group" aria-label="{lab}">' + a('ru', ru_url) + a('en', '/en' + ru_url) + '</span>'
def heads(ru_url):
    return (f'<link rel="alternate" hreflang="ru" href="{HOST}{ru_url}"/>'
            f'<link rel="alternate" hreflang="en" href="{HOST}/en{ru_url}"/>'
            f'<link rel="alternate" hreflang="x-default" href="{HOST}{ru_url}"/>'
            '<script src="/assets/lang.js"></script>')
BRAND = re.compile(r'(<header class="site"><div class="nav"><a [^>]*class="brand"[^>]*>.*?</a>)', re.S)
def add_common(t, ru_url, cur):
    t = t.replace('</head>', heads(ru_url) + '</head>', 1)
    t, n = BRAND.subn(lambda m: m.group(1) + langsw(ru_url, cur), t, count=1)
    assert n == 1, ru_url
    return t
ATTR = re.compile(r'(\s)([a-zA-Z_:][-a-zA-Z0-9_:.]*)(\s*=\s*)("([^"]*)"|\'([^\']*)\')')
def tag_en(raw, tag):
    def f(m):
        k = m.group(2).lower(); v = m.group(5) if m.group(5) is not None else m.group(6)
        nv = v
        if k in ('href', 'src', 'action', 'data-href'):
            if k == 'src' and re.fullmatch(r'/assets/[a-z-]+\.js', v) and os.path.basename(v) in JS: nv = '/assets/en/' + os.path.basename(v)
            elif k == 'href' and v.startswith(HOST) and tag == 'link': nv = HOST + enpath(v[len(HOST):])
            elif k != 'src': nv = enpath(v)
        elif k == 'lang' and v == 'ru': nv = 'en'
        elif k == 'content' and v.startswith(HOST + '/'): nv = HOST + enpath(v[len(HOST):])
        elif CYR.search(v):
            x = tr(v)
            if x is not None: nv = H.escape(x, quote=True)
        if nv == v: return m.group(0)
        return f'{m.group(1)}{m.group(2)}{m.group(3)}"{nv}"'
    return ATTR.sub(f, raw)
def ldjson(s):
    try: o = json.loads(s)
    except Exception: return s
    if isinstance(o, dict):
        if 'headline' in o:
            x = tr(o['headline']); o['headline'] = x if x else o['headline']
        if o.get('inLanguage') == 'ru': o['inLanguage'] = 'en'
        if isinstance(o.get('url'), str) and o['url'].startswith(HOST): o['url'] = HOST + enpath(o['url'][len(HOST):])
    return json.dumps(o, ensure_ascii=False)
def page_en(t):
    out = []; skip = None
    toks = tokens(t)
    for i, (kind, txt, tag, attrs) in enumerate(toks):
        if kind == 'tag':
            if tag in ('script', 'style'): skip = (tag, dict(attrs or []).get('type'))
            out.append(tag_en(txt, tag))
        elif kind == 'raw':
            if skip and tag == skip[0]: skip = None
            out.append(txt)
        else:
            if skip:
                out.append(ldjson(txt) if skip[1] == 'application/ld+json' else txt); continue
            x = tr(txt)
            if x is None: out.append(txt)
            else:
                lead = re.match(r'\s*', txt).group(0); trail = re.search(r'\s*$', txt).group(0)
                out.append(lead + H.escape(x, quote=False) + trail)
    return ''.join(out)
pgs = pages(root)
for p in pgs:
    rel = os.path.relpath(p, root); ru_url = twin_ru(rel)
    t = open(p, encoding='utf-8').read()
    en = add_common(page_en(t), ru_url, 'en')
    ru = add_common(t, ru_url, 'ru')
    open(p, 'w', encoding='utf-8').write(ru)
    q = os.path.join(root, 'en', rel); os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'w', encoding='utf-8').write(en)
# черновики приглашения (.txt)
for p in sorted(glob.glob(root + '/invitation/drafts/*.txt')):
    lines = []
    for line in open(p, encoding='utf-8').read().split('\n'):
        x = tr(line); lines.append(x if x is not None else line)
    q = os.path.join(root, 'en/invitation/drafts', os.path.basename(p)); os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'w', encoding='utf-8').write('\n'.join(lines))
# JS
LIT = re.compile(r'(["\'`])((?:\\.|(?!\1).)*?)\1')
os.makedirs(root + '/assets/en', exist_ok=True)
for f, mp in JS.items():
    s = open(os.path.join(root, 'assets', f), encoding='utf-8').read()
    def g(m):
        q, v = m.group(1), m.group(2)
        if v in mp:
            x = re.sub(r'(?<!\\)' + re.escape(q), '\\\\' + q, mp[v]); return q + x + q
        if CYR.search(v): miss.add('JS:' + f + ':' + v)
        return m.group(0)
    open(os.path.join(root, 'assets/en', f), 'w', encoding='utf-8').write(LIT.sub(g, s))

# EN-ключевые слова для эвристик классификации (JS-регэкспы)
RX = {'mvp-lsm.js': [('/основател/', '/основател|founder/')],
 'mvp-kab.js': [
  ('/команд|основател|сотрудн|директор|опыт|партн|CEO|CTO/i', '/команд|основател|сотрудн|директор|опыт|партн|CEO|CTO|team|founder|staff|director|experience|partner|engineer/i'),
  ('/пациент|больн|заболев|проблем|осложн|распростран|нагрузк|детей|людей|человек/i', '/пациент|больн|заболев|проблем|осложн|распростран|нагрузк|детей|людей|человек|patient|disease|illness|problem|complication|prevalen|burden|children|people/i'),
  ('/данн|исследован|эксперимент|эффект|результат|точност|чувствит|прототип|образц|доклин|безопасн/i', '/данн|исследован|эксперимент|эффект|результат|точност|чувствит|прототип|образц|доклин|безопасн|data|study|research|experiment|effect|result|accura|sensitiv|prototype|sample|preclinical|safety/i'),
  ('/конкурент|аналог|альтернатив|лучше|стандарт лечения|насос/i', '/конкурент|аналог|альтернатив|лучше|стандарт лечения|насос|competit|analogue|analog|alternative|better|standard of care|pump/i'),
  ('/регистрац|Росздрав|ЕАЭС|класс риска|испытани|РУ|1684/i', '/регистрац|Росздрав|ЕАЭС|класс риска|испытани|РУ|1684|regist|Roszdrav|EAEU|risk class|class 2|trial|marketing authori/i'),
  ('/производ|GMP|ISO|качеств|себестоим|поставщ|сборк/i', '/производ|GMP|ISO|качеств|себестоим|поставщ|сборк|manufactur|production|quality|unit cost|supplier|assembl/i'),
  ('/патент|заявк|лиценз|прав|ноу-хау|FTO/i', '/патент|заявк|лиценз|прав|ноу-хау|FTO|patent|application|licen|rights|know-how/i'),
  ('/рынок|покупател|закуп|цена|продаж|письм|LOI|договор|спрос|клиник.*(готов|купит)|оплат/i', '/рынок|покупател|закуп|цена|продаж|письм|LOI|договор|спрос|клиник.*(готов|купит)|оплат|market|buyer|procure|price|sales|letter|contract|demand|clinics?.*(ready|buy)|payment/i'),
  ('/деньг|млн|руб|₽|грант|раунд|инвест|расход|бюджет|runway/i', '/деньг|млн|руб|₽|грант|раунд|инвест|расход|бюджет|runway|money|million|rubles?|grant|round|invest|burn|budget|bank/i'),
  ('/план|будет|ожида|прогноз|планиру/i', '/план|будет|ожида|прогноз|планиру|plan|will|expect|forecast/i')]}
for f, reps in RX.items():
    q = os.path.join(root, 'assets/en', f); s2 = open(q, encoding='utf-8').read()
    for a, b in reps:
        assert a in s2, (f, a); s2 = s2.replace(a, b)
    open(q, 'w', encoding='utf-8').write(s2)
open(root + '/assets/lang.js', 'w', encoding='utf-8').write(r'''/* RU/EN: автоопределение при первом визите, ручной выбор хранится в localStorage (nv-lang) */
(function(){var K='nv-lang',p=location.pathname,en=(p==='/en'||p.indexOf('/en/')===0),cur=en?'en':'ru';
function twin(to){var b=en?(p.replace(/^\/en/,'')||'/'):p;return (to==='en'?'/en'+b:b)+location.search+location.hash;}
var st=null;try{st=localStorage.getItem(K);}catch(e){}
document.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('.langsw a[data-lang]'):null;if(a){try{localStorage.setItem(K,a.getAttribute('data-lang'));}catch(x){}}},true);
if(st==='ru'||st==='en'){if(st!==cur)location.replace(twin(st));return;}
if(!en){var l=((navigator.languages&&navigator.languages[0])||navigator.language||'ru').toLowerCase();
if(!/^(ru|be|kk|ky|hy|uz|uk|tg|az)\b/.test(l))location.replace(twin('en'));}
})();
''')
print('EN pages', len(pgs), 'missing', len(miss))
for m in sorted(miss)[:40]: print('  MISS', m[:160])
