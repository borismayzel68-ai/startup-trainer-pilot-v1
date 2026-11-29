# b15 · методика v0.3: строгие «положительный» и «высокая». Пересмотр двух карточек, где прежняя метка не проходит новые условия.
import json,os
T=os.path.dirname(os.path.abspath(__file__)); p=os.path.join(T,'cards_b14.json')
D=json.load(open(p,encoding='utf-8')); by={d['id']:d for d in D}; log=[]
CH=[('П-41','res5','положительный','нет данных','v0.3: «положительный» требует документа не от разработчика с показателем и сравнением; опубликованный веб-кабинет этого не показывает'),
    ('П-28','rel3','высокая','средняя','v0.3: «высокая» требует данных независимо от разработчика; опровергающая публикация — самой компании')]
for pid,f,a,b,why in CH:
    assert by[pid][f]==a,(pid,f,by[pid][f]); by[pid][f]=b; log.append(dict(id=pid,field=f,before=a,after=b,why=why))
json.dump(D,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(log,open('/workspace/b15/crosscheck/fixes_v03.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('v03 changes',len(log))
