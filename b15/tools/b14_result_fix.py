# b14 · 3 значения флагов (v0.2) + пересчёт «Результат»/«Надёжность» по правилам score.py для исправленных карточек.
import json,re,os
T=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(os.path.join(T,'cards_b14.json'),encoding='utf-8'))
C={c['vc']:c for c in json.load(open('/workspace/showcase/cards.json'))}
M=json.load(open('/workspace/showcase/mapping_internal.json')); inv={v:k for k,v in M.items()}
FIXED=sorted({x['id'] for x in json.load(open('/workspace/b15/crosscheck/fixes.json'))})
# правки отнесения строк справки к оси «Результат» (E = эффект и безопасность), те же, что в сверке флагов
OUT_E={'П-06':['ИИ-детекция ТЭЛА'],'П-14':['Письма о намерениях'],'П-19':['Оферта, правила'],'П-23':['Программа для ЭВМ'],'П-30':['Академические аналоги'],'П-45':['Письмо РСПП']}
IN_E={'П-01':['Готовность MVP']}
AS_NEG={'П-38':['Продукт не работает на реальных данных']}   # документ опровергает заявление
R5={'положительный':'положительный','частично положительный':'смешанный','смешанный':'смешанный','отрицательный':'отрицательный','нет данных':'нет данных'}
INDEP=r'независим|внешн|банк|реестр|ФИПС|рецензир|публикац'
def rel(cs):
    cs=[c for c in cs if c['label']]
    if not cs: return 'нет данных'
    docs=[c for c in cs if c['label'] in('doc','docl','neg')]
    if not docs: return 'низкая'
    ind=[c for c in docs if re.search(INDEP,c['meaning'],re.I) and not re.search(r'не независим|не сверен|не проверен',c['meaning'],re.I)]
    full=[c for c in docs if c['label'] in('doc','neg')]
    return 'высокая' if ind and full else 'средняя'
def result(ls):
    docs=[c for c in ls if c['label'] in('doc','docl')]; negs=[c for c in ls if c['label']=='neg']
    if negs and docs: return 'смешанный'
    if negs: return 'отрицательный'
    if docs: return R5['положительный' if not any(c['label'] in('word','nod','docl') for c in ls) else 'частично положительный']
    return 'нет данных'
hit=lambda pid,th,tab: any(th.startswith(x) for x in tab.get(pid,[]))
# причины опровержения (одна строка, обезличено)
WHY={
'П-05':('Документ опровергает заявленное число подключённых клиник.','A document refutes the stated number of connected clinics.','Ein Dokument widerlegt die angegebene Zahl angebundener Kliniken.'),
'П-07':('Документ опровергает заявление об отсутствии альтернатив методу.','A document refutes the claim that the method has no alternatives.','Ein Dokument widerlegt die Aussage, es gebe keine Alternativen zur Methode.'),
'П-20':('Документ опровергает заявление о продлениях договоров клиниками.','A document refutes the claim about clinics renewing their contracts.','Ein Dokument widerlegt die Aussage zu Vertragsverlängerungen durch Kliniken.'),
'П-28':('Публикация самой компании опровергает заявленную точность.','The company’s own publication refutes the stated accuracy.','Die eigene Veröffentlichung des Unternehmens widerlegt die angegebene Genauigkeit.'),
'П-38':('Стенограмма встречи опровергает заявление о работе продукта на реальных данных.','A meeting transcript refutes the claim that the product works on real data.','Ein Gesprächsprotokoll widerlegt die Aussage, das Produkt funktioniere mit realen Daten.'),
'П-39':('Документы опровергают заявления об отсутствии конкурентов и о финансовом прогнозе.','Documents refute the claims of no competitors and the financial forecast.','Dokumente widerlegen die Aussagen zu fehlender Konkurrenz und zur Finanzprognose.'),
'П-53':('Материалы проекта опровергают заявление о лечебном действии: прибор измеряет, а не лечит.','Project materials refute the claim of a treatment effect: the device measures, it does not treat.','Projektunterlagen widerlegen die Aussage einer Heilwirkung: Das Gerät misst, es behandelt nicht.'),
}
# флаги: «документ противоречит» → «есть документ» (опровергающий документ в той же зоне);
# П-07 и П-39: опровергнутые тезисы — о рынке и финансах, не о технике/клинике → зона по остальным строкам справки
NEGFLAG={('П-07','tech'):'word',('П-39','tech'):'word',('П-39','clin'):'word'}
log=[]
by={d['id']:d for d in D}
for d in D:
    for k,v in list(d['f5'].items()):
        if v=='neg':
            nv=NEGFLAG.get((d['id'],k),'doc'); d['f5'][k]=nv; log.append(dict(id=d['id'],field='f5.'+k,before='документ противоречит',after={'doc':'есть документ','word':'только слова'}[nv]))
    if d['id']=='П-38' and d['f5']['tech']=='neg': pass
TARGET=sorted(set(FIXED)|set(WHY))
for pid in TARGET:
    d=by[pid]; c=C[inv[pid]]; E=[]
    for r in c['claims']:
        if not r['label']: continue
        th=r['thesis']; inE=(r['cat'] in('eff','saf') and not hit(pid,th,OUT_E)) or hit(pid,th,IN_E)
        if inE:
            x=dict(r); 
            if hit(pid,th,AS_NEG): x['label']='neg'
            E.append(x)
    res=result(E); rl=rel(E)
    # опровержение в любой из 5 зон отражается в «Результате» (методика v0.2, п. о документах-опровержениях)
    if pid in WHY and res not in('отрицательный','смешанный'):
        zone_docs=[k for k,v in d['f5'].items() if v=='doc']
        res='смешанный' if (res=='смешанный' or any(x['label'] in('doc','docl') for x in E)) else 'отрицательный'
    for f,nv in (('res5',res),('rel3',rl)):
        if d[f]!=nv: log.append(dict(id=pid,field=f,before=d[f],after=nv))
        d[f]=nv
    if pid in WHY: d['why']=dict(zip(('ru','en','de'),WHY[pid]))
# следующий шаг по обновлённым флагам
EARLY=('Идея','Прототип','Исследование','Доклиника','Клиническая стадия')
for d in D:
    prio=['tech','clin','reg','ip','com'] if d['stage'] in EARLY else ['com','reg','tech','clin','ip']
    g=[k for k in prio if d['f5'][k]!='doc']; d['gap5']=g[0] if g else None
    assert all(v in('doc','word','nod') for v in d['f5'].values()),d['id']
json.dump(D,open(os.path.join(T,'cards_b14.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(log,open('/workspace/b15/crosscheck/fixes_round2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for x in log: print(x['id'],x['field'],x['before'],'→',x['after'])
print('changes',len(log),'recalculated cards',len(TARGET))
