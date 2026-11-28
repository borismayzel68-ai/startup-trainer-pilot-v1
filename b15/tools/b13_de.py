# b13_de.py — deutsche Rollenseiten (b13, 11.11.2026): /de/for/startups|investors|technology-buyers|licensees/, /de/mvp/lsm/, /de/catalog/, /de/catalog/brands/licvera/.
# Vorlage /de/for/ (Kopf, Menü, Fuß auf Deutsch, noindex). Kurzfassung auf Deutsch, ausführliche Fassung auf Englisch verlinkt.
import os,re,sys,glob
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    fp=os.path.join(R,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
XF=re.search(r'<aside aria-labelledby="vzx-h" class="vz vz-xfer" id="vz-transfer">.*?</aside>',rd('de/index.html'),re.S).group(0)
def chain(items,cls='c6'): return '<ol class="vz-chain %s">'%cls+''.join('<li><b>%s</b><span class="vz-d">%s</span></li>'%x for x in items)+'</ol>'
def fields(items): return '<dl class="vz-fields">'+''.join('<div><dt>%s</dt><dd>%s</dd></div>'%x for x in items)+'</dl>'
def acts(links): return '<p class="actions">'+''.join('<a class="btn%s" href="%s">%s</a>'%(' ghost' if i else '',u,t) for i,(t,u) in enumerate(links))+'</p>'
def sec(i,h,body,sub=''): return '<section aria-labelledby="%s-h" class="vz" id="%s"><h2 class="vz-h" id="%s-h">%s</h2>%s%s</section>'%(i,i,i,h,('<p class="vz-sub">%s</p>'%sub) if sub else '',body)
EN='<p class="note">Ausführliche Fassung und Werkzeuge auf Englisch: <a href="%s">%s</a>.</p>'
P={}
P['for/startups']=dict(t='Für Gründer — Nocvela',d='Gründer: das Asset bis zur geplanten Anwendung entwickeln.',crumb=('Für wen','/de/for/'),
 h1='Für Gründer: das Asset bis zur geplanten Anwendung entwickeln',sub='Ihr Projekt — bis zu einem geprüften Ergebnis und zur nächsten Finanzierung',
 lead='Verbinden Sie die Technologie mit prüfbaren Grundlagen und dem nächsten Meilenstein.',
 body=sec('de-f1','Vom wissenschaftlichen Ergebnis zur nächsten prüfbaren Phase',chain([('Wissenschaftliches Ergebnis','was gemessen ist und was es bestätigt'),('Projektpass','Produkttyp, Land, Phase, Geld'),('LSM-Roadmap','Phasen, Fristen, Budget, Risiken'),('Prüfbarer Meilenstein','ein Ergebnis, das ein Risiko beseitigt'),('Neuer Nachweis','ein Dokument, keine Worte'),('Aktualisiertes Asset','Pass und Route neu berechnet')])+'<p class="vz-note">↺ Jedes neue Ergebnis kehrt in die Roadmap zurück: Plan, Fristen und Budget werden neu berechnet und die nächste Phase neu gewählt.</p>','Eine LSM-Roadmap statt verstreuter Dokumente: was zu tun ist, wann, was es kostet, welche Risiken bestehen und was zu belegen ist.')
  +'<div class="vz-card" style="margin-top:16px"><span class="vz-k">Was Sie erhalten</span><h3>Eine Roadmap und einen Asset-Pass</h3><p>Phasen bis zum Markt, zur Lizenz oder zum Verkauf · das nächste prüfbare Ergebnis · eine Abbruchbedingung · was Sie einem Investor und einem Käufer auf Ihre Einladung zeigen.</p></div>'
  +'<p class="vz-note"><b>Beispiel.</b> Weder Wertsteigerung noch Käuferinteresse werden versprochen: Gründe dafür entstehen erst nach Prüfungen.</p>',
 links=[('LSM-Roadmap','/de/mvp/lsm/'),('Für Investoren','/de/for/investors/'),('Für Käufer','/de/for/technology-buyers/')],en='/en/for/startups/')
P['for/investors']=dict(t='Für Investoren — Nocvela',d='Investoren: Grundlagen für die nächste Investition.',crumb=('Für wen','/de/for/'),
 h1='Für Investoren: Grundlagen für die nächste Investition',sub='Ihr Abschluss — mit klarem Blick auf das Risiko',
 lead='Bewerten Sie das Projekt über seine Anwendung, Ressourcen und Beteiligungsbedingungen.',
 body=sec('de-i1','Welches Risiko die nächste Phase beseitigt und was sie kostet',
  '<div class="vz-card"><span class="vz-k">Karte der nächsten Phase · <span class="vz-tag acc">Beispiel</span></span><h3>FlashDx-GBS</h3>'+fields([('Jetzt','19 von 20 positiven Proben in Charge 1 · Rechte an der Methode nicht geklärt'),('Phase','Nachweisgrenze: eine Charge mit negativen Proben in einem unabhängigen Labor'),('Wie viel','30 Mio. RUB — bedingt, Beispiel'),('Frist','12 Monate — bedingt, Beispiel'),('Beseitigtes Risiko','unbekannte Nachweisgrenze: „19 von 20“ ist die Häufigkeit in einer Charge, keine klinische Sensitivität'),('Was erreicht werden muss','ein Protokoll eines unabhängigen Labors gegen ein vorab festgelegtes Kriterium'),('Möglicher Käufer','klinische Labore — Beispiel; Nachfrage nicht bestätigt, Interesse ist keine Verpflichtung'),('Wer entscheidet','der Investor und das Team — anhand von Dokumenten'),('Wenn es gelingt','die Aussage stützt sich auf eine unabhängige Prüfung; Pass und Roadmap werden neu berechnet; es gibt eine Grundlage, die nächste Phase zu besprechen'),('Wenn es scheitert','die Abbruchbedingung greift: Verluste bleiben auf die Phase begrenzt; Verwendungszweck oder Technologie werden vor weiteren Investitionen überdacht')])+'</div>',
  'Beispiel FlashDx-GBS. Alle Zahlen sind bedingt. Keine Anlageberatung.')
  +'<p class="vz-note"><b>Beispiel.</b> Es werden weder Erfolgsaussichten noch eine Wertsteigerung gezeigt: dafür wären vergleichbare historische Daten nötig. Entscheidungen treffen Menschen.</p>',
 links=[('Asset-Pass (EN)','/en/mvp/kabinet/#obrazec'),('Für Gründer','/de/for/startups/'),('Konzeptentwurf','/de/concept/')],en='/en/for/investors/')
P['for/technology-buyers']=dict(t='Für Käufer von Technologien — Nocvela',d='Käufer: eine Technologie für Ihre Aufgabe.',crumb=('Für wen','/de/for/'),
 h1='Für Käufer: eine Technologie für Ihre Aufgabe',sub='Eine fertige Lösung — geprüft, mit klaren Bedingungen',
 lead='Beginnen Sie damit, was sich in Ihrem Prozess oder Produkt ändern soll.',
 body=sec('de-b1','Zuerst Ihre Aufgabe — dann die Technologie',chain([('Ihre Aufgabe','was sich ändern soll und wie stark'),('Abnahmekriterien','wie gemessen wird und ab welchem Wert Sie abnehmen'),('Vergleich der Optionen','Kandidaten gegen Ihre Kriterien'),('Prüfung in Ihrem Prozess','eine eigene Phase mit Ihrem Kriterium'),('Rechte und Bedingungen','Lizenz, Option, Gebiet'),('Mögliche Verhandlungen','nur mit Zustimmung des Rechteinhabers')]),'Die Antwort bestimmt Kriterien, Vergleich und Bedingungen.')
  +'<div class="vz-card" style="margin-top:16px"><span class="vz-k">Nachweiskarte · <span class="vz-tag acc">Beispiel</span> FlashDx-GBS</span>'+fields([('Angabe','„gerätefreier Test“'),('Quelle','Projektbeschreibung'),('Bestätigung','Widerspruch in den Projektunterlagen — ein optisches Lesegerät'),('Grenze','Rechte an der Methode nicht geklärt; die Prüfung in Ihrem Prozess ist eine eigene Phase')])+'</div>'
  +'<p class="vz-note"><b>Beispiel.</b> Eine Technologiebeschreibung ist keine Nutzungserlaubnis; Kontakt zum Rechteinhaber nur mit Zustimmung.</p>',
 links=[('Für Lizenznehmer','/de/for/licensees/'),('LICVERA','/de/catalog/brands/licvera/'),('Katalog','/de/catalog/')],en='/en/for/technology-buyers/')
P['for/licensees']=dict(t='Für Lizenznehmer — Nocvela',d='Lizenznehmer: Rechte und Bedingungen vor den Verhandlungen.',crumb=('Für wen','/de/for/'),
 h1='Für Lizenznehmer: eine Technologie für Ihre Aufgabe',sub='Rechte und Bedingungen — vor den Verhandlungen',
 lead='Finden Sie eine Technologie für Ihre Produktionsaufgabe, prüfen Sie die Rechte und vergleichen Sie Lizenz- oder Optionsbedingungen.',
 body='<ul class="b13-acts"><li class="b13-act"><h3><a href="/de/for/technology-buyers/">Technologie für die Aufgabe</a></h3><p>Ein Käufer sucht keine Technologie, sondern einen Weg, seine Aufgabe zu lösen.</p></li><li class="b13-act"><h3><a href="/en/catalog/development/rights-and-licenses/">Rechte und Gebiet (EN)</a></h3><p>Wessen Rechte, in welchem Gebiet und mit welchen Grenzen.</p></li><li class="b13-act"><h3><a href="/de/catalog/brands/licvera/">Lizenz oder Option</a></h3><p>Übersicht der Bedingungen und Rechner: Vorauszahlung, Lizenzgebühren, Meilensteine.</p></li><li class="b13-act"><h3><a href="/de/transfer/">Einführung in einem anderen Land</a></h3><p>Route des internationalen Transfers — Entwicklungsrichtung, Zugang auf Einladung.</p></li></ul>',
 links=[('Lizenzrechner (EN)','/en/catalog/brands/licvera/calculator/'),('Für Käufer','/de/for/technology-buyers/')],en='/en/for/licensees/',tail='<p class="note">Kontakt — auf Einladung.</p>')
P['mvp/lsm']=dict(t='LSM-Roadmap — Nocvela',d='LSM-Roadmap: was nach einem neuen Ergebnis zu tun ist.',crumb=('LSM','/de/mvp/lsm/'),
 h1='LSM-Roadmap: was nach einem neuen Ergebnis zu tun ist',sub='Life Science Manager · Roadmap',
 lead='Vergleichen Sie Entwicklungsoptionen eines Projekts und sehen Sie, was sich nach einer Prüfung ändern soll. Das Beispiel führt keine Forschung durch, benennt keine realen Ausführenden und bestätigt keine Produktreife.',
 body=sec('de-l1','Sieben Schritte — eine Karte: Phasen, Fristen, Budget',chain([('0 · Gebiet','Regeln und Verfahren'),('1 · Projektpass','Produkttyp, Phase, Geld'),('2 · Markt','jede Zahl mit Quelle'),('3 · Szenarien','ungünstig und günstig'),('4 · Phasen','Monate, Budget, Quelle'),('5 · Zehn LSM-Fragen','Zusammenfassung für eine Entscheidung')])+'<p class="vz-note">Schritt 6 · Fähigkeiten: was zum Meilenstein hinzuzufügen ist. Alles wird in Ihrem Browser berechnet; eine Zahl ohne Quelle ist als „Ihre Worte“ markiert.</p>','Von oben nach unten ausfüllen.')
  +'<div class="vz-card" style="margin-top:16px"><span class="vz-k">Modellkarte</span>'+fields([('Eingaben','Gebiet, Produkttyp, Phasen (Zeit, Geld, Quelle), Markt'),('Berechnung','Zeit und Geld je Phase, Szenarien, das nächste prüfbare Ergebnis'),('Ergebnis','eine Roadmap zum Markt und eine Abbruchbedingung'),('Annahmen','Zahlen ohne Quelle sind „Ihre Worte“; das System erfindet keine Erfolgsquoten')])+'</div>'
  +'<p class="vz-note"><b>So lesen Sie das Ergebnis.</b> Geld ist an ein Ergebnis gebunden, das ein bestimmtes Risiko beseitigt. Eine Phase ist erst abgeschlossen, wenn ein reales Ergebnis vorliegt und geprüft ist. LSM ist ein Arbeitsprogramm, keine Ergebnisgarantie.</p>',
 links=[('Roadmap öffnen (EN)','/en/mvp/lsm/'),('Für Gründer','/de/for/startups/')],en='/en/mvp/lsm/')
P['catalog']=dict(t='Katalog — Nocvela',d='Wissen und Werkzeuge für die Entwicklung eines Assets.',crumb=None,
 h1='Wissen und Werkzeuge für die Entwicklung eines Assets',sub='',
 lead='Hier finden Sie Fragen und Ansätze, die helfen, ein wissenschaftliches oder technisches Ergebnis zu entwickeln. Wählen Sie Material für Ihre nächste Aufgabe, statt den ganzen Katalog durchzugehen.',
 body=sec('de-c1','Aufgabe wählen — der Katalog schlägt eine Methode vor und zeigt das Ergebnis',chain([('Ihre Aufgabe','was jetzt zu lösen ist'),('Methode oder Modell','ein passender Ansatz und seine Grenzen'),('Prüfung durch Menschen','Quellen, Rechte, Sicherheit'),('Ergebnis','eine Karte mit Schluss und Grenzen')],'c4'),'Die Methode wird für die Aufgabe gewählt; ein Mensch prüft immer das Ergebnis. Eine Methode im Katalog ist kein automatischer Dienst.')
  +sec('de-c2','Richtungen','<ul class="vz-grid">'+''.join('<li class="vz-card"><h4><a href="%s">%s</a></h4><p>%s</p></li>'%x for x in [('/en/catalog/#tx1','Fragen zu Käufer, Abschluss und Nachfrage (EN)','Interesse oder Zahlungsbereitschaft, Marktbedingungen.'),('/en/catalog/guides/prepare-trial/','Schritt-für-Schritt-Aufgaben (EN)','Prüfung, Meilensteinbudget, Finanzierung.'),('/en/catalog/problems/find-technology/','Wissenschaftliche und technische Aufgaben (EN)','Technologie finden, Eigenschaft prüfen.'),('/en/catalog/evidence/reproducibility/','Nachweisprüfung (EN)','Reproduzierbarkeit und Grenzen.'),('/en/catalog/development/readiness-levels/','Entwicklung der Forschung (EN)','Reife, Rechte, Registrierung.'),('/de/catalog/brands/licvera/','LICVERA','Lizenz und Option als Modellschätzung.')])+'</ul>'),
 links=[('Methoden (EN)','/en/methods/'),('LSM-Roadmap','/de/mvp/lsm/')],en='/en/catalog/',noxf=True)
P['catalog/brands/licvera']=dict(t='LICVERA — Nocvela',d='LICVERA: von der anwendbaren Technologie zu den Bedingungen ihrer Nutzung.',crumb=('Katalog','/de/catalog/'),
 h1='LICVERA: von der anwendbaren Technologie zu den Bedingungen ihrer Nutzung',sub='',
 lead='LICVERA bereitet Technologien und Rechte für die kommerzielle Nutzung vor: berechnet Lizenzen und Optionen. Es verbindet die Aufgabe des Käufers mit der Anwendbarkeit der Entwicklung und den Bedingungen eines möglichen Abschlusses. Es ist kein bestätigter Markt fertiger Angebote.',
 body='<aside class="note"><strong>Worauf Sie achten sollten.</strong> Eine Lizenz schafft ein Nutzungsrecht im Rahmen des Vertrags, bestätigt aber für sich weder die technische Eignung der Technologie noch ihren kommerziellen Wert.</aside>'
  +'<ul class="vz-grid" style="margin-top:16px"><li class="vz-card"><h4>Für den Rechteinhaber</h4><p>Bestimmen Sie, was genau angeboten werden kann: eine Methode, eine Technologie, Dokumentation oder ein Nutzungsrecht. Klären Sie die Verfügungsgrundlage, das zulässige Anwendungsfeld und die Nachweise des Nutzens. Mögliche Einnahmen sind eine vereinbarte Bezahlung für Entwicklung oder Rechte. Eine Karte allein schafft keine Nachfrage.</p></li><li class="vz-card"><h4>Für den Käufer</h4><p>Beginnen Sie mit dem benötigten Ergebnis und der besten verfügbaren Alternative. Vergleichen Sie die Technologie nach Eignung, Prüfkosten, Einführung und Nutzungsbeschränkungen. Der Nutzen kann in Ihrem Produkt oder Ihren Kosten entstehen, nicht im Erwerb der Lizenz selbst.</p></li><li class="vz-card"><h4>Entscheidungen und Ausführung</h4><p>Das System analysiert Optionen und bereitet Grundlagen vor. Menschen führen Prüfungen durch, vereinbaren Gegenstand und Bedingungen des Vertrags, unterzeichnen und zahlen.</p></li></ul>',
 links=[('Rechner (EN)','/en/catalog/brands/licvera/calculator/'),('Beispielkarten (EN)','/en/catalog/brands/licvera/vitrina/'),('Für Käufer','/de/for/technology-buyers/')],en='/en/catalog/brands/licvera/')
T=rd('de/for/index.html'); hi=T.index('<main'); he=T.index('</main>')+7
for path,d in P.items():
    head=T[:hi]; tail=T[he:]; u='/'+path+'/'
    head=re.sub(r'<title>.*?</title>','<title>%s</title>'%d['t'],head,count=1,flags=re.S)
    head=re.sub(r'<meta content="[^"]*" name="description"/>','<meta content="%s" name="description"/>'%d['d'],head,count=1)
    head=re.sub(r'<link href="[^"]*" rel="canonical"/>','<link href="https://first.nocvela.ru/de%s" rel="canonical"/>'%u,head,count=1)
    head=re.sub(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]*"/>)+',''.join('<link rel="alternate" hreflang="%s" href="https://first.nocvela.ru%s"/>'%(l,x) for l,x in (('ru',u),('en','/en'+u),('de','/de'+u),('x-default',u))),head,count=1)
    assert 'noindex' in head
    sw='<span class="langsw" role="group" aria-label="Sprache">'+''.join('<a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a>'%(x,l,l,l,' aria-current="true"' if l=='de' else '',l.upper()) for l,x in (('ru',u),('en','/en'+u),('de','/de'+u)))+'</span>'
    head,c=re.subn(r'<span class="langsw".*?</span>',sw,head,count=1,flags=re.S); assert c==1
    head=head.replace(' aria-current="page"','')
    cr='<a href="/de/">Startseite</a>'+((' / <a href="%s">%s</a>'%(d['crumb'][1],d['crumb'][0])) if d['crumb'] and d['crumb'][1]!='/de'+u else '')
    m=('<main id="main" tabindex="-1"><nav aria-label="Navigationspfad" class="crumbs">%s</nav><h1>%s</h1>%s<p class="lead">%s</p>%s%s%s%s%s</main>'%(cr,d['h1'],('<p class="rolesub">%s</p>'%d['sub']) if d['sub'] else '',d['lead'],d['body'],'' if d.get('noxf') else XF,acts(d['links']),EN%(d['en'],d['en']),d.get('tail','')))
    wr('de'+u+'index.html',head+m+tail)
NEW=['/'+p+'/' for p in P]
# Verweise: DE-Seiten → neue DE-Seiten; RU/EN-Sprachumschalter → DE-Zwilling
n=0
for f in glob.glob(os.path.join(R,'**/*.html'),recursive=True):
    rel=os.path.relpath(f,R).replace(os.sep,'/'); s=open(f,encoding='utf-8').read(); o=s
    if rel.startswith('de/'):
        for u in NEW: s=s.replace('href="/en%s"'%u,'href="/de%s"'%u)
    else:
        base='/'+(rel[3:] if rel.startswith('en/') else rel)[:-10]
        if base in NEW:
            s=re.sub(r'(<span class="langsw".*?<a href=")/de/(" hreflang="de")',r'\g<1>/de%s\2'%base,s,count=1,flags=re.S)
            a='<link rel="alternate" hreflang="x-default"'
            if 'hreflang="de" href="https://first.nocvela.ru/de%s"'%base not in s and a in s: s=s.replace(a,'<link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de%s"/>'%base+a,1)
    if s!=o: open(f,'w',encoding='utf-8').write(s); n+=1
js=rd('assets/lang.js'); a="DE=['/','/for/','/concept/','/routes/','/transfer/'"; assert a in js
wr('assets/lang.js',js.replace(a,a+''.join(",'%s'"%u for u in NEW),1))
print('DE OK',len(P),'pages; files relinked',n)
