# -*- coding: utf-8 -*-
# b13_meaning.py — смысловая переделка главной RU/EN/DE и меню всех страниц (17.11.2026).
# Основание: док 04 «Задание Гроку — исправить смысл сайта», result_definition.md (d5, К1–К11).
import os,re,sys,glob,shutil,html
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from b13_meaning_text import T
R=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__))
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s): open(os.path.join(R,p),'w',encoding='utf-8').write(s)
HOME={'ru':'index.html','en':'en/index.html','de':'de/index.html'}

def loop_svg(t):
    # один актив в центре, три задачи по кругу, стрелки обратной связи
    n=[(t['tt'][0][1],160,38),(t['tt'][1][1],282,236),(t['tt'][2][1],38,236)]
    s=['<svg class="nvm-loop" viewBox="0 0 320 300" role="img" aria-label="%s"><defs><marker id="nvm-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#F2B65A"/></marker></defs>'%html.escape(t['tt_h'])]
    s.append('<path d="M196 52 A120 120 0 0 1 286 196" fill="none" stroke="#F2B65A" stroke-width="2" marker-end="url(#nvm-ar)"/>')
    s.append('<path d="M246 262 A120 120 0 0 1 74 262" fill="none" stroke="#F2B65A" stroke-width="2" marker-end="url(#nvm-ar)"/>')
    s.append('<path d="M34 196 A120 120 0 0 1 124 52" fill="none" stroke="#F2B65A" stroke-width="2" stroke-dasharray="5 5" marker-end="url(#nvm-ar)"/>')
    s.append('<circle cx="160" cy="160" r="54" fill="#070E24" stroke="#264D6D" stroke-width="1.5"/><text x="160" y="156" text-anchor="middle" fill="#FCF8E2" font-size="15" font-weight="700">%s</text><text x="160" y="176" text-anchor="middle" fill="#9AA6CF" font-size="10.5">%s</text>'%(html.escape(t['asset']),html.escape(t['asset_d'][:26])))
    for i,(lab,x,y) in enumerate(n):
        s.append('<circle cx="%d" cy="%d" r="24" fill="#041029" stroke="#F2B65A" stroke-width="2"/><text x="%d" y="%d" text-anchor="middle" fill="#F2B65A" font-size="17" font-weight="700">%d</text>'%(x,y,x,y+6,i+1))
    s.append('</svg>'); return ''.join(s)

def chips(t):
    return '<nav class="nvm-chips" aria-label="%s">%s</nav>'%(t['chips_aria'],''.join('<a class="nvm-chip" data-role="%d" href="%s">%s</a>'%(i,u,a) for i,(a,u) in enumerate(t['chips'])))
def mini_frame(t):
    m=t['mini']
    rows=''.join('<div class="nvm-mini-row"><dt>%s</dt><dd>%s</dd></div>'%(a,b) for a,b in m['rows'])
    return ('<aside class="nvm-mini" aria-label="%s"><p class="nvm-mini-tag"><span class="pc-fict">%s</span></p>'
            '<dl class="nvm-mini-dl">%s</dl></aside>')%(m['aria'],m['tag'],rows)

def hero(t,_):
    q={'ru':('«','»'),'en':('“','”'),'de':('„','“')}[[k for k in T if T[k] is t][0]]
    roles=''.join('<li><a class="nvm-role" href="%s"><span class="nvm-rk">%s</span><span class="nvm-rq">%s%s%s</span></a></li>'%(u,a,q[0],x,q[1]) for a,x,u in t['r'])
    return ('<div class="nvm-hero-grid"><div class="nvm-hero-txt">'
     '<p class="eyebrow">%s</p><h1 id="h1">%s</h1><p class="lead">%s</p>%s'
     '<p class="nvm-cont">%s</p>'
     '<div class="actions"><a class="btn" href="%s">%s</a> <a class="btn-quiet" href="%s">%s</a></div></div>'
     '<div class="nvm-hero-side"><p class="nvm-slogan">%s</p>%s</div></div>'
     '<ul class="nvm-roles" aria-label="%s">%s</ul><p class="nvm-status">%s</p>')%(t['eyebrow'],t['h1'],t['lead'],chips(t),t['cont'],t['cta1u'],t['cta1'],t['inv'],t['cta2'],t['slogan'],mini_frame(t),t['roles_aria'],roles,t['status'])

def sec(i,k,h,sub,body,cls=''):
    return '<section aria-labelledby="%s-h" class="band nvm %s" id="%s"><p class="eyebrow">%s</p><h2 id="%s-h">%s</h2>%s%s</section>'%(i,cls,i,k,i,h,('<p class="nvm-sub">%s</p>'%sub) if sub else '',body)

def roles_sec(t):
    cards=''.join('<li class="nvm-card"><h3>%s</h3><p class="nvm-l">%s</p><p class="nvm-q">%s</p><p class="nvm-l">%s</p><p>%s</p><p class="nvm-l">%s</p><p><a class="nvm-go" href="%s">%s →</a></p><p class="nvm-small"><a href="%s">%s</a></p></li>'%(a,t['lab_q'],q,t['lab_g'],g,t['lab_n'],nu,nt,ru,t['role_page']) for a,q,g,nt,nu,ru in t['rc'])
    return sec('roles',t['roles_k'],t['roles_h'],t['roles_sub'],'<ul class="nvm-grid3">%s</ul><p class="nvm-small">%s</p>'%(cards,t['also']))

def tasks_sec(t):
    cards=[]
    for x,h in zip(t['tt'],t['here']):
        cards.append('<li class="nvm-card"><p class="nvm-here">%s</p><span class="nvm-n">%s</span><h3>%s</h3><p>%s</p><p class="nvm-step"><a href="%s">%s →</a></p></li>'%(h[0],x[0],x[1],x[2],h[2],h[1]))
    return sec('three-tasks',t['tt_k'],t['tt_h'],t['tt_sub'],'<div class="nvm-loopwrap">%s<ol class="nvm-col">%s</ol></div><p class="nvm-callout">%s</p>'%(loop_svg(t),''.join(cards),t['loop']))

def lsm_sec(t):
    steps=''.join('<li><span class="nvm-sn">%d</span>%s</li>'%(i+1,x) for i,x in enumerate(t['lsm']))
    body=('<ol class="nvm-cycle">%s<li class="nvm-back">↺ %s</li></ol>'
      '<div class="nvm-grid2"><div class="nvm-card"><h3>%s</h3><p>%s</p></div><div class="nvm-card"><h3>%s</h3><p>%s</p></div></div>'
      '<p class="nvm-callout" id="difference">%s</p><p class="nvm-small">%s</p>'
      '<p class="actions"><a class="btn" href="%s">%s</a> <a class="btn-quiet" href="%s">%s</a></p>')%(steps,t['lsm_back'],t['lsm_f'][0],t['lsm_f'][1],t['lsm_i'][0],t['lsm_i'][1],t['diff'],t['lsm_note'],t['lsm_a'][1],t['lsm_a'][0],t['lsm_b'][1],t['lsm_b'][0])
    return sec('lsm',t['lsm_k'],t['lsm_h'],t['lsm_sub'],body)

def co_sec(t):
    cards=''.join(('<li class="nvm-card nvm-route"><h3><a href="%s">%s</a></h3><p>%s</p></li>'%(x[2],x[0],x[1])) if len(x)>2 else '<li class="nvm-card nvm-route"><h3>%s</h3><p>%s</p></li>'%x for x in t['co'])
    body='<ul class="nvm-grid4">%s</ul><p class="nvm-small">%s</p><p class="actions"><a class="btn" href="%s">%s</a> <a class="btn-quiet" href="%s">%s</a></p>'%(cards,t['co_note'],t['co_a'][1],t['co_a'][0],t['co_b'][1],t['co_b'][0])
    return sec('commercialisation',t['co_k'],t['co_h'],t['co_sub'],body)

def bs_sec(t):
    c=t['bs_cols']; L='АБВ' if t is T['ru'] else 'ABC'
    rows=''.join('<tr><th scope="row">%s. %s</th><td data-l="%s">%s</td><td data-l="%s" class="ok">%s</td><td data-l="%s" class="bad">%s</td><td data-l="%s" class="warn">%s</td></tr>'%(L[i],r[0],c[1],r[1],c[2],r[2],c[3],r[3],c[4],r[4]) for i,r in enumerate(t['bs']))
    body=('<p class="nvm-tagline"><span class="pc-fict">%s</span></p>'
      '<div class="nvm-was"><h3>%s</h3><p>%s</p></div>'
      '<div class="nvm-tablewrap"><table class="nvm-bs"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
      '<div class="nvm-was nvm-now"><h3>%s</h3><p>%s</p></div>')%(t['bs_tag'].upper(),t['bs_was'][0],t['bs_was'][1],''.join('<th scope="col">%s</th>'%x for x in c),rows,t['bs_now'][0],t['bs_now'][1])
    return sec('before-after',t['bs_k'],t['bs_h'],t['bs_sub'],body)

def ex_sec(t,pcard,algos):
    el=t['ex_line']
    body='<p class="nvm-exline"><b>%s</b> %s <a href="%s">%s →</a></p><div id="founder-path" class="nvm-fp">%s%s</div>'%(el[0],el[1],t['ex_a'][1],el[2],('<h3 class="nvp-ah">%s</h3>'%t['fp_h']) if t['fp_h'] else '',algos)
    return sec('example',t['ex_k'],t['ex_h'],'',body,'nvp')

def menu_html(t,cur):
    return ''.join('<li><a href="%s"%s>%s</a></li>'%(u,' aria-current="page"' if u==cur else '',a) for a,u in t['menu'])+'<li class="cta"><a href="%s">%s</a></li>'%(t['menu_cta'][1],t['menu_cta'][0])

def page_lang(s):
    m=re.search(r'<html lang="(\w+)"',s); return {'ru':'ru','en':'en','de':'de'}.get(m.group(1) if m else 'ru','ru')

# 1. меню на всех страницах
nm=0
for f in glob.glob(R+'/**/index.html',recursive=True):
    p=os.path.relpath(f,R); s=rd(p); lang=page_lang(s); t=T[lang]
    o=s
    s=re.sub(r'(<ul class="menu" id="menu">).*?(</ul></nav>)',lambda m:m.group(1)+menu_html(t,None)+m.group(2),s,count=1,flags=re.S)
    s=re.sub(r'(<ul class="nvs-quick">).*?(</ul><p class="nvs-empty")',lambda m:m.group(1)+menu_html(t,None)+m.group(2),s,count=1,flags=re.S)
    # группа «Развитие и трансфер» — первой; LSM первым пунктом, паспорт — вспомогательным под LSM
    mg=re.search(r'<li class="nvs-g" data-g="grow">.*?</ul></li>',s,re.S)
    if mg and 'nvm-side' not in s:
        g=mg.group(0)
        items=re.findall(r'<li class="nvs-i[^"]*">.*?</li>',g,re.S)
        lsm=[x for x in items if '/mvp/lsm/' in x][:1]
        rest=[x for x in items if x not in lsm]
        new=lsm+['<li class="nvs-i nvm-side nvm-sub"><a href="%s">%s</a></li>'%(t['side_pass'][1],t['side_pass'][0]),'<li class="nvs-i nvm-side"><a href="%s">%s</a></li>'%(t['side_co'][1],t['side_co'][0])]+rest
        head=g[:g.find(items[0])]; tail=g[g.find(items[-1])+len(items[-1]):]
        g2=head+''.join(new)+tail
        s=s.replace(g,'',1)
        s=s.replace('<ul class="nvs-groups" id="nvs-groups">','<ul class="nvs-groups" id="nvs-groups">'+g2,1)
        # «Решить задачу»: первым — выбор роли и выгоды
        s=re.sub(r'(<ul class="nvs-items" id="nvg-solve" hidden>)',lambda m:m.group(1)+'<li class="nvs-i nvm-side"><a href="%s">%s</a></li>'%(t['side_role'][1],t['side_role'][0]),s,count=1)
    # панель «Работа»: паспорт — вспомогательный инструмент LSM
    s=re.sub(r'(<span class="fname">)[^<]*(</span><span class="fpur">[^<]*</span><span class="flinks"><a href="[^"]*kabinet/">)',lambda m:m.group(1)+t['wp_pass']+m.group(2),s,count=1)
    if s!=o: wr(p,s); nm+=1

# 2. главная RU/EN/DE
for lang,p in HOME.items():
    t=T[lang]; s=rd(p)
    s=re.sub(r'<title>.*?</title>','<title>%s</title>'%t['title'],s,count=1,flags=re.S)
    s=re.sub(r'(<meta content=")[^"]*(" name="description"/>)',lambda m:m.group(1)+t['desc']+m.group(2),s,count=1)
    a=s.find('<main'); a=s.find('>',a)+1; b=s.find('</main>')
    m=s[a:b]
    st=[x.start() for x in re.finditer(r'<section',m)]
    assert len(st)==16,(p,len(st))
    pre=m[:st[0]]; tail_js=m[m.rfind('</section>')+10:]
    S=[m[st[i]:(st[i+1] if i+1<len(st) else m.rfind('</section>')+10)] for i in range(16)]
    for i,x,y in t['rep']:
        assert x in S[i],(lang,i,x); S[i]=S[i].replace(x,y,1)
    h0=S[0]
    pcard=re.search(r'<aside aria-labelledby="pc-h" class="pcard">.*?</aside>',h0,re.S).group(0)
    sky=re.search(r'<div aria-hidden="true" class="nv-sky">.*?</video></div>',h0,re.S).group(0)
    newhero='<section aria-labelledby="h1" class="hero nv-skyhero nvm-hero" data-b11="">'+sky+hero(t,True)+'</section>'
    fp=S[5]; algos=fp[fp.find('<div class="nvp-algo" id="algos">'):fp.rfind('</section>')]
    assert algos
    xf=re.search(r'<aside[^>]*id="vz-transfer".*?</aside>',S[10],re.S).group(0)
    co=co_sec(t); co=co[:co.rfind('</section>')]+'<div class="nvm-xf">'+xf+'</div></section>'
    order=[newhero,roles_sec(t),tasks_sec(t),lsm_sec(t),co,S[6],bs_sec(t),ex_sec(t,pcard,algos),S[8],S[2],S[14],S[15]]
    s=s[:a]+pre+'\n'.join(order)+tail_js+s[b:]
    if 'nvmeaning.css' not in s: s=s.replace('</head>','<link href="/assets/nvmeaning.css" rel="stylesheet"/></head>',1)
    wr(p,s)
# 3. CSS (главная + исправление парусника на телефоне для всех страниц с небом)
shutil.copy(os.path.join(H,'nvmeaning.css'),os.path.join(R,'assets/nvmeaning.css'))
for f in glob.glob(R+'/**/index.html',recursive=True):
    p=os.path.relpath(f,R); s=rd(p)
    if 'nv-skyhero' in s and 'nvmeaning.css' not in s:
        wr(p,s.replace('</head>','<link href="/assets/nvmeaning.css" rel="stylesheet"/></head>',1))
print('meaning OK menu pages',nm)
