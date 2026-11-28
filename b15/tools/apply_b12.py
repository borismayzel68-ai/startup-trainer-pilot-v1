#!/usr/bin/env python3
"""Сборка 12 (v4.9): правки RU поверх превью сборки 11. Запуск: apply_b12.py <preview_dir>"""
import os, re, sys, glob, shutil
R = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
def rd(p): return open(os.path.join(R, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(R, p), 'w', encoding='utf-8').write(s)
def sub1(s, old, new, p):
    if old not in s: raise SystemExit(f"anchor not found in {p}: {old[:80]}")
    return s.replace(old, new, 1)

shutil.copy(os.path.join(HERE, 'nocvela-mark-light.svg'), os.path.join(R, 'assets/logos/nocvela-mark-light.svg'))

# ---------- Rounds: убрать имя из адреса (страница-сирота) ----------
old = os.path.join(R, 'catalog/brands/rounds'); new = os.path.join(R, 'catalog/guides/funding-preparation')
if os.path.isdir(old):
    shutil.move(old, new)

# ---------- глобальные замены ----------
GLOBAL = [
 ("Версия v4.8 · 09.11.2026 · сборка 11 · превью для показа, не публикация", "Версия v4.9 · 10.11.2026 · сборка 12 · превью для показа, не публикация"),
 ("/catalog/brands/rounds/", "/catalog/guides/funding-preparation/"),
 ("Насвяжитесь с командой пилота — канал связи уточняется; тема обращения —", "Связь — по приглашению. Если приглашение у вас есть, тема обращения —"),
 ("Откроется письмо на канал связи уточняется с вашим выбором — без файлов и конфиденциальных данных.", "Связь — по приглашению: кнопка лишь готовит тему обращения с вашим выбором — без файлов и конфиденциальных данных, ничего не отправляется."),
 ("и отправьте на канал связи уточняется; тема обращения —", "и передайте её после приглашения (связь — по приглашению); тема обращения —"),
 ("Отправить: канал связи уточняется, тема", "Связь — по приглашению; тема"),
 ("Канал связи уточняется: адрес и порядок обращения будут опубликованы после утверждения получателя и условий обработки сведений.", "Связь — по приглашению. Адрес и порядок обращения появятся после утверждения получателя и условий обработки сведений."),
 (" Ответ — в течение 2 рабочих дней.", ""),
 ("; ответ — в течение 2 рабочих дней", ""),
 (" — наблюдаемая частота 95 %", ""),
 ("канал связи уточняется", "связь — по приглашению"),
]
for p in glob.glob(R + '/**/*', recursive=True):
    if not p.endswith(('.html', '.txt', '.js')) or '/fonts/' in p: continue
    s = open(p, encoding='utf-8').read(); o = s
    for a, b in GLOBAL: s = s.replace(a, b)
    if s != o: open(p, 'w', encoding='utf-8').write(s)
wr('robots.txt', "# Nocvela — превью сборки 12. Не для индексации.\nUser-agent: *\nDisallow: /\n")
wr('CNAME', "nocvela-preview-2026-b12.surge.sh\n")

# ---------- ГЛАВНАЯ ----------
p = 'index.html'; s = rd(p)
s = sub1(s, '<div>\n<p class="eyebrow">Наука · права · доказательства · следующий шаг</p>',
 '<div>\n<figure class="heromark"><img alt="Знак Nocvela" height="112" src="/assets/logos/nocvela-mark-light.svg" width="120"/><figcaption>Путеводная звезда научного актива</figcaption></figure>\n<p class="eyebrow">Наука · права · доказательства · следующий шаг</p>', p)
s = sub1(s, 'помогает изучать возможное практическое применение научным результатам, развивать технологии и готовить основания для их использования, лицензирования или продажи.',
 'помогает изучать практическое применение научных результатов, находить для них новые применения и покупателей, развивать технологии и готовить основания для использования, лицензирования или продажи.', p)
s = sub1(s, '<div class="actions"><a class="btn" href="/example/">Посмотреть путь актива</a> <a class="btn-quiet" href="/catalog/brands/lsm/">Развить проект</a> <a class="btn-quiet" href="/for/technology-buyers/">Найти технологию</a> <a class="btn-quiet" href="/for/researchers/">Найти применение результату</a></div>',
 '<div class="actions"><a class="btn" href="/mvp/lsm/">Разобрать следующий шаг моего проекта</a> <a class="btn-quiet" href="/mvp/#vekha">Посмотреть паспорт глазами инвестора</a> <a class="btn-quiet" href="/for/technology-buyers/">Найти технологию</a> <a class="btn-quiet" href="/for/researchers/">Найти применение результату</a></div>\n<p class="muted cta-note">Кнопки ведут к учебным инструментам в браузере: ничего не отправляется, личные данные не собираются.</p>', p)

PASSPORT = '''<section aria-labelledby="ap-h" class="band" id="passport"><div class="sec-head"><div><p class="eyebrow">Главная единица работы</p><h2 id="ap-h">Паспорт актива</h2></div><p class="muted">Собрали один раз — показываете инвестору, партнёру, покупателю. Паспорт обновляется после каждой проверки.</p></div>
<div class="apass"><p class="apass-top"><b>FlashDx-GBS</b> · экспресс-тест · <span class="fict">ВЫМЫШЛЕННЫЙ ПРИМЕР</span></p>
<ul class="aprows">
<li><span class="lv lv2">E2</span><p><b>«Тест реагирует на СГБ: 19 из 20 положительных образцов»</b><br/><span class="muted">Документ разработчика: учебный протокол серии 1. Одна серия, без отрицательных образцов.</span></p></li>
<li><span class="lv lv1">E1</span><p><b>«Принцип распознавания работает в похожих тестах»</b><br/><span class="muted">Публичные источники о похожей технологии — не о вашем образце.</span></p></li>
<li><span class="lv lv0">E0</span><p><b>«Лаборатории готовы покупать»</b><br/><span class="muted">Слова в переписке. Письма, заказа или условий нет.</span></p></li>
<li><span class="lv lvnd">нет данных</span><p><b>Предел обнаружения (LoD) и клиническая точность</b><br/><span class="muted">Не измерялись. Пустая строка видна, а не спрятана.</span></p></li>
<li><span class="lv lvbad">противоречие</span><p><b>«Бесприборный тест» ↔ «читается оптическим считывателем»</b><br/><span class="muted">Описание нельзя показывать как есть, пока команда не выберет одно.</span></p></li>
</ul>
<p class="apass-next"><b>Следующий шаг:</b> определить LoD на серии с отрицательными образцами в независимой лаборатории — это переведёт главное утверждение с E2 на E3. Вывод принимает человек.</p>
<details class="elegend"><summary>Что означают уровни E0–E4</summary><ul><li><b>E0</b> — заявление без документа</li><li><b>E1</b> — публичный источник о похожей технологии</li><li><b>E2</b> — документ по вашему образцу (протокол, отчёт)</li><li><b>E3</b> — независимая проверка или воспроизведение</li><li><b>E4</b> — подтверждено в реальных условиях применения и принято третьей стороной</li></ul><p class="muted">Рабочая шкала закрытого пилота. Уровень ставит человек по документам; система лишь предлагает.</p></details>
<p class="actions"><a class="btn ghost" href="/mvp/kabinet/#obrazec">Открыть полный учебный паспорт</a></p></div></section>
'''
s = sub1(s, '<section aria-labelledby="tx1" class="band"><h2 id="tx1">Что становится активом</h2>', PASSPORT + '<section aria-labelledby="tx1" class="band"><h2 id="tx1">Что становится активом</h2>', p)

NEWOPP = '''<section aria-labelledby="no-h" class="band" id="new-opportunities"><p class="eyebrow">Новая способность Nocvela</p><h2 id="no-h">Новые возможности для вашего результата</h2>
<p>Между научным результатом и его применением часто не хватает звена: доказательства, ясного назначения, права использования, исполнителя или покупателя. Nocvela помогает увидеть такие разрывы, предложить новые применения и проверить, есть ли за ними покупатель.</p>
<ul class="situ"><li><b>У вас статья или метод,</b> но непонятно, кому он нужен за пределами исходной задачи.</li><li><b>Технология работает в одной области</b> — а в соседней ей могут заплатить больше.</li><li><b>Покупатель ищет не технологию,</b> а способ решить свою производственную задачу.</li><li><b>У института десятки результатов</b> лежат без применения и без лицензии.</li></ul>
<ol class="flow nflow"><li>Исследование, технология или проблема</li><li>Поиск отсутствующих звеньев и неудовлетворённых потребностей</li><li>Новые применения, покупатели, варианты продукта</li><li>Доказательства · права · цена · себестоимость · спрос</li><li>Один недорогой опыт с реальным покупателем</li><li>Развитие или отказ</li></ol>
<p class="rule"><b>Новый рынок не считается найденным, пока нет внешних доказательств потребности.</b> Интересная идея системы — это гипотеза, а не рынок.</p>
<p class="muted">Всё сохраняется в том же паспорте актива. Статус: методическая возможность закрытого пилота, на реальных проектах ещё не проверена (E0 — цель, а не результат). Это не отдельная платформа и не автоматическая услуга.</p>
<p class="actions"><a class="btn ghost" href="/for/researchers/">Найти применение результату</a><a class="btn ghost" href="/catalog/guides/confirm-demand/">Как подтвердить спрос</a></p></section>
'''
PATH = '''<section aria-labelledby="tx2" class="band"><h2 id="tx2">Путь проекта</h2><ol class="flow hpath"><li>Научный результат</li><li><a href="/mvp/lsm/">LSM</a>: следующее доказательство</li><li><a href="/mvp/kabinet/#obrazec">Паспорт актива</a></li><li><a href="/for/funds/">Фонд</a> / <a href="/catalog/brands/licvera/">лицензия (LICVERA)</a></li><li>Решение человека</li></ol><p>На каждом шаге можно продолжить, изменить путь, отложить работу или остановиться.</p></section>'''
s = re.sub(r'<section aria-labelledby="tx2" class="band"><h2 id="tx2">Как меняется разработка</h2>.*?</section>', lambda m: PATH, s, count=1, flags=re.S)
s = sub1(s, '<section aria-labelledby="tx3" class="band">', NEWOPP + '<section aria-labelledby="tx3" class="band">', p)
ROLES = '''<ol class="rolelist"><li><a href="/for/researchers/">Исследователь</a> и <a href="/for/startups/">разработчик</a></li><li><a href="/for/funds/">Фонд</a> и <a href="/for/investors/">инвестор</a></li><li>Правообладатель и <a href="/for/technology-buyers/">покупатель технологии</a></li><li><a href="/for/publishers/">Издательство</a> и <a href="/for/scientific-organizations/">научный институт</a></li></ol>'''
s = sub1(s, '<p><a href="/for/">Выбрать свою роль</a> · научная организация', ROLES + '<p><a href="/for/">Выбрать свою роль</a> · научная организация', p)
NOT = '''<section aria-labelledby="nn-h" class="band"><h2 id="nn-h">Чем Nocvela не является</h2><ul class="notlist"><li><b>Не замена эксперта.</b> Система предлагает, эксперт проверяет и подписывает.</li><li><b>Не поиск сделок.</b> Мы не сводим стороны и не берём комиссию за знакомство.</li><li><b>Не автономное решение.</b> Решения принимают люди.</li><li><b>Не отдельная платформа.</b> Поиск новых возможностей — часть той же работы и того же паспорта актива.</li></ul></section>
'''
s = sub1(s, '<section aria-labelledby="in-h" class="band cta11">', NOT + '<section aria-labelledby="in-h" class="band cta11">', p)
s = re.sub(r'<p class="note">Чтобы запросить приглашение, напишите команде пилота — связь — по приглашению — с темой «Пилот — \[роль\]»: роль, тип разработки, ближайшая цель\. Файлы на первом шаге не прикладывайте\.</p>',
 '<p class="note">Связь — по приглашению. Если приглашение у вас есть, укажите тему «Пилот — [роль]»: роль, тип разработки, ближайшая цель. Файлы на первом шаге не прикладывайте.</p>', s)
# марки LSM / LICVERA на карточках инструментов
LSMM = '<img alt="LSM" class="toolmark" height="154" src="/assets/logos/lsm.png" width="600"/>'
LICM = '<img alt="LICVERA" class="toolmark" height="179" src="/assets/logos/licvera.png" width="600"/>'
s = s.replace('<h3><a href="/catalog/brands/licvera/calculator/">Калькулятор лицензии</a></h3>', LICM + '<h3><a href="/catalog/brands/licvera/calculator/">Калькулятор лицензии</a></h3>', 1)
s = s.replace('<h3><a href="/catalog/brands/licvera/calculator/#cmp-h">Лицензия или опцион</a></h3>', LICM + '<h3><a href="/catalog/brands/licvera/calculator/#cmp-h">Лицензия или опцион</a></h3>', 1)
s = s.replace('<h3><a href="/mvp/lsm/">Маршрут LSM</a></h3>', LSMM + '<h3><a href="/mvp/lsm/">Маршрут LSM</a></h3>', 1)
assert s.count('class="toolmark"') == 3
wr(p, s)

# ---------- РОЛИ ----------
ROLE = {
 'scientific-organizations': ('Ваша разработка — до лицензии и применения', 'возможности коммерческого применения портфеля исследований'),
 'startups': ('Ваш проект — до проверенной гипотезы и раунда', 'новая гипотеза продукта, покупателя и рынка'),
 'funds': ('Ваша сделка — с понятным риском', 'возможности роста стоимости и цена проверки ключевого риска'),
 'investors': ('Ваша сделка — с понятным риском', 'возможности роста стоимости и цена проверки ключевого риска'),
 'publishers': ('Ваш метод — в работе у других', 'законные способы создавать прикладную ценность из научной информации'),
 'technology-buyers': ('Готовое решение — с проверкой и условиями', 'новый способ решить собственную задачу'),
 'researchers': ('Ваш результат — до применения за пределами исходной задачи', 'неочевидные применения научного результата'),
}
for slug, (sub, line) in ROLE.items():
    p = f'for/{slug}/index.html'; s = rd(p)
    s = re.sub(r'(<h1[^>]*>.*?</h1>)', lambda m: m.group(1) + f'<p class="rolesub">{sub}</p>', s, count=1, flags=re.S)
    s = re.sub(r'(<p class="lead">.*?</p>)', lambda m: m.group(1) + f'<aside class="newopp"><p><b>Что даёт поиск новых возможностей:</b> {line}.</p><p class="muted">Методическая возможность закрытого пилота; новый рынок не считается найденным без внешних доказательств потребности. <a href="/#new-opportunities">Как это устроено</a></p></aside>', s, count=1, flags=re.S)
    wr(p, s)

# /for/ — порядок аудиторий: разработчик/исследователь → фонд → покупатель → издательство/институт
p = 'for/index.html'; s = rd(p)
cards = re.findall(r'<li class="card">.*?</li>\n', s, flags=re.S)
def card(name): return next(c for c in cards if f'<h3>{name}</h3>' in c)
order = ['Исследователь', 'Основатель', 'Фонд', 'Инвестор', 'Покупатель технологии', 'Издатель', 'Научная организация']
block = ''.join(cards)
s = s.replace(block, ''.join(card(n) for n in order), 1)
s = s.replace('Приглашённый эксперт выполняет согласованную работу по договору.', 'Приглашённый эксперт выполняет согласованную работу по договору; поиск новых возможностей помогает увидеть новые области применения его метода.', 1)
wr(p, s)

# ---------- ПОДХОД: цепь новой пользы + научные источники методов (ChatGPT, 13IlXCH9 п.2) ----------
p = 'approach/index.html'; s = rd(p)
APP = '''<section aria-labelledby="nc-h"><h2 id="nc-h">Как ищем новую пользу</h2><ol class="flow"><li>Исходная технология или задача</li><li>Незакрытая потребность и те, кто сегодня не покупает</li><li>2–3 возможных новых применения</li><li>Проверка полезности, цены, издержек и прав</li><li>Следующий опыт</li><li>Решение человека</li></ol><p class="muted">Это методика работы людей с системой, а не автоматический поиск рынков. Статус: проверяется в закрытом пилоте.</p></section>
<section aria-labelledby="ms-h"><h2 id="ms-h">Откуда берутся наши методы</h2><p>В работе с научно-технологическими задачами полезны исследования из теории решений, экономики информации, теории контрактов и оптимизации. Мы используем применимые идеи как инструменты постановки вопросов и проектирования проверок. Научная награда автора не заменяет проверку конкретного вывода.</p>
<ul class="grid lau">
<li class="card"><p class="muted">Решение буксует из-за неопределённости</p><h3>Ограниченная рациональность</h3><p>Герберт Саймон — премия по экономике памяти Нобеля, 1978. Применение: определить, какой информации достаточно для следующего действия.</p><p class="muted">Статус: методическая основа. <a href="https://www.nobelprize.org/prizes/economic-sciences/1978/summary/" rel="noopener">Источник: nobelprize.org</a></p></li>
<li class="card"><p class="muted">Покупатель не может сам оценить разработку</p><h3>Асимметрия информации</h3><p>Джордж Акерлоф, Майкл Спенс, Джозеф Стиглиц — премия 2001. Применение: паспорт происхождения утверждений, доказательств и ограничений.</p><p class="muted">Статус: методическая основа. <a href="https://www.nobelprize.org/prizes/economic-sciences/2001/summary/" rel="noopener">Источник: nobelprize.org</a></p></li>
<li class="card"><p class="muted">Стороны по-разному понимают права и стимулы</p><h3>Теория контрактов</h3><p>Оливер Харт, Бенгт Хольмстрём — премия 2016. Применение: вопросы к условиям партнёрства и распределению обязанностей.</p><p class="muted">Статус: вопросы, не юридическое заключение. <a href="https://www.nobelprize.org/prizes/economic-sciences/2016/summary/" rel="noopener">Источник: nobelprize.org</a></p></li>
<li class="card"><p class="muted">Задач больше, чем ресурса</p><h3>Оптимальное распределение ресурсов</h3><p>Леонид Канторович (вместе с Тьяллингом Купмансом) — премия 1975. Применение: какая работа даёт больший полезный эффект при реальных ограничениях.</p><p class="muted">Статус: методическая основа, алгоритм в пилоте не реализован. <a href="https://www.nobelprize.org/prizes/economic-sciences/1975/summary/" rel="noopener">Источник: nobelprize.org</a></p></li>
</ul>
<p class="note">Научный источник подтверждает существование метода. Полезность конкретного решения нужно подтвердить отдельно. Лауреаты и их организации не связаны с Nocvela и не одобряли её работу.</p></section>
'''
s = sub1(s, '<section aria-labelledby="tx2" class=""><h2 id="tx2">Строим программу развития</h2>', APP + '<section aria-labelledby="tx2" class=""><h2 id="tx2">Строим программу развития</h2>', p)
wr(p, s)

# ---------- КАТАЛОГ (ChatGPT п.3) ----------
p = 'catalog/index.html'; s = rd(p)
s = sub1(s, '<section aria-labelledby="tx-h"><h2 id="tx-h">С чего начать</h2>',
 '<section aria-labelledby="ct-h"><h2 id="ct-h">Выберите не имя учёного, а решаемую задачу</h2><p>Начните с ситуации: доказать полезность, уменьшить неопределённость для покупателя, выбрать следующий опыт, согласовать стимулы или найти недостающий ресурс. Каталог показывает применимые методы, границы их использования и нужную человеческую проверку. Наличие метода в каталоге не означает, что он уже работает как автоматическая услуга.</p></section><section aria-labelledby="tx-h"><h2 id="tx-h">С чего начать</h2>', p)
wr(p, s)

# ---------- ПРИМЕР (ChatGPT п.4) ----------
p = 'example/index.html'; s = rd(p)
EX = '''<section aria-labelledby="ml-h" class="thought"><h2 id="ml-h">Найдите недостающее звено</h2><p>В учебном примере есть исходный результат, но не всё нужное для его использования подтверждено. Вот как в этом же примере выявляется главный пробел:</p><ol class="flow"><li>Исходное утверждение: «помогает соблюдать режим приёма»</li><li>Источник: описание прототипа командой</li><li>Недостающее: работа при смене режима</li><li>Следующий опыт: доработка и повторная проверка</li><li>Решение человека: доработка, изменение назначения или остановка</li></ol><p><span class="fict">УЧЕБНАЯ ГИПОТЕЗА</span> Пересмотр применения: если ограничение при смене режима не устраняется, сценарий может смениться на применение только при постоянном режиме — это новая гипотеза, её снова проверяют.</p><p class="muted">Это статическое пояснение учебного примера, а не программная функция.</p></section>
'''
s = sub1(s, '<h2 id="tx8">', EX + '<h2 id="tx8">', p)
wr(p, s)

# ---------- CSS ----------
CSS = '''
/* b12 */
.heromark{margin:0 0 14px;display:flex;flex-direction:column;align-items:flex-start;gap:6px}
.heromark img{width:clamp(72px,14vw,120px);height:auto}
.heromark figcaption{font-family:var(--ff-h);font-size:.82rem;letter-spacing:.08em;text-transform:uppercase;color:var(--acc)}
.cta-note{font-size:.85rem;margin:-6px 0 12px}
.apass{border:1px solid var(--line2);border-radius:var(--r);padding:20px;background:linear-gradient(160deg,rgba(28,48,104,.6),rgba(10,20,50,.8))}
.apass-top{margin:0 0 10px}
.aprows{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.aprows li{display:grid;grid-template-columns:auto minmax(0,1fr);gap:12px;align-items:start;border-top:1px solid var(--line);padding-top:10px}
.aprows p{margin:0}
.lv{display:inline-block;min-width:3.2em;text-align:center;font-weight:700;font-size:.8rem;border-radius:8px;padding:3px 7px;border:1px solid currentColor;white-space:nowrap}
.lv0{color:var(--muted)}.lv1{color:var(--warn)}.lv2{color:var(--ok)}.lvnd{color:var(--none)}.lvbad{color:var(--bad)}
.apass-next{margin:14px 0 8px}
.elegend summary{cursor:pointer;color:var(--acc)}
.elegend ul{margin:8px 0}
.situ{list-style:none;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}
.situ li{border:1px solid var(--line);border-radius:var(--r2);padding:14px}
.rule{border-left:3px solid var(--acc);padding-left:12px}
.rolelist{padding-left:1.3em}.rolelist li{margin:4px 0}
.notlist{padding-left:1.2em}.notlist li{margin:6px 0}
.rolesub{font-family:var(--ff-h);font-size:1.15rem;color:var(--acc);margin:-4px 0 10px}
.newopp{border:1px solid var(--line2);border-radius:var(--r2);padding:12px 14px;margin:12px 0 18px}
.newopp p{margin:4px 0}
.toolmark{height:22px;width:auto;align-self:flex-start;margin-top:4px}
.lau .card h3{margin:4px 0}
.langsw{display:inline-flex;gap:2px;margin-left:8px;align-items:center}
.langsw a{font-size:.8rem;font-weight:700;padding:4px 7px;border-radius:8px;color:var(--muted);text-decoration:none;border:1px solid transparent}
.langsw a[aria-current="true"]{color:var(--text);border-color:var(--line2)}
@media (max-width:480px){.aprows li{grid-template-columns:minmax(0,1fr)}.lv{justify-self:start}}
'''
p = 'assets/theme.css'; s = rd(p)
if '/* b12 */' not in s: wr(p, s + CSS)
print("apply_b12: OK")
