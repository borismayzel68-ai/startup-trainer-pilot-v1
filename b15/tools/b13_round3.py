# -*- coding: utf-8 -*-
# b13 · раунд 3 (18.11.2026): LSM как непрерывный цикл; «Если приглашения нет»; DE-ссылки на EN — на DE-страницу или с пометкой (EN).
import os,re,sys,glob
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s): open(os.path.join(R,p),'w',encoding='utf-8').write(s)
# ---------- 1. LSM: заголовок и вводный абзац про непрерывное сопровождение по всему циклу ----------
LSM={
 'mvp/lsm/index.html':('Дорожная карта LSM: что делать после нового результата',
   'Дорожная карта LSM: непрерывное сопровождение актива — от цели до пересмотра стратегии и стоимости',
   'LSM ведёт актив весь цикл: цель → новые применения → программа и вехи → результат → пересмотр стратегии и стоимости — и снова к следующей цели. Ниже — демонстрация на условном проекте: она не выполняет исследования, не назначает реальных исполнителей и не подтверждает готовность продукта.'),
 'catalog/brands/lsm/index.html':('LSM: управляемый путь развития медицинского актива',
   'LSM: непрерывное сопровождение медицинского актива на всём цикле развития',
   'LSM ведёт биотехнологический или медицинский проект по циклу: цель → новые применения → программа и вехи → результат → пересмотр стратегии и стоимости — и снова к следующей цели. Его задача — управлять развитием актива до нужного применения, а не составить разовый отчёт.'),
 'en/mvp/lsm/index.html':('LSM roadmap: what to do after a new result',
   'LSM roadmap: continuous guidance of an asset — from the goal to a review of strategy and value',
   'LSM guides an asset through the whole cycle: goal → new applications → programme and milestones → result → review of strategy and value — and on to the next goal. Below is a demo on a sample project: it does not carry out research, appoint real performers or confirm product readiness.'),
 'en/catalog/brands/lsm/index.html':('LSM: a managed development path for a medical asset',
   'LSM: continuous guidance of a medical asset across the whole development cycle',
   'LSM guides a biotech or medical project through the cycle: goal → new applications → programme and milestones → result → review of strategy and value — and on to the next goal. Its job is to manage the asset’s development up to the intended use, not to produce a one-off report.'),
 'de/mvp/lsm/index.html':('LSM-Roadmap: was nach einem neuen Ergebnis zu tun ist',
   'LSM-Roadmap: kontinuierliche Begleitung eines Assets – vom Ziel bis zur Überprüfung von Strategie und Wert',
   'LSM begleitet ein Asset durch den ganzen Zyklus: Ziel → neue Anwendungen → Programm und Meilensteine → Ergebnis → Überprüfung von Strategie und Wert – und weiter zum nächsten Ziel. Unten ein Beispiel an einem angenommenen Projekt: Es führt keine Forschung durch, benennt keine realen Ausführenden und bestätigt keine Produktreife.'),
}
for p,(old,h1,lead) in LSM.items():
    s=rd(p); assert '<h1>%s</h1>'%old in s,p
    s=s.replace(old,h1)
    i=s.index('<h1>'); j=s.index('<p class="lead">',i); k=s.index('</p>',j)
    assert j-i<400,p
    s=s[:j]+'<p class="lead">'+lead+s[k:]
    s=re.sub(r'(<meta content=")[^"]*(" name="description"/>)',lambda m:m.group(1)+lead.split(' Ниже')[0].split(' Below')[0].split(' Unten')[0].split(' Его задача')[0].split(' Its job')[0]+m.group(2),s,count=1)
    wr(p,s)
for p in ('llms.txt','llms-full.txt'):
    if os.path.exists(os.path.join(R,p)):
        s=rd(p)
        for q,(old,h1,_) in LSM.items(): s=s.replace(old,h1)
        wr(p,s)
# ---------- 2. /invitation/: нейтральный шаг «Если приглашения нет» (без адреса и формы) ----------
NI={'invitation/index.html':('Если приглашения нет','Пока можно без приглашения: выбрать свою роль и посмотреть, что она получает, или открыть пример на условном активе.',[('Выбрать роль','/for/'),('Открыть пример','/mvp/kabinet/#obrazec')]),
    'en/invitation/index.html':('If you have no invitation','Without an invitation you can already choose your role and see what it gets, or open the example on a sample asset.',[('Choose your role','/en/for/'),('Open the example','/en/mvp/kabinet/#obrazec')]),
    'de/invitation/index.html':('Wenn Sie keine Einladung haben','Auch ohne Einladung können Sie Ihre Rolle wählen und sehen, was sie bekommt, oder das Beispiel an einem angenommenen Asset öffnen.',[('Rolle wählen','/de/for/'),('Beispiel öffnen (EN)','/en/mvp/kabinet/#obrazec')])}
for p,(h,txt,links) in NI.items():
    s=rd(p); a='<p class="nvm-callout" id="contact-note">'; assert a in s and 'id="no-invite"' not in s,p
    blk='<h2 id="no-invite">%s</h2>\n<p>%s</p>\n<p class="actions">%s</p>\n'%(h,txt,' '.join('<a class="btn-quiet" href="%s">%s →</a>'%(u,l) for l,u in links))
    wr(p,s.replace(a,blk+a,1))
# ---------- 3. DE-страницы: ссылки на /en/ → DE-страница, если есть; иначе пометка (EN) ----------
SPECIAL={'catalog/brands/lsm/':'mvp/lsm/'}
st={'repointed':0,'labelled':0,'already':0}
AR=re.compile(r'<a\b([^>]*?)href="/en/([^"#]*)(#[^"]*)?"([^>]*)>(.*?)</a>',re.S)
def de_exists(rest):
    return os.path.exists(os.path.join(R,'de',rest,'index.html')) if rest.endswith('/') or rest=='' else False
def fix(m):
    a1,rest,frag,a2,inner=m.group(1),m.group(2),m.group(3) or '',m.group(4),m.group(5)
    attrs=a1+a2
    if 'data-lang' in attrs: return m.group(0)
    tgt=SPECIAL.get(rest,rest)
    if de_exists(tgt):
        st['repointed']+=1
        if tgt!=rest: frag=''
        return '<a%shref="/de/%s%s"%s>%s</a>'%(a1,tgt,frag,a2,inner)
    txt=re.sub(r'<[^>]+>','',inner)
    if '(EN)' in txt or '(EN)' in attrs: st['already']+=1; return m.group(0)
    st['labelled']+=1
    if 'hreflang' not in attrs: a2=a2+' hreflang="en"'
    if not txt.strip():
        if 'aria-label="' in attrs:
            a1=re.sub(r'aria-label="([^"]*)"',r'aria-label="\1 (EN)"',a1); a2=re.sub(r'aria-label="([^"]*)"',r'aria-label="\1 (EN)"',a2)
        return '<a%shref="/en/%s%s"%s>%s</a>'%(a1,rest,frag,a2,inner)
    lab='<span class="nvm-en"> (EN)</span>'
    mm=re.search(r'\s*→\s*$',inner)
    inner=inner[:mm.start()]+lab+inner[mm.start():] if mm else inner+lab
    return '<a%shref="/en/%s%s"%s>%s</a>'%(a1,rest,frag,a2,inner)
for f in glob.glob(R+'/de/**/index.html',recursive=True):
    s=open(f,encoding='utf-8').read(); n=AR.sub(fix,s)
    if n!=s: open(f,'w',encoding='utf-8').write(n)
# проверка: на DE-страницах не осталось ссылок на /en/ без пометки (кроме переключателя языка)
bad=[]
for f in glob.glob(R+'/de/**/index.html',recursive=True):
    for m in AR.finditer(open(f,encoding='utf-8').read()):
        at=m.group(1)+m.group(4)
        if 'data-lang' in at: continue
        if '(EN)' not in re.sub(r'<[^>]+>','',m.group(5)) and '(EN)' not in at: bad.append((f,m.group(2)))
assert not bad,bad[:5]
print('OK b13_round3',st)
