# b13: карточки главной, «На плечах гигантов», /transfer/, /for/experts/, /for/licensees/, лицензиат в кабинете
import os,re,sys
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
def L(lang,p):
    if lang=='ru': return p
    base,_,h=p.partition('#'); h=('#'+h) if h else ''
    if lang=='de' and base in ('/','/for/'): return '/de'+base+h
    return '/en'+base+h
CSS='''
/* b13: карточки действий, путь, маршрут трансфера, «На плечах гигантов» */
.b13-acts{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px}
.b13-act{position:relative;border:1px solid #264D6D;border-radius:18px;background:#070E24;padding:18px 18px 16px;display:flex;flex-direction:column;gap:6px;min-width:0}
.b13-act h3{margin:0;font-size:18px;line-height:1.3}
.b13-act h3 a{color:#FCF8E2;text-decoration:none}
.b13-act h3 a::after{content:"";position:absolute;inset:0;border-radius:18px}
.b13-act:hover{border-color:#F2B65A}
.b13-act p{margin:0;color:#BACECB;font-size:14.5px}
.b13-act .b13-ico{width:30px;height:30px}
.b13-tag{align-self:flex-start;margin-top:4px;padding:2px 10px;border-radius:999px;border:1px solid rgba(242,182,90,.55);color:#F2B65A;font-size:12.5px}
.b13-path{list-style:none;margin:16px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;counter-reset:st}
.b13-path li{display:flex;align-items:center;gap:8px;color:#FCF8E2;font-size:14.5px;font-weight:600}
.b13-path li span{padding:6px 12px;border:1px solid #264D6D;border-radius:999px;background:#0C223E}
.b13-path li:last-child span{border-color:#F2B65A;color:#F2B65A}
.b13-path li:not(:last-child)::after{content:"→";color:#9AA6CF}
.b13-route{list-style:none;margin:18px 0;padding:0;display:grid;gap:10px;counter-reset:rt}
.b13-route li{counter-increment:rt;position:relative;padding:12px 14px 12px 56px;border:1px solid #264D6D;border-radius:14px;background:#070E24;min-width:0}
.b13-route li::before{content:counter(rt);position:absolute;left:14px;top:12px;width:28px;height:28px;border-radius:50%;border:1.5px solid #F2B65A;color:#F2B65A;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
.b13-route li b{display:block;color:#FCF8E2}
.b13-route li span{color:#BACECB;font-size:14.5px}
@media (min-width:1100px){.b13-route{grid-template-columns:repeat(7,1fr)}.b13-route li{padding:52px 12px 12px}.b13-route li::before{top:12px;left:12px}}
.b13-giants{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:14px}
.b13-gc{border:1px solid #264D6D;border-radius:18px;background:#070E24;padding:16px 18px;min-width:0}
.b13-gh{display:flex;gap:12px;align-items:center;margin-bottom:8px}
.b13-mono{flex:0 0 46px;width:46px;height:46px;border-radius:12px;border:1.5px solid #9AA6CF;color:#9AA6CF;display:flex;align-items:center;justify-content:center;font-weight:700;letter-spacing:.04em}
.b13-gc h3{margin:0;font-size:17px;line-height:1.25}
.b13-cat{margin:2px 0 0;color:#F2B65A;font-size:12.5px;letter-spacing:.04em}
.b13-gc p{margin:6px 0 0;font-size:14.5px;color:#BACECB;overflow-wrap:anywhere}
.b13-gc p b{color:#FCF8E2}
'''
# ---------- главная: 6 карточек действий + путь ----------
ICON={'app':'<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>',
'dev':'<path d="M4 18l5-5 4 3 7-8"/><path d="M15 8h5v5"/>',
'pass':'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/>',
'meth':'<path d="M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V5c-3-.5-6 0-8 1.5z"/><path d="M12 6.5v13"/>',
'tr':'<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/><circle cx="18" cy="6" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>',
'lic':'<path d="M7 11V8a5 5 0 0 1 10 0v3"/><rect x="5" y="11" width="14" height="10" rx="2"/><circle cx="12" cy="16" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>'}
def ico(k): return '<svg aria-hidden="true" class="b13-ico" fill="none" stroke="#9AA6CF" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 24 24">'+ICON[k]+'</svg>'
ACTS={'ru':[('app','Найти новое применение','Где ещё результат может решить чью-то задачу.','/#new-opportunities',None),
 ('dev','Развить технологию','Следующий шаг, вехи и бюджет на дорожной карте LSM.','/mvp/lsm/',None),
 ('pass','Подготовить паспорт','Что подтверждено по объекту, чем и с какими ограничениями.','/mvp/kabinet/#obrazec',None),
 ('meth','Найти метод или модель','Алгоритмы, навыки и расчёты для вашей задачи.','/methods/',None),
 ('tr','Международный трансфер технологий','Актив, созданный в одной стране, — применение в другой.','/transfer/','Направление развития · доступ по приглашению'),
 ('lic','Условия использования технологии','Права, лицензия или опцион — до переговоров.','/catalog/development/rights-and-licenses/',None)],
'en':[('app','Find a new use','Where else the result can solve someone’s problem.','/#new-opportunities',None),
 ('dev','Develop a technology','Next step, milestones and budget on the LSM roadmap.','/mvp/lsm/',None),
 ('pass','Prepare a passport','What is confirmed about the asset, by what, and within which limits.','/mvp/kabinet/#obrazec',None),
 ('meth','Find a method or model','Algorithms, skills and calculations for your problem.','/methods/',None),
 ('tr','International technology transfer','An asset created in one country — applied in another.','/transfer/','Development direction · access by invitation'),
 ('lic','Terms of technology use','Rights, licence or option — before negotiations.','/catalog/development/rights-and-licenses/',None)],
'de':[('app','Neue Anwendung finden','Wo das Ergebnis noch eine Aufgabe lösen kann.','/#new-opportunities',None),
 ('dev','Technologie entwickeln','Nächster Schritt, Meilensteine und Budget auf der LSM-Roadmap.','/mvp/lsm/',None),
 ('pass','Pass vorbereiten','Was zum Objekt belegt ist, womit und mit welchen Grenzen.','/mvp/kabinet/#obrazec',None),
 ('meth','Methode oder Modell finden','Algorithmen, Fähigkeiten und Berechnungen für Ihre Aufgabe.','/methods/',None),
 ('tr','Internationaler Technologietransfer','Ein in einem Land geschaffener Wert — angewendet in einem anderen.','/transfer/','Entwicklungsrichtung · Zugang auf Einladung'),
 ('lic','Nutzungsbedingungen der Technologie','Rechte, Lizenz oder Option — vor den Verhandlungen.','/catalog/development/rights-and-licenses/',None)]}
HEAD={'ru':('Что можно сделать','С чего начать работу с технологией','Путь работы','Задача|Проверки|Доказательства|План|Паспорт|Следующее решение'),
'en':('What you can do','Where to start working with a technology','How the work goes','Problem|Checks|Evidence|Plan|Passport|Next decision'),
'de':('Was Sie tun können','Womit die Arbeit an einer Technologie beginnt','Ablauf der Arbeit','Aufgabe|Prüfungen|Nachweise|Plan|Pass|Nächste Entscheidung')}
def acts(lang):
    e,h,ph,steps=HEAD[lang]
    o=['<section aria-labelledby="act-h" class="band" id="actions"><p class="eyebrow">%s</p><h2 id="act-h">%s</h2><ul class="b13-acts">'%(e,h)]
    for k,t,d,p,tag in ACTS[lang]:
        idattr=' id="transfer"' if k=='tr' else ''
        o.append('<li class="b13-act"%s>%s<h3><a href="%s">%s</a></h3><p>%s</p>%s</li>'%(idattr,ico(k),L(lang,p),t,d,('<span class="b13-tag">%s</span>'%tag) if tag else ''))
    o.append('</ul><h3 class="b13-ph">%s</h3><ol class="b13-path">'%ph)
    o+=['<li><span>%s</span></li>'%s for s in steps.split('|')]
    o.append('</ol></section>')
    return ''.join(o)
for lang,p in (('ru','index.html'),('en','en/index.html'),('de','de/index.html')):
    s=rd(p); i=s.index('class="hero"'); j=s.index('</section>',i)+len('</section>')
    s=s[:j]+'\n'+acts(lang)+s[j:]; wr(p,s)
# ---------- «На плечах гигантов» в /approach/#giants ----------
GI={'ru':dict(h='На плечах гигантов',sub='От великих идей — к решениям ваших задач',lead='Научные идеи, на которые мы опираемся при подготовке проверяемых процедур. Сначала — задача участника, потом имя и награда.',note='Имена указаны как авторы методов; сотрудничество с Nocvela не подразумевается. Фотографии и эмблемы премий не используются.',task='Задача участника',use='Как используем',usev='как научную основу при подготовке проверяемой процедуры',src='Источник',award='Награда',contrib='Вклад',
 cards=[('ДК','Наука и доказательства','Даниэль Канеман','Нобелевский лауреат','Премия по экономике памяти Нобеля, 2002 — исследования суждений и решений в условиях неопределённости.','обнаруживать когнитивные искажения в оценке проекта','проверить уверенность инвестиционного вывода','https://www.nobelprize.org/prizes/economic-sciences/2002/summary/'),
 ('КП','Наука и доказательства','Карл Поппер','Лауреат другой премии','Киотская премия, 1992 — критический рационализм и принцип опровержимости.','заранее назвать наблюдение, которое опровергнет утверждение проекта','отличить доказательство от предположения','https://www.kyotoprize.org/en/laureates/karl_raimund_popper/'),
 ('ЭО','Экономика и решения','Элинор Остром','Нобелевский лауреат','Премия по экономике памяти Нобеля, 2009 — анализ экономического управления, особенно общих ресурсов.','правила совместного использования ресурсов','договориться о честном использовании знаний и научных активов','https://www.nobelprize.org/prizes/economic-sciences/2009/ostrom/facts/'),
 ('ШД','Экономика и решения','Шейла Джасанова','Лауреат другой премии','Премия Хольберга, 2022 — исследования взаимодействия науки, технологий и общества.','институциональные и правовые условия внедрения','найти препятствия к внедрению до сделки','https://holbergprize.org/laureates/holbergprize/sheila-jasanoff/'),
 ('РС','Математика и вычисления','Ричард Саттон','Лауреат другой премии','Премия Тьюринга за 2024 год (вместе с Эндрю Барто) — основы обучения с подкреплением.','циклы обратной связи с измеримым исходом','спроектировать проверку, где результат можно измерить','https://awards.acm.org/about/2024-turing'),
 ('СМ','Наука и доказательства','Светлана Мойсов','Лауреат другой премии','Премия Ласкера — Дебейки, 2024 (вместе с Джоэлом Хабенером и Лотте Бьерре Кнудсен) — вклад в создание терапии на основе ГПП-1.','цепочка от биологического открытия до лекарства','понять, какие звенья отделяют открытие от продукта','https://laskerfoundation.org/winners/glp-1-based-therapy-for-obesity/'),
 ('ГА','Практические методы ТРИЗ','Генрих Альтшуллер','Автор методики','Автор теории решения изобретательских задач (ТРИЗ) и алгоритма АРИЗ.','формулировать и разрешать технические противоречия','найти решение, не жертвуя одним свойством ради другого','https://www.altshuller.ru/'),
 ('СС','Практические методы ТРИЗ','Сергей Сычёв','Автор методики','Известен вкладом в методы ТРИЗ в бизнесе: закономерности развития услуг, оптимизация процессов.','найти узкое место процесса и проверить эффект изменения','повысить результативность процесса','https://www.triz-ri.ru/sch?name=sychev_sergej_valerevich'),
 ('ИВ','Практические методы ТРИЗ','Игорь Викентьев','Автор методики','Известен вкладом в систематизацию методов профессионального творчества и постановки нетривиальных задач.','точнее формулировать задачу и противоречие','подобрать метод под нестандартную задачу','https://www.vikent.ru/author/31/')]),
'en':dict(h='On the shoulders of giants',sub='From great ideas to solutions for your problems',lead='Scientific ideas we rely on when preparing verifiable procedures. The participant’s problem comes first, then the name and the award.',note='Names are given as authors of methods; no cooperation with Nocvela is implied. No photographs or prize emblems are used.',task='Participant’s problem',use='How we use it',usev='as a scientific basis when preparing a verifiable procedure',src='Source',award='Award',contrib='Contribution',
 cards=[('DK','Science and evidence','Daniel Kahneman','Nobel laureate','Sveriges Riksbank Prize in Economic Sciences in Memory of Alfred Nobel, 2002 — research on judgment and decision-making under uncertainty.','detect cognitive biases in a project assessment','check how certain an investment conclusion is','https://www.nobelprize.org/prizes/economic-sciences/2002/summary/'),
 ('KP','Science and evidence','Karl Popper','Laureate of another prize','Kyoto Prize, 1992 — critical rationalism and falsifiability.','name in advance the observation that would refute a project claim','tell evidence from assumption','https://www.kyotoprize.org/en/laureates/karl_raimund_popper/'),
 ('EO','Economics and decisions','Elinor Ostrom','Nobel laureate','Prize in Economic Sciences, 2009 — analysis of economic governance, especially the commons.','rules for shared use of resources','agree fair use of knowledge and scientific assets','https://www.nobelprize.org/prizes/economic-sciences/2009/ostrom/facts/'),
 ('SJ','Economics and decisions','Sheila Jasanoff','Laureate of another prize','Holberg Prize, 2022 — research on the interaction of science, technology and society.','institutional and legal conditions of adoption','find barriers to adoption before a deal','https://holbergprize.org/laureates/holbergprize/sheila-jasanoff/'),
 ('RS','Mathematics and computing','Richard Sutton','Laureate of another prize','ACM A.M. Turing Award for 2024 (with Andrew Barto) — foundations of reinforcement learning.','feedback loops with a measurable outcome','design a check whose result can be measured','https://awards.acm.org/about/2024-turing'),
 ('SM','Science and evidence','Svetlana Mojsov','Laureate of another prize','Lasker–DeBakey Award, 2024 (with Joel Habener and Lotte Bjerre Knudsen) — contribution to GLP-1-based therapy.','the chain from biological discovery to medicine','see which links separate a discovery from a product','https://laskerfoundation.org/winners/glp-1-based-therapy-for-obesity/'),
 ('GA','Practical TRIZ methods','Genrich Altshuller','Method author','Author of the theory of inventive problem solving (TRIZ) and the ARIZ algorithm.','formulate and resolve technical contradictions','find a solution without sacrificing one property for another','https://www.altshuller.ru/'),
 ('SS','Practical TRIZ methods','Sergey Sychev','Method author','Known for TRIZ methods in business: patterns of service development, process optimisation.','find the bottleneck of a process and check the effect of a change','make a process more effective','https://www.triz-ri.ru/sch?name=sychev_sergej_valerevich'),
 ('IV','Practical TRIZ methods','Igor Vikentiev','Method author','Known for systematising methods of professional creativity and of framing non-trivial problems.','frame the problem and the contradiction more precisely','choose a method for a non-standard problem','https://www.vikent.ru/author/31/')])}
def giants(lang):
    g=GI[lang]; o=['<section aria-labelledby="giants-h" class="band" id="giants"><p class="eyebrow">%s</p><h2 id="giants-h">%s</h2><p class="lead">%s</p><ul class="b13-giants">'%(g['sub'],g['h'],g['lead'])]
    for mono,cat,name,kind,award,idea,task,url in g['cards']:
        lab=g['award'] if 'Автор' not in kind and 'author' not in kind else g['contrib']
        o.append('<li class="b13-gc"><div class="b13-gh"><span class="b13-mono" aria-hidden="true">%s</span><div><h3>%s</h3><p class="b13-cat">%s · %s</p></div></div><p><b>%s:</b> %s</p><p><b>%s:</b> %s.</p><p><b>%s:</b> %s — %s.</p><p><b>%s:</b> <a href="%s" rel="noopener">%s</a></p></li>'%(mono,name,kind,cat,g['task'],task,lab,award.rstrip('.'),g['use'],idea,g['usev'],g['src'],url,re.sub(r'^https?://(www\.)?','',url).split('/')[0]))
    o.append('</ul><p class="note">%s</p></section>'%g['note'])
    return ''.join(o)
for lang,p in (('ru','approach/index.html'),('en','en/approach/index.html')):
    s=rd(p); i=s.index('id="ms-h"'); j=s.index('</section>',i)+len('</section>')
    s=s[:j]+'\n'+giants(lang)+s[j:]; wr(p,s)
# ---------- новые страницы из шаблона /for/investors/ ----------
def page(lang,newpath,title,desc,crumbs,mainhtml):
    src='for/investors/index.html' if lang=='ru' else 'en/for/investors/index.html'
    s=rd(src); hi=s.index('<main'); he=s.index('</main>')
    head=s[:hi]
    head=head.replace('/for/investors/',newpath)  # canonical, hreflang
    head=re.sub(r'<title>.*?</title>','<title>%s — Nocvela</title>'%title,head,count=1,flags=re.S)
    head=re.sub(r'<meta content="[^"]*" name="description"/>','<meta content="%s" name="description"/>'%desc,head,count=1)
    # вернуть ссылку «Инвестору» в шапочном меню
    head=head.replace('<a href="%s">Инвестору</a>'%newpath,'<a href="/for/investors/">Инвестору</a>').replace('<a href="/en%s">'%newpath+'For investors</a>','<a href="/en/for/investors/">For investors</a>')
    head=head.replace('<a href="/en%s">'%newpath,'<a href="/en/for/investors/">') if False else head
    main='<main id="main" tabindex="-1"><nav aria-label="%s" class="crumbs">%s</nav>%s</main>'%('Путь по разделам' if lang=='ru' else 'Breadcrumbs',crumbs,mainhtml)
    out=head+main+s[he+len('</main>'):]
    wr(newpath.strip('/')+'/index.html' if lang=='ru' else 'en'+newpath+'index.html',out)
    return out
CR={'ru':'<a href="/">Главная</a> / <a href="/for/">Для кого</a>','en':'<a href="/en/">Home</a> / <a href="/en/for/">Who it is for</a>'}
CRH={'ru':'<a href="/">Главная</a>','en':'<a href="/en/">Home</a>'}
def cards(lst):
    return '<ul class="b13-acts">'+''.join('<li class="b13-act"><h3><a href="%s">%s</a></h3><p>%s</p></li>'%(h,t,d) for t,d,h in lst)+'</ul>'
# experts
page('ru','/for/experts/','Экспертам: один вопрос — одно заключение','Как эксперт работает в Nocvela: вопрос в пределах компетенции, проверка, подпись заключения, вознаграждение по договору.',CR['ru'],
 '<h1>Экспертам: один вопрос — одно заключение</h1><p class="rolesub">Ваша компетенция — в проверяемом документе</p><p class="lead">Система предлагает, эксперт проверяет и подписывает. Решение принимает человек.</p>'+cards([
 ('Получить вопрос','Один согласованный вопрос по проекту в пределах вашей компетенции — без заключения «обо всём сразу».','/mvp/kabinet/#expert'),
 ('Проверить','Утверждения, источники и ограничения видны в паспорте актива.','/mvp/kabinet/#obrazec'),
 ('Подписать заключение','Заключение подписывает назначенный эксперт; без него экспертного заключения нет.','/example/experts/'),
 ('Вознаграждение','Условия и вознаграждение эксперта согласуются по договору в закрытом пилоте.','/invitation/')])+
 '<p class="actions"><a class="btn" href="/mvp/kabinet/#expert">Открыть кабинет эксперта</a><a class="btn ghost" href="/example/experts/">Пример работы эксперта</a></p><p class="note">Связь — по приглашению.</p>')
page('en','/for/experts/','For experts: one question — one conclusion','How an expert works in Nocvela: a question within your competence, a check, a signed conclusion, a fee under contract.',CR['en'],
 '<h1>For experts: one question — one conclusion</h1><p class="rolesub">Your competence in a verifiable document</p><p class="lead">The system suggests, the expert checks and signs. A person makes the decision.</p>'+cards([
 ('Receive a question','One agreed question on the project within your competence — no conclusion “about everything”.','/en/mvp/kabinet/#expert'),
 ('Check','Claims, sources and limits are visible in the asset passport.','/en/mvp/kabinet/#obrazec'),
 ('Sign the conclusion','The appointed expert signs the conclusion; without one there is no expert conclusion.','/en/example/experts/'),
 ('Fee','Terms and the expert’s fee are agreed under contract in the closed pilot.','/en/invitation/')])+
 '<p class="actions"><a class="btn" href="/en/mvp/kabinet/#expert">Open the expert workspace</a><a class="btn ghost" href="/en/example/experts/">Example of expert work</a></p><p class="note">Contact — by invitation.</p>')
# licensees
page('ru','/for/licensees/','Лицензиатам: технология под вашу задачу','Как лицензиат работает в Nocvela: технология под задачу, права и территория, лицензия или опцион, план внедрения.',CR['ru'],
 '<h1>Лицензиатам: технология под вашу задачу</h1><p class="rolesub">Права и условия — до переговоров</p><p class="lead">Найдите технологию под производственную задачу, проверьте права и сравните условия лицензии или опциона.</p>'+cards([
 ('Технология под задачу','Покупатель ищет не технологию, а способ решить свою задачу.','/catalog/problems/find-technology/'),
 ('Права и территория','Чьи права, на какой территории и с какими ограничениями.','/catalog/development/rights-and-licenses/'),
 ('Лицензия или опцион','Витрина условий и калькулятор: аванс, роялти, вехи.','/catalog/brands/licvera/vitrina/'),
 ('Внедрение в другой стране','Маршрут международного трансфера — направление развития, доступ по приглашению.','/transfer/')])+
 '<p class="actions"><a class="btn" href="/mvp/kabinet/#licensee">Открыть кабинет лицензиата</a><a class="btn ghost" href="/catalog/brands/licvera/calculator/">Калькулятор лицензии</a></p><p class="note">Связь — по приглашению.</p>')
page('en','/for/licensees/','For licensees: a technology for your problem','How a licensee works in Nocvela: a technology for the problem, rights and territory, licence or option, deployment plan.',CR['en'],
 '<h1>For licensees: a technology for your problem</h1><p class="rolesub">Rights and terms — before negotiations</p><p class="lead">Find a technology for your production problem, check the rights and compare licence or option terms.</p>'+cards([
 ('A technology for the problem','A buyer looks not for a technology but for a way to solve their problem.','/en/catalog/problems/find-technology/'),
 ('Rights and territory','Whose rights, in which territory and with which limits.','/en/catalog/development/rights-and-licenses/'),
 ('Licence or option','Terms showcase and calculator: upfront, royalties, milestones.','/en/catalog/brands/licvera/vitrina/'),
 ('Deployment in another country','International transfer route — development direction, access by invitation.','/en/transfer/')])+
 '<p class="actions"><a class="btn" href="/en/mvp/kabinet/#licensee">Open the licensee workspace</a><a class="btn ghost" href="/en/catalog/brands/licvera/calculator/">Licence calculator</a></p><p class="note">Contact — by invitation.</p>')
# transfer
RT={'ru':[('Страна происхождения','где создан научный результат и кому принадлежат права'),('Потребность в другой стране','у кого там задача решается плохо, долго или дорого'),('Доказательства','что подтверждено и чем, что ещё нужно проверить'),('Права и ограничения','территория прав, лицензии, ограничения на передачу'),('Требования страны назначения','регуляторные и технические требования'),('Условия передачи','лицензия, опцион или иная форма — по договорённости сторон'),('План внедрения','следующий шаг, исполнители, сроки и бюджет')],
'en':[('Country of origin','where the result was created and who holds the rights'),('Need in another country','who there solves the problem badly, slowly or expensively'),('Evidence','what is confirmed and by what, what still needs checking'),('Rights and restrictions','territory of rights, licences, restrictions on transfer'),('Requirements of the destination country','regulatory and technical requirements'),('Transfer terms','licence, option or another form — as agreed by the parties'),('Deployment plan','next step, performers, timing and budget')]}
def route(l): return '<ol class="b13-route">'+''.join('<li><b>%s</b><span>%s</span></li>'%x for x in RT[l])+'</ol>'
page('ru','/transfer/','Международный трансфер технологий','Маршрут: актив, созданный в одной стране, — применение в другой. Направление развития, доступ по приглашению.',CRH['ru'],
 '<h1>Международный трансфер технологий</h1><p class="rolesub"><span class="b13-tag">Направление развития · доступ по приглашению</span></p><p class="lead">Актив, созданный в одной стране, может решить задачу в другой. Маршрут показывает, что нужно проверить на каждом шаге.</p>'+route('ru')+
 '<aside class="note"><p><b>Регуляторный маршрут первого выпуска — ЕАЭС.</b></p><p>Nocvela не обещает сделку, получение лицензии или регистрацию в другой стране. Ограничения на передачу технологий проверяет юрист по применимому праву.</p></aside><p class="actions"><a class="btn ghost" href="/catalog/development/rights-and-licenses/">Права и лицензии</a><a class="btn ghost" href="/catalog/development/eaeu-registration/">Регистрация в ЕАЭС</a><a class="btn ghost" href="/invitation/">Как попасть в пилот</a></p>')
page('en','/transfer/','International technology transfer','Route: an asset created in one country — applied in another. Development direction, access by invitation.',CRH['en'],
 '<h1>International technology transfer</h1><p class="rolesub"><span class="b13-tag">Development direction · access by invitation</span></p><p class="lead">An asset created in one country can solve a problem in another. The route shows what needs checking at each step.</p>'+route('en')+
 '<aside class="note"><p><b>The regulatory route of the first release is the EAEU.</b></p><p>Nocvela does not promise a deal, a licence or registration in another country. Restrictions on technology transfer are checked by a lawyer under the applicable law.</p></aside><p class="actions"><a class="btn ghost" href="/en/catalog/development/rights-and-licenses/">Rights and licences</a><a class="btn ghost" href="/en/catalog/development/eaeu-registration/">EAEU registration</a><a class="btn ghost" href="/en/invitation/">How to join the pilot</a></p>')
# /for/: ссылки на новые страницы ролей
for p,a,b,c,d in (('for/index.html','<a class="more" href="/example/experts/">Пример работы эксперта →</a>','<a class="more" href="/for/experts/">Страница эксперта →</a>','<a class="more" href="/catalog/brands/licvera/vitrina/">Витрина лицензий и опционов →</a>','<a class="more" href="/for/licensees/">Страница лицензиата →</a>'),):
    s=rd(p); assert a in s and c in s; s=s.replace(a,a+' · '+b,1).replace(c,d+' · '+c,1); wr(p,s)
s=rd('en/for/index.html'); m1=re.search(r'<a class="more" href="/en/example/experts/">[^<]*</a>',s); m2=re.search(r'<a class="more" href="/en/catalog/brands/licvera/vitrina/">[^<]*</a>',s)
if m1: s=s.replace(m1.group(0),m1.group(0)+' · <a class="more" href="/en/for/experts/">Expert page →</a>',1)
if m2: s=s.replace(m2.group(0),'<a class="more" href="/en/for/licensees/">Licensee page →</a> · '+m2.group(0),1)
wr('en/for/index.html',s); print('en /for/ links',bool(m1),bool(m2))
# кабинет: роль «Лицензиат» + выбор роли по #якорю
for p,opt,js,view in (('mvp/kabinet/index.html','<option value="licensee">Лицензиат</option>','assets/mvp-roles.js',"licensee:{title:'Лицензиат',text:'Берёте технологию по лицензии или опциону: какие права и на какой территории, что уже подтверждено, какие условия сравнить до переговоров.',links:[['/for/licensees/','Страница роли'],['/catalog/brands/licvera/vitrina/','Витрина'],['/catalog/brands/licvera/calculator/','Лицензия и опцион'],['/transfer/','Трансфер']]},"),
                      ('en/mvp/kabinet/index.html','<option value="licensee">Licensee</option>','assets/en/mvp-roles.js',"licensee:{title:'Licensee',text:'You take a technology under a licence or option: which rights in which territory, what is already confirmed, which terms to compare before negotiations.',links:[['/en/for/licensees/','Role page'],['/en/catalog/brands/licvera/vitrina/','Showcase'],['/en/catalog/brands/licvera/calculator/','Licence and option'],['/en/transfer/','Transfer']]},")):
    s=rd(p); i=s.index('<option value="expert">'); j=s.index('</option>',i)+9; s=s[:j]+opt+s[j:]; wr(p,s)
    t=rd(js); assert 'var VIEWS={' in t; t=t.replace('var VIEWS={','var VIEWS={'+view,1)
    t=t.replace('sel.addEventListener("change",render);','var hh=(location.hash||"").slice(1);if(hh&&VIEWS[hh]){sel.value=hh;}\n  sel.addEventListener("change",render);',1)
    assert 'VIEWS[hh]' in t; wr(js,t)
open(os.path.join(R,'assets/theme.css'),'a',encoding='utf-8').write(CSS)
print('content OK')
