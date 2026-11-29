# b14 правки по слепой проверке 18.11 16:15: заголовки карточек, лид методики, DE-эксперты, подвал, CSS героя.
import os,re,sys,json
R=sys.argv[1]; log=[]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    os.makedirs(os.path.dirname(os.path.join(R,p)),exist_ok=True); open(os.path.join(R,p),'w',encoding='utf-8').write(s)
# 1. CSS: H1 героя (Manrope 800 + отрицательный трекинг склеивал «ln») и высота героя на 1440×900
css='''
/* b14 fix1 */
.nvm-hero h1,#h1{font-weight:700}
html[lang=de] .nvm-hero h1,html[lang=de] #h1{letter-spacing:-.005em}
@media (min-width:1024px) and (max-height:960px){.nvm-hero h1,#h1{font-size:40px}.nvm-hero .eyebrow{margin-bottom:6px}}
@media (min-width:1024px){.nvm-hero{padding-top:16px}.nvm-hero .lead{margin-top:14px}.nvm-hero .actions{margin-top:12px}.nvm-roles{margin-top:8px}}
'''
t=rd('assets/nvmenu.css'); 
if 'b14 fix1' not in t: wr('assets/nvmenu.css',t+css); log.append('css')
# 2. Разные заголовки карточек П-33 / П-37 (по справкам: звонки+МИС частной клиники / стоматологии: напоминания и возврат пациентов)
T={'showcase/index.html':{'p33':('ИИ-администратор для частных клиник','ИИ-администратор звонков с записью пациента в МИС клиники'),'p37':('ИИ-администратор для частных клиник','ИИ-администратор стоматологии: запись, напоминания, возврат пациентов')},
 'de/showcase/index.html':{'p33':('KI-Empfang für Privatkliniken','KI-Telefonempfang mit Terminbuchung im Praxissystem'),'p37':('KI-Empfang für Privatkliniken','KI-Empfang für Zahnkliniken: Termine, Erinnerungen, Patientenrückgewinnung')},
 'en/showcase/index.html':{'p33':('AI front desk for private clinics','AI phone receptionist that books patients into the clinic system'),'p37':('AI front desk for private clinics','AI front desk for dental clinics: booking, reminders, patient recall')}}
for p,M in T.items():
    s=rd(p)
    for cid,(a,b) in M.items():
        i=s.index('id="%s"'%cid); j=s.find('<li class="nvsc-card"',i+5); j=len(s) if j<0 else j
        blk=s[i:j]; n=blk.count(a); s=s[:i]+blk.replace(a,b)+s[j:]; log.append('%s %s x%d'%(p,cid,n))
    wr(p,s)
# 3. Методика: лид = польза; статус калибровки и «не оцениваем» → раздел 8 «Ограничения»
ML={'ru':('showcase/method/index.html','Шкала ещё не откалибрована; ни одна карточка пока не утверждена.','Мы не оцениваем команду, рынок и цену.','8. Что оценка не означает','8. Ограничения: что оценка не означает',
  'Используйте методику, чтобы прочитать любую карточку витрины: что оценивается, на каких документах и что значит каждая метка. Сравнивайте технологии по документам и задавайте разработчику точные вопросы. Методика опубликована целиком — любой разработчик, клиника или инвестор может оспорить паспорт. Версия 0.2 · 18.11.2026.',
  'Статус методики: шкала ещё не откалибрована на экспертах; ни одна карточка пока не утверждена — все оценки предварительные. Команду, рынок и цену методика не оценивает.'),
 'de':('de/showcase/method/index.html','Die Skala ist noch nicht kalibriert; noch keine Karte ist freigegeben.','Team, Markt und Preis bewerten wir nicht.','8. Was die Bewertung nicht bedeutet','8. Grenzen: was die Bewertung nicht bedeutet',
  'Mit dieser Methodik lesen Sie jede Karte im Schaufenster: was bewertet wird, auf welchen Dokumenten es beruht und was jede Kennzeichnung bedeutet. Vergleichen Sie Technologien anhand von Dokumenten und stellen Sie dem Entwickler gezielte Fragen. Die Methodik ist vollständig veröffentlicht – jeder Entwickler, jede Klinik und jeder Investor kann einen Pass anfechten. Version 0.2 · 18.11.2026.',
  'Stand der Methodik: Die Skala ist noch nicht mit Expertinnen und Experten kalibriert; noch keine Karte ist freigegeben – alle Bewertungen sind vorläufig. Team, Markt und Preis bewertet die Methodik nicht.'),
 'en':('en/showcase/method/index.html','The scale is not yet calibrated; no card is approved yet.',None,'8. What the assessment does not mean','8. Limits: what the assessment does not mean',
  'Use this method to read any card in the showcase: what is assessed, which documents it rests on and what each label means. Compare technologies by their documents and ask the developer precise questions. The method is published in full — any developer, clinic or investor can challenge a passport. Version 0.2 · 18.11.2026.',
  'Method status: the scale is not yet calibrated with experts; no card is approved yet — all assessments are preliminary. The method does not assess team, market or price.')}
for L,(p,cal,neg,h8,h8n,lead,lim) in ML.items():
    s=rd(p); o=s
    s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">%s</p>'%lead,s,count=1,flags=re.S)
    if neg is None:
        m=re.search(r'(<h2>1\. What we assess</h2><p>.*?)(\s*We do not assess[^.]*\.|\s*Team, market and price[^.]*\.)',s,re.S)
        if m: s=s.replace(m.group(2),'',1); log.append('en neg removed')
        else: log.append('en neg NOT FOUND')
    else:
        s=s.replace(' '+neg,'',1) if (' '+neg) in s else s.replace(neg,'',1)
    assert h8 in s,(L,h8); s=s.replace('<h2>%s</h2>'%h8,'<h2 id="limits">%s</h2><p><b>%s</b></p>'%(h8n,lim),1)
    assert cal not in s; wr(p,s); log.append('method '+L)
# 4. DE-страница для экспертов (Sie) на основе оболочки /de/for/investors/
s=rd('de/for/investors/index.html'); hb=s.index('<body'); head=s[:hb].replace('for/investors/','for/experts/'); body=s[hb:]
head=re.sub(r'<title>.*?</title>','<title>Für Expertinnen und Experten — Nocvela</title>',head,count=1)
head=re.sub(r'(<meta name="description" content=")[^"]*','\\1Eine Frage – ein Gutachten: Erhalten Sie abgestimmte Fragen zu Projekten und unterzeichnen Sie Gutachten in Ihrem Fachgebiet.',head,count=1)
head=re.sub(r'(<meta property="og:title" content=")[^"]*','\\1Für Expertinnen und Experten — Nocvela',head,count=1)
body=re.sub(r'(<span class="langsw".*?</span>)',lambda m:m.group(1).replace('for/investors/','for/experts/'),body,count=1,flags=re.S)
main='''<main id="main" tabindex="-1"><nav aria-label="Navigationspfad" class="crumbs"><a href="/de/">Startseite</a> / <a href="/de/#roles">Für wen</a></nav><h1>Für Expertinnen und Experten: eine Frage – ein Gutachten</h1><p class="rolesub">Ihre Kompetenz in einem nachvollziehbaren Dokument</p><p class="lead">Erhalten Sie präzise Fragen zu Projekten und unterzeichnen Sie Gutachten in Ihrem Fachgebiet.</p><ul class="b13-acts"><li class="b13-act"><h3><a href="/en/mvp/kabinet/#expert" hreflang="en">Frage erhalten (EN)</a></h3><p>Erhalten Sie eine abgestimmte Frage zum Projekt innerhalb Ihrer Kompetenz.</p></li><li class="b13-act"><h3><a href="/en/mvp/kabinet/#obrazec" hreflang="en">Prüfen (EN)</a></h3><p>Aussagen, Quellen und Grenzen sehen Sie im Asset-Pass.</p></li><li class="b13-act"><h3><a href="/en/example/experts/" hreflang="en">Gutachten unterzeichnen (EN)</a></h3><p>Unterzeichnen Sie das Gutachten – es wird zum Dokument im Asset-Pass.</p></li><li class="b13-act"><h3><a href="/de/invitation/">Vergütung</a></h3><p>Vereinbaren Sie Bedingungen und Vergütung per Vertrag.</p></li></ul><p class="actions"><a class="btn" href="/de/invitation/">Teilnahme anfragen</a><a class="btn ghost" href="/en/example/experts/" hreflang="en">Beispiel einer Expertenarbeit (EN)</a></p><p class="note">Kontakt – auf Einladung.</p></main>'''
body=re.sub(r'<main id="main".*?</main>',lambda m:main,body,count=1,flags=re.S)
wr('de/for/experts/index.html',head+body); log.append('de experts')
for p in ('for/experts/index.html','en/for/experts/index.html'):
    s=rd(p); s=re.sub(r'(<span class="langsw".*?</span>)',lambda m:m.group(1).replace('href="/de/" hreflang="de"','href="/de/for/experts/" hreflang="de"'),s,count=1,flags=re.S)
    s=s.replace('https://first.nocvela.ru/de/" />','https://first.nocvela.ru/de/for/experts/" />'); wr(p,s)
# 5. EN/RU эксперты: «без него заключения нет», «закрытый пилот» → польза
REP={'en/for/experts/index.html':[('The appointed expert signs the conclusion; without one there is no expert conclusion.','Sign the conclusion — it becomes a document in the asset passport.'),('Terms and the expert’s fee are agreed under contract in the closed pilot.','Agree your terms and fee under contract.')],
     'for/experts/index.html':[('Условия и вознаграждение эксперта согласуются по договору в закрытом пилоте.','Согласуйте условия и вознаграждение по договору.')]}
for p,L in REP.items():
    s=rd(p)
    for a,b in L:
        log.append('%s %s'%(p,'ok' if a in s else 'MISS: '+a[:30])); s=s.replace(a,b)
    wr(p,s)
# 6. Старый подвал-карта сайта → короткий подвал по §4.1
FT={'ru':[('/approach/','Подход'),('/tasks/','С какой задачей вы пришли'),('/invitation/','Связь — по приглашению')],
    'en':[('/en/approach/','Approach'),('/en/tasks/','What brings you here'),('/en/invitation/','Contact — by invitation')],
    'de':[('/en/approach/','Ansatz (EN)'),('/en/tasks/','Mit welcher Aufgabe kommen Sie? (EN)'),('/de/invitation/','Kontakt – auf Einladung')]}
LS='<li><a href="/" hreflang="ru">RU</a> · <a href="/en/" hreflang="en">EN</a> · <a href="/de/" hreflang="de">DE</a></li>'
nf=0
for d,_,fs in os.walk(R):
    if 'index.html' not in fs: continue
    p=os.path.relpath(os.path.join(d,'index.html'),R).replace(os.sep,'/')
    lang='en' if p.startswith('en/') else ('de' if p.startswith('de/') else 'ru')
    s=rd(p)
    m=re.search(r'(<footer class="site"><div class="in">)<ul>.*?</ul>',s,re.S)
    if not m: continue
    ul='<ul>'+''.join('<li><a href="%s"%s>%s</a></li>'%(h,' hreflang="en"' if lang=='de' and h.startswith('/en/') else '',t) for h,t in FT[lang])+'</ul>'
    s=s[:m.start()]+m.group(1)+ul+s[m.end():]; wr(p,s); nf+=1
log.append('footers %d'%nf)
# 7. llms.txt: нейтральная формулировка вместо «проверенному решению»
old='От проблемы к проверенному решению'
new='От проблемы к применимому решению'
for rel in ('llms.txt','llms-full.txt'):
    try: t=rd(rel)
    except FileNotFoundError: log.append('llms.txt missing'); continue
    if old in t:
        wr(rel,t.replace(old,new)); log.append('llms.txt wording')
    elif new in t:
        log.append('llms.txt already neutral')
    else:
        log.append('llms.txt phrase NOT FOUND')
print('\n'.join(log))
