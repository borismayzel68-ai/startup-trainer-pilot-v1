# b13: боковой навигатор (6 групп), RU/EN/DE. Генерирует статический HTML в каждую страницу.
import os,re,sys,html
ROOT=sys.argv[1]
I=lambda d:'<svg aria-hidden="true" focusable="false" fill="none" stroke="#9AA6CF" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 24 24">'+d+'</svg>'
ICO={
'solve':I('<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/><circle cx="12" cy="12" r="1.3" fill="#F2B65A" stroke="#F2B65A"/>'),
'skills':I('<path d="M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V5c-3-.5-6 0-8 1.5z"/><path d="M12 6.5v13"/>'),
'models':I('<path d="M4 20h16"/><path d="M7 16v-4M12 16V8M17 16v-7"/><circle cx="17" cy="6" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>'),
'verify':I('<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/>'),
'grow':I('<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/><circle cx="18" cy="6" r="1.5" fill="#F2B65A" stroke="#F2B65A"/>'),
'mine':I('<path d="M3.5 7a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>'),
}
# (key, {ru,en,de}, [(ru,en,de,path|None)])
G=[
('solve',('Решить задачу','Solve a problem','Aufgabe lösen'),[
 ('Сформулировать проблему','Formulate the problem','Problem formulieren','/tasks/'),
 ('Определить цель','Define the goal','Ziel festlegen','/approach/#tx1'),
 ('Найти противоречие','Find the contradiction','Widerspruch finden','/methods/#m1'),
 ('Найти новые варианты решения','Find new solution options','Neue Lösungswege finden','/catalog/problems/find-technology/'),
 ('Подобрать метод','Choose a method','Methode wählen','/methods/'),
 ('Выбрать технологическую карту','Choose a technology map','Technologiekarte wählen',None),
 ('Найти новое применение технологии','Find a new use for a technology','Neue Anwendung finden','/#new-opportunities')]),
('skills',('Навыки и знания','Skills and knowledge','Fähigkeiten und Wissen'),[
 ('Каталог профессиональных навыков','Professional skills catalogue','Katalog der Fachkompetenzen','/catalog/'),
 ('Научные методы','Scientific methods','Wissenschaftliche Methoden','/methods/#m4'),
 ('Проверка мастерства','Mastery check','Kompetenzprüfung',None),
 ('Создать свой навык','Create your own skill','Eigene Fähigkeit erstellen',None),
 ('Мои навыки','My skills','Meine Fähigkeiten',None),
 ('Библиотека научных знаний','Library of scientific knowledge','Bibliothek des Fachwissens','/approach/#ms-h'),
 ('Карточки научных эффектов','Scientific effect cards','Karten wissenschaftlicher Effekte',None),
 ('Ошибки и закономерности','Errors and patterns','Fehler und Muster','/approach/#nz-h'),
 ('Неочевидные связи между знаниями','Non-obvious links between knowledge','Nicht offensichtliche Zusammenhänge',None),
 ('Научные идеи и их авторы','Scientific ideas and their authors','Wissenschaftliche Ideen und ihre Autoren','/approach/#giants')]),
('models',('Модели и инструменты','Models and tools','Modelle und Werkzeuge'),[
 ('Математические модели','Mathematical models','Mathematische Modelle','/methods/#m3'),
 ('Экономические модели','Economic models','Ökonomische Modelle','/approach/#tx5'),
 ('Оценка рыночного потенциала','Market potential estimate','Marktpotenzial abschätzen','/life-science/market-potential/'),
 ('Бюджет развития','Development budget','Entwicklungsbudget','/catalog/guides/milestone-budget/'),
 ('Экономика лицензии','Licence economics','Lizenzökonomie','/catalog/brands/licvera/calculator/'),
 ('Анализ чувствительности','Sensitivity analysis','Sensitivitätsanalyse',None),
 ('Сравнение альтернатив','Comparing alternatives','Alternativen vergleichen',None),
 ('Расчёт необходимых ресурсов','Resource estimate','Ressourcenbedarf berechnen','/mvp/#vekha'),
 ('Прогнозы и сценарии','Forecasts and scenarios','Prognosen und Szenarien',None)]),
('verify',('Проверить и доказать','Check and prove','Prüfen und belegen'),[
 ('Проверка научных утверждений','Checking scientific claims','Wissenschaftliche Aussagen prüfen','/mvp/kabinet/'),
 ('Проверка источников','Source check','Quellenprüfung','/catalog/methods/evidence-review/'),
 ('Проверка воспроизводимости','Reproducibility check','Reproduzierbarkeit prüfen','/catalog/evidence/reproducibility/'),
 ('Оценка готовности технологии','Technology readiness','Technologiereife bewerten','/catalog/development/readiness-levels/'),
 ('Проверка интеллектуальных прав','Intellectual property check','Schutzrechte prüfen','/catalog/development/rights-and-licenses/'),
 ('Регуляторные требования','Regulatory requirements','Regulatorische Anforderungen','/catalog/development/eaeu-registration/'),
 ('Оценка рисков','Risk assessment','Risikobewertung','/for/investors/'),
 ('Паспорт доказательств','Evidence passport','Nachweispass','/mvp/kabinet/#obrazec'),
 ('История изменений и проверок','History of changes and checks','Änderungs- und Prüfverlauf',None)]),
('grow',('Развитие и трансфер','Development and transfer','Entwicklung und Transfer'),[
 ('Развитие научной технологии','Developing a technology','Technologie entwickeln','/approach/#tx2'),
 ('Дорожная карта LSM','LSM roadmap','LSM-Roadmap','/mvp/lsm/'),
 ('Новые рынки и применения','New markets and uses','Neue Märkte und Anwendungen','/catalog/guides/market-potential/'),
 ('Международный трансфер технологий','International technology transfer','Internationaler Technologietransfer','/transfer/'),
 ('Права на результаты','Rights to results','Rechte an Ergebnissen','/catalog/development/rights-and-licenses/'),
 ('Лицензии и опционы','Licences and options','Lizenzen und Optionen','/catalog/brands/licvera/vitrina/'),
 ('Производство и внедрение','Production and deployment','Produktion und Einführung',None),
 ('План следующего этапа','Next-stage plan','Plan der nächsten Etappe','/catalog/guides/prepare-trial/'),
 ('Бюджет и сроки до результата','Budget and time to result','Budget und Zeit bis zum Ergebnis','/catalog/guides/milestone-budget/')]),
('mine',('Мои результаты','My results','Meine Ergebnisse'),[
 ('Мои проекты','My projects','Meine Projekte','/mvp/kabinet/'),
 ('Мои паспорта','My passports','Meine Pässe',None),
 ('Мои навыки','My skills','Meine Fähigkeiten',None),
 ('Мои расчёты','My calculations','Meine Berechnungen',None),
 ('История изменений','Change history','Änderungsverlauf',None),
 ('Следующие действия','Next steps','Nächste Schritte',None),
 ('Сохранённые материалы','Saved materials','Gespeicherte Materialien',None)]),
]
ROLES=[('founder',('Основатель','Founder','Gründer')),('investor',('Инвестор','Investor','Investor')),('expert',('Эксперт','Expert','Experte')),('researcher',('Исследователь','Researcher','Forscher')),('buyer',('Покупатель','Buyer','Käufer')),('licensee',('Лицензиат','Licensee','Lizenznehmer'))]
T={'ru':dict(nav='Навигатор',open='Открыть навигатор',close='Закрыть навигатор',collapse='Свернуть навигатор',expand='Развернуть навигатор',search='Какую задачу хотите решить?',slabel='Поиск по разделам',soon='скоро',empty='Ничего не найдено. Попробуйте другое слово.',role='Вид меню по роли',rnote='Меняет только порядок разделов, права не меняет.',contact='Связь — по приглашению',xclose='Закрыть'),
   'en':dict(nav='Navigator',open='Open navigator',close='Close navigator',collapse='Collapse navigator',expand='Expand navigator',search='Which problem do you want to solve?',slabel='Search sections',soon='soon',empty='Nothing found. Try another word.',role='Menu view by role',rnote='Changes only the order of sections, not access rights.',contact='Contact — by invitation',xclose='Close'),
   'de':dict(nav='Navigator',open='Navigator öffnen',close='Navigator schließen',collapse='Navigator einklappen',expand='Navigator ausklappen',search='Welche Aufgabe möchten Sie lösen?',slabel='Bereiche durchsuchen',soon='bald',empty='Nichts gefunden. Versuchen Sie ein anderes Wort.',role='Menüansicht nach Rolle',rnote='Ändert nur die Reihenfolge, nicht die Zugriffsrechte.',contact='Kontakt — auf Einladung',xclose='Schließen')}
LI={'ru':0,'en':1,'de':2}
def href(p,lang):
    if lang=='ru': return p
    base,_,h=p.partition('#'); h=('#'+h) if h else ''
    if lang=='de' and base in ('/','/for/'): return '/de'+base+h
    return '/en'+base+h
def build(lang,cur):
    t=T[lang];k=LI[lang];e=html.escape
    out=['<div class="nvs-back" id="nvs-back" hidden></div><aside class="nvs" id="nvside" aria-label="%s" data-lang="%s">'%(e(t['nav']),lang)]
    out.append('<div class="nvs-head"><a class="nvs-brand" href="%s" aria-label="Nocvela"><svg aria-hidden="true" focusable="false" class="nvs-mark" fill="none" stroke="#9AA6CF" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 24 24"><path d="M12 4L5 19h14Z"/><path d="M12 4l2 9 5 6"/><circle cx="12" cy="4" fill="#F2B65A" r="1.8" stroke="#F2B65A"/><circle cx="5" cy="19" fill="#F2B65A" r="1.8" stroke="#F2B65A"/><circle cx="19" cy="19" fill="#F2B65A" r="1.8" stroke="#F2B65A"/><circle cx="14" cy="13" fill="#F2B65A" r="1.5" stroke="#F2B65A"/></svg><span class="nvs-logo">NOCVELA</span></a><button type="button" class="nvs-x" id="nvs-x" aria-label="%s">%s</button></div>'%(href('/',lang),e(t['close']),e(t['xclose'])))
    out.append('<div class="nvs-search"><label class="nvs-sr" for="nvs-q">%s</label><input id="nvs-q" type="search" autocomplete="off" placeholder="%s"/></div>'%(e(t['slabel']),e(t['search'])))
    out.append('<p class="nvs-empty" id="nvs-empty" hidden>%s</p><ul class="nvs-groups" id="nvs-groups">'%e(t['empty']))
    for key,names,items in G:
        gid='nvg-'+key
        out.append('<li class="nvs-g" data-g="%s"><button type="button" class="nvs-gb" aria-expanded="false" aria-controls="%s"><span class="nvs-ic">%s</span><span class="nvs-gl">%s</span><span class="nvs-chev" aria-hidden="true"></span></button><ul class="nvs-items" id="%s" hidden>'%(key,gid,ICO[key],e(names[k]),gid))
        for it in items:
            lab=it[k]
            if it[3] is None:
                out.append('<li class="nvs-i nvs-soon"><span>%s</span> <span class="nvs-tag">%s</span></li>'%(e(lab),e(t['soon'])))
            else:
                h=href(it[3],lang); ac=' aria-current="page"' if h.split('#')[0]==cur and '#' not in h else ''
                out.append('<li class="nvs-i"><a href="%s"%s>%s</a></li>'%(h,ac,e(lab)))
        out.append('</ul></li>')
    out.append('</ul><div class="nvs-roles" role="group" aria-label="%s"><p class="nvs-rl">%s</p>'%(e(t['role']),e(t['role'])))
    for r,n in ROLES: out.append('<button type="button" class="nvs-chip" data-role="%s" aria-pressed="false">%s</button>'%(r,e(n[k])))
    out.append('<p class="nvs-rn">%s</p></div><p class="nvs-foot"><a href="%s">%s</a></p></aside>'%(e(t['rnote']),href('/invitation/',lang),e(t['contact'])))
    return ''.join(out)
OPEN={'ru':'Открыть навигатор','en':'Open navigator','de':'Navigator öffnen'}
n=0
for d,_,fs in os.walk(ROOT):
    for f in fs:
        if f!='index.html': continue
        p=os.path.join(d,f); rel='/'+os.path.relpath(d,ROOT).replace('\\','/')+'/'; rel=rel.replace('/./','/') if rel!='/./' else '/'
        if rel=='/./': rel='/'
        lang='en' if rel.startswith('/en/') else ('de' if rel.startswith('/de/') else 'ru')
        s=open(p,encoding='utf-8').read()
        if 'id="nvside"' in s: continue
        s=s.replace('<link href="/assets/theme.css" rel="stylesheet"/>','<link href="/assets/theme.css" rel="stylesheet"/><link href="/assets/nvmenu.css" rel="stylesheet"/>',1)
        btn='<button type="button" class="nvs-open" id="nvs-open" aria-controls="nvside" aria-expanded="false" aria-label="%s">'%OPEN[lang]+I('<path d="M4 6h16M4 12h16M4 18h16"/>')+'</button>'
        s=s.replace('<div class="nav"><a ','<div class="nav">'+btn+'<a ',1)
        s=re.sub(r'(<a class="skip" href="#main">[^<]*</a>)',lambda m:m.group(1)+build(lang,rel),s,count=1)
        s=s.replace('</body>','<script src="/assets/nvmenu.js"></script></body>',1)
        assert 'id="nvside"' in s and 'nvs-open' in s and 'nvmenu.css' in s, p
        open(p,'w',encoding='utf-8').write(s); n+=1
print('menu pages',n)
