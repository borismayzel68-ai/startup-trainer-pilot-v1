"""Сборка 12: исправления по QA маршрутов (до EN-зеркала)."""
import sys, re, glob
root = sys.argv[1]
fx = {'/tasks/#problem': '/tasks/#tx1', '/tasks/#technology': '/tasks/#tx2', '/tasks/#expertise': '/tasks/#tx3'}
n = 0
for p in glob.glob(root + '/**/index.html', recursive=True):
    t = open(p, encoding='utf-8').read(); o = t
    for a, b in fx.items(): t = t.replace(f'href="{a}"', f'href="{b}"')
    if t != o: open(p, 'w', encoding='utf-8').write(t); n += 1
print('fix_b12: anchors fixed in', n, 'pages')
# Передача между инструментами — тот же порядок, что «Путь проекта» на главной:
# научный результат → LSM → паспорт → фонд / лицензия (LICVERA) → решение человека
def rep(rel, a, b):
    p = f'{root}/{rel}'; t = open(p, encoding='utf-8').read(); assert t.count(a) == 1, (rel, a); open(p, 'w', encoding='utf-8').write(t.replace(a, b))
rep('mvp/kabinet/index.html',
    '<h2>Дальше</h2><div class="actions"><a class="btn" href="/mvp/lsm/">Перейти к программе LSM</a><a class="btn ghost" href="/example/">Посмотреть общий путь</a></div>',
    '<h2>Дальше</h2><p>Паспорт — общий документ для следующего разговора: с фондом или инвестором о вехе, с покупателем — о лицензии. Решение принимает человек.</p>'
    '<div class="actions"><a class="btn" href="/mvp/#vekha">Показать паспорт глазами инвестора</a><a class="btn ghost" href="/catalog/brands/licvera/calculator/">Лицензия (LICVERA)</a><a class="btn ghost" href="/mvp/lsm/">Вернуться к программе LSM</a></div>')
rep('mvp/lsm/index.html',
    '<h2>Дальше</h2><div class="actions"><a class="btn" href="/mvp/standart/">Изучить результат LSM</a><a class="btn ghost" href="/mvp/kabinet/">Проверить основания</a></div>',
    '<h2>Дальше</h2><p>Результат программы сохраняется в паспорте актива; оттуда — разговор с фондом или о лицензии (LICVERA). Решение принимает человек.</p>'
    '<div class="actions"><a class="btn" href="/mvp/kabinet/">Сохранить основания в паспорте</a><a class="btn ghost" href="/mvp/standart/">Изучить результат LSM</a></div>')
print('fix_b12: handoffs kabinet→investor/LICVERA, LSM→passport')
# id="passport" занят старым виджетом шагов в site.js → блок «Паспорт актива» получает свой id
for p in glob.glob(root + '/**/index.html', recursive=True):
    t = open(p, encoding='utf-8').read(); o = t
    t = t.replace('class="band" id="passport"', 'class="band" id="asset-passport"').replace('href="/#passport"', 'href="/#asset-passport"')
    if t != o: open(p, 'w', encoding='utf-8').write(t)
# Исследователь — начало пути на главной (результат → LSM): даём прямой следующий шаг в LSM
rep('for/researchers/index.html', '<a class="btn ghost" href="/tasks/">Выбрать задачу',
    '<a class="btn ghost" href="/mvp/lsm/">Разобрать следующий шаг моего проекта</a><a class="btn ghost" href="/tasks/">Выбрать задачу')
# шапка на 390 px: переключатель языка + «Работа» + «Меню» в одну строку
css = '''
@media (max-width:480px){.nav{gap:6px;padding:8px 14px}.brand img{height:22px}.langsw{margin-left:0}.langsw a{padding:4px 5px}.workbtn,.menubtn{padding:8px 10px}}
'''
open(root + '/assets/theme.css', 'a', encoding='utf-8').write(css)
