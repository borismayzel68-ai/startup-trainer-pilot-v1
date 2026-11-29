# b13_routes.py — МАКЕТ /routes/ (RU/EN/DE): карта маршрутов коммерциализации (11.11.2026).
# noindex, не в меню; ссылка только со страницы /concept/. Компоненты — assets/nvviz.css.
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from b13_routes_text import TXT,F
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
GT={'ru':['доход по договору','финансирование развития','новые покупатели'],'en':['revenue under a contract','development funding','new buyers'],'de':['Einnahmen per Vertrag','Entwicklungsfinanzierung','neue Käufer']}
GC=['ok','warn','star']
def main_html(d):
    lang=d['lang']; o=['<main id="main" tabindex="-1"><nav aria-label="%s" class="crumbs">%s</nav>'%(d['crumbl'],d['crumbs'])]
    o.append('<section aria-labelledby="r-h" class="vz" id="r-top"><p class="vz-mock">%s</p><h1 id="r-h">%s</h1><p class="vz-sub">%s</p><ul class="vz-rnotes">%s</ul></section>'%(d['mock'],d['h1'],d['lead'],''.join('<li>%s</li>'%n for n in d['notes'])))
    n=0
    for g,(gh,gs,routes) in enumerate(d['groups']):
        o.append('<section aria-labelledby="rg%d-h" class="vz vz-rgrp" id="r-g%d"><h2 id="rg%d-h">%s <span class="vz-tag %s">%s</span></h2><p class="vz-sub">%s</p><ul class="vz-rcards">'%(g+1,g+1,g+1,gh,GC[g],GT[lang][g],gs))
        for r in routes:
            n+=1; name,one,fields=r[0],r[1],r[2]; link=r[3] if len(r)>3 else None
            title=('<a href="%s">%s →</a>'%(link,name)) if link else name
            dl=''.join('<div><dt>%s</dt><dd>%s</dd></div>'%(F[lang][i],fields[i]) for i in range(6))
            o.append('<li class="vz-card vz-rcard" id="route-%d"><h3>%s</h3><p>%s</p><details class="vz-more"><summary>%s</summary><div><dl class="vz-fields">%s</dl></div></details></li>'%(n,title,one,d['more'],dl))
        o.append('</ul></section>')
    o.append('<p class="vz-note" style="margin-top:22px">%s</p><p class="actions"><a class="btn ghost" href="%s">%s</a></p></main>'%(d['foot'],d['back'][1],d['back'][0]))
    return ''.join(o),n
SRC={'ru':'concept/index.html','en':'en/concept/index.html','de':'de/concept/index.html'}
OUT={'ru':'routes/index.html','en':'en/routes/index.html','de':'de/routes/index.html'}
LS={'ru':'Язык','en':'Language','de':'Sprache'}
for lang in ('ru','en','de'):
    d=TXT[lang]; s=rd(SRC[lang]); hi=s.index('<main'); he=s.index('</main>')+7; head=s[:hi]; tail=s[he:]
    head=re.sub(r'<title>.*?</title>','<title>%s</title>'%d['title'],head,count=1,flags=re.S)
    head=re.sub(r'<meta content="[^"]*" name="description"/>','<meta content="%s" name="description"/>'%d['desc'],head,count=1)
    head=head.replace('first.nocvela.ru/concept/','first.nocvela.ru/routes/').replace('first.nocvela.ru/en/concept/','first.nocvela.ru/en/routes/').replace('first.nocvela.ru/de/concept/','first.nocvela.ru/de/routes/')
    assert 'noindex' in head and '/concept/' not in re.sub(r'<span class="langsw".*?</span>','',head,flags=re.S).split('<body')[0],lang
    sw='<span class="langsw" role="group" aria-label="%s">'%LS[lang]+''.join('<a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a>'%(u,l,l,l,' aria-current="true"' if l==lang else '',l.upper()) for l,u in (('ru','/routes/'),('en','/en/routes/'),('de','/de/routes/')))+'</span>'
    head,c=re.subn(r'<span class="langsw".*?</span>',sw,head,count=1,flags=re.S); assert c==1
    m,n=main_html(d); assert n==17,n
    wr(OUT[lang],head+m+tail)
js=rd('assets/lang.js'); a="DE=['/','/for/','/concept/'"; assert a in js; wr('assets/lang.js',js.replace(a,"DE=['/','/for/','/concept/','/routes/'",1))
print('routes OK',list(OUT.values()))
