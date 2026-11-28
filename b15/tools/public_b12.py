"""Сборка 12: публичная чистка (правило 09.11) — до EN-зеркала.
1) панель «Работа»: убрать внутреннюю сетку 25 блоков и 17 станций, оставить нейтральный список инструментов среды;
2) /mvp/kabinet/, /mvp/lsm/: загрузка файлов отключена, предупреждение — над полями ввода;
3) llms*.txt: «Насвяжитесь …» → «Связь — по приглашению»."""
import sys, re, glob, os
root = sys.argv[1]
NEW = ('<p class="fcap">Методы и инструменты среды. Открытые учебные инструменты работают на вымышленных данных; расчёты идут в вашем браузере. Оплата на сайте не открыта.</p>'
 '<ul class="ftable">'
 '<li class="fcont"><h3>ИНСТРУМЕНТЫ</h3><ul class="frows">'
 '<li class="frow fhot">{IC16}<span class="fno">01</span><span class="fname">Программа LSM</span><span class="fpur">следующий шаг вашего проекта после нового результата</span><span class="flinks"><a href="/mvp/lsm/">Маршрут LSM</a></span></li>'
 '<li class="frow fhot">{IC12}<span class="fno">02</span><span class="fname">Паспорт актива</span><span class="fpur">что подтверждено по вашему объекту и чем</span><span class="flinks"><a href="/mvp/kabinet/">Учебный паспорт</a></span></li>'
 '<li class="frow fhot">{IC18}<span class="fno">03</span><span class="fname">Калькуляторы</span><span class="fpur">учебные расчёты для вашей задачи</span><span class="flinks"><a href="/catalog/brands/licvera/calculator/">Лицензия и опцион</a> · <a href="/life-science/market-potential/">Рынок</a> · <a href="/mvp/">Веха</a> · <a href="/catalog/brands/licvera/vitrina/">Витрина</a></span></li>'
 '</ul></li>'
 '<li class="fcont"><h3>ЗНАНИЯ</h3><ul class="frows">'
 '<li class="frow fhot">{IC20}<span class="fno">04</span><span class="fname">Каталог</span><span class="fpur">методы, источники и права</span><span class="flinks"><a href="/catalog/methods/evidence-review/">Источники</a> · <a href="/catalog/evidence/reproducibility/">Воспроизводимость</a> · <a href="/catalog/development/rights-and-licenses/">Права</a> · <a href="/catalog/">Весь каталог</a></span></li>'
 '<li class="frow"><span class="fno">05</span><span class="fname">Задачи</span><span class="fpur">с какой задачи начать</span><span class="flinks"><a href="/tasks/">Задачи</a></span></li>'
 '</ul></li></ul>'
 '<p class="fcap">Как устроена работа — на странице <a href="/approach/">подхода</a>. Цена, продавец и договор согласуются отдельно — <a href="/invitation/">как попасть в пилот</a>.</p>')
HEAD_END = '</div>'  # конец workpanel-head
def panel(t):
    s = t.find('<div aria-labelledby="workpanel-h"')
    if s < 0: return t, 0
    d = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', t[s:]):
        d += -1 if m.group(1) else 1
        if d == 0: e = s + m.end(); break
    blk = t[s:e]
    h = blk.find('<div class="workpanel-head">'); he = blk.find('</div>', h) + 6
    assert blk.endswith('</div></div>'), 'panel tail'
    ics = re.findall(r'<span aria-hidden="true" class="nv-ic">.*?</span>', blk[he:], re.S)
    assert len(ics) == 4, len(ics)  # строки 12, 16, 18, 20 исходной панели
    new = NEW.replace('{IC12}', ics[0]).replace('{IC16}', ics[1]).replace('{IC18}', ics[2]).replace('{IC20}', ics[3])
    nb = blk[:he] + new + '</div></div>'
    return t[:s] + nb + t[e:], 1
n = 0
for p in glob.glob(root + '/**/index.html', recursive=True):
    if '/en/' in p[len(root):]: continue
    t = open(p, encoding='utf-8').read(); t2, k = panel(t)
    if k: open(p, 'w', encoding='utf-8').write(t2); n += 1
print('public_b12: work panel neutralised in', n, 'pages')
def rep(rel, a, b):
    p = f'{root}/{rel}'; t = open(p, encoding='utf-8').read(); assert t.count(a) == 1, (rel, a[:60], t.count(a)); open(p, 'w', encoding='utf-8').write(t.replace(a, b))
LOAD_A = '<label class="sec btn" style="display:inline-block;background:transparent;color:var(--text);border:1px solid var(--line)">Загрузить файл<input accept=".json" hidden="" id="ld" type="file"/></label>'
LOAD_B = '<span class="muted" id="ld-off">Загрузка файлов отключена в открытой учебной версии.</span><input disabled="" id="ld" type="hidden"/>'
WARN = ('<p class="mvp-note" id="nodata-warn" role="note"><b>Только вымышленные данные.</b> Не вводите реальные материалы проекта, данные пациентов или финансовые модели. '
        'Всё считается в вашем браузере, на сервер ничего не отправляется. Загрузка файлов отключена в открытой учебной версии.</p>')
for rel in ('mvp/kabinet/index.html', 'mvp/lsm/index.html'): rep(rel, LOAD_A, LOAD_B)
rep('mvp/kabinet/index.html', '<div class="mvp-card noprint"><h3>Шаг 0.', WARN + '<div class="mvp-card noprint"><h3>Шаг 0.')
rep('mvp/lsm/index.html', '<div class="mvp-card noprint" id="terrcard">', WARN + '<div class="mvp-card noprint" id="terrcard">')
print('public_b12: file upload off + warning above inputs (kabinet, lsm)')
for p in glob.glob(root + '/llms*.txt'):
    t = open(p, encoding='utf-8').read(); o = t
    t = t.replace('Насвяжитесь с командой пилота — связь — по приглашению с темой', 'Связь — по приглашению. Если приглашение у вас есть, тема обращения —')
    t = t.replace('Насвяжитесь', 'Свяжитесь').replace('канал связи уточняется', 'связь — по приглашению')
    if t != o: open(p, 'w', encoding='utf-8').write(t); print('public_b12: contact wording fixed in', os.path.basename(p))
# в описании действий кнопки «Открыть учебный файл» больше нет
rep('mvp/kabinet/index.html', '<p>«Открыть учебный файл».</p>', '')
print('public_b12: «Открыть учебный файл» removed from kabinet help')
