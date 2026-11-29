# b13_concept.py — МАКЕТ /concept/ (RU/EN/DE) для обсуждения позиционирования (11.11.2026).
# noindex, не связан с меню и главной; утверждённый H1 сайта не меняется. Компоненты — из assets/nvviz.css.
import os,re,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from b13_concept2_text import C2
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
def L(lang,p):
    if lang=='ru' or p.startswith('#'): return p
    return '/en'+p
IC={'found':'<path d="M12 20v-7"/><path d="M12 13c0-4 3-7 7-7 0 4-3 7-7 7z"/><path d="M12 15c0-3-2.5-5.5-6-5.5 0 3 2.5 5.5 6 5.5z"/>',
'inv':'<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
'buy':'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1.2" fill="#F2B65A" stroke="#F2B65A"/>',
'need':'<circle cx="9" cy="8" r="3"/><path d="M3.5 19c.8-3.2 3-5 5.5-5s4.7 1.8 5.5 5"/><path d="M16 8h5M18.5 5.5v5"/>',
'unc':'<path d="M4 12h3l2-5 3 10 2-5h6"/>',
'rights':'<path d="M7 11V8a5 5 0 0 1 10 0v3"/><rect x="5" y="11" width="14" height="10" rx="2"/><circle cx="12" cy="16" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>',
'path':'<path d="M4 18l5-5 4 3 7-8"/><path d="M15 8h5v5"/>'}
def ico(k,col='#9AA6CF'): return '<svg aria-hidden="true" class="vz-ico" fill="none" stroke="%s" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 24 24">%s</svg>'%(col,IC[k])
SKY=('<svg aria-hidden="true" class="vz-sky" viewBox="0 0 100 60" preserveAspectRatio="none" fill="none">'
 '<path d="M50 6L30 50h40Z" stroke="#9AA6CF" stroke-width=".12"/><path d="M50 6l6 26 14 18" stroke="#9AA6CF" stroke-width=".12"/>'
 +''.join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>'%c for c in [(50,6,.5,'#F2B65A'),(30,50,.45,'#9AA6CF'),(70,50,.45,'#9AA6CF'),(56,32,.4,'#F2B65A'),(12,10,.22,'#9AA6CF'),(88,14,.25,'#9AA6CF'),(8,44,.2,'#9AA6CF'),(93,40,.22,'#9AA6CF'),(22,24,.18,'#9AA6CF'),(78,28,.18,'#9AA6CF'),(64,8,.16,'#9AA6CF'),(38,18,.16,'#9AA6CF')])+'</svg>')
T={'ru':dict(lang='ru',title='Макет концепции главной — Nocvela',desc='Макет для обсуждения: как научная разработка становится более понятным и ценным активом.',
 mock='Макет для обсуждения · утверждённый заголовок сайта не меняется',varlab='Вариант заголовка',
 vars=[('A · действующий','От проблемы к проверенному решению'),('B','От научного результата — к активу с коммерческой ценностью'),('C','Помогаем научным разработкам становиться более ценными активами')],
 sub='Nocvela связывает потребности покупателей, научные доказательства, права на технологию и путь к рынку — чтобы стартапы и инвесторы могли принимать обоснованные решения.',
 s=('Стартап','Развивает актив'),b=('Покупатель','Определяет спрос'),i=('Инвестор','Оценивает риск'),
 as_='доказательства',ab='требования',ai='финансирование этапа',ak='Один',ah='Научный актив',
 traits=['Подтверждённая полезность','Доказательства и ограничения','Права и условия','Следующая проверяемая веха'],
 pick='Кто вы?',picks=['Стартап','Инвестор','Покупатель'],
 h2='Что делает научную разработку более ценной?',sub2='Четыре источника обоснованности. Каждый можно проверить.',
 cards=[('need','Подтверждённая потребность','Понятно, кто и зачем может использовать технологию и какой результат ему нужен.'),('unc','Снижение неопределённости','Испытания и независимые проверки дают основания доверять заявленным свойствам.'),('rights','Понятные права','Известно, кто владеет результатом и на каких условиях его можно передать или использовать.'),('path','Реалистичный путь к рынку','Известны следующие этапы, ресурсы, сроки и основные препятствия.')],
 concl=('Меньше критической неопределённости.','Больше оснований для финансирования, лицензирования или покупки.'),
 h3='Что получает каждая сторона',sub3='Выберите роль — схема меняется без перезагрузки.',
 roles=[('found','Стартап','Развивайте не просто технологию, а её коммерческую ценность','Требования рынка|Нужные исследования|Подтверждение результатов|Обновление паспорта|Переговоры о следующем этапе','Обоснованный план развития и единое представление доказательств.'),
  ('inv','Инвестор','Понимайте, какой риск финансируете','Состояние актива|Главная неопределённость|Необходимый результат|Бюджет и срок|Новое решение','Основания оценить, стоит ли финансировать следующий этап.'),
  ('buy','Покупатель','Получайте технологию под конкретную задачу','Потребность|Критерии пригодности|Проверяемые свойства|Права|Возможная форма сделки','Более понятные основания для оценки и переговоров.')],
 rk='Результат',extra='Другие роли:',extras=[('Исследователь','/for/researchers/'),('Эксперт','/for/experts/'),('Научная организация','/for/scientific-organizations/')],
 h4='Было → Nocvela → Стало',sub4='Пример FlashDx-GBS: экспресс-тест. Показано, какие неопределённости сняты и какие остались. Деньги и проценты роста не показываются.',
 ex='пример',was='Было',wash='Научный результат',
 wasl=[('open','19 из 20 положительных образцов в одной серии — без отрицательных образцов'),('bad','Неподтверждённые свойства: «бесприборный тест» ↔ «читается оптическим считывателем»'),('open','Кому нужен тест и по каким критериям — неизвестно'),('open','Права на метод не установлены')],
 mid='Работа с Nocvela',midl=['Задача','Проверка','Доказательство','Решение'],midn='Требования покупателя · план проверки · дорожная карта LSM · обновление паспорта',
 now='Стало',nowh='Актив, подготовленный к разговору',
 nowl=[('ok','Описание выбрано одно — противоречие снято'),('ok','Критерии приёмки возможного покупателя записаны'),('ok','Предел обнаружения измерен в независимой лаборатории'),('open','Клиническая точность ещё не подтверждена'),('open','Спрос клиник не подтверждён письмом или заказом'),('open','Права ждут заключения юриста')],
 exn='Пример показывает, как может измениться состояние актива после проверок. Это не результат реального проекта.',
 h5='Замкнутый цикл, а не дорожка к гарантированной сделке',sub5='Каждый подтверждённый результат меняет состояние актива и может изменить решения участников.',
 cyc=[('Требование покупателя','что должно измениться'),('План проверки','критерий, срок, бюджет'),('Результат','протокол, а не слова'),('Обновлённый паспорт','что подтверждено и что нет'),('Переоценка рисков','что осталось открытым'),('Решение','финансировать, вести переговоры или остановиться'),('Следующий этап','новый цикл')],
 core=('Научный актив','состояние меняется с каждым результатом'),back='↺ снова к шагу 1',
 people='Решения принимают люди. Подтверждённый результат — не гарантия сделки. Иногда лучший результат — вовремя остановиться.',
 h6='Без Nocvela → С Nocvela → возможный эффект',sub6='Для трёх сторон. Эффект ещё не измерен: цифр нет, пока их не даст пилот.',
 effh=('Без Nocvela','С Nocvela','Возможный эффект'),effv='не подтверждено — измерим на пилоте',
 eff=[('found','Стартап','Развивает технологию, не зная требований покупателя; доказательства разрознены.','Требования покупателя записаны; план проверки и паспорт актива — в одном месте.'),
  ('inv','Инвестор','Оценивает по презентации; главная неопределённость не названа.','Видит состояние актива, открытые вопросы и критерий следующего этапа.'),
  ('buy','Покупатель','Ищет технологию сам; свойства и права неясны.','Получает критерии пригодности, проверяемые свойства и статус прав.')],
 rlink=('Карта маршрутов коммерциализации','/routes/'),
 crumbs='<a href="/">Главная</a> / Макет',crumbl='Путь по разделам'),
'en':dict(lang='en',title='Home page concept mock-up — Nocvela',desc='Mock-up for discussion: how a scientific development becomes a clearer and more valuable asset.',
 mock='Mock-up for discussion · the approved site headline does not change',varlab='Headline option',
 vars=[('A · current','From problem to verified solution'),('B','From a scientific result to an asset with commercial value'),('C','We help scientific developments become more valuable assets')],
 sub='Nocvela links buyers’ needs, scientific evidence, technology rights and the path to market — so that start-ups and investors can make well-founded decisions.',
 s=('Start-up','Develops the asset'),b=('Buyer','Defines demand'),i=('Investor','Assesses the risk'),
 as_='evidence',ab='requirements',ai='funding of a stage',ak='One',ah='Scientific asset',
 traits=['Confirmed usefulness','Evidence and limitations','Rights and terms','Next verifiable milestone'],
 pick='Who are you?',picks=['Start-up','Investor','Buyer'],
 h2='What makes a scientific development more valuable?',sub2='Four sources of justification. Each can be checked.',
 cards=[('need','Confirmed need','It is clear who could use the technology, why, and what result they need.'),('unc','Less uncertainty','Trials and independent checks give grounds to trust the claimed properties.'),('rights','Clear rights','It is known who owns the result and on which terms it can be transferred or used.'),('path','Realistic path to market','The next stages, resources, timing and main obstacles are known.')],
 concl=('Less critical uncertainty.','More grounds for funding, licensing or purchase.'),
 h3='What each side gets',sub3='Choose a role — the scheme changes without reloading.',
 roles=[('found','Start-up','Develop not just the technology but its commercial value','Market requirements|Studies needed|Confirmation of results|Passport update|Talks on the next stage','A justified development plan and one view of the evidence.'),
  ('inv','Investor','Understand which risk you are funding','State of the asset|Main uncertainty|Required result|Budget and timing|New decision','Grounds to assess whether to fund the next stage.'),
  ('buy','Buyer','Get a technology for a specific problem','Need|Suitability criteria|Verifiable properties|Rights|Possible form of the deal','Clearer grounds for assessment and negotiations.')],
 rk='Result',extra='Other roles:',extras=[('Researcher','/for/researchers/'),('Expert','/for/experts/'),('Scientific organisation','/for/scientific-organizations/')],
 h4='Before → Nocvela → After',sub4='Example FlashDx-GBS: a rapid test. Shows which uncertainties were removed and which remain. No money or growth percentages are shown.',
 ex='example',was='Before',wash='Scientific result',
 wasl=[('open','19 of 20 positive samples in one batch — no negative samples'),('bad','Unconfirmed properties: “instrument-free test” ↔ “read by an optical reader”'),('open','Who needs the test and by which criteria — unknown'),('open','Rights to the method not established')],
 mid='Work with Nocvela',midl=['Task','Check','Evidence','Decision'],midn='Buyer requirements · check plan · LSM roadmap · passport update',
 now='After',nowh='An asset ready for a conversation',
 nowl=[('ok','One description chosen — the contradiction is resolved'),('ok','Acceptance criteria of a possible buyer recorded'),('ok','Limit of detection measured in an independent laboratory'),('open','Clinical accuracy not yet confirmed'),('open','Demand from clinics not confirmed by a letter or an order'),('open','Rights await a lawyer’s opinion')],
 exn='The example shows how the state of an asset can change after checks. It is not the result of a real project.',
 h5='A closed cycle, not a track to a guaranteed deal',sub5='Every confirmed result changes the state of the asset and may change the participants’ decisions.',
 cyc=[('Buyer requirement','what should change'),('Check plan','criterion, timing, budget'),('Result','a protocol, not words'),('Updated passport','what is confirmed and what is not'),('Risk reassessment','what remains open'),('Decision','fund, negotiate or stop'),('Next stage','a new cycle')],
 core=('Scientific asset','its state changes with every result'),back='↺ back to step 1',
 people='People make the decisions. A confirmed result is not a guarantee of a deal. Sometimes the best result is to stop in time.',
 h6='Without Nocvela → With Nocvela → possible effect',sub6='For three sides. The effect has not been measured yet: no figures until the pilot provides them.',
 effh=('Without Nocvela','With Nocvela','Possible effect'),effv='not confirmed — we will measure it in the pilot',
 eff=[('found','Start-up','Develops the technology without knowing the buyer’s requirements; evidence is scattered.','Buyer requirements are recorded; the check plan and the asset passport are in one place.'),
  ('inv','Investor','Assesses from a presentation; the main uncertainty is not named.','Sees the state of the asset, the open questions and the criterion for the next stage.'),
  ('buy','Buyer','Searches for a technology alone; properties and rights are unclear.','Gets suitability criteria, verifiable properties and the status of rights.')],
 rlink=('Map of commercialisation routes','/en/routes/'),
 crumbs='<a href="/en/">Home</a> / Mock-up',crumbl='Breadcrumbs'),
'de':dict(lang='de',title='Konzeptentwurf der Startseite — Nocvela',desc='Entwurf zur Diskussion: wie eine wissenschaftliche Entwicklung zu einem klareren und wertvolleren Asset wird.',
 mock='Entwurf zur Diskussion · die freigegebene Überschrift der Website ändert sich nicht',varlab='Variante der Überschrift',
 vars=[('A · aktuell','Vom Problem zur geprüften Lösung'),('B','Vom wissenschaftlichen Ergebnis zum Asset mit kommerziellem Wert'),('C','Wir helfen wissenschaftlichen Entwicklungen, wertvollere Assets zu werden')],
 sub='Nocvela verbindet den Bedarf von Käufern, wissenschaftliche Nachweise, Rechte an der Technologie und den Weg zum Markt — damit Start-ups und Investoren fundierte Entscheidungen treffen können.',
 s=('Start-up','Entwickelt das Asset'),b=('Käufer','Bestimmt den Bedarf'),i=('Investor','Bewertet das Risiko'),
 as_='Nachweise',ab='Anforderungen',ai='Finanzierung einer Phase',ak='Ein',ah='Wissenschaftliches Asset',
 traits=['Bestätigter Nutzen','Nachweise und Grenzen','Rechte und Bedingungen','Nächster prüfbarer Meilenstein'],
 pick='Wer sind Sie?',picks=['Start-up','Investor','Käufer'],
 h2='Was macht eine wissenschaftliche Entwicklung wertvoller?',sub2='Vier Quellen der Begründung. Jede lässt sich prüfen.',
 cards=[('need','Bestätigter Bedarf','Klar ist, wer die Technologie wozu nutzen könnte und welches Ergebnis gebraucht wird.'),('unc','Weniger Unsicherheit','Versuche und unabhängige Prüfungen geben Gründe, den angegebenen Eigenschaften zu vertrauen.'),('rights','Klare Rechte','Bekannt ist, wem das Ergebnis gehört und zu welchen Bedingungen es übertragen oder genutzt werden kann.'),('path','Realistischer Weg zum Markt','Die nächsten Phasen, Ressourcen, Fristen und Haupthindernisse sind bekannt.')],
 concl=('Weniger kritische Unsicherheit.','Mehr Gründe für Finanzierung, Lizenzierung oder Kauf.'),
 h3='Was jede Seite erhält',sub3='Wählen Sie eine Rolle — das Schema wechselt ohne Neuladen.',
 roles=[('found','Start-up','Entwickeln Sie nicht nur die Technologie, sondern ihren kommerziellen Wert','Marktanforderungen|Nötige Studien|Bestätigung der Ergebnisse|Aktualisierung des Passes|Gespräche über die nächste Phase','Ein begründeter Entwicklungsplan und eine gemeinsame Sicht auf die Nachweise.'),
  ('inv','Investor','Verstehen Sie, welches Risiko Sie finanzieren','Zustand des Assets|Größte Unsicherheit|Benötigtes Ergebnis|Budget und Frist|Neue Entscheidung','Gründe für die Bewertung, ob die nächste Phase finanziert werden soll.'),
  ('buy','Käufer','Erhalten Sie eine Technologie für eine konkrete Aufgabe','Bedarf|Eignungskriterien|Prüfbare Eigenschaften|Rechte|Mögliche Form des Abschlusses','Klarere Grundlagen für Bewertung und Verhandlungen.')],
 rk='Ergebnis',extra='Weitere Rollen:',extras=[('Forscher','/for/researchers/'),('Experte','/for/experts/'),('Forschungseinrichtung','/for/scientific-organizations/')],
 h4='Vorher → Nocvela → Nachher',sub4='Beispiel FlashDx-GBS: ein Schnelltest. Gezeigt wird, welche Unsicherheiten beseitigt sind und welche bleiben. Geldbeträge und Wachstumsprozente werden nicht gezeigt.',
 ex='Beispiel',was='Vorher',wash='Wissenschaftliches Ergebnis',
 wasl=[('open','19 von 20 positiven Proben in einer Charge — ohne negative Proben'),('bad','Unbestätigte Eigenschaften: „gerätefreier Test“ ↔ „mit optischem Lesegerät abgelesen“'),('open','Wer den Test braucht und nach welchen Kriterien — unbekannt'),('open','Rechte an der Methode nicht geklärt')],
 mid='Arbeit mit Nocvela',midl=['Aufgabe','Prüfung','Nachweis','Entscheidung'],midn='Käuferanforderungen · Prüfplan · LSM-Roadmap · Aktualisierung des Passes',
 now='Nachher',nowh='Ein für das Gespräch vorbereitetes Asset',
 nowl=[('ok','Eine Beschreibung gewählt — der Widerspruch ist beseitigt'),('ok','Abnahmekriterien eines möglichen Käufers festgehalten'),('ok','Nachweisgrenze in einem unabhängigen Labor gemessen'),('open','Klinische Genauigkeit noch nicht bestätigt'),('open','Nachfrage von Kliniken nicht durch Schreiben oder Auftrag bestätigt'),('open','Rechte warten auf das Gutachten eines Juristen')],
 exn='Das Beispiel zeigt, wie sich der Zustand eines Assets nach Prüfungen ändern kann. Es ist nicht das Ergebnis eines realen Projekts.',
 h5='Ein geschlossener Kreislauf, kein Weg zu einem garantierten Abschluss',sub5='Jedes bestätigte Ergebnis ändert den Zustand des Assets und kann die Entscheidungen der Beteiligten ändern.',
 cyc=[('Anforderung des Käufers','was sich ändern soll'),('Prüfplan','Kriterium, Frist, Budget'),('Ergebnis','ein Protokoll, keine Worte'),('Aktualisierter Pass','was bestätigt ist und was nicht'),('Neubewertung der Risiken','was offen bleibt'),('Entscheidung','finanzieren, verhandeln oder aufhören'),('Nächste Phase','ein neuer Kreislauf')],
 core=('Wissenschaftliches Asset','sein Zustand ändert sich mit jedem Ergebnis'),back='↺ zurück zu Schritt 1',
 people='Entscheidungen treffen Menschen. Ein bestätigtes Ergebnis ist keine Garantie für einen Abschluss. Manchmal ist das beste Ergebnis, rechtzeitig aufzuhören.',
 h6='Ohne Nocvela → Mit Nocvela → möglicher Effekt',sub6='Für drei Seiten. Der Effekt ist noch nicht gemessen: keine Zahlen, bis das Pilotprojekt sie liefert.',
 effh=('Ohne Nocvela','Mit Nocvela','Möglicher Effekt'),effv='nicht bestätigt — wir messen es im Pilotprojekt',
 eff=[('found','Start-up','Entwickelt die Technologie, ohne die Anforderungen des Käufers zu kennen; Nachweise sind verstreut.','Käuferanforderungen sind festgehalten; Prüfplan und Asset-Pass an einem Ort.'),
  ('inv','Investor','Bewertet anhand einer Präsentation; die größte Unsicherheit ist nicht benannt.','Sieht den Zustand des Assets, offene Fragen und das Kriterium für die nächste Phase.'),
  ('buy','Käufer','Sucht eine Technologie allein; Eigenschaften und Rechte sind unklar.','Erhält Eignungskriterien, prüfbare Eigenschaften und den Status der Rechte.')],
 rlink=('Karte der Vermarktungswege','/de/routes/'),
 crumbs='<a href="/de/">Startseite</a> / Entwurf',crumbl='Navigationspfad')}
def ring(n):
    r=42; o=['<svg aria-hidden="true" class="vz-ring" viewBox="0 0 100 100" fill="none"><circle cx="50" cy="50" r="%d" stroke="#264D6D" stroke-width=".35"/>'%r]
    for k in range(n):
        f=-90+360*(k+.5)/n; a=math.radians(f); x=50+r*math.cos(a); y=50+r*math.sin(a)
        o.append('<path d="M-1.3 -1.2L.9 0L-1.3 1.2" stroke="#F2B65A" stroke-width=".45" stroke-linecap="round" stroke-linejoin="round" transform="translate(%.2f %.2f) rotate(%.1f)"/>'%(x,y,f+90))
    return ''.join(o)+'</svg>'
def pos(k,n):
    a=math.radians(-90+360*k/n); return '--x:%.1f%%;--y:%.1f%%'%(50+42*math.cos(a),50+42*math.sin(a))
def main_html(d):
    lang=d['lang']; o=[]; c2=C2[lang]; V=d['vars']+c2['vars45']; DEF=4
    o.append('<main id="main" tabindex="-1"><nav aria-label="%s" class="crumbs">%s</nav>'%(d['crumbl'],d['crumbs']))
    # 1. hero
    o.append('<section aria-labelledby="c1-h" class="vz" id="c-hero"><p class="vz-mock">%s</p><div class="vz-var">'%d['mock'])
    for k in range(1,6): o.append('<input %sclass="vz-radio vz-v%d" id="cv%d" name="cv" type="radio" aria-label="%s %s"/>'%('checked="" ' if k==DEF else '',k,k,d['varlab'],V[k-1][0]))
    o.append('<div class="vz-varrow" aria-hidden="true">'+''.join('<label class="vz-vl%d" for="cv%d">%s</label>'%(k,k,V[k-1][0]) for k in range(1,6))+'</div>')
    o.append('<h1 class="vz-vh" id="c1-h">'+''.join('<span class="vt%d">%s</span>'%(k,V[k-1][1]) for k in range(1,6))+'</h1>')
    o.append('<p class="vz-sub vz-vsub"><span class="vs0">%s</span><span class="vs4">%s</span></p></div>'%(d['sub'],c2['subD']))
    o.append('<div class="vz-trio">'+SKY)
    o.append('<div class="vz-side ga-s">%s<div><b>%s</b><span>%s</span></div></div>'%(ico('found','#F2B65A'),*d['s']))
    o.append('<div class="vz-arr ga-as"><i aria-hidden="true"></i>%s</div>'%d['as_'])
    o.append('<div class="vz-asset ga-a"><span class="vz-k">%s</span><h3>%s</h3><ul class="vz-traits">%s</ul></div>'%(d['ak'],d['ah'],''.join('<li>%s</li>'%t for t in d['traits'])))
    o.append('<div class="vz-arr ga-ab"><i aria-hidden="true"></i>%s</div>'%d['ab'])
    o.append('<div class="vz-side ga-b">%s<div><b>%s</b><span>%s</span></div></div>'%(ico('buy','#F2B65A'),*d['b']))
    o.append('<div class="vz-arr ga-ai"><i aria-hidden="true"></i>%s</div>'%d['ai'])
    o.append('<div class="vz-side ga-i">%s<div><b>%s</b><span>%s</span></div></div></div>'%(ico('inv','#F2B65A'),*d['i']))
    o.append('<div class="vz-pick"><p>%s</p>%s</div></section>'%(d['pick'],''.join('<a class="vz-btn%s" data-pick="cr%d" href="#c-roles">%s</a>'%(' pri' if k==1 else '',k,t) for k,t in enumerate(d['picks'],1))))
    # 2. value
    o.append('<section aria-labelledby="c2-h" class="vz" id="c-value"><h2 class="vz-h" id="c2-h">%s</h2><p class="vz-sub">%s</p><ul class="vz-grid">'%(d['h2'],d['sub2']))
    for n,(k,t,s) in enumerate(d['cards'],1): o.append('<li class="vz-card">%s<span class="vz-num">0%d</span><h4>%s</h4><p>%s</p></li>'%(ico(k),n,t,s))
    o.append('</ul><p class="vz-concl">%s<span>%s</span></p></section>'%d['concl'])
    # 2b. три процесса + стороны + полоса LSM
    o.append('<section aria-labelledby="c2b-h" class="vz" id="c-process"><h2 class="vz-h" id="c2b-h">%s</h2><p class="vz-sub">%s</p>'%(c2['ph'],c2['psub']))
    o.append('<ol class="vz-proc">'+''.join('<li><em>%d</em><b>%s</b><span>%s</span></li>'%(k,t,x) for k,(t,x) in enumerate(c2['procs'],1))+'</ol>')
    o.append('<p class="vz-band"><b>%s</b> — %s</p>'%c2['band'])
    o.append('<div class="vz-hubrow"><p class="vz-hubasset">%s</p><ul class="vz-sides2">'%c2['asset'])
    for ic,n,goal,gv,gt in c2['sides']: o.append('<li>%s<div><b>%s</b><span class="vz-goal">%s</span><span class="vz-two"><i>→ %s: %s</i><i>← %s: %s</i></span></div></li>'%(ico(ic,'#F2B65A'),n,goal,c2['give'],gv,c2['get'],gt))
    o.append('</ul></div></section>')
    # 3. roles
    o.append('<section aria-labelledby="c3-h" class="vz" id="c-roles"><h2 class="vz-h" id="c3-h">%s</h2><p class="vz-sub">%s</p><div class="vz-roles">'%(d['h3'],d['sub3']))
    for k,(ic,n,h,fl,res) in enumerate(d['roles'],1): o.append('<input %sclass="vz-radio vz-r%d" id="cr%d" name="cr" type="radio" aria-label="%s"/>'%('checked="" ' if k==1 else '',k,k,n))
    o.append('<div class="vz-rolerow">'+''.join('<label class="vz-role vz-l%d" for="cr%d">%s<div><b>%s</b></div></label>'%(k,k,ico(ic,'#F2B65A'),n) for k,(ic,n,h,fl,res) in enumerate(d['roles'],1))+'</div>')
    for k,(ic,n,h,fl,res) in enumerate(d['roles'],1):
        o.append('<div class="vz-panel vz-p%d"><h4>%s</h4><ol class="vz-mini">%s</ol><p><b>%s:</b> %s</p></div>'%(k,h,''.join('<li><span>%s</span></li>'%x for x in fl.split('|')),d['rk'],res))
    o.append('</div><p class="vz-extra">%s %s</p></section>'%(d['extra'],' · '.join('<a href="%s">%s</a>'%(L(lang,u),t) for t,u in d['extras'])))
    # 3b. роли: главный вопрос и цена привычного пути
    o.append('<section aria-labelledby="c3b-h" class="vz" id="c-loss"><h2 class="vz-h" id="c3b-h">%s</h2><p class="vz-sub">%s</p><ul class="vz-grid vz-loss">'%(c2['lh'],c2['lsub']))
    for n,q,l in c2['loss']: o.append('<li class="vz-card"><h3>%s</h3><p class="vz-q"><span class="vz-k">%s</span>%s</p><p class="vz-lo"><span class="vz-k">%s</span>%s</p></li>'%(n,c2['lq'],q,c2['ll'],l))
    o.append('</ul></section>')
    # 3c. доверие
    o.append('<section aria-labelledby="c3c-h" class="vz" id="c-trust"><h2 class="vz-h" id="c3c-h">%s</h2><p class="vz-sub">%s</p><ol class="vz-lev">'%(c2['th'],c2['tsub']))
    for k,(cl,t,tag,x) in enumerate(c2['lev'],1): o.append('<li class="vz-card"><em>%d</em><h3>%s</h3><span class="vz-tag %s">%s</span><p>%s</p></li>'%(k,t,cl,tag,x))
    o.append('</ol><div class="vz-card vz-fact"><span class="vz-k">%s</span><dl class="vz-fields">%s</dl></div><p class="vz-note"><b>%s</b></p></section>'%(c2['fh'],''.join('<div><dt>%s</dt><dd>%s</dd></div>'%x for x in c2['ff']),c2['tnote']))
    # 4. before/after
    st=lambda lst:'<ul class="vz-st">'+''.join('<li class="%s">%s</li>'%x for x in lst)+'</ul>'
    o.append('<section aria-labelledby="c4-h" class="vz" id="c-change"><h2 class="vz-h" id="c4-h">%s</h2><p class="vz-sub">%s</p><div class="vz-scn">'%(c2['ch'],c2['chs']))
    o.append('<div class="vz-card"><span class="vz-k">%s · <span class="vz-tag acc">%s</span></span><h3>%s</h3>%s</div>'%(c2['was'],c2['ex'],c2['wash'],st(c2['wasl'])))
    o.append('<div class="vz-card vz-mid"><span class="vz-k">%s · <span class="vz-tag acc">%s</span></span><ol class="vz-rts">%s</ol></div>'%(c2['rh'],c2['sc'],''.join('<li><b>%s</b><span>%s</span></li>'%x for x in c2['rts'])))
    o.append('</div><h3 class="vz-h3">%s</h3><ul class="vz-outs">'%c2['oh'])
    for cl,t,x in c2['outs']: o.append('<li class="vz-card %s"><span class="vz-tag %s">%s</span><h4>%s</h4><p>%s</p></li>'%(cl if cl!='warn' else '',cl,c2['sc'],t,x))
    o.append('</ul><p class="vz-note">%s</p></section>'%c2['cnote'])
    # 4b. новые рынки
    o.append('<section aria-labelledby="c4b-h" class="vz" id="c-markets"><h2 class="vz-h" id="c4b-h">%s</h2><p class="vz-sub">%s</p><ol class="vz-chain c6">%s</ol><p class="vz-extra"><a class="vz-btn" href="%s">%s →</a></p></section>'%(c2['mh'],c2['msub'],''.join('<li%s><b>%s</b><span class="vz-d">%s</span></li>'%(' class="vz-end"' if k==5 else '',t,x) for k,(t,x) in enumerate(c2['mk'])),d['rlink'][1],c2['mlink']))
    # 5. cycle
    n=len(c2['cyc2'])
    o.append('<section aria-labelledby="c5-h" class="vz" id="c-cycle"><h2 class="vz-h" id="c5-h">%s</h2><p class="vz-sub">%s</p><div class="vz-cyc">%s<ol>'%(c2['cyc2h'],c2['cyc2s'],ring(n)))
    for k,(t,s) in enumerate(c2['cyc2']): o.append('<li style="%s"><em>%d</em>%s<small>%s</small></li>'%(pos(k,n),k+1,t,s))
    o.append('</ol><p class="vz-core"><b>%s</b>%s</p><p class="vz-back">%s</p></div><p class="vz-people">%s</p></section>'%(d['core'][0],d['core'][1],d['back'],d['people']))
    # 6. без → с → эффект
    o.append('<section aria-labelledby="c6-h" class="vz" id="c-effect"><h2 class="vz-h" id="c6-h">%s</h2><p class="vz-sub">%s</p><div class="vz-eff">'%(d['h6'],d['sub6']))
    for ic,n,a,b in d['eff']:
        o.append('<div class="vz-effrow"><h3>%s%s</h3><div class="vz-effc e0"><span class="vz-k">%s</span><p>%s</p></div><div class="vz-effc e1"><span class="vz-k">%s</span><p>%s</p></div><div class="vz-effc e2"><span class="vz-k">%s</span><p>%s</p></div></div>'%(ico(ic,'#F2B65A'),n,d['effh'][0],a,d['effh'][1],b,d['effh'][2],d['effv']))
    o.append('</div><p class="vz-extra"><a class="vz-btn" href="%s">%s →</a></p></section>'%(d['rlink'][1],d['rlink'][0]))
    o.append('<script>document.querySelectorAll("a[data-pick]").forEach(function(a){a.addEventListener("click",function(){var r=document.getElementById(a.getAttribute("data-pick"));if(r)r.checked=true;})});</script></main>')
    return ''.join(o)
SRC={'ru':'for/investors/index.html','en':'en/for/investors/index.html','de':'de/for/index.html'}
OUT={'ru':'concept/index.html','en':'en/concept/index.html','de':'de/concept/index.html'}
LS={'ru':'Язык','en':'Language','de':'Sprache'}
for lang in ('ru','en','de'):
    d=T[lang]; s=rd(SRC[lang]); hi=s.index('<main'); he=s.index('</main>')+len('</main>')
    head=s[:hi]; tail=s[he:]
    head=re.sub(r'<title>.*?</title>','<title>%s</title>'%d['title'],head,count=1,flags=re.S)
    head=re.sub(r'<meta content="[^"]*" name="description"/>','<meta content="%s" name="description"/>'%d['desc'],head,count=1)
    head=re.sub(r'<link href="[^"]*" rel="canonical"/>','<link href="https://first.nocvela.ru%s" rel="canonical"/>'%('/'+OUT[lang][:-10]),head,count=1)
    head=re.sub(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]*"/>)+','<link rel="alternate" hreflang="ru" href="https://first.nocvela.ru/concept/"/><link rel="alternate" hreflang="en" href="https://first.nocvela.ru/en/concept/"/><link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de/concept/"/><link rel="alternate" hreflang="x-default" href="https://first.nocvela.ru/concept/"/>',head,count=1)
    assert 'noindex' in head
    sw='<span class="langsw" role="group" aria-label="%s">'%LS[lang]+''.join('<a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a>'%(u,l,l,l,' aria-current="true"' if l==lang else '',l.upper()) for l,u in (('ru','/concept/'),('en','/en/concept/'),('de','/de/concept/')))+'</span>'
    head,c=re.subn(r'<span class="langsw".*?</span>',sw,head,count=1,flags=re.S); assert c==1
    head=head.replace(' aria-current="page"','')
    if 'nvviz.css' not in head: head=head.replace('</head>','<link href="/assets/nvviz.css" rel="stylesheet"/></head>',1)
    wr(OUT[lang],head+main_html(d)+tail)
# переключатель языка: у /concept/ есть DE
js=rd('assets/lang.js'); a="DE=['/','/for/']"; assert a in js; wr('assets/lang.js',js.replace(a,"DE=['/','/for/','/concept/']"))
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nvviz.css'),os.path.join(R,'assets/nvviz.css'))
print('concept OK',list(OUT.values()))
