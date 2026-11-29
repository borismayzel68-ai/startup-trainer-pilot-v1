# b13 P0 (11.11): убрать внутреннюю шкалу E0–E4 с публичных страниц; убрать обещания «Вход через Google» и
# сохранения ответов на сервере (в b13 этого нет); нейтральная формулировка «защищённый кабинет — по приглашению».
import os,re,sys,glob
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s): open(os.path.join(R,p),'w',encoding='utf-8').write(s)
LAB={'ru':{'2':'документ','1':'источник','0':'слова'},'en':{'2':'document','1':'source','0':'claim'},'de':{'2':'Dokument','1':'Quelle','0':'Aussage'}}
NEXT={'ru':('это переведёт главное утверждение с E2 на E3','это переведёт главное утверждение от документа разработчика к независимой проверке'),
      'en':('this moves the main claim from E2 to E3','this moves the main claim from a developer document to an independent check'),
      'de':('damit steigt die Hauptaussage von E2 auf E3','damit stützt sich die Hauptaussage nicht mehr nur auf ein Entwicklerdokument, sondern auf eine unabhängige Prüfung')}
LEG={'ru':'<details class="elegend"><summary>Как читать метки</summary><ul><li><b>слова</b> — заявление без документа</li><li><b>источник</b> — публичный источник о похожей технологии</li><li><b>документ</b> — документ по вашему образцу (протокол, отчёт)</li></ul><p class="muted">Метку ставит человек по документам.</p></details>',
     'en':'<details class="elegend"><summary>How to read the labels</summary><ul><li><b>claim</b> — a statement without a document</li><li><b>source</b> — a public source about a similar technology</li><li><b>document</b> — a document on your own sample (protocol, report)</li></ul><p class="muted">A person sets the label from documents.</p></details>',
     'de':'<details class="elegend"><summary>Wie die Markierungen zu lesen sind</summary><ul><li><b>Aussage</b> – eine Aussage ohne Dokument</li><li><b>Quelle</b> – eine öffentliche Quelle zu einer ähnlichen Technologie</li><li><b>Dokument</b> – ein Dokument zu Ihrem eigenen Muster (Protokoll, Bericht)</li></ul><p class="muted">Die Markierung setzt ein Mensch anhand der Dokumente.</p></details>'}
n=0
for lang,p in (('ru','index.html'),('en','en/index.html'),('de','de/index.html')):
    s=rd(p)
    for k,v in LAB[lang].items():
        a='<span class="lv lv%s">E%s</span>'%(k,k); assert a in s,(p,a); s=s.replace(a,'<span class="lv lv%s">%s</span>'%(k,v)); n+=1
    a,b=NEXT[lang]; assert a in s,(p,a); s=s.replace(a,b)
    s,c=re.subn(r'<details class="elegend">.*?</details>',LEG[lang],s,flags=re.S); assert c==1,p
    wr(p,s)
for p,a,b in (('methods/index.html','Паспорт актива и уровни доказательств E0–E4','Паспорт актива и уровни доказательств'),
              ('en/methods/index.html','Asset passport and evidence levels E0–E4','Asset passport and evidence levels')):
    s=rd(p); assert a in s; wr(p,s.replace(a,b))
# --- вход через Google / сохранение ответов ---
REP=[('Вход через Google по приглашению закрытого пилота.','Защищённый кабинет — по приглашению закрытого пилота. На сайте — открытый пример без персональных данных.'),
 ('<b>Результат:</b> Учётная запись участника','<b>Результат:</b> Приглашение в защищённый кабинет'),
 ('Сохранённые ответы с источниками','Ответы с источниками по каждому шагу'),
 ('Ответы сохраняются: можно остановиться и продолжить с того же шага. На любом шаге можно попросить помощь ИИ, в том числе платного навыка; черновик ИИ человек принимает или правит.','Открытый пример считается в браузере и ничего не сохраняет. Продолжение с того же шага и помощь ИИ предусмотрены в защищённом кабинете по приглашению; черновик ИИ человек принимает или правит.'),
 ('на данных и ничего не сохраняется; в кабинете пилота ответы хранятся у проекта.','и ничего не сохраняется; защищённый кабинет — по приглашению.'),
 ('вопросы, сохранённые ответы, помощь ИИ по желанию','вопрос — ответ — следующий шаг, с источниками'),
 ('Sign in with Google by invitation to the closed pilot.','Protected workspace — by invitation to the closed pilot. On the site — an open example without personal data.'),
 ('<b>Result:</b> A participant account','<b>Result:</b> An invitation to the protected workspace'),
 ('Saved answers with sources','Answers with sources at every step'),
 ('Answers are saved, so you can stop and continue from the same step. At any step you can ask for AI help, including a paid skill; a person accepts or edits the AI draft.','The open example is calculated in your browser and saves nothing. Continuing from the same step and AI help are provided in the protected workspace by invitation; a person accepts or edits the AI draft.'),
 ('on data and nothing is saved; in the pilot workspace answers are kept with the project.','and nothing is saved; the protected workspace is by invitation.'),
 ('questions, saved answers, optional AI help','question — answer — next step, with sources'),
 ('Anmeldung mit Google auf Einladung zum geschlossenen Pilotprojekt.','Geschützter Arbeitsbereich – auf Einladung zum geschlossenen Pilotprojekt. Auf der Website – ein offenes Beispiel ohne personenbezogene Daten.'),
 ('<b>Ergebnis:</b> Ein Teilnehmerkonto','<b>Ergebnis:</b> Eine Einladung in den geschützten Arbeitsbereich'),
 ('Gespeicherte Antworten mit Quellen','Antworten mit Quellen bei jedem Schritt'),
 ('Antworten werden gespeichert: Sie können jederzeit unterbrechen und beim selben Schritt weitermachen. Bei jedem Schritt können Sie KI-Hilfe anfordern, auch eine kostenpflichtige Fähigkeit; den Entwurf der KI übernimmt oder korrigiert ein Mensch.','Das offene Beispiel wird im Browser berechnet und speichert nichts. Fortsetzen beim selben Schritt und KI-Hilfe sind im geschützten Arbeitsbereich auf Einladung vorgesehen; den Entwurf der KI übernimmt oder korrigiert ein Mensch.')]
hits={}
for f in glob.glob(R+'/**/*.html',recursive=True)+glob.glob(R+'/*.txt'):
    s=open(f,encoding='utf-8').read(); o=s
    for a,b in REP:
        if a in s: hits[a]=hits.get(a,0)+s.count(a); s=s.replace(a,b)
    if s!=o: open(f,'w',encoding='utf-8').write(s)
REP2=('mit Daten berechnet und nichts gespeichert; im Arbeitsbereich des Pilotprojekts bleiben die Antworten beim Projekt.','berechnet und nichts gespeichert; der geschützte Arbeitsbereich ist auf Einladung.')
s=rd('de/index.html'); assert REP2[0] in s; wr('de/index.html',s.replace(*REP2)); hits['de-satz']=1
miss=[a for a,_ in REP if a not in hits]
print('P0 E-labels',n,'| replaced',sum(hits.values()),'| missing',miss)
