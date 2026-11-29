# b13_finish.py — завершение b13 (11.11.2026): фон-парусник (видео/кадр) в первом экране главной RU/EN/DE и /concept/,
# единое меню на телефоне, короткая подсказка поиска, фаза 2 единого стиля (CSS на всех страницах).
import os,re,sys,glob,shutil
R=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__))
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s): open(os.path.join(R,p),'w',encoding='utf-8').write(s)
os.makedirs(os.path.join(R,'assets/media'),exist_ok=True)
for f in os.listdir(os.path.join(H,'media')): shutil.copy(os.path.join(H,'media',f),os.path.join(R,'assets/media',f))
shutil.copy(os.path.join(H,'nvfinish.css'),os.path.join(R,'assets/nvfinish.css'))
SKY=('<div aria-hidden="true" class="nv-sky"><picture><source media="(max-width:899px)" srcset="/assets/media/nv-sail-800.webp" type="image/webp"/>'
 '<source srcset="/assets/media/nv-sail.webp" type="image/webp"/><img alt="" decoding="async" fetchpriority="high" height="900" src="/assets/media/nv-sail.jpg" width="1600"/></picture>'
 '<video loop="" muted="" playsinline="" poster="/assets/media/nv-sail.jpg" preload="none" data-webm="/assets/media/nv-sail.webm" data-mp4="/assets/media/nv-sail.mp4"></video></div>')
JS=('<script>(function(){var v=document.querySelector(".nv-sky video");if(!v)return;var m=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)");'
 'var c=navigator.connection;if((m&&m.matches)||(c&&c.saveData))return;'
 'function add(s,t){var e=document.createElement("source");e.src=v.getAttribute(s);e.type=t;v.appendChild(e);}add("data-webm","video/webm");add("data-mp4","video/mp4");'
 'v.muted=true;v.load();v.addEventListener("playing",function(){v.classList.add("on");});var p=v.play();if(p&&p.catch)p.catch(function(){});'
 'if(m&&m.addEventListener)m.addEventListener("change",function(e){if(e.matches){v.pause();v.classList.remove("on");}});})();</script>')
n_sky=0
for p in ('index.html','en/index.html','de/index.html'):
    s=rd(p); a='<section aria-labelledby="h1" class="hero" data-b11="">'; assert a in s,p
    s=s.replace(a,'<section aria-labelledby="h1" class="hero nv-skyhero" data-b11="">'+SKY,1).replace('</main>',JS+'</main>',1); wr(p,s); n_sky+=1
for p in ('concept/index.html','en/concept/index.html','de/concept/index.html'):
    s=rd(p); a='<section aria-labelledby="c1-h" class="vz" id="c-hero">'; assert a in s,p
    s=s.replace(a,'<section aria-labelledby="c1-h" class="vz nv-skyhero" id="c-hero">'+SKY,1).replace('</main>',JS+'</main>',1); wr(p,s); n_sky+=1
PH={'ru':'Поиск задачи или раздела','en':'Search a task or section','de':'Aufgabe oder Bereich suchen'}
n=0
for f in glob.glob(os.path.join(R,'**/*.html'),recursive=True):
    s=open(f,encoding='utf-8').read(); o=s
    if '</head>' in s and 'nvfinish.css' not in s: s=s.replace('</head>','<link href="/assets/nvfinish.css" rel="stylesheet"/></head>',1)
    m=re.search(r'<aside class="nvs" id="nvside" aria-label="[^"]*" data-lang="(\w+)">',s)
    if m:
        lang=m.group(1)
        s=re.sub(r'(<input id="nvs-q" type="search" autocomplete="off" placeholder=")[^"]*"',r'\g<1>%s"'%PH.get(lang,PH['en']),s,count=1)
        mm=re.search(r'<ul class="menu" id="menu">(.*?)</ul>',s,re.S)
        if mm and 'nvs-quick' not in s:
            s=s.replace('<p class="nvs-empty"','<ul class="nvs-quick">%s</ul><p class="nvs-empty"'%mm.group(1).replace(' aria-current="page"',''),1)
    if s!=o: open(f,'w',encoding='utf-8').write(s); n+=1
print('finish OK sky',n_sky,'pages touched',n)
