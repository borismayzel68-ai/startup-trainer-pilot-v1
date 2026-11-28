# b14 фаза 2: меню §4.1, удаления (noindex-указатели), DE-указатели §5.1, «Предпринимай» на первых экранах.
import os,re,sys,html,json
R=sys.argv[1]; E=html.escape; log={}
def ex(p): return os.path.exists(os.path.join(R,p.strip('/'),'index.html')) if p!='/' else True
# ---------- 1. меню ----------
LSM=[('Дорожная карта LSM','LSM roadmap','LSM-Roadmap','/mvp/lsm/'),
 ('Пример одного актива','Example of one asset','Beispiel eines Assets','/example/'),
 ('Паспорт актива','Asset passport','Asset-Pass','/mvp/kabinet/'),
 ('Пути сделки: лицензия, пилот, продажа','Deal paths: licence, pilot, sale','Deal-Wege: Lizenz, Pilot, Verkauf','/transfer/'),
 ('Экономика лицензирования (расчёт на примере)','Licensing economics (worked example)','Lizenzökonomie (Rechenbeispiel)','/catalog/brands/licvera/calculator/')]
VIT=[('Витрина: паспорта технологий','Showcase: technology passports','Schaufenster: Technologiepässe','/showcase/'),
 ('Методика витрины','Showcase methodology','Methodik des Schaufensters','/showcase/method/')]
KN=[('Все знания по стадиям','All knowledge by stage','Wissen nach Phasen','/catalog/'),
 ('Создать · готовность технологии','Create · technology readiness','Schaffen · Technologiereife','/catalog/development/readiness-levels/'),
 ('Создать · права на результаты','Create · rights to results','Schaffen · Rechte an Ergebnissen','/catalog/development/rights-and-licenses/'),
 ('Создать · проверка источников','Create · source review','Schaffen · Quellenprüfung','/catalog/methods/evidence-review/'),
 ('Развить · воспроизводимость','Develop · reproducibility','Entwickeln · Reproduzierbarkeit','/catalog/evidence/reproducibility/'),
 ('Развить · спрос','Develop · demand','Entwickeln · Nachfrage','/catalog/guides/confirm-demand/'),
 ('Развить · рынок','Develop · market','Entwickeln · Markt','/catalog/guides/market-potential/'),
 ('Развить · регистрация ЕАЭС','Develop · EAEU registration','Entwickeln · EAWU-Registrierung','/catalog/development/eaeu-registration/'),
 ('Реализовать · бюджет вехи','Realise · milestone budget','Realisieren · Meilensteinbudget','/catalog/guides/milestone-budget/'),
 ('Реализовать · условия сделки','Realise · deal terms','Realisieren · Deal-Bedingungen','/catalog/questions/deal-control-terms/')]
ROLES=[('Основателям и учёным','Founders and scientists','Gründer und Forschende','/for/startups/'),
 ('Инвесторам и фондам','Investors and funds','Investoren und Fonds','/for/investors/'),
 ('Покупателям технологий и клиникам','Technology buyers and clinics','Technologiekäufer und Kliniken','/for/technology-buyers/'),
 ('Экспертам','Experts','Expertinnen und Experten','/for/experts/')]
PART=('Участие','Participation','Teilnahme','/invitation/')
GR=[('lsm',('Как работает LSM','How LSM works','So funktioniert LSM'),LSM),('vit',('Витрина технологий','Technology showcase','Technologie-Schaufenster'),VIT),('kn',('Знания по стадиям','Knowledge by stage','Wissen nach Phasen'),KN)]
LI={'ru':0,'en':1,'de':2}
def href(p,lang):
    if lang=='ru': return p,False
    if lang=='de' and ex('/de'+p): return '/de'+p,False
    return '/en'+p,(lang=='de')
def a(item,lang,cur,cls=''):
    h,en=href(item[3],lang); lab=E(item[LI[lang]])+(' <span class="nvs-tag">EN</span>' if en else '')
    ac=' aria-current="page"' if h==cur else ''; hl=' hreflang="en"' if en else ''
    return '<a href="%s"%s%s>%s%s</a>'%(h,hl,ac,lab,' (EN)' if en else '') if False else '<a href="%s"%s%s>%s</a>'%(h,hl,ac,(E(item[LI[lang]])+(' (EN)' if en else '')))
def menu(lang,cur):
    q='<ul class="nvs-quick">'+''.join('<li>%s</li>'%a(r,lang,cur) for r in ROLES)+'<li class="cta">%s</li></ul>'%a(PART,lang,cur)
    g=['<ul class="nvs-groups" id="nvs-groups">']
    for key,names,items in GR:
        gid='nvg-'+key; open_=any(href(i[3],lang)[0]==cur for i in items)
        g.append('<li class="nvs-g" data-g="%s"><button type="button" class="nvs-gb" aria-expanded="%s" aria-controls="%s"><span class="nvs-gl">%s</span><span class="nvs-chev" aria-hidden="true"></span></button><ul class="nvs-items" id="%s"%s>'%(key,'true' if open_ else 'false',gid,E(names[LI[lang]]),gid,'' if open_ else ' hidden'))
        for it in items: g.append('<li class="nvs-i">%s</li>'%a(it,lang,cur))
        g.append('</ul></li>')
    g.append('</ul>')
    return q,''.join(g)
# ---------- 2/3. указатели ----------
PTR={'/concept/':'/','/en/concept/':'/en/','/de/concept/':'/de/',
 '/for/publishers/':'/for/startups/','/en/for/publishers/':'/en/for/startups/',
 '/example/publishers/':'/example/','/en/example/publishers/':'/en/example/',
 '/de/for/':'/de/#roles','/de/for/licensees/':'/de/for/technology-buyers/','/de/routes/':'/de/transfer/','/de/catalog/brands/licvera/':'/de/transfer/'}
TXT={'ru':('Страница перенесена','Откройте новую страницу:'),'en':('This page has moved','Open the new page:'),'de':('Diese Seite wurde verschoben','Öffnen Sie die neue Seite:')}
def stub(lang,target):
    t=TXT[lang]; en=' (EN)' if lang=='de' and target.startswith('/en/') else ''
    return '<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="robots" content="noindex,follow"/><link rel="canonical" href="https://nocvela-preview-2026-b14.surge.sh%s"/><meta http-equiv="refresh" content="0; url=%s"/><title>%s · Nocvela</title><link href="/assets/theme.css" rel="stylesheet"/></head><body><main id="main" class="wrap" style="padding:40px 20px"><h1>%s</h1><p>%s <a href="%s"%s>%s%s</a></p></main><footer class="foot"><p>© 2026 Nocvela</p></footer></body></html>'%(lang,target,target,t[0],t[0],t[1],target,' hreflang="en"' if en else '',target,en)
# ---------- 4. «Предпринимай» ----------
REP={
 'for/startups/index.html':[('Ваш проект — до проверенного результата и раунда','Доведите проект до результата с документами и до раунда')],
 'en/for/startups/index.html':[('Your project — to a verified result and a funding round','Take your project to a documented result and a funding round')],
 'de/for/startups/index.html':[('Ihr Projekt — bis zu einem geprüften Ergebnis und zur nächsten Finanzierung','Bringen Sie Ihr Projekt zu einem belegten Ergebnis und zur nächsten Finanzierung')],
 'for/technology-buyers/index.html':[('Готовое решение — с проверкой и условиями','Выберите готовое решение — с документами и понятными условиями'),('Вы здесь, если есть производственная задача и нужно найти технологию под неё, а не листать каталог.','Вы здесь, если есть производственная задача: опишите её — и получите технологии под неё.')],
 'en/for/technology-buyers/index.html':[('A ready solution — checked, with clear terms','Choose a ready solution — with documents and clear terms'),('You are here if you have a production problem and need to find a technology for it, rather than browse a catalogue.','You are here if you have a production problem: describe it and get technologies that fit.')],
 'de/for/technology-buyers/index.html':[('Eine fertige Lösung — geprüft, mit klaren Bedingungen','Wählen Sie eine fertige Lösung — mit Dokumenten und klaren Bedingungen'),('Sie sind hier, wenn Sie eine Produktionsaufgabe haben und eine Technologie dafür finden müssen — und nicht den Katalog durchblättern.','Sie sind hier, wenn Sie eine Produktionsaufgabe haben: Beschreiben Sie sie und erhalten Sie passende Technologien.')],
 'for/investors/index.html':[('Ваша сделка — риск виден до решения','Увидьте риск сделки до решения')],
 'en/for/investors/index.html':[('Your deal — the risk is visible before you decide','See the deal risk before you decide')],
 'de/for/investors/index.html':[('Ihr Abschluss — das Risiko ist vor der Entscheidung sichtbar','Sehen Sie das Risiko des Abschlusses vor der Entscheidung')],
 'for/experts/index.html':[('Система предлагает, эксперт проверяет и подписывает. Решение принимает человек.','Получайте точные вопросы по проектам и подписывайте заключения в своей области.'),('Один согласованный вопрос по проекту в пределах вашей компетенции — без заключения «обо всём сразу».','Получайте один согласованный вопрос по проекту в пределах вашей компетенции.'),('Заключение подписывает назначенный эксперт; без него экспертного заключения нет.','Подпишите заключение — оно становится документом в паспорте актива.')],
 'en/for/experts/index.html':[('The system suggests, the expert checks and signs. A person makes the decision.','Receive precise questions on projects and sign conclusions in your field.'),('One agreed question on the project within your competence — no conclusion “about everything”.','Receive one agreed question on the project within your competence.')],
}
MOVED={'ru':'Как устроена работа: система предлагает черновик, эксперт подписывает заключение, решения принимают люди. Материалы — не инвестиционная и не медицинская рекомендация.',
 'en':'How the work is organised: the system drafts, the expert signs the conclusion, people make decisions. Materials are not investment or medical advice.',
 'de':'Arbeitsweise: Das System erstellt einen Entwurf, die Expertin oder der Experte unterzeichnet, Entscheidungen treffen Menschen. Die Materialien sind keine Anlage- oder medizinische Empfehlung.'}
n_menu=0; n_rep=0; miss=[]
for d,_,fs in os.walk(R):
    if 'index.html' not in fs: continue
    p=os.path.join(d,'index.html'); rel='/'+os.path.relpath(d,R).replace(os.sep,'/')+'/'; rel='/' if rel=='/./' else rel
    if rel in PTR: continue
    lang='en' if rel.startswith('/en/') else ('de' if rel.startswith('/de/') else 'ru')
    s=open(p,encoding='utf-8').read(); o=s
    if 'id="nvside"' in s:
        q,g=menu(lang,rel)
        s,k1=re.subn(r'<ul class="nvs-quick">.*?</ul>',lambda m:q,s,count=1,flags=re.S)
        i=s.find('<ul class="nvs-groups"'); j=s.find('<div class="nvs-roles"',i)
        if i>0 and j>0: s=s[:i]+g+s[j:]; n_menu+=1
        else: miss.append('menu '+rel)
    key=os.path.relpath(p,R).replace(os.sep,'/')
    for a_,b_ in REP.get(key,[]):
        for va in (a_,E(a_,quote=False)):
            if va in s: s=s.replace(va,b_,1); n_rep+=1; break
        else: miss.append('rep %s: %s'%(key,a_[:40]))
    if key in REP and '© 2026 Nocvela' in s and 'nv14-moved' not in s:
        s=s.replace('© 2026 Nocvela','<span class="nv14-moved" style="display:block;font-size:12px;opacity:.75;margin-bottom:6px">%s</span>© 2026 Nocvela'%E(MOVED[lang]),1)
    if s!=o: open(p,'w',encoding='utf-8').write(s)
n_ptr=0
for src,tgt in PTR.items():
    d=os.path.join(R,src.strip('/'))
    if not os.path.isdir(d): miss.append('ptr absent '+src); continue
    lang='en' if src.startswith('/en/') else ('de' if src.startswith('/de/') else 'ru')
    for f in os.listdir(d):
        if os.path.isdir(os.path.join(d,f)): pass
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(stub(lang,tgt)); n_ptr+=1
print(json.dumps(dict(menu_pages=n_menu,replacements=n_rep,pointers=n_ptr,miss=miss),ensure_ascii=False,indent=0))
