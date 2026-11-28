# b13_viz.py — этап 1 единого визуального стандарта (11.11.2026): шесть ключевых страниц RU/EN (+ главная DE).
# Вставляет блоки из общих компонентов nvviz.css; существующее содержание, расчёты, ссылки и функции не удаляются.
import os,re,sys
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s): open(os.path.join(R,p),'w',encoding='utf-8').write(s)
def L(lang,p):
    if lang=='ru' or p.startswith(('http','#')): return p
    base,_,h=p.partition('#'); h=('#'+h) if h else ''
    if lang=='de' and base in ('/','/for/'): return '/de'+base+h
    return '/en'+base+h
IC={'found':'<path d="M12 20v-7"/><path d="M12 13c0-4 3-7 7-7 0 4-3 7-7 7z"/><path d="M12 15c0-3-2.5-5.5-6-5.5 0 3 2.5 5.5 6 5.5z"/>',
'inv':'<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
'buy':'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1.2" fill="#F2B65A" stroke="#F2B65A"/>',
'q':'<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .8-1 1.5V14"/><circle cx="12" cy="17" r=".8" fill="#9AA6CF"/>',
'steps':'<path d="M4 18h5v-5h5V8h6"/><circle cx="20" cy="8" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>',
'sci':'<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3"/><path d="M7.5 15h9"/>',
'meth':'<path d="M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V5c-3-.5-6 0-8 1.5z"/><path d="M12 6.5v13"/>',
'ev':'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/>',
'dev':'<path d="M4 18l5-5 4 3 7-8"/><path d="M15 8h5v5"/>',
'res':'<path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.9z"/>'}
def ico(k,col='#9AA6CF'): return '<svg aria-hidden="true" class="vz-ico" fill="none" stroke="%s" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 24 24">%s</svg>'%(col,IC[k])
def tag(t,c='star'): return '<span class="vz-tag %s">%s</span>'%(c,t)
def chain(items,cls='c4'):
    o=['<ol class="vz-chain %s">'%cls]
    for i,it in enumerate(items):
        b,d=it[0],it[1]; tg=it[2] if len(it)>2 else None
        o.append('<li%s><b>%s</b><span class="vz-d">%s</span>%s</li>'%(' class="vz-end"' if i==len(items)-1 else '',b,d,tag(*tg) if tg else ''))
    return ''.join(o)+'</ol>'
def loop(t,s): return '<p class="vz-loop"><span class="vz-lg" aria-hidden="true">↺</span><b>%s <span>%s</span></b></p>'%(t,s)
def fields(rows): return '<dl class="vz-fields">'+''.join('<div><dt>%s</dt><dd>%s</dd></div>'%r for r in rows)+'</dl>'
def nxt(k,btns,lang): return '<div class="vz-next"><p class="vz-k">%s</p>%s</div>'%(k,''.join('<a class="vz-btn%s" href="%s">%s</a>'%(' pri' if i==0 else '',L(lang,h),t) for i,(t,h) in enumerate(btns)))
def more(summ,html): return '<details class="vz-more"><summary>%s</summary><div>%s</div></details>'%(summ,html)
def sec(sid,eyebrow,h,sub,body,band=False):
    return '<section aria-labelledby="%s-h" class="%svz" id="%s"><p class="vz-eyebrow">%s</p><h2 class="vz-h" id="%s-h">%s</h2><p class="vz-sub">%s</p>%s</section>'%(sid,'band ' if band else '',sid,eyebrow,sid,h,sub,body)
# ================= ГЛАВНАЯ =================
HOME={'ru':dict(eb='LSM · одна развивающаяся технология',h='Одна технология — три задачи',sub='Основатель, инвестор и покупатель смотрят на один актив. Выберите свою задачу — ниже появится, что вы получаете и куда идти дальше.',
 roles=[('found','Основатель','Развить стартап'),('inv','Инвестор','Финансировать снятие риска'),('buy','Покупатель','Найти и приобрести технологию')],
 hub='Развивающийся актив',hubtag='пример FlashDx-GBS',chips='Доказательства|Риски|План|Сроки|Бюджет|Права',
 attn=[('ok','19 из 20 положительных образцов в серии 1 — протокол разработчика'),('','Предел обнаружения не измерен'),('','Права на метод не установлены'),('bad','Спрос клиник не подтверждён')],
 panels=[('Развить стартап','Дорожная карта LSM: что делать, когда, сколько стоит, какие риски и что доказать на следующем этапе.','Обновляемый маршрут до лицензии, рынка или продажи и следующий проверяемый результат.',[('Дорожная карта LSM','/mvp/lsm/'),('Основателю','/for/startups/')]),
  ('Финансировать снятие риска','Какой конкретный риск снимает следующий этап, сколько он стоит и что будет при успехе и при неудаче.','Карточка следующего этапа: сумма, срок, снимаемый риск, условие остановки.',[('Инвестору','/for/investors/'),('Дорожная карта LSM','/mvp/lsm/')]),
  ('Найти и приобрести технологию','Начните со своей задачи: критерии приёмки, сравнение вариантов, проверка в вашем процессе, права и условия.','Список пробелов и программа проверки под ваши критерии — до затратного пилота.',[('Покупателю','/for/technology-buyers/'),('Лицензия и опцион','/catalog/brands/licvera/calculator/')])],
 pk='Задача',pr='Результат',
 ch='Сквозной пример: как один результат становится основанием для переговоров',
 steps=[('Научный результат','19 из 20 положительных образцов в серии 1',('в примере','ok')),('План развития','Дорожная карта LSM: этапы, сроки, бюджет',('LSM','acc')),('Требования возможного покупателя','Критерии приёмки, цена внедрения',('предположение','warn')),('Проверяемый этап','Предел обнаружения на серии с отрицательными образцами',('запланировано','star')),
  ('Финансирование этапа','Сумма привязана к одному снимаемому риску',('не подтверждено','warn')),('Новые доказательства','Результат независимой лаборатории',('после проверки','star')),('Обновлённый актив','Паспорт и маршрут пересчитаны',('после проверки','star')),('Возможные переговоры','Только по согласию правообладателя',('возможно','star'))],
 lt='Новый результат меняет дальнейший план:',ls='данные шага 6 возвращаются в шаг 2 — дорожная карта LSM пересчитывается, следующий этап выбирается заново.',
 note='<b>Пример.</b> Интерес покупателя, финансирование, рост стоимости и сделка здесь — возможные шаги, а не подтверждённые события.',
 nk='Следующий шаг',nb=[('Открыть дорожную карту LSM','/mvp/lsm/'),('Паспорт актива (пример)','/mvp/kabinet/#obrazec')]),
'en':dict(eb='LSM · one developing technology',h='One technology — three tasks',sub='The founder, the investor and the buyer look at one asset. Choose your task — below you will see what you get and where to go next.',
 roles=[('found','Founder','Develop a start-up'),('inv','Investor','Fund the removal of a risk'),('buy','Buyer','Find and acquire a technology')],
 hub='Developing asset',hubtag='example FlashDx-GBS',chips='Evidence|Risks|Plan|Timing|Budget|Rights',
 attn=[('ok','19 of 20 positive samples in batch 1 — developer protocol'),('','Limit of detection not measured'),('','Rights to the method not established'),('bad','Demand from clinics not confirmed')],
 panels=[('Develop a start-up','LSM roadmap: what to do, when, what it costs, which risks and what to prove at the next stage.','An updated route to a licence, the market or a sale, and the next verifiable result.',[('LSM roadmap','/mvp/lsm/'),('For founders','/for/startups/')]),
  ('Fund the removal of a risk','Which specific risk the next stage removes, what it costs and what happens on success and on failure.','A next-stage card: amount, timing, risk removed, stop condition.',[('For investors','/for/investors/'),('LSM roadmap','/mvp/lsm/')]),
  ('Find and acquire a technology','Start from your own problem: acceptance criteria, comparison of options, a check in your process, rights and terms.','A list of gaps and a check programme for your criteria — before a costly pilot.',[('For buyers','/for/technology-buyers/'),('Licence and option','/catalog/brands/licvera/calculator/')])],
 pk='Task',pr='Result',
 ch='Cross-cutting example: how one result becomes a basis for negotiations',
 steps=[('Scientific result','19 of 20 positive samples in batch 1',('in the example','ok')),('Development plan','LSM roadmap: stages, timing, budget',('LSM','acc')),('Requirements of a possible buyer','Acceptance criteria, cost of adoption',('assumption','warn')),('Verifiable stage','Limit of detection on a batch with negative samples',('planned','star')),
  ('Funding of the stage','The amount is tied to one risk to be removed',('not confirmed','warn')),('New evidence','Result from an independent laboratory',('after the check','star')),('Updated asset','Passport and route recalculated',('after the check','star')),('Possible negotiations','Only with the right holder’s consent',('possible','star'))],
 lt='A new result changes the further plan:',ls='the data from step 6 return to step 2 — the LSM roadmap is recalculated and the next stage is chosen again.',
 note='<b>Example.</b> Buyer interest, funding, value growth and a deal are possible steps here, not confirmed events.',
 nk='Next step',nb=[('Open the LSM roadmap','/mvp/lsm/'),('Asset passport (example)','/mvp/kabinet/#obrazec')]),
'de':dict(eb='LSM · eine sich entwickelnde Technologie',h='Eine Technologie — drei Aufgaben',sub='Gründer, Investor und Käufer sehen auf ein und dasselbe Asset. Wählen Sie Ihre Aufgabe — darunter sehen Sie, was Sie erhalten und wie es weitergeht.',
 roles=[('found','Gründer','Start-up entwickeln'),('inv','Investor','Risikoabbau finanzieren'),('buy','Käufer','Technologie finden und erwerben')],
 hub='Sich entwickelndes Asset',hubtag='Beispiel FlashDx-GBS',chips='Nachweise|Risiken|Plan|Fristen|Budget|Rechte',
 attn=[('ok','19 von 20 positiven Proben in Charge 1 — Protokoll des Entwicklers'),('','Nachweisgrenze nicht gemessen'),('','Rechte an der Methode nicht geklärt'),('bad','Nachfrage von Kliniken nicht bestätigt')],
 panels=[('Start-up entwickeln','LSM-Roadmap: was zu tun ist, wann, was es kostet, welche Risiken und was in der nächsten Phase zu belegen ist.','Ein aktualisierter Weg zu Lizenz, Markt oder Verkauf und das nächste prüfbare Ergebnis.',[('LSM-Roadmap','/mvp/lsm/'),('Für Gründer','/for/startups/')]),
  ('Risikoabbau finanzieren','Welches konkrete Risiko die nächste Phase beseitigt, was sie kostet und was bei Erfolg und bei Misserfolg geschieht.','Eine Karte der nächsten Phase: Betrag, Frist, beseitigtes Risiko, Abbruchbedingung.',[('Für Investoren','/for/investors/'),('LSM-Roadmap','/mvp/lsm/')]),
  ('Technologie finden und erwerben','Beginnen Sie mit Ihrer Aufgabe: Abnahmekriterien, Vergleich der Varianten, Prüfung in Ihrem Prozess, Rechte und Bedingungen.','Eine Liste der Lücken und ein Prüfprogramm für Ihre Kriterien — vor einem teuren Pilotprojekt.',[('Für Käufer','/for/technology-buyers/'),('Lizenz und Option','/catalog/brands/licvera/calculator/')])],
 pk='Aufgabe',pr='Ergebnis',
 ch='Durchgehendes Beispiel: wie ein Ergebnis zur Grundlage für Verhandlungen wird',
 steps=[('Wissenschaftliches Ergebnis','19 von 20 positiven Proben in Charge 1',('im Beispiel','ok')),('Entwicklungsplan','LSM-Roadmap: Phasen, Fristen, Budget',('LSM','acc')),('Anforderungen eines möglichen Käufers','Abnahmekriterien, Einführungskosten',('Annahme','warn')),('Prüfbare Phase','Nachweisgrenze an einer Charge mit negativen Proben',('geplant','star')),
  ('Finanzierung der Phase','Der Betrag ist an ein zu beseitigendes Risiko gebunden',('nicht bestätigt','warn')),('Neue Nachweise','Ergebnis eines unabhängigen Labors',('nach der Prüfung','star')),('Aktualisiertes Asset','Pass und Weg neu berechnet',('nach der Prüfung','star')),('Mögliche Verhandlungen','Nur mit Zustimmung des Rechteinhabers',('möglich','star'))],
 lt='Ein neues Ergebnis verändert den weiteren Plan:',ls='die Daten aus Schritt 6 fließen in Schritt 2 zurück — die LSM-Roadmap wird neu berechnet, die nächste Phase neu gewählt.',
 note='<b>Beispiel.</b> Käuferinteresse, Finanzierung, Wertsteigerung und ein Abschluss sind hier mögliche Schritte, keine bestätigten Ereignisse.',
 nk='Nächster Schritt',nb=[('LSM-Roadmap öffnen','/mvp/lsm/'),('Asset-Pass (Beispiel)','/mvp/kabinet/#obrazec')])}
def roles_block(lang,d):
    o=['<div class="vz-roles">']
    for i,(k,n,t) in enumerate(d['roles'],1):
        o.append('<input %sclass="vz-radio vz-r%d" id="vzr%d" name="vzr" type="radio" aria-label="%s — %s"/>'%('checked="" ' if i==1 else '',i,i,n,t))
    o.append('<div class="vz-rolerow">')
    for i,(k,n,t) in enumerate(d['roles'],1):
        o.append('<label class="vz-role vz-l%d" for="vzr%d">%s<div><b>%s</b><span>%s</span></div></label>'%(i,i,ico(k,'#F2B65A'),n,t))
    o.append('</div><div class="vz-links" aria-hidden="true"><i></i><i></i><i></i></div>')
    o.append('<div class="vz-hub"><p class="vz-hub-t"><b>%s</b>%s</p><ul class="vz-chips">%s</ul><ul class="vz-attn">%s</ul></div>'%(d['hub'],tag(d['hubtag'],'acc'),''.join('<li>%s</li>'%c for c in d['chips'].split('|')),''.join('<li%s>%s</li>'%((' class="%s"'%c) if c else '',t) for c,t in d['attn'])))
    for i,(h,task,res,btns) in enumerate(d['panels'],1):
        o.append('<div class="vz-panel vz-p%d"><h4>%s</h4><p><b>%s:</b> %s</p><p><b>%s:</b> %s</p><p>%s</p></div>'%(i,h,d['pk'],task,d['pr'],res,' '.join('<a class="vz-btn%s" href="%s">%s</a>'%(' pri' if j==0 else '',L(lang,u),t) for j,(t,u) in enumerate(btns))))
    o.append('</div>')
    return ''.join(o)
def home(lang):
    d=HOME[lang]
    body=roles_block(lang,d)+'<h3 class="vz-h3">%s</h3>'%d['ch']+chain(d['steps'],'c4')+loop(d['lt'],d['ls'])+'<p class="vz-note">%s</p>'%d['note']+nxt(d['nk'],d['nb'],lang)
    return sec('three-tasks',d['eb'],d['h'],d['sub'],body,band=True)
# ================= ОСНОВАТЕЛЬ =================
FOUND={'ru':dict(eb='Основателю · маршрут к ценности',h='От научного результата — к следующему проверяемому этапу',sub='Одна дорожная карта LSM вместо разрозненных документов: что делать, когда, сколько стоит, какие риски и что доказать.',
 steps=[('Научный результат','Что уже измерено и чем подтверждено'),('Паспорт проекта','Тип продукта, страна, этап, деньги'),('Дорожная карта LSM','Этапы, сроки, бюджет, риски'),('Проверяемая веха','Один результат, который снимает один риск'),('Новые доказательства','Документ, а не слова'),('Обновлённый актив','Паспорт и маршрут пересчитаны')],
 lt='Каждый новый результат возвращается в дорожную карту:',ls='план, сроки и бюджет пересчитываются, следующий этап выбирается заново.',
 rk='Что вы получаете',rh='Дорожная карта и паспорт актива',rp='Этапы до рынка, лицензии или продажи · следующий проверяемый результат · условие остановки · что показать инвестору и покупателю по вашему приглашению.',
 tk='Четыре алгоритма основателя',tasks=[('ev','Паспорт проекта','Карточка проекта — первым шагом.','/mvp/lsm/#terrcard'),('dev','Рынок','Выручка в трёх сценариях, у каждой цифры — источник.','/life-science/market-potential/'),('meth','Лицензия и опцион','Модельная оценка, не цена и не оферта.','/catalog/brands/licvera/calculator/'),('steps','Дорожная карта LSM','Этапы, следующий результат, условие остановки.','/mvp/lsm/')],
 note='<b>Пример.</b> Рост оценки и интерес покупателя не обещаются: их основания появляются только после проверок.',nk='Следующий шаг',nb=[('Построить дорожную карту','/mvp/lsm/'),('Паспорт FlashDx-GBS (пример)','/mvp/kabinet/#obrazec')]),
'en':dict(eb='For founders · route to value',h='From a scientific result to the next verifiable stage',sub='One LSM roadmap instead of scattered documents: what to do, when, what it costs, which risks and what to prove.',
 steps=[('Scientific result','What has been measured and what confirms it'),('Project passport','Product type, country, stage, money'),('LSM roadmap','Stages, timing, budget, risks'),('Verifiable milestone','One result that removes one risk'),('New evidence','A document, not words'),('Updated asset','Passport and route recalculated')],
 lt='Every new result returns to the roadmap:',ls='plan, timing and budget are recalculated and the next stage is chosen again.',
 rk='What you get',rh='A roadmap and an asset passport',rp='Stages to the market, a licence or a sale · the next verifiable result · a stop condition · what to show an investor and a buyer by your invitation.',
 tk='Four founder algorithms',tasks=[('ev','Project passport','The project card comes first.','/mvp/lsm/#terrcard'),('dev','Market','Revenue in three scenarios, every number with a source.','/life-science/market-potential/'),('meth','Licence and option','A model estimate, not a price or an offer.','/catalog/brands/licvera/calculator/'),('steps','LSM roadmap','Stages, next result, stop condition.','/mvp/lsm/')],
 note='<b>Example.</b> No valuation growth or buyer interest is promised: their grounds appear only after checks.',nk='Next step',nb=[('Build the roadmap','/mvp/lsm/'),('FlashDx-GBS passport (example)','/mvp/kabinet/#obrazec')])}
def task_cards(lang,tasks): return '<ul class="vz-grid">'+''.join('<li class="vz-card vz-task">%s<div><h4><a href="%s">%s</a></h4><p>%s</p></div></li>'%(ico(k),L(lang,u),t,d) for k,t,d,u in tasks)+'</ul>'
def founder(lang):
    d=FOUND[lang]
    body=chain(d['steps'],'c3')+loop(d['lt'],d['ls'])+'<div class="vz-two"><div class="vz-card vz-result"><span class="vz-k">%s</span><h4>%s</h4><p>%s</p></div></div>'%(d['rk'],d['rh'],d['rp'])+'<h3 class="vz-h3">%s</h3>'%d['tk']+task_cards(lang,d['tasks'])+'<p class="vz-note">%s</p>'%d['note']+nxt(d['nk'],d['nb'],lang)
    return sec('vz-founder',d['eb'],d['h'],d['sub'],body)
# ================= ИНВЕСТОР =================
INV={'ru':dict(eb='Инвестору · карточка следующего этапа',h='Какой риск снимает следующий этап и сколько это стоит',sub='Пример FlashDx-GBS. Все цифры условные. Не инвестиционная рекомендация.',
 tl=[('now','Сейчас','19 из 20 положительных образцов в серии 1 · права на метод не установлены'),('','Этап: предел обнаружения','Серия с отрицательными образцами в независимой лаборатории · <em>12 мес. · 30 млн ₽ условно</em>'),('','Решение','Продолжать, менять назначение или остановиться — решают люди')],
 rows=[('Сколько','30 млн ₽ <small>условно, пример</small>'),('Срок','12 мес. <small>условно, пример</small>'),('Какой риск снимается','Неизвестен предел обнаружения: «19 из 20» — частота одной серии, а не клиническая чувствительность'),('Что должно быть получено','Протокол независимой лаборатории по заранее заданному критерию'),('Возможный покупатель','Лаборатории клиник — <b>пример</b>; спрос не подтверждён, интерес не означает обязательства'),('Кто решает','Инвестор и команда — по документам')],
 ok=('Если получится','Утверждение опирается на независимую проверку; паспорт и дорожная карта пересчитываются; появляется основание обсуждать следующий этап. Рост оценки не обещается.'),
 bad=('Если не получится','Условие остановки срабатывает: потери ограничены этапом; назначение или технологию пересматривают до следующих вложений.'),
 note='<b>Пример.</b> Вероятность успеха и рост стоимости не показываются: для них нужны сопоставимые исторические данные.',nk='Следующий шаг',nb=[('Разобрать веху на дорожной карте','/mvp/lsm/'),('Паспорт FlashDx-GBS (пример)','/mvp/kabinet/#obrazec')],dk='Карточка решения'),
'en':dict(eb='For investors · next-stage card',h='Which risk the next stage removes and what it costs',sub='Example FlashDx-GBS. All figures are conditional. Not investment advice.',
 tl=[('now','Now','19 of 20 positive samples in batch 1 · rights to the method not established'),('','Stage: limit of detection','A batch with negative samples in an independent laboratory · <em>12 months · RUB 30 m conditional</em>'),('','Decision','Continue, change the intended use or stop — people decide')],
 rows=[('How much','RUB 30 m <small>conditional, example</small>'),('Timing','12 months <small>conditional, example</small>'),('Risk removed','Unknown limit of detection: “19 of 20” is the frequency in one batch, not clinical sensitivity'),('What must be obtained','A protocol from an independent laboratory against a criterion set in advance'),('Possible buyer','Clinical laboratories — <b>example</b>; demand not confirmed, interest is not a commitment'),('Who decides','The investor and the team — from documents')],
 ok=('If it succeeds','The claim rests on an independent check; passport and roadmap are recalculated; there is a basis to discuss the next stage. No valuation growth is promised.'),
 bad=('If it fails','The stop condition applies: losses are limited to the stage; the intended use or the technology is reconsidered before further investment.'),
 note='<b>Example.</b> No probability of success or value growth is shown: that requires comparable historical data.',nk='Next step',nb=[('Review the milestone on the roadmap','/mvp/lsm/'),('FlashDx-GBS passport (example)','/mvp/kabinet/#obrazec')],dk='Decision card')}
def investor(lang):
    d=INV[lang]
    tl='<ol class="vz-tl h">'+''.join('<li%s><b>%s</b><span>%s</span></li>'%(' class="now"' if c else '',b,s) for c,b,s in d['tl'])+'</ol>'
    body=tl+'<div class="vz-card vz-dec" style="margin-top:16px"><span class="vz-k">%s</span>%s</div>'%(d['dk'],fields(d['rows']))+'<div class="vz-two"><div class="vz-card ok"><span class="vz-k">%s</span><p>%s</p></div><div class="vz-card bad"><span class="vz-k">%s</span><p>%s</p></div></div>'%(d['ok']+d['bad'])+'<p class="vz-note">%s</p>'%d['note']+nxt(d['nk'],d['nb'],lang)
    return sec('vz-investor',d['eb'],d['h'],d['sub'],body)
# ================= ПОКУПАТЕЛЬ =================
BUY={'ru':dict(eb='Покупателю · от вашей задачи',h='Сначала ваша задача — потом технология',sub='Что должно измениться в вашем процессе или продукте? От ответа зависят критерии, сравнение и условия.',
 steps=[('Ваша задача','Что должно измениться и насколько'),('Критерии приёмки','Чем измерим, при каком значении берём'),('Сравнение вариантов','Кандидаты против ваших критериев'),('Проверка в вашем процессе','Отдельный этап с вашим критерием'),('Права и условия','Лицензия, опцион, территория'),('Возможные переговоры','Только по согласию правообладателя')],
 ek='Карточка доказательства · пример FlashDx-GBS',ev=[('Утверждение','«Бесприборный тест»'),('Источник','Описание проекта'),('Подтверждение','<span class="vz-tag bad">противоречие</span> в документах проекта — оптический считыватель'),('Ограничение','Права на метод не установлены; проверка в вашем процессе — отдельно')],
 rk='Что вы получаете',rh='Пробелы и программа проверки под ваши критерии',rp='До затратного пилота: что подтверждено, чего нет, какая проверка нужна в вашем процессе и какие права сверить.',
 note='<b>Пример.</b> Описание технологии не является разрешением её использовать; контакт с правообладателем — только по согласию.',nk='Следующий шаг',nb=[('Лицензия и опцион','/catalog/brands/licvera/calculator/'),('Витрина лицензий','/catalog/brands/licvera/vitrina/'),('Найти технологию','/catalog/problems/find-technology/')])
,'en':dict(eb='For buyers · from your problem',h='Your problem first — then the technology',sub='What should change in your process or product? The answer sets the criteria, the comparison and the terms.',
 steps=[('Your problem','What should change and by how much'),('Acceptance criteria','How we measure it, at what value you accept'),('Comparison of options','Candidates against your criteria'),('Check in your process','A separate stage with your criterion'),('Rights and terms','Licence, option, territory'),('Possible negotiations','Only with the right holder’s consent')],
 ek='Evidence card · example FlashDx-GBS',ev=[('Claim','“Instrument-free test”'),('Source','Project description'),('Confirmation','<span class="vz-tag bad">contradiction</span> in the project documents — an optical reader'),('Limitation','Rights to the method not established; a check in your process is separate')],
 rk='What you get',rh='Gaps and a check programme for your criteria',rp='Before a costly pilot: what is confirmed, what is missing, which check is needed in your process and which rights to verify.',
 note='<b>Example.</b> A technology description is not permission to use it; contact with the right holder only with consent.',nk='Next step',nb=[('Licence and option','/catalog/brands/licvera/calculator/'),('Licence showcase','/catalog/brands/licvera/vitrina/'),('Find a technology','/catalog/problems/find-technology/')])}
def buyer(lang):
    d=BUY[lang]
    body=chain(d['steps'],'c3')+'<div class="vz-two"><div class="vz-card vz-ev"><span class="vz-k">%s</span>%s</div><div class="vz-card vz-result"><span class="vz-k">%s</span><h4>%s</h4><p>%s</p></div></div>'%(d['ek'],fields(d['ev']),d['rk'],d['rh'],d['rp'])+'<p class="vz-note">%s</p>'%d['note']+nxt(d['nk'],d['nb'],lang)
    return sec('vz-buyer',d['eb'],d['h'],d['sub'],body)
# ================= LSM =================
LSMD={'ru':dict(eb='Как устроена дорожная карта',h='Семь шагов — одна карта: этапы, сроки, бюджет',sub='Заполняйте сверху вниз. Всё считается в браузере; цифра без источника помечается как «ваши слова».',
 tl=[('0','Территория','нормы и процедуры'),('1','Паспорт проекта','тип продукта, этап, деньги'),('2','Рынок','у каждой цифры — источник'),('3','Сценарии','плохой и хороший'),('4','Этапы','месяцы · млн ₽ · шанс успеха'),('5','Десять вопросов LSM','итог для решения'),('6','Навыки','что подключить к вехе')],
 mk='Карточка модели',mrows=[('Входы','Территория, тип продукта, этапы (срок, деньги, шанс успеха, источник), рынок'),('Расчёт','Сроки и деньги по этапам, сценарии, следующий проверяемый результат'),('Результат','Дорожная карта до рынка и условие остановки'),('Допущения','Цифры без источника — «ваши слова»; процент успеха для изделий система не придумывает')],
 lt='Новый документ — новая карта:',ls='отметьте его в паспорте актива и постройте карту снова — видно, что изменилось.',
 more=('Как читать результат','<p>Деньги привязаны к результату, который снимает конкретный риск. Смена статуса в примере не означает, что испытание проведено: этап завершён только после получения и проверки реального результата.</p>'),
 nk='Начать',nb=[('Шаг 0 · территория','#terrcard'),('Каталог LSM','/catalog/brands/lsm/')]),
'en':dict(eb='How the roadmap works',h='Seven steps — one map: stages, timing, budget',sub='Fill in from top to bottom. Everything is calculated in your browser; a number without a source is marked as “your words”.',
 tl=[('0','Territory','rules and procedures'),('1','Project passport','product type, stage, money'),('2','Market','every number with a source'),('3','Scenarios','bad and good'),('4','Stages','months · RUB m · chance of success'),('5','Ten LSM questions','summary for a decision'),('6','Skills','what to add to the milestone')],
 mk='Model card',mrows=[('Inputs','Territory, product type, stages (time, money, chance of success, source), market'),('Calculation','Time and money by stage, scenarios, the next verifiable result'),('Result','A roadmap to the market and a stop condition'),('Assumptions','Numbers without a source are “your words”; the system does not invent success rates for devices')],
 lt='A new document — a new map:',ls='mark it in the asset passport and build the map again — you will see what changed.',
 more=('How to read the result','<p>Money is tied to a result that removes a specific risk. A status change in the example does not mean a trial was run: a stage is complete only after a real result is obtained and checked.</p>'),
 nk='Start',nb=[('Step 0 · territory','#terrcard'),('LSM catalogue','/catalog/brands/lsm/')])}
def lsm(lang):
    d=LSMD[lang]
    tl='<ol class="vz-tl h">'+''.join('<li%s><b>%s · %s</b><span>%s</span></li>'%(' class="now"' if n=='0' else '',n,b,s) for n,b,s in d['tl'])+'</ol>'
    body=tl+'<div class="vz-two"><div class="vz-card vz-model"><span class="vz-k">%s</span>%s</div></div>'%(d['mk'],fields(d['mrows']))+loop(d['lt'],d['ls'])+more(*d['more'])+nxt(d['nk'],[(t,u if u.startswith('#') else u) for t,u in d['nb']],lang)
    return sec('vz-lsm',d['eb'],d['h'],d['sub'],body)
# ================= КАТАЛОГ =================
CAT={'ru':dict(eb='Каталог · от задачи к результату',h='Выберите задачу — каталог подскажет метод и покажет результат',sub='Метод выбирается под задачу; результат всегда проверяет человек. Наличие метода в каталоге не означает автоматическую услугу.',
 steps=[('Ваша задача','Что нужно решить сейчас'),('Метод или модель','Подходящий подход и его границы'),('Проверка человеком','Источники, права, безопасность'),('Результат','Карточка с выводом и ограничениями')],
 tasks=[('q','Направления: витрины','Вопросы покупателя, сделки и спроса','#questions'),('steps','Задачи по шагам','Испытание, бюджет вехи, финансирование','#guides'),('sci','Научные и технологические проблемы','Найти технологию, проверить свойство','#problems'),('meth','Методы и области применения','Как оценить источники','#methods'),('ev','Проверка доказательств','Воспроизводимость и ограничения','#evidence'),('dev','Развитие исследований','Готовность, права, регистрация','#development'),('res','Модельные примеры результатов','Как выглядит итог','#results')],
 mk='Карточка модели · пример LICVERA',mrows=[('Входы','Стадия, пиковая выручка, сроки, роялти, аванс, ставка'),('Расчёт','Модельная оценка лицензии сейчас и права заключить её позже (опцион)'),('Результат','Диапазон для разговора о лицензии'),('Допущения','Это не цена и не оферта; условия проверяет юрист')],
 nk='Следующий шаг',nb=[('Открыть калькулятор LICVERA','/catalog/brands/licvera/calculator/'),('Все методы и модели','/methods/')]),
'en':dict(eb='Catalogue · from problem to result',h='Choose a problem — the catalogue suggests a method and shows the result',sub='The method is chosen for the problem; a person always checks the result. A method in the catalogue is not an automatic service.',
 steps=[('Your problem','What needs solving now'),('Method or model','A suitable approach and its limits'),('Human check','Sources, rights, safety'),('Result','A card with the conclusion and limitations')],
 tasks=[('q','Directions: showcases','Buyer, deal and demand questions','#questions'),('steps','Step-by-step tasks','Trial, milestone budget, funding','#guides'),('sci','Scientific and technology problems','Find a technology, check a property','#problems'),('meth','Methods and fields of use','How to assess sources','#methods'),('ev','Evidence check','Reproducibility and limitations','#evidence'),('dev','Research development','Readiness, rights, registration','#development'),('res','Model examples of results','What the outcome looks like','#results')],
 mk='Model card · example LICVERA',mrows=[('Inputs','Stage, peak revenue, timing, royalty, upfront, discount rate'),('Calculation','A model estimate of a licence now and of the right to conclude it later (option)'),('Result','A range for a licence conversation'),('Assumptions','Not a price and not an offer; terms are checked by a lawyer')],
 nk='Next step',nb=[('Open the LICVERA calculator','/catalog/brands/licvera/calculator/'),('All methods and models','/methods/')])}
def catalog(lang):
    d=CAT[lang]
    tc='<ul class="vz-grid" style="margin-top:16px">'+''.join('<li class="vz-card vz-task">%s<div><h4><a href="%s">%s</a></h4><p>%s</p></div></li>'%(ico(k),u,t,s) for k,t,s,u in d['tasks'])+'</ul>'
    body=chain(d['steps'],'c4')+tc+'<div class="vz-two"><div class="vz-card vz-model"><span class="vz-k">%s</span>%s</div></div>'%(d['mk'],fields(d['mrows']))+nxt(d['nk'],d['nb'],lang)
    return sec('vz-catalog',d['eb'],d['h'],d['sub'],body)
# ================= вставка =================
LINK='<link href="/assets/nvviz.css" rel="stylesheet"/>'
def put_after_lead(s,html):
    i=s.index('<main'); m=re.compile(r'<p class="lead">.*?</p>',re.S).search(s,i); assert m
    return s[:m.end()]+html+s[m.end():]
def inject(p,fn):
    s=rd(p); assert 'id="vz-' not in s and 'id="three-tasks"' not in s,p
    s=fn(s); s=s.replace('</head>',LINK+'</head>',1); wr(p,s)
changed=[]
for lang,pre in (('ru',''),('en','en/'),('de','de/')):
    def h(s,lang=lang):
        i=s.index('class="hero"'); j=s.index('</section>',i)+len('</section>'); return s[:j]+home(lang)+s[j:]
    inject(pre+'index.html',h); changed.append(pre+'index.html')
    if lang=='de': continue
    for p,fn in (('for/startups/',founder),('for/investors/',investor),('for/technology-buyers/',buyer),('mvp/lsm/',lsm),('catalog/',catalog)):
        inject(pre+p+'index.html',lambda s,fn=fn,lang=lang: put_after_lead(s,fn(lang))); changed.append(pre+p+'index.html')
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nvviz.css'),os.path.join(R,'assets/nvviz.css'))
print('viz OK',len(changed),changed)
