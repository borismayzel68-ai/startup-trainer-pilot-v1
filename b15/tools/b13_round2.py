# -*- coding: utf-8 -*-
# b13_round2.py — раунд 2 после слепой проверки (17.11.2026): без «гарант*» по всему сайту, страница «Как устроено участие» RU/EN/DE,
# без автопереадресации по языку браузера, ссылки DE на /de/invitation/, без ссылки на /concept/ со страницы DE инвестора.
import os,re,sys,glob
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
REP=[('Финансирование и рост стоимости не гарантируются.','Финансирование и рост стоимости не обещаем.'),
('Финансирование следующего раунда не является гарантированным выходом.','Финансирование следующего раунда — не обещанный выход.'),
('LSM — программа работ, а не гарантия результата.','LSM — программа работ; результат не обещаем.'),
('Программа работ, а не гарантия результата.','Программа работ; результат не обещаем.'),
('Витрина не гарантирует сделку','Витрина не обещает сделку'),
('Удачный сценарий, не гарантия.','Удачный сценарий; результат не обещаем.'),
('Наличие профиля не означает гарантированного потока заказов.','Наличие профиля не означает обещанного потока заказов.'),
('Модельный расчёт — не финансовая гарантия.','Модельный расчёт — не финансовое обещание.'),
('Подтверждённый результат — не гарантия сделки.','Подтверждённый результат сделку не обещает.'),
('Письмо не гарантирует продажу','Письмо не обещает продажу'),
('Без гарантий инвестиций','Инвестиции не обещаем'),
('Это не гарантирует регистрацию, продажи или рост оценки.','Регистрацию, продажи или рост оценки это не обещает.'),
('программа госгарантий','программа бесплатной медицинской помощи'),
('state guarantees programme','state programme of free medical care'),
('A model calculation is not a financial guarantee.','A model calculation is not a financial promise.'),
('A confirmed result is not a guarantee of a deal.','A confirmed result does not promise a deal.'),
('A successful scenario, not a guarantee.','A successful scenario; the result is not promised.'),
('Financing the next round is not a guaranteed exit.','Financing the next round is not a promised exit.'),
('The showcase does not guarantee a deal','The showcase does not promise a deal'),
('LSM is a work programme, not a guarantee of results.','LSM is a work programme; results are not promised.'),
('A work programme, not a guarantee of results.','A work programme; results are not promised.'),
('Financing and value growth are not guaranteed.','Financing and value growth are not promised.'),
('This does not guarantee registration, sales or a higher valuation.','Registration, sales or a higher valuation are not promised.'),
('A letter does not guarantee a sale','A letter does not promise a sale'),
('Having a profile does not mean a guaranteed flow of orders.','Having a profile does not mean a promised flow of orders.'),
('LSM ist ein Arbeitsprogramm, keine Ergebnisgarantie.','LSM ist ein Arbeitsprogramm; keine Zusage eines Ergebnisses.'),
('Ein Arbeitsprogramm, keine Ergebnisgarantie.','Ein Arbeitsprogramm; keine Zusage eines Ergebnisses.'),
('Ein bestätigtes Ergebnis ist keine Garantie für einen Abschluss.','Ein bestätigtes Ergebnis ist keine Zusage für einen Abschluss.')]
FILES=[os.path.relpath(p,R) for p in glob.glob(R+'/**/*',recursive=True) if os.path.isfile(p) and re.search(r'\.(html|txt|js|xml|json|md)$',p)]
n=0
for p in FILES:
    s=rd(p); o=s
    for a,b in REP: s=s.replace(a,b)
    if s!=o: wr(p,s); n+=1
# --- «Как устроено участие»
P={'ru':dict(home='/',crumb='Главная',title='Как устроено участие — Nocvela',desc='Участие в закрытом пилоте Nocvela — по приглашению: шаги от выбора роли до работы в LSM.',
  h1='Как устроено участие',lead='Nocvela работает в закрытом пилоте. Участие — по приглашению. Ниже по шагам: как оно устроено и что происходит на каждом шаге.',
  steps=[('Выберите роль и задачу','Основатель, инвестор, покупатель технологий, исследователь, эксперт или лицензиат — у каждой роли свой вопрос и своя выгода.','/for/','Выбрать свою роль'),
   ('Посмотрите пример','Как развивается один актив и какое экономическое решение становится возможным.','/example/','Посмотреть пример'),
   ('Приглашение','Участник получает приглашение от команды Nocvela или от участника, который уже работает с активом: например, основатель приглашает инвестора посмотреть разрешённую картину актива.',None,None),
   ('Первый разговор','О типе задачи, стадии и ожидаемом результате. До согласования порядка работы закрытые материалы не передаются: документы проекта, финансовые модели, сведения о пациентах, неопубликованные результаты.',None,None),
   ('Согласование условий','Состав работ, условия доступа и порядок передачи разрешённых материалов согласуются отдельно. Приглашение не обязывает инвестировать, покупать технологию или заключать договор.',None,None),
   ('Работа в LSM','Цель → возможности → программа работ → результаты → проверка → обновлённое состояние → пересмотр стратегии. Система предлагает следующий шаг; решения принимают люди.','/mvp/lsm/','Дорожная карта LSM')],
  h_people='Что делает система и что делают люди',people='Система помогает разобрать вопрос, сравнить варианты и подготовить программу следующего этапа. Вы выбираете направление и принимаете решения. Исследования, испытания, переговоры и подписание документов выполняют уполномоченные люди.',
  h_before='Прежде чем передавать материалы',before='Убедитесь, что понимаете, кому передаются материалы, для какой цели и на каких условиях. Публичная демонстрация не является защищённой комнатой данных.',
  contact='Связь — по приглашению.',crumbs_aria='Путь по разделам',steps_aria='Шаги участия',step='Шаг'),
 'en':dict(home='/en/',crumb='Home',title='How participation works — Nocvela',desc='Participation in the Nocvela closed pilot is by invitation: the steps from choosing a role to working in LSM.',
  h1='How participation works',lead='Nocvela runs as a closed pilot. Participation is by invitation. Below, step by step: how it works and what happens at each step.',
  steps=[('Choose your role and task','Founder, investor, technology buyer, researcher, expert or licensee — each role has its own question and its own benefit.','/en/for/','Choose your role'),
   ('Look at the example','How one asset develops and which economic decision becomes possible.','/en/example/','See the example'),
   ('Invitation','A participant receives an invitation from the Nocvela team or from a participant already working with the asset: for example, a founder invites an investor to see the permitted picture of the asset.',None,None),
   ('First conversation','About the type of task, the stage and the expected result. Until the way of working is agreed, no confidential materials are handed over: project documents, financial models, patient information, unpublished results.',None,None),
   ('Agreeing the terms','The scope of work, access terms and the procedure for handing over permitted materials are agreed separately. An invitation creates no obligation to invest, buy a technology or sign a contract.',None,None),
   ('Work in LSM','Goal → opportunities → work programme → results → check → updated state → strategy review. The system proposes the next step; people make the decisions.','/en/mvp/lsm/','LSM roadmap')],
  h_people='What the system does and what people do',people='The system helps work through the question, compare options and prepare the programme for the next stage. You choose the direction and make the decisions. Research, trials, negotiations and signing of documents are carried out by authorised people.',
  h_before='Before handing over materials',before='Make sure you understand to whom the materials are handed, for what purpose and on what terms. A public demo is not a secure data room.',
  contact='Contact — by invitation.',crumbs_aria='Section path',steps_aria='Steps of participation',step='Step'),
 'de':dict(home='/de/',crumb='Startseite',title='Wie die Teilnahme funktioniert — Nocvela',desc='Die Teilnahme am geschlossenen Pilotprojekt von Nocvela erfolgt auf Einladung: die Schritte von der Rollenwahl bis zur Arbeit in LSM.',
  h1='Wie die Teilnahme funktioniert',lead='Nocvela läuft als geschlossenes Pilotprojekt. Die Teilnahme erfolgt auf Einladung. Unten Schritt für Schritt: wie sie funktioniert und was bei jedem Schritt geschieht.',
  steps=[('Rolle und Aufgabe wählen','Gründer, Investor, Technologiekäufer, Forschende, Experten oder Lizenznehmer – jede Rolle hat ihre eigene Frage und ihren eigenen Nutzen.','/de/for/','Ihre Rolle wählen'),
   ('Das Beispiel ansehen','Wie sich ein Asset entwickelt und welche wirtschaftliche Entscheidung möglich wird.','/en/example/','Beispiel ansehen (EN)'),
   ('Einladung','Eine Einladung kommt vom Nocvela-Team oder von einem Beteiligten, der bereits mit dem Asset arbeitet: Zum Beispiel lädt ein Gründer einen Investor ein, das freigegebene Bild des Assets zu sehen.',None,None),
   ('Erstes Gespräch','Über die Art der Aufgabe, die Phase und das erwartete Ergebnis. Bis die Arbeitsweise vereinbart ist, werden keine vertraulichen Unterlagen übergeben: Projektunterlagen, Finanzmodelle, Patientendaten, unveröffentlichte Ergebnisse.',None,None),
   ('Bedingungen vereinbaren','Arbeitsumfang, Zugangsbedingungen und das Verfahren zur Übergabe freigegebener Unterlagen werden gesondert vereinbart. Eine Einladung verpflichtet weder zu einer Investition noch zum Kauf einer Technologie oder zu einem Vertrag.',None,None),
   ('Arbeit in LSM','Ziel → Möglichkeiten → Arbeitsprogramm → Ergebnisse → Prüfung → aktualisierter Stand → Überprüfung der Strategie. Das System schlägt den nächsten Schritt vor; Entscheidungen treffen Menschen.','/de/mvp/lsm/','LSM-Roadmap')],
  h_people='Was das System tut und was Menschen tun',people='Das System hilft, die Frage zu durchdenken, Optionen zu vergleichen und das Programm für die nächste Phase vorzubereiten. Sie wählen die Richtung und treffen die Entscheidungen. Forschung, Prüfungen, Verhandlungen und Unterschriften übernehmen befugte Menschen.',
  h_before='Bevor Sie Unterlagen übergeben',before='Vergewissern Sie sich, wem die Unterlagen übergeben werden, zu welchem Zweck und zu welchen Bedingungen. Eine öffentliche Demonstration ist kein geschützter Datenraum.',
  contact='Kontakt — nur mit Einladung.',crumbs_aria='Navigationspfad',steps_aria='Schritte der Teilnahme',step='Schritt')}
def inv_main(t):
    li=''.join('<li class="nvm-card"><span class="nvm-n">%d</span><h3>%s</h3><p>%s</p>%s</li>'%(i+1,a,b,('<p><a class="nvm-go" href="%s">%s →</a></p>'%(u,l)) if u else '') for i,(a,b,u,l) in enumerate(t['steps']))
    return ('<main id="main" tabindex="-1">\n<nav aria-label="%s" class="crumbs"><a href="%s">%s</a></nav>\n<h1>%s</h1>\n<p class="lead">%s</p>\n'
            '<ol class="nvm-grid3 nvm-steps" id="tx2" aria-label="%s">%s</ol>\n<h2 id="tx3">%s</h2>\n<p>%s</p>\n<h2 id="tx5">%s</h2>\n<p>%s</p>\n'
            '<p class="nvm-callout" id="contact-note"><b>%s</b></p>\n</main>')%(t['crumbs_aria'],t['home'],t['crumb'],t['h1'],t['lead'],t['steps_aria'],li,t['h_people'],t['people'],t['h_before'],t['before'],t['contact'])
def put(p,t,src=None):
    s=rd(src or p)
    s=re.sub(r'<title>.*?</title>','<title>%s</title>'%t['title'],s,count=1,flags=re.S)
    s=re.sub(r'(<meta content=")[^"]*(" name="description"/>)',lambda m:m.group(1)+t['desc']+m.group(2),s,count=1)
    a=s.find('<main'); b=s.find('</main>')+7
    s=s[:a]+inv_main(t)+s[b:]
    if 'nvmeaning.css' not in s: s=s.replace('</head>','<link href="/assets/nvmeaning.css" rel="stylesheet"/></head>',1)
    wr(p,s)
put('invitation/index.html',P['ru']); put('en/invitation/index.html',P['en'])
put('de/invitation/index.html',P['de'],src='de/for/index.html')
d=rd('de/invitation/index.html')
d=d.replace('https://first.nocvela.ru/de/for/','https://first.nocvela.ru/de/invitation/').replace('https://first.nocvela.ru/en/for/','https://first.nocvela.ru/en/invitation/').replace('https://first.nocvela.ru/for/','https://first.nocvela.ru/invitation/')
d=re.sub(r'<span class="langsw".*?</span>','<span class="langsw" role="group" aria-label="Sprache"><a href="/invitation/" hreflang="ru" lang="ru" data-lang="ru">RU</a><a href="/en/invitation/" hreflang="en" lang="en" data-lang="en">EN</a><a href="/de/invitation/" hreflang="de" lang="de" data-lang="de" aria-current="true">DE</a></span>',d,count=1,flags=re.S)
d=d.replace(' aria-current="page"','')
wr('de/invitation/index.html',d)
for p in ('invitation/index.html','en/invitation/index.html'):
    s=rd(p); s=re.sub(r'(<a href=")[^"]*(" hreflang="de" lang="de" data-lang="de")',lambda m:m.group(1)+'/de/invitation/'+m.group(2),s,count=1); wr(p,s)
# DE-страницы: приглашение — на немецком
nd=0
for p in [x for x in FILES if x.startswith('de/') and x.endswith('.html')]+['de/invitation/index.html']:
    s=rd(p); o=s; s=s.replace('href="/en/invitation/"','href="/de/invitation/"')
    if s!=o: wr(p,s); nd+=1
# DE инвестор: без ссылки на макет /concept/
p='de/for/investors/index.html'; s=rd(p); o=s
s=re.sub(r'<a class="btn ghost" href="/de/concept/">[^<]*</a>','<a class="btn ghost" href="/de/mvp/lsm/">LSM-Roadmap</a>',s)
assert '/concept/' not in re.sub(r'<script.*?</script>','',s,flags=re.S), 'concept link left on DE investors'
wr(p,s)
# lang.js: без автопереадресации по языку браузера; ручной выбор сохраняется; мягкая подсказка
js=rd('assets/lang.js'); m=re.search(r"DE=\[([^\]]*)\]",js); DE=m.group(1)
if "'/invitation/'" not in DE: DE+=",'/invitation/'"
wr('assets/lang.js',r'''/* RU/EN/DE (17.11): без автопереадресации по языку браузера. Ручной выбор хранится в localStorage (nv-lang) и применяется. Для нерусского браузера — небольшая подсказка, не перекрывающая страницу. DE есть не у всех страниц. */
(function(){var K='nv-lang',p=location.pathname,DE=[%s],en=(p==='/en'||p.indexOf('/en/')===0),de=(p==='/de'||p.indexOf('/de/')===0),cur=de?'de':(en?'en':'ru');
var b=en?(p.replace(/^\/en/,'')||'/'):(de?(p.replace(/^\/de/,'')||'/'):p);
function twin(to){return (to==='en'?'/en'+b:(to==='de'?(DE.indexOf(b)>=0?'/de'+b:'/de/'):b))+location.search+location.hash;}
var st=null;try{st=localStorage.getItem(K);}catch(e){}
document.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('.langsw a[data-lang], .nv-langhint a[data-lang]'):null;if(a){try{localStorage.setItem(K,a.getAttribute('data-lang'));}catch(x){}}},true);
if(st==='ru'||st==='en'){if(st!==cur)location.replace(twin(st));return;}
if(st==='de'){if(cur!=='de'&&DE.indexOf(b)>=0)location.replace(twin('de'));return;}
if(cur!=='ru')return;
var l=((navigator.languages&&navigator.languages[0])||navigator.language||'ru').toLowerCase();
if(/^(ru|be|kk|ky|hy|uz|uk|tg|az)\b/.test(l))return;
var hid=null;try{hid=sessionStorage.getItem('nv-langhint');}catch(e){}
if(hid)return;
function show(){if(document.querySelector('.nv-langhint'))return;var d=document.createElement('div');d.className='nv-langhint';d.setAttribute('role','note');d.setAttribute('lang','en');
var g=/^de\b/.test(l);d.innerHTML=(g?'<a data-lang="de" lang="de" href="'+twin('de')+'">Deutsche Fassung</a> · ':'')+'<a data-lang="en" href="'+twin('en')+'">English version</a><button type="button" aria-label="Close">×</button>';
d.style.cssText='position:fixed;right:12px;bottom:12px;z-index:60;display:flex;gap:10px;align-items:center;padding:6px 8px 6px 12px;border:1px solid #264D6D;border-radius:999px;background:rgba(7,14,36,.94);color:#FCF8E2;font:500 13.5px/1.2 system-ui,sans-serif';
d.querySelector('button').style.cssText='background:none;border:0;color:#9AA6CF;font-size:18px;min-width:32px;min-height:32px;cursor:pointer';
[].forEach.call(d.querySelectorAll('a'),function(a){a.style.color='#F2B65A';});
d.querySelector('button').addEventListener('click',function(){d.remove();try{sessionStorage.setItem('nv-langhint','1');}catch(e){}});document.body.appendChild(d);}
if(document.body)show();else document.addEventListener('DOMContentLoaded',show);
})();
'''%DE)
left=[p for p in FILES+['de/invitation/index.html'] if re.search(r'(?i)гарант|guarant|garant',rd(p))]
assert not left, ('guarantee root left', left)
print('round2 OK files rephrased',n,'DE invitation links',nd)
