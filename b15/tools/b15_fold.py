# b15 · правки первого экрана по аудиту всех страниц (qa/fs_all.py): одна главная кнопка, короткий подзаголовок, H1 в первом экране
import os, re, sys
R = sys.argv[1]
LB = {'ru': ('Заполнить заявку', 'Заполнить карточку', 'Открыть витрину'), 'en': ('Fill in the request', 'Fill in the card', 'Open the showcase'), 'de': ('Anfrage ausfüllen', 'Karte ausfüllen', 'Schaufenster öffnen')}
n = 0
def rw(p, f):
    global n
    s = open(p, encoding='utf-8').read(); t = f(s)
    if t != s: open(p, 'w', encoding='utf-8').write(t); n += 1
    else: raise SystemExit('b15_fold: no change ' + p)
for lang, pre in (('ru', ''), ('en', 'en/'), ('de', 'de/')):
    pp = '/' + pre if pre else '/'
    # формы: кнопка-якорь к первому полю под подзаголовком
    for page, lab in (('invitation/', LB[lang][0]), ('submit/', LB[lang][1])):
        def f(s, lab=lab):
            return re.sub(r'(<h1>[^<]*</h1><p class="lead">.*?</p>)', lambda m: m.group(1) + '<p class="fcta"><a class="btn p" href="#nv-form">%s</a></p>' % lab, s, count=1, flags=re.S)
        rw(os.path.join(R, pre, page, 'index.html'), f)
    # методика: короткий подзаголовок (1-е предложение), главная кнопка, таблица шагов — после вступления
    def fm(s, lang=lang, pp=pp):
        m = re.search(r'(<section class="steps6" id="steps">.*?</section>)', s, re.S); steps = m.group(1); s = s.replace(steps, '', 1)
        def lead(g):
            txt = g.group(2); i = txt.find('. ') + 1
            short = {'ru': txt[:i], 'en': 'Read any showcase card with this method: what is assessed, on which documents, and what each label means.', 'de': 'Lesen Sie jede Karte mit dieser Methodik: was bewertet wird, auf welchen Dokumenten und was jede Kennzeichnung bedeutet.'}[lang]
            return g.group(1) + '<p class="lead">' + short + '</p><p class="fcta"><a class="btn p" href="%s#vitrina">%s</a></p><p>' % (pp, LB[lang][2]) + txt[i:].strip() + '</p>' + steps
        s, k = re.subn(r'(<h1>[^<]*</h1>)<p class="lead">(.*?)</p>', lead, s, count=1, flags=re.S); assert k
        return s
    rw(os.path.join(R, pre, 'showcase/method/index.html'), fm)
    # карточка: заголовок карточки — H1 страницы
    def fc(s):
        a = 'c.className="btn p";t.appendChild(c);t.hidden=false;'
        assert a in s
        return s.replace(a, a + 'var h=d.querySelector("h3");if(h&&!d.querySelector("h1")){var n=document.createElement("h1");n.className="ch1";n.innerHTML=h.innerHTML;h.replaceWith(n);}', 1)
    rw(os.path.join(R, pre, 'card/index.html'), fc)
css = '\n/* b15 fold */.fcta{margin:6px 0 14px}#nv-detail h1.ch1{font-size:clamp(20px,2.2vw,26px);line-height:1.2;margin:4px 0 8px}\n'
open(os.path.join(R, 'assets/app.css'), 'a', encoding='utf-8').write(css)
print('b15_fold pages', n)
# ---- видео A (петля парусника 7,7 с) — фон героя главной RU/EN/DE, по VIDEO_DECISION.md ----
import shutil
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'media'); D = os.path.join(R, 'assets', 'media'); os.makedirs(D, exist_ok=True)
for f in ('nv-sail-hero.mp4', 'nv-sail-hero.webm', 'nv-sail-hero.webp', 'nv-sail-hero.jpg'): shutil.copy2(os.path.join(M, f), os.path.join(D, f))
HV = ('<div class="hv" aria-hidden="true"><video class="hv-v" autoplay muted loop playsinline preload="metadata" poster="/assets/media/nv-sail-hero.webp" disablepictureinpicture>'
      '<source src="/assets/media/nv-sail-hero.mp4" type="video/mp4"><source src="/assets/media/nv-sail-hero.webm" type="video/webm"></video></div>')
for pre in ('', 'en/', 'de/'):
    def fh(s):
        a = '<section class="hero hero3"><div class="wrap">'
        assert s.count(a) == 1, 'hero3'
        lang = {'': 'ru', 'en/': 'en', 'de/': 'de'}[pre]
        import importlib.util as iu; sp = iu.spec_from_file_location('mission', os.path.join(M, '..', 'mission.py')); MSm = iu.module_from_spec(sp); sp.loader.exec_module(MSm)
        s = s.replace(a, a + HV + MSm.caption(lang, '/' + pre.rstrip('/') if pre else ''), 1)
        s, k = re.subn(r'(<section class="hero hero3">.*?<p class="lead">.*?</p>)', lambda m: m.group(1) + '<p class="hcta"><a class="btn p" id="cta-hero" href="#vitrina">%s</a></p>' % LB[lang][2], s, count=1, flags=re.S); assert k
        return s
    rw(os.path.join(R, pre, 'index.html'), fh)
open(os.path.join(R, 'assets/app.css'), 'a', encoding='utf-8').write('''
/* b15 video A: фон героя главной */
.hero3{position:relative;overflow:hidden;isolation:isolate}
.hero3 .hv{position:absolute;left:0;right:0;top:0;height:min(100%,820px);z-index:-1;pointer-events:none}
.hero3 .hv-v{width:100%;height:100%;object-fit:cover;object-position:60% 55%;opacity:.55;display:block}
.hero3 .hv::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,27,45,.80) 0,rgba(15,27,45,.55) 45%,rgba(15,27,45,.85) 80%,#0f1b2d 100%)}
@media (prefers-reduced-motion:reduce){.hero3 .hv-v{display:none}.hero3 .hv{background:url(/assets/media/nv-sail-hero.webp) 60% 55%/cover}}
/* <1024: видео — компактная рамка сразу под главной кнопкой героя (лодка видна), вместо тёмного фона */
.ent-buyer .eb #cta-find{display:none}
@media (max-width:1023px){
.hero3>.wrap{display:flex;flex-direction:column}
.hero3>.wrap>*{order:10}.hero3>.wrap>.kicker{order:1}.hero3>.wrap>h1{order:2}.hero3>.wrap>.lead{order:3}.hero3>.wrap>.hcta{order:4;margin:0 0 10px}.hero3>.wrap>.hv{order:5}.hero3>.wrap>.hvcap{order:6}
.hero3 .hv{position:relative;inset:auto;height:auto;width:100%;max-width:560px;aspect-ratio:16/9;border-radius:14px;overflow:hidden;z-index:0;margin:0 0 12px;border:1px solid rgba(255,255,255,.14);box-shadow:0 8px 22px rgba(0,0,0,.35)}
.hero3 .hv-v{opacity:1;object-position:46% 58%}
.hero3 .hv::after{background:linear-gradient(180deg,rgba(15,27,45,0) 70%,rgba(15,27,45,.3) 100%)}}
@media (max-width:1023px) and (prefers-reduced-motion:reduce){.hero3 .hv{background:url(/assets/media/nv-sail-hero.webp) 46% 58%/cover}}
@media (min-width:561px){.ent-buyer>p{flex:none}.ent-buyer>.eb{margin-top:auto}}
@media (min-width:1024px){
.hero3>.wrap{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);column-gap:40px;align-items:start}
.hero3>.wrap>*{grid-column:1/-1}
.hero3>.wrap>.kicker,.hero3>.wrap>h1,.hero3>.wrap>.lead,.hero3>.wrap>.hcta{grid-column:1}
.hero3>.wrap>.hvcap{grid-column:2;grid-row:4;align-self:start;margin:0 0 14px}
.hero3>.wrap>.kicker{grid-row:1}.hero3>.wrap>h1{grid-row:2}.hero3>.wrap>.lead{grid-row:3}.hero3>.wrap>.hcta{grid-row:4;margin:4px 0 18px}
.hero3 .hv{position:relative;inset:auto;grid-column:2;grid-row:1/span 3;align-self:center;height:auto;aspect-ratio:16/10;max-height:330px;width:100%;border-radius:18px;overflow:hidden;z-index:0;margin:0 0 16px;box-shadow:0 10px 30px rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.12)}
.hero3 .hv-v{opacity:1;object-position:46% 58%}
.hero3 .hv::after{background:linear-gradient(180deg,rgba(15,27,45,0) 70%,rgba(15,27,45,.35) 100%)}
}
@media (min-width:1024px) and (prefers-reduced-motion:reduce){.hero3 .hv{background:url(/assets/media/nv-sail-hero.webp) 46% 58%/cover}}
''')
print('b15_fold video ok')
# ---- версии ассетов в ссылках (?v=sha8): новая HTML всегда тянет новый CSS/JS, даже если узел CDN держит старую копию ----
import hashlib
A = os.path.join(R, 'assets'); V = {}
for f in os.listdir(A):
    if f.endswith(('.css', '.js')): V[f] = hashlib.sha256(open(os.path.join(A, f), 'rb').read()).hexdigest()[:8]
# CSS делим на две части < 16 КБ по границе правил: узел CDN Surge периодически обнуляет 20 байт около 16,9 КБ в сжатом ответе app.css
css = open(os.path.join(A, 'app.css'), encoding='utf-8').read(); cut = None; dep = 0; lim = 13000
for i, ch in enumerate(css):
    if ch == '{': dep += 1
    elif ch == '}':
        dep -= 1
        if dep == 0 and i > lim and css[i + 1:i + 2] == '\n': cut = i + 2; break
assert cut and css[:cut].count('{') == css[:cut].count('}')
P1, P2 = 'app1.%s.css' % V['app.css'], 'app2.%s.css' % V['app.css']
open(os.path.join(A, P1), 'w', encoding='utf-8').write(css[:cut]); open(os.path.join(A, P2), 'w', encoding='utf-8').write(css[cut:])
hn = 0
for d_, _, fs in os.walk(R):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d_, f); s = open(p, encoding='utf-8').read()
        t = re.sub(r'((?:href|src)=")/assets/([\w.-]+\.(?:css|js))"', lambda m: '%s/assets/%s?v=%s"' % (m.group(1), m.group(2), V[m.group(2)]) if m.group(2) in V else m.group(0), s)
        t = t.replace('<link rel="stylesheet" href="/assets/app.css?v=%s">' % V['app.css'], '<link rel="stylesheet" href="/assets/%s"><link rel="stylesheet" href="/assets/%s">' % (P1, P2))
        if t != s: open(p, 'w', encoding='utf-8').write(t); hn += 1
print('b15_fold asset versions', len(V), 'html', hn)
