# b13_transfer.py — видимые входы в маршрут международного трансфера (b13, 11.11.2026).
# Карточка «Международный трансфер · по приглашению» + схема из 6 шагов (компоненты nvviz.css).
# Трансфер — маршрут, а не источник дохода; деньги даёт договор. Проверка экспорта, санкций и прав — часть шага проверки.
import os,re,sys
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
T={'ru':dict(k='Маршрут',h='Международный трансфер · по приглашению',tag='по приглашению',url='/transfer/',
  steps=[('Технология в стране А','где создан результат и кому принадлежат права'),('Потребность в стране Б','у кого там задача решается плохо, долго или дорого'),('Проверка пригодности и прав','доказательства для этой задачи, права на территорию, экспортный контроль и санкционные ограничения'),('Требования страны назначения','регуляторные и технические требования'),('Договорный маршрут','лицензия, опцион, продажа прав или совместная разработка — по договорённости сторон'),('Возможное внедрение','если договор заключён: исполнители, сроки, бюджет')],
  note='<b>Трансфер — маршрут, а не источник дохода.</b> Деньги даёт договор. Экспортный контроль, санкционные ограничения и права на территорию проверяются на шаге проверки; ограничения на передачу оценивает юрист по применимому праву. Nocvela не обещает сделку, регистрацию или услуги в другой стране.',
  btn='Маршрут трансфера'),
'en':dict(k='Route',h='International transfer · by invitation',tag='by invitation',url='/en/transfer/',
  steps=[('Technology in country A','where the result was created and who owns the rights'),('Need in country B','who there solves the problem poorly, slowly or expensively'),('Check of suitability and rights','evidence for this problem, territorial rights, export control and sanctions restrictions'),('Requirements of the destination country','regulatory and technical requirements'),('Contractual route','licence, option, sale of rights or joint development — as agreed by the parties'),('Possible deployment','if a contract is signed: contractors, timing, budget')],
  note='<b>Transfer is a route, not a source of revenue.</b> Money comes from a contract. Export control, sanctions restrictions and territorial rights are checked at the check step; restrictions on transfer are assessed by a lawyer under the applicable law. Nocvela does not promise a deal, registration or services in another country.',
  btn='Transfer route'),
'de':dict(k='Route',h='Internationaler Transfer · auf Einladung',tag='auf Einladung',url='/de/transfer/',
  steps=[('Technologie in Land A','wo das Ergebnis entstanden ist und wem die Rechte gehören'),('Bedarf in Land B','wer dort die Aufgabe schlecht, langsam oder teuer löst'),('Prüfung von Eignung und Rechten','Nachweise für diese Aufgabe, Rechte für das Gebiet, Exportkontrolle und Sanktionsbeschränkungen'),('Anforderungen des Ziellandes','regulatorische und technische Anforderungen'),('Vertraglicher Weg','Lizenz, Option, Verkauf von Rechten oder gemeinsame Entwicklung — nach Vereinbarung der Parteien'),('Mögliche Einführung','wenn ein Vertrag geschlossen ist: Ausführende, Fristen, Budget')],
  note='<b>Transfer ist eine Route, keine Einnahmequelle.</b> Geld kommt aus einem Vertrag. Exportkontrolle, Sanktionsbeschränkungen und Gebietsrechte werden im Prüfschritt geprüft; Beschränkungen der Übertragung beurteilt ein Jurist nach anwendbarem Recht. Nocvela verspricht keinen Abschluss, keine Registrierung und keine Leistungen in einem anderen Land.',
  btn='Transferroute')}
def card(lang,full=False,hid='vzx-h'):
    d=T[lang]
    li=''.join('<li%s><b>%s</b>%s</li>'%(' class="vz-chk"' if i==2 else '',t,('<span class="vz-d">%s</span>'%s) if (full or i==2) else '') for i,(t,s) in enumerate(d['steps']))
    btn='' if full else '<a class="vz-btn" href="%s">%s →</a>'%(d['url'],d['btn'])
    return ('<aside aria-labelledby="%s" class="vz vz-xfer" id="vz-transfer"><div class="vz-xhead"><span class="vz-k">%s</span><h3 id="%s">%s</h3></div>'
            '<ol class="vz-chain c6 vz-xc">%s</ol><p class="vz-note">%s</p>%s</aside>')%(hid,d['k'],hid,d['h'],li,d['note'],btn)
def ins_main(p,lang,html):
    s=rd(p); a=s.index('<main'); b=s.index('</main>'); m=s[a:b]
    assert 'id="vz-transfer"' not in m,p
    if p.endswith('index.html') and p in ('index.html','en/index.html','de/index.html'):
        i=m.index('aria-labelledby="ty1"'); j=m.index('</section>',i); pos=j
    else:
        marks=['<details class="roleframe-wrap"','<section aria-labelledby="txa-h"','<p class="actions">','<h2>Дальше</h2>','<h2>Next</h2>','<p class="note">']
        c=[m.find(x) for x in marks if m.find(x)>0]; pos=min(c) if c else len(m)
    wr(p,s[:a]+m[:pos]+html+m[pos:]+s[b:])
    if 'nvviz.css' not in s[:a]:
        t=rd(p); wr(p,t.replace('</head>','<link href="/assets/nvviz.css" rel="stylesheet"/></head>',1))
    return p
PAGES={'ru':['index.html','for/technology-buyers/index.html','for/licensees/index.html','for/startups/index.html','mvp/lsm/index.html','catalog/brands/licvera/index.html'],
       'en':['en/index.html','en/for/technology-buyers/index.html','en/for/licensees/index.html','en/for/startups/index.html','en/mvp/lsm/index.html','en/catalog/brands/licvera/index.html'],
       'de':['de/index.html']}
done=[]
for lang,ps in PAGES.items():
    for p in ps: done.append(ins_main(p,lang,card(lang)))
# схема на самой странице /transfer/ (RU/EN): заменить прежний список из 7 шагов на схему из 6
for lang,p in (('ru','transfer/index.html'),('en','en/transfer/index.html')):
    s=rd(p); s2,c=re.subn(r'<ol class="b13-route">.*?</ol>',card(lang,full=True,hid='vzx-h1'),s,count=1,flags=re.S); assert c==1,p
    if 'nvviz.css' not in s2: s2=s2.replace('</head>','<link href="/assets/nvviz.css" rel="stylesheet"/></head>',1)
    # теперь есть /de/transfer/: переключатель языка и hreflang
    s2,c=re.subn(r'(<span class="langsw".*?<a href=")/de/(" hreflang="de")',r'\1/de/transfer/\2',s2,count=1,flags=re.S); assert c==1,p
    a='<link rel="alternate" hreflang="x-default"'; assert a in s2; s2=s2.replace(a,'<link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de/transfer/"/>'+a,1)
    wr(p,s2); done.append(p)
# DE: страницы /de/transfer/ не было — создаём по шаблону /de/for/ (noindex сохраняется)
s=rd('de/for/index.html'); hi=s.index('<main'); he=s.index('</main>')+7; head=s[:hi]; tail=s[he:]
head=re.sub(r'<title>.*?</title>','<title>Internationaler Technologietransfer — Nocvela</title>',head,count=1,flags=re.S)
head=re.sub(r'<meta content="[^"]*" name="description"/>','<meta content="Route des internationalen Technologietransfers: was bei jedem Schritt zu prüfen ist. Auf Einladung." name="description"/>',head,count=1)
head=re.sub(r'<link href="[^"]*" rel="canonical"/>','<link href="https://first.nocvela.ru/de/transfer/" rel="canonical"/>',head,count=1)
head=re.sub(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]*"/>)+','<link rel="alternate" hreflang="ru" href="https://first.nocvela.ru/transfer/"/><link rel="alternate" hreflang="en" href="https://first.nocvela.ru/en/transfer/"/><link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de/transfer/"/><link rel="alternate" hreflang="x-default" href="https://first.nocvela.ru/transfer/"/>',head,count=1)
assert 'noindex' in head
sw='<span class="langsw" role="group" aria-label="Sprache">'+''.join('<a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a>'%(u,l,l,l,' aria-current="true"' if l=='de' else '',l.upper()) for l,u in (('ru','/transfer/'),('en','/en/transfer/'),('de','/de/transfer/')))+'</span>'
head,c=re.subn(r'<span class="langsw".*?</span>',sw,head,count=1,flags=re.S); assert c==1
head=head.replace(' aria-current="page"','')
if 'nvviz.css' not in head: head=head.replace('</head>','<link href="/assets/nvviz.css" rel="stylesheet"/></head>',1)
main=('<main id="main" tabindex="-1"><nav aria-label="Navigationspfad" class="crumbs"><a href="/de/">Startseite</a></nav><h1>Internationaler Technologietransfer</h1>'
 '<p class="rolesub"><span class="b13-tag">Entwicklungsrichtung · Zugang auf Einladung</span></p>'
 '<p class="lead">Ein in einem Land geschaffener Wert kann eine Aufgabe in einem anderen Land lösen. Die Route zeigt, was bei jedem Schritt zu prüfen ist.</p>'
 +card('de',full=True,hid='vzx-h1')+
 '<aside class="note"><p><b>Regulatorischer Weg der ersten Ausgabe — EAWU.</b></p><p>Nocvela verspricht keinen Abschluss, keine Lizenz und keine Registrierung in einem anderen Land.</p></aside>'
 '<p class="actions"><a class="btn ghost" href="/en/catalog/development/rights-and-licenses/">Rechte und Lizenzen (EN)</a><a class="btn ghost" href="/de/">Startseite</a></p></main>')
wr('de/transfer/index.html',head+main+tail); done.append('de/transfer/index.html')
# DE-Seiten verweisen jetzt auf /de/transfer/
n=0
for root,_,fs in os.walk(os.path.join(R,'de')):
    for f in fs:
        if f.endswith('.html'):
            fp=os.path.join(root,f); t=open(fp,encoding='utf-8').read()
            if 'href="/en/transfer/"' in t: n+=t.count('href="/en/transfer/"'); open(fp,'w',encoding='utf-8').write(t.replace('href="/en/transfer/"','href="/de/transfer/"'))
js=rd('assets/lang.js'); a="DE=['/','/for/','/concept/'"; assert a in js; wr('assets/lang.js',js.replace(a,"DE=['/','/for/','/concept/','/transfer/'",1))
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nvviz.css'),os.path.join(R,'assets/nvviz.css'))
print('transfer OK',len(done),'pages; DE links repointed:',n)
