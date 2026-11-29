"""Сборка 12 · правки по аудиту 10.11 (qa/audit_full_2026-11-10.md, топ-10 пп. 1–9 и 10 частично).
Запуск последним шагом (после roles_kabinet_b12.py). RU и EN обрабатываются своими словарями.
Не трогает: «Не поиск сделок. Мы не сводим стороны», строку о товарных знаках в подвале, адрес для связи (вопросы Борису)."""
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(__file__))
from auditfix_snip import *
root = sys.argv[1]
from auditfix_b12_pages import DE_PAGES  # страницы с немецкой версией; остальные ссылки DE ведут на /de/
hits = {}
def R(t, pairs, tag):
    for a, b in pairs:
        n = t.count(a)
        if n: t = t.replace(a, b); hits[(tag, a)] = hits.get((tag, a), 0) + n
        else: hits.setdefault((tag, a), 0)
    return t

# ---------- 1. «гипотеза» → «допущение» / «требует подтверждения» ----------
HYP_RU = [
 ('запланировано / гипотеза (не факт)', 'запланировано / допущение (не факт)'),
 ('(гипотеза редакции, не результат опроса)', '(допущение редакции, не результат опроса)'),
 ('Ваш проект — до проверенной гипотезы и раунда', 'Ваш проект — до проверенного результата и раунда'),
 ('новая гипотеза продукта, покупателя и рынка.', 'новые варианты продукта, покупателя и рынка — каждый требует подтверждения.'),
 ('Промышленное применение — гипотеза', 'Промышленное применение — требует подтверждения'),
 ('и уточнённая гипотеза,', 'и уточнённый вопрос исследования,'),
 ('чтобы проверить инвестиционную гипотезу', 'чтобы проверить инвестиционные допущения'),
 ('Один актив: от гипотезы до решения о применении', 'Один актив: от идеи до решения о применении'),
 ('От научной гипотезы к применению', 'От научного результата к применению'),
 ('если данные противоречат гипотезе', 'если данные противоречат допущению'),
 ('сформулировать новую гипотезу', 'сформулировать новое предположение'),
 ('основание для гипотезы, а не', 'основание для предположения, а не'),
 ('Отделите гипотезу будущего покупателя', 'Отделите предположение о будущем покупателе'),
 (' Гипотеза; связь с Nocvela не утверждена.', ''),
 ('которые противоречат гипотезе, а не только поддерживают её', 'которые противоречат вашему предположению, а не только поддерживают его'),
 ('Интересная идея системы — это гипотеза, а не рынок.', 'Интересная идея системы требует подтверждения: это ещё не рынок.'),
 ('менять гипотезу или остановиться', 'менять допущение или остановиться'),
 ('изменить гипотезу или остановиться', 'изменить допущение или остановиться'),
 ('ГИПОТЕЗА ПРИМЕРА', 'ДОПУЩЕНИЕ ПРИМЕРА'),
 ('это новая гипотеза, её снова проверяют', 'это новое допущение, его снова проверяют'),
 ('Пересмотреть гипотезу', 'Пересмотреть допущение'),
 ('Гипотеза: производитель', 'Допущение: производитель'), ('Гипотеза: тот же', 'Допущение: тот же'),
 ('Возможная выгода — гипотеза', 'Возможная выгода — допущение'),
 ('программа и инвестиционная гипотеза пересматриваются', 'программа и инвестиционные допущения пересматриваются'),
 ('помечается гипотезой', 'помечается как допущение'),
 ('оценка основателя · ГИПОТЕЗА', 'оценка основателя · ДОПУЩЕНИЕ'), ('"ГИПОТЕЗА")', '"ДОПУЩЕНИЕ")'),
 ('<span class="lab h">ГИПОТЕЗА</span>', '<span class="lab h">ДОПУЩЕНИЕ</span>'), ('оценки основателя · ГИПОТЕЗА</span>', 'оценки основателя · ДОПУЩЕНИЕ</span>'), ('Есть оценки основателя · ГИПОТЕЗА.', 'Есть оценки основателя · ДОПУЩЕНИЕ.'),
 ('она будет помечена как ваша гипотеза', 'она будет помечена как ваше допущение'),
 ('Клиническая гипотеза:', 'Клинический вопрос:'),
 ('"ГИПОТЕЗА","h"', '"ДОПУЩЕНИЕ","h"'), ('есть только заявления или гипотезы', 'есть только заявления или допущения'),
 ('гипотез и пробелов', 'допущений и пробелов'), ('изменение гипотезы.', 'изменение допущения.'),
 ('**Возможная выгода — гипотеза**', '**Возможная выгода — допущение**'), ('Гипотеза: ', 'Допущение: '), ('ASSUME=/ГИПОТЕЗ|', 'ASSUME=/'),
]
HYP_EN = [
 ('planned / hypothesis (not a fact)', 'planned / assumption (not a fact)'),
 ('(an editorial hypothesis, not a survey result)', '(an editorial assumption, not a survey result)'),
 ('Your project — to a tested hypothesis and a funding round', 'Your project — to a verified result and a funding round'),
 ('a new hypothesis of product, buyer and market.', 'new options for product, buyer and market, each to be confirmed.'),
 ('Industrial application — a hypothesis', 'Industrial application — to be confirmed'),
 ('a refined hypothesis', 'a refined research question'),
 ('to check the investment hypothesis', 'to check the investment assumptions'),
 ('One asset: from hypothesis to a decision on use', 'One asset: from an idea to a decision on use'),
 ('From a scientific hypothesis to use', 'From a scientific result to use'),
 ('if the data contradict the hypothesis', 'if the data contradict the assumption'),
 ('formulate a new hypothesis', 'formulate a new assumption'),
 ('a basis for a hypothesis, not proof', 'a basis for an assumption, not proof'),
 ('Separate the hypothesis of a future buyer', 'Separate assumptions about a future buyer'),
 (' A hypothesis; the link with Nocvela has not been approved.', ''),
 ('contradicts the hypothesis, not only information that supports it', 'contradicts your assumption, not only information that supports it'),
 ('An interesting idea from the system is a hypothesis, not a market.', 'An interesting idea from the system needs confirmation: it is not yet a market.'),
 ('change the hypothesis or stop', 'change the assumption or stop'),
 ('SAMPLE HYPOTHESIS', 'SAMPLE ASSUMPTION'),
 ('this is a new hypothesis and it is checked again', 'this is a new assumption and it is checked again'),
 ('Revise the hypothesis', 'Revise the assumption'),
 ('Hypothesis: a maker', 'Assumption: a maker'), ('Hypothesis: the same', 'Assumption: the same'),
 ('Possible benefit — a hypothesis', 'Possible benefit — an assumption'),
 ('the investment hypothesis are revisited', 'the investment assumptions are revisited'),
 ('is marked as a hypothesis', 'is marked as an assumption'),
 ("founder's estimate · HYPOTHESIS", "founder's estimate · ASSUMPTION"), ('"HYPOTHESIS")', '"ASSUMPTION")'),
 ('<span class="lab h">HYPOTHESIS</span>', '<span class="lab h">ASSUMPTION</span>'), ("founder\\'s estimates · HYPOTHESIS</span>", "founder\\'s estimates · ASSUMPTION</span>"), ("There are founder\\'s estimates · HYPOTHESIS.", "There are founder\\'s estimates · ASSUMPTION."),
 ('it will be marked as your hypothesis', 'it will be marked as your assumption'),
 ('Clinical hypothesis:', 'Clinical question:'),
 ('"HYPOTHESIS","h"', '"ASSUMPTION","h"'), ('there are only claims or hypotheses', 'there are only claims or assumptions'),
 ('hypotheses and gaps', 'assumptions and gaps'), ('a change of hypothesis.', 'a change of assumption.'),
]
# ---------- 2. обесценивающие подписи ----------
DEV_RU = [
 (' Направление развивается.</p>', '</p>'),
 ('<p>LICVERA — развивающееся направление подготовки к передаче прав и лицензированию.</p>', '<p>LICVERA считает лицензию и опцион и готовит условия передачи прав.</p>'),
 ('<p>TRIZOS — концепция поиска проверяемых решений сложных противоречий; в пилоте не предлагается как услуга.</p>', '<p>TRIZOS — метод работы со сложными противоречиями: найти решение и проверить его малым опытом.</p>'),
 ('LSM — развивающееся направление сопровождения биотехнологических и медицинских проектов.', 'LSM сопровождает биотехнологические и медицинские проекты и строит для них дорожную карту.'),
 ('LICVERA — развивающееся направление подготовки к коммерческому использованию технологий и прав.', 'LICVERA готовит технологии и права к коммерческому использованию: считает лицензию и опцион.'),
 ('LSM — развивающееся направление сопровождения программы.', 'LSM сопровождает программу развития.'),
 ('<p>Направление развивается; примеры не подтверждают полный действующий сервис.</p>', '<p>Примеры на сайте вымышленные.</p>'),
 ('TRIZOS — концепция работы со сложными', 'TRIZOS — метод работы со сложными'),
 ('LICVERA — развивающееся направление подготовки к передаче прав и лицензированию.', 'LICVERA считает лицензию и опцион и готовит условия передачи прав.'),
 ('TRIZOS — концепция поиска проверяемых решений сложных противоречий; в пилоте не предлагается как услуга.', 'TRIZOS — метод работы со сложными противоречиями: найти решение и проверить его малым опытом.'),
 ('<span class="pill none">не услуга</span>', '<span class="pill ok">метод</span>'), ('<li class="rc none "><div class="rc-h"><p class="rc-t">TRIZOS', '<li class="rc ok "><div class="rc-h"><p class="rc-t">TRIZOS'), ('<li class="rc warn "><div class="rc-h"><p class="rc-t">LICVERA', '<li class="rc ok "><div class="rc-h"><p class="rc-t">LICVERA'),
 ('Статус: методическая возможность закрытого пилота, на реальных проектах ещё не проверена (E0 — цель, а не результат). Это не отдельная платформа и не автоматическая услуга.', 'Это часть той же работы в закрытом пилоте, а не отдельная платформа и не автоматическая услуга.'),
 ('<p class="muted">Методическая возможность закрытого пилота; новый рынок', '<p class="muted">Новый рынок'),
 ('Статус: методическая основа, алгоритм в пилоте не реализован.', 'Статус: методическая основа; в пилоте метод распределения ресурсов применяет человек, расчёт не автоматизирован.'),
 ('Nocvela — тестовый сайт (закрытый пилот)', 'Nocvela — предпросмотр закрытого пилота'), ('Nocvela — тестовый сайт', 'Nocvela — предпросмотр закрытого пилота'), ('тестовый сайт', 'предпросмотр закрытого пилота'),
 ('Испытательная сборка', 'Предпросмотр закрытого пилота'),
 ('Концепция поиска', 'Метод поиска'),
 # b12s: плашки
 ('<span class="pill warn">E0 — цель</span>', '<span class="pill warn">в пилоте</span>'),
 ('<span class="pill ok">развивается</span>', '<span class="pill ok">дорожная карта</span>'), ('<span class="pill warn">развивается</span>', '<span class="pill ok">лицензия и опцион</span>'),
]
DEV_EN = [
 (' The direction is being developed.</p>', '</p>'),
 ('<p>LICVERA is a developing direction for preparing rights transfer and licensing.</p>', '<p>LICVERA calculates licences and options and prepares the terms of a rights transfer.</p>'),
 ('<p>TRIZOS is a concept for finding testable solutions to hard contradictions; it is not offered as a service in the pilot.</p>', '<p>TRIZOS is a method for hard contradictions: find a solution and check it with a small experiment.</p>'),
 ('LSM is a developing direction for supporting biotech and medical projects.', 'LSM supports biotech and medical projects and builds a roadmap for them.'),
 ('LICVERA is a developing direction for preparing technologies and rights for commercial use.', 'LICVERA prepares technologies and rights for commercial use: it calculates licences and options.'),
 ('LSM is a developing direction for supporting the programme.', 'LSM supports the development programme.'),
 ('<p>The direction is being developed; fictional examples do not confirm a fully operating service.</p>', '<p>The examples on the site are fictional.</p>'),
 ('TRIZOS is a concept for working on complex', 'TRIZOS is a method for working on complex'),
 ('A concept for finding solutions', 'A method for finding solutions'),
 ('Status: a methodological capability of the closed pilot, not yet tested on real projects (E0 — a target, not a result). It is not a separate platform and not an automated service.', 'It is part of the same work in the closed pilot, not a separate platform and not an automated service.'),
 ('<p class="muted">A methodological capability of the closed pilot; a new market', '<p class="muted">A new market'),
 ('Status: methodological basis; the algorithm is not implemented in the pilot.', 'Status: methodological basis; in the pilot a person applies the resource-allocation method, the calculation is not automated.'),
]
# ---------- 3. паспорт: два термина; 7–8 жаргон, ссылки, подписи ----------
PASS_RU = [
 ('<li><a href="/mvp/kabinet/#obrazec">Паспорт проекта</a></li><li><a href="/mvp/">Инвестору</a></li>', '<li><a href="/mvp/kabinet/#obrazec">Паспорт актива</a></li><li><a href="/for/investors/">Инвестору</a></li>'),
 ('<li><a href="/mvp/lsm/">LSM</a></li><li><a href="/for/">Для кого</a></li>', '<li><a href="/mvp/lsm/">LSM</a></li><li><a href="/methods/">Методы</a></li><li><a href="/for/">Для кого</a></li>'),
 ('<li><a href="/mvp/kabinet/#obrazec">Пример паспорта</a></li><li><a href="/mvp/">Инвестиционный паспорт</a></li>', '<li><a href="/mvp/kabinet/#obrazec">Паспорт актива</a></li><li><a href="/mvp/">Инструменты на вымышленном проекте</a></li><li><a href="/methods/">Методы и инструменты</a></li>'),
 ('<li><a href="/mvp/lsm/">Маршрут LSM</a></li>', '<li><a href="/mvp/lsm/">Дорожная карта LSM</a></li>'),
 ('<span class="fname">Программа LSM</span>', '<span class="fname">Дорожная карта LSM</span>'), ('<a href="/mvp/lsm/">Маршрут LSM</a></span>', '<a href="/mvp/lsm/">Дорожная карта LSM</a></span>'),
 ('<a href="/mvp/kabinet/">Паспорт примера</a></span>', '<a href="/mvp/kabinet/">Паспорт актива FlashDx-GBS</a></span>'),
 (' · <a href="/mvp/">Веха</a> · ', ' · <a href="/mvp/#vekha">Веха</a> · '),
 ('<li class="frow"><span class="fno">05</span><span class="fname">Задачи</span>', '<li class="frow fhot"><span class="fno">05</span><span class="fname">Методы и инструменты</span><span class="fpur">алгоритмы, навыки, расчёты и методы</span><span class="flinks"><a href="/methods/">Все методы</a></span></li><li class="frow"><span class="fno">06</span><span class="fname">Задачи</span>'),
 ('Паспорт доказательств', 'Паспорт актива'), ('паспорте доказательств', 'паспорте актива'), ('паспорта доказательств', 'паспорта актива'),
 ('Инвестиционный паспорт и веха', 'Инвестиционная веха'), ('Черновик Паспорта доказательств', 'Черновик паспорта актива'),
 
 ("'Паспорт примера']", "'Паспорт актива']"),
 ('>Паспорт примера</a>', '>Паспорт актива</a>'),
 ('href="/mvp/#vekha">Посмотреть паспорт глазами инвестора', 'href="/mvp/kabinet/#obrazec">Посмотреть паспорт глазами инвестора'),
 ('<a class="btn" href="/mvp/#vekha">Показать паспорт глазами инвестора</a>', '<a class="btn" href="/for/investors/">Показать паспорт глазами инвестора</a>'),
 ('href="/for/funds/">Утру управляющего →', 'href="/for/funds/">Портфель фонда →'),
 ('<a class="btn ghost" href="/for/scientific-organizations/">Предложить экспертизу</a>', '<a class="btn ghost" href="/example/experts/">Предложить экспертизу</a>'),
 ('<a class="btn ghost" href="/mvp/">Посмотреть доступные демонстрации</a>', '<a class="btn ghost" href="/mvp/">Инструменты на вымышленном проекте</a> <a class="btn ghost" href="/methods/">Методы и инструменты</a>'),
 # жаргон
 ('<nav class="crumbs"><a href="/">Главная</a> / MVP</nav><p class="kicker">Nocvela · Паспорт актива · MVP v2</p>', '<nav class="crumbs"><a href="/">Главная</a> / Паспорт актива</nav><p class="kicker">Nocvela · Паспорт актива</p>'),
 ('<a href="/catalog/brands/lsm/">LSM</a> / MVP</nav><p class="kicker">Life Science Manager · MVP v2</p>', '<a href="/catalog/brands/lsm/">LSM</a> / Дорожная карта</nav><p class="kicker">Life Science Manager · дорожная карта</p>'),
 ('<b>Рабочая версия MVP · стандарт v4.</b> ', ''),
 ('<p class="kicker">Nocvela · цифровой Life Science Manager · MVP · 06.11.2026</p>', '<p class="kicker">Nocvela · Life Science Manager</p>'),
 ('<h1>Попробуйте логику развития на вымышленном проекте</h1>', '<h1>Инструменты на вымышленном проекте</h1>'),
 ('<title>Попробуйте логику развития на вымышленном проекте', '<title>Инструменты на вымышленном проекте'),
 ('пилотную версию цифрового Life Science Manager (MVP)', 'дорожную карту Life Science Manager (LSM)'),
 ('Лестница спроса (гл. 10, подраздел 15)', 'Лестница спроса'),
 ('<p class="muted">Ниже — рабочий инструмент: впишите свои утверждения. Его расчёт не изменялся.</p>', '<p class="muted">Ниже — инструмент: впишите свои вымышленные утверждения.</p>'),
 ('Точность ниже минимума TPP', 'Точность ниже минимума целевого профиля продукта'), ('Ниже порога TPP', 'Ниже порога целевого профиля продукта'),
 ('VC-990 (вымышленный проект)', 'Монитор дыхания (вымышленный проект)'), ('VC-990 · модельный проект (вымышленный)', 'Монитор дыхания · модельный проект (вымышленный)'),
 ('<h1>Программа развития: что делать после нового результата</h1>', '<h1>Дорожная карта LSM: что делать после нового результата</h1>'),
 ('<title>Программа развития: что делать после нового результата', '<title>Дорожная карта LSM: что делать после нового результата'),
 ('<h3><a href="/mvp/lsm/">Предварительная карта LSM</a></h3>', '<h3><a href="/mvp/lsm/">Дорожная карта LSM</a></h3>'),
 ('<h3><a href="/mvp/lsm/">Маршрут LSM</a></h3>', '<h3><a href="/mvp/lsm/">Дорожная карта LSM</a></h3>'),
 ('<h3>1. Проект</h3>', '<h3>1. Паспорт проекта</h3>'),
 # 9. кнопки
 ('Построить по моим данным', 'Построить по введённым данным'),
 # прочее
 ("b.textContent=o?'Меню':'Закрыть меню'", "b.textContent=o?'Меню':'Закрыть';b.setAttribute('aria-label',o?'Меню':'Закрыть меню')"),
]
PASS_EN = [
 ('<a class="btn" href="/en/mvp/#vekha">See the passport through an investor', '<a class="btn" href="/en/for/investors/">See the passport through an investor'),
 ('<li><a href="/en/mvp/kabinet/#obrazec">Project passport</a></li><li><a href="/en/mvp/">For investors</a></li>', '<li><a href="/en/mvp/kabinet/#obrazec">Asset passport</a></li><li><a href="/en/for/investors/">For investors</a></li>'),
 ('<li><a href="/en/mvp/lsm/">LSM</a></li><li><a href="/en/for/">', '<li><a href="/en/mvp/lsm/">LSM</a></li><li><a href="/en/methods/">Methods</a></li><li><a href="/en/for/">'),
 ('<li><a href="/en/mvp/kabinet/#obrazec">Sample passport</a></li><li><a href="/en/mvp/">Investment passport</a></li>', '<li><a href="/en/mvp/kabinet/#obrazec">Asset passport</a></li><li><a href="/en/mvp/">Tools on a fictional project</a></li><li><a href="/en/methods/">Methods and tools</a></li>'),
 ('<li><a href="/en/mvp/kabinet/#obrazec">Passport example</a></li><li><a href="/en/mvp/">Investment passport</a></li>', '<li><a href="/en/mvp/kabinet/#obrazec">Asset passport</a></li><li><a href="/en/mvp/">Tools on a fictional project</a></li><li><a href="/en/methods/">Methods and tools</a></li>'),
 ('<li><a href="/en/mvp/lsm/">LSM route</a></li>', '<li><a href="/en/mvp/lsm/">LSM roadmap</a></li>'),
 ('<span class="fname">LSM programme</span>', '<span class="fname">LSM roadmap</span>'), ('<a href="/en/mvp/lsm/">LSM route</a></span>', '<a href="/en/mvp/lsm/">LSM roadmap</a></span>'),
 ('<a href="/en/mvp/kabinet/">Sample passport</a></span>', '<a href="/en/mvp/kabinet/">FlashDx-GBS asset passport</a></span>'),
 (' · <a href="/en/mvp/">Milestone</a> · ', ' · <a href="/en/mvp/#vekha">Milestone</a> · '),
 ('<li class="frow"><span class="fno">05</span><span class="fname">Tasks</span>', '<li class="frow fhot"><span class="fno">05</span><span class="fname">Methods and tools</span><span class="fpur">algorithms, skills, calculations and methods</span><span class="flinks"><a href="/en/methods/">All methods</a></span></li><li class="frow"><span class="fno">06</span><span class="fname">Tasks</span>'),
 ('Evidence passport', 'Asset passport'), ('evidence passport', 'asset passport'),
 ('Investment passport and milestone', 'Investment milestone'),
 ('<p class="pc-title">Project passport</p>', '<p class="pc-title">Asset passport</p>'),
 ("'Sample passport']", "'Asset passport']"), ('>Sample passport</a>', '>Asset passport</a>'),
 ('<h1>Sample passport: the grounds for the next step</h1>', '<h1>Asset passport: the grounds for the next step</h1>'),
 ('<title>Sample passport: the grounds for the next step', '<title>Asset passport: the grounds for the next step'),
 ('href="/en/mvp/#vekha">See the passport through an investor', 'href="/en/mvp/kabinet/#obrazec">See the passport through an investor'),
 ('href="/en/mvp/#vekha">View the passport through an investor', 'href="/en/mvp/kabinet/#obrazec">View the passport through an investor'),
 ('<a class="btn" href="/en/mvp/#vekha">Show the passport through an investor', '<a class="btn" href="/en/for/investors/">Show the passport through an investor'),
 ("href=\"/en/for/funds/\">To the manager's morning →", 'href="/en/for/funds/">Fund portfolio →'),
 ('<a class="btn ghost" href="/en/for/scientific-organizations/">Offer expertise</a>', '<a class="btn ghost" href="/en/example/experts/">Offer expertise</a>'),
 # жаргон
 ('<nav class="crumbs"><a href="/en/">Home</a> / MVP</nav><p class="kicker">Nocvela · Asset passport · MVP v2</p>', '<nav class="crumbs"><a href="/en/">Home</a> / Asset passport</nav><p class="kicker">Nocvela · Asset passport</p>'),
 ('<a href="/en/catalog/brands/lsm/">LSM</a> / MVP</nav><p class="kicker">Life Science Manager · MVP v2</p>', '<a href="/en/catalog/brands/lsm/">LSM</a> / Roadmap</nav><p class="kicker">Life Science Manager · roadmap</p>'),
 ('<b>Working MVP version · standard v4.</b> ', ''),
 ('<p class="kicker">Nocvela · digital Life Science Manager · MVP · 06.11.2026</p>', '<p class="kicker">Nocvela · Life Science Manager</p>'),
 ('<h1>Try the development logic on a fictional project</h1>', '<h1>Tools on a fictional project</h1>'),
 ('<title>Try the development logic on a fictional project', '<title>Tools on a fictional project'),
 ('pilot version of the digital Life Science Manager (MVP)', 'Life Science Manager (LSM) roadmap'),
 ('Demand ladder (ch. 10, subsection 15)', 'Demand ladder'),
 ('<p class="muted">Below is a working tool: enter your own claims. Its calculation has not been changed.</p>', '<p class="muted">Below is the tool: enter your own fictional claims.</p>'),
 ('Accuracy below the TPP minimum', 'Accuracy below the target product profile minimum'), ('Below the TPP threshold', 'Below the target product profile threshold'),
 ('VC-990 (fictional project)', 'Breathing monitor (fictional project)'), ('VC-990 · model project (fictional)', 'Breathing monitor · model project (fictional)'),
 ('Build from my data', 'Build from entered data'),
 ('<h3><a href="/en/mvp/lsm/">LSM route</a></h3>', '<h3><a href="/en/mvp/lsm/">LSM roadmap</a></h3>'),
 ('<h3><a href="/en/mvp/lsm/">Preliminary LSM map</a></h3>', '<h3><a href="/en/mvp/lsm/">LSM roadmap</a></h3>'),
 ('<a class="btn ghost" href="/en/mvp/">See the available demos</a>', '<a class="btn ghost" href="/en/mvp/">Tools on a fictional project</a> <a class="btn ghost" href="/en/methods/">Methods and tools</a>'),
 ('<h1>Development programme: what to do after a new result</h1>', '<h1>LSM roadmap: what to do after a new result</h1>'),
 ('<title>Development programme: what to do after a new result', '<title>LSM roadmap: what to do after a new result'),
 ('<h3>1. Project</h3>', '<h3>1. Project passport</h3>'),
 ("b.textContent=o?'Menu':'Close menu'", "b.textContent=o?'Menu':'Close';b.setAttribute('aria-label',o?'Menu':'Close menu')"),
]
# ---------- llms-full.txt (текстовая копия страниц) ----------
TXT_RU = [
 (' Направление развивается.', ''), ('LICVERA — развивающееся направление подготовки к передаче прав и лицензированию.', 'LICVERA считает лицензию и опцион и готовит условия передачи прав.'),
 ('TRIZOS — концепция поиска проверяемых решений сложных противоречий; в пилоте не предлагается как услуга.', 'TRIZOS — метод работы со сложными противоречиями: найти решение и проверить его малым опытом.'),
 ('Направление развивается; примеры не подтверждают полный действующий сервис.', 'Примеры на сайте вымышленные.'),
 ('Nocvela · цифровой Life Science Manager · MVP · 06.11.2026', 'Nocvela · Life Science Manager'), ('Nocvela · Паспорт актива · MVP v2', 'Nocvela · Паспорт актива'),
 ('Life Science Manager · MVP v2', 'Life Science Manager · дорожная карта'), ('Рабочая версия MVP · стандарт v4. ', ''),
 ('Утру управляющего →', 'Портфель фонда →'), ('; история версий с авторами и решениями — в закрытом кабинете, он пока на испытательном стенде и участникам не открыт', '; история версий с авторами и решениями — в кабинете закрытого пилота'),
 ('# Попробуйте логику развития на вымышленном проекте', '# Инструменты на вымышленном проекте'), ('# Программа развития: что делать после нового результата', '# Дорожная карта LSM: что делать после нового результата'),
 ('Ниже — рабочий инструмент: впишите свои утверждения. Его расчёт не изменялся.', 'Ниже — инструмент: впишите свои вымышленные утверждения.'),
]

# ---------- 9. «Как пользоваться» на /mvp/kabinet/ и /mvp/lsm/ — по реальному интерфейсу ----------
HOWTO = {
 ('ru', 'mvp/kabinet'): '<section aria-labelledby="txa-h" class="txt12"><h2 id="txa-h">Как пользоваться паспортом актива</h2><ol><li>В поле «Кто вы» выберите роль, в поле «Направление» — «Медтех» или «Биотех».</li><li>Нажмите «Посмотреть на примере» или впишите вымышленные утверждения по одному на строку и нажмите «Разобрать».</li><li>У каждой строки укажите, чем она подтверждена, и нажмите «Построить по введённым данным». Результат можно сохранить кнопкой «Сохранить файл» или «PDF / печать».</li></ol><p class="muted">Только вымышленные данные. Выбор подписи не проверяет подлинность материала; вывод принимает человек.</p></section>',
 ('ru', 'mvp/lsm'): '<section aria-labelledby="txa-h" class="txt12"><h2 id="txa-h">Как пользоваться дорожной картой</h2><ol><li>Выберите территорию и страну (шаг 0), затем заполните паспорт проекта: «Кто вы», «Направление», название, тип продукта, этап, деньги на счету и расход (шаг 1).</li><li>Заполните рынок, сценарии и этапы (шаги 2–4) и ответьте на десять итоговых вопросов (шаг 5). У каждой цифры укажите источник или пометку «допущение».</li><li>Нажмите «Посмотреть на примере» или «Построить по введённым данным». Результат сохраняется кнопкой «Сохранить файл» или «PDF / печать».</li></ol><p class="muted">Только вымышленные данные. Смена статуса в примере не означает, что работа выполнена.</p></section>',
 ('en', 'mvp/kabinet'): '<section aria-labelledby="txa-h" class="txt12"><h2 id="txa-h">How to use the asset passport</h2><ol><li>In “Who are you” choose your role; in “Field” choose “Medtech” or “Biotech”.</li><li>Press “See it on the example”, or enter fictional claims one per line and press “Analyse”.</li><li>For each line, state what confirms it and press “Build from entered data”. Save the result with “Save file” or “PDF / print”.</li></ol><p class="muted">Fictional data only. Choosing a label does not check that a document is genuine; a person makes the conclusion.</p></section>',
 ('en', 'mvp/lsm'): '<section aria-labelledby="txa-h" class="txt12"><h2 id="txa-h">How to use the roadmap</h2><ol><li>Choose the territory and country (step 0), then fill in the project passport: “Who are you”, “Field”, name, product type, stage, cash on hand and monthly spend (step 1).</li><li>Fill in the market, scenarios and stages (steps 2–4) and answer the ten final questions (step 5). Give every figure a source or the label “assumption”.</li><li>Press “See it on the example” or “Build from entered data”. Save the result with “Save file” or “PDF / print”.</li></ol><p class="muted">Fictional data only. A status change in the example does not mean the work has been done.</p></section>',
}
LSM_ROLES = {'ru': '<p class="muted nvp-rl">Здесь две стороны расчёта: основатель и инвестор. Другие роли — исследователь или аспирант, научная организация, издатель, фонд, покупатель технологий, эксперт — <a href="/mvp/kabinet/#role">в кабинете</a>.</p>',
             'en': '<p class="muted nvp-rl">This calculation has two sides: founder and investor. Other roles (researcher or PhD student, research organisation, publisher, fund, technology buyer, expert) are <a href="/en/mvp/kabinet/#role">in the workspace</a>.</p>'}

SEC = lambda h2id: re.compile(r'<section aria-labelledby="%s"([^>]*)>(.*?)</section>' % h2id, re.S)
def sub1(t, rx, fn, tag):
    t2, n = rx.subn(fn, t, count=1); hits[(tag, rx.pattern[:60])] = hits.get((tag, rx.pattern[:60]), 0) + n; return t2

def struct(t, rel, lang):
    page = os.path.dirname(rel[3:] if lang == 'en' else rel)
    if page == '':  # главная
        def fp(m):
            cls = re.search(r'class="([^"]*)"', m.group(1)); cls = cls.group(1) if cls else 'band'
            pref = re.search(r'<h2 id="tx2">(<span class="s2n">[^<]*</span> ?)', m.group(2)); pref = pref.group(1) if pref else ''
            return path_html(lang, sec_id='founder-path', h2_id='tx2', h2_prefix=pref, cls=cls)
        t = sub1(t, SEC('tx2'), fp, 'home path')
        def rl(m):
            body = m.group(2)
            body = re.sub(r'<(ol class="rolelist"|ul class="ev4 roles")>.*?</(ol|ul)>', lambda _: roles_html(lang), body, count=1, flags=re.S)
            return f'<section aria-labelledby="tx3"{m.group(1)}>{body}</section>'
        t = sub1(t, SEC('tx3'), rl, 'home roles')
        t = t.replace('Один актив — разные интересы', 'Один актив — разные роли').replace('One asset — different interests', 'One asset — different roles')
    elif page == 'mvp':
        t = sub1(t, re.compile(r'<section aria-labelledby="put-h" class="mvp-card" id="put">.*?</section>', re.S), lambda m: path_html(lang, sec_id='put', h2_id='put-h', cls='mvp-card', full=False), 'mvp path')
    elif page == 'for/startups':
        t = sub1(t, re.compile(r'<article aria-labelledby="st-path" class="thought">.*?</article>', re.S), lambda m: path_html(lang, sec_id='st-path-s', h2_id='st-path', cls='thought', full=True), 'startups path')
    elif page == 'startups/questions':
        if lang == 'ru':
            t = R(t, [('<p>Новый результат → анализ последствий → варианты → решение человека → выполнение работы → проверка → обновление программы. Документы отражают этот цикл. Если действия не выполнены, статус остаётся открытым.</p>',
                       f'<p>Путь основателя один: {path_inline("ru")}. Новый результат возвращается в паспорт актива, и дорожная карта пересчитывается. Если работа не выполнена, статус остаётся открытым. <a href="/#founder-path">Схема пути и четыре алгоритма →</a></p>')], 'questions path')
        else:
            t = re.sub(r'(<h2 id="tx7">[^<]*</h2>\s*)<p>[^<]*</p>', lambda m: m.group(1) + f'<p>The founder path is one: {path_inline("en")}. A new result goes back into the asset passport, and the roadmap is recalculated. If the work has not been done, the status stays open. <a href="/en/#founder-path">The path and the four algorithms →</a></p>', t, count=1)
    elif page == 'approach':
        t = sub1(t, re.compile(r'(<section aria-labelledby="cy-h" id="cycle">)'), lambda m: path_html(lang, sec_id='approach-path', h2_id='apx-h', cls='band', full=False) + m.group(1), 'approach path')
        t = t.replace('<h2 id="cy-h">Полный цикл модельного примера</h2>', '<h2 id="cy-h">Как проходит проверка: модельный пример</h2>').replace('<h2 id="cy-h">The full cycle of the model example</h2>', '<h2 id="cy-h">How a check goes: a model example</h2>')
    elif page == 'for':
        t = sub1(t, re.compile(r'(<li class="card"><h3>(Научная организация|Research organisation)</h3>.*?</li>\s*)</ul>\s*<p class="muted">[^<]*</p>', re.S), lambda m: m.group(1) + FOR_CARDS[lang] + '</ul>', 'for cards')
    elif page == 'example':
        t = sub1(t, re.compile(r'(<aside[^>]*class="note"[^>]*>.*?</aside>)', re.S), lambda m: m.group(1) + exroles_html(lang), 'example roles')
    if page in ('mvp/kabinet', 'mvp/lsm'):
        t = sub1(t, re.compile(r'<section aria-labelledby="txa-h" class="txt12">.*?</section>', re.S), lambda m: HOWTO[(lang, page)], 'howto ' + page)
        # блок «Хотите такую карту…» оставляем только на /mvp/lsm/
    if page == 'mvp/lsm':
        t = sub1(t, re.compile(r'(<h3>1\. (Паспорт проекта|Project passport)</h3>)'), lambda m: m.group(1) + LSM_ROLES[lang], 'lsm roles note')
    return t

# ---------- 10 (часть). Переключатель RU/EN/DE ----------
def de_url(ru_url): return '/de' + ru_url if ru_url in DE_PAGES else '/de/'
def add_de(t, ru_url):
    def f(m):
        s = m.group(0)
        if 'data-lang="de"' in s: return s
        return s.replace('</span>', f'<a href="{de_url(ru_url)}" hreflang="de" lang="de" data-lang="de">DE</a></span>', 1)
    t = re.sub(r'<span class="langsw"[^>]*>.*?</span>', f, t, count=1, flags=re.S)
    if ru_url in DE_PAGES and 'hreflang="de"' not in t.split('</head>')[0]:
        t = t.replace('<link rel="alternate" hreflang="x-default"', f'<link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de{ru_url}"/><link rel="alternate" hreflang="x-default"', 1)
    return t

LANGJS = r'''/* RU/EN/DE: автоопределение при первом визите, ручной выбор хранится в localStorage (nv-lang). DE есть не у всех страниц. */
(function(){var K='nv-lang',p=location.pathname,DE=%s,en=(p==='/en'||p.indexOf('/en/')===0),de=(p==='/de'||p.indexOf('/de/')===0),cur=de?'de':(en?'en':'ru');
var b=en?(p.replace(/^\/en/,'')||'/'):(de?(p.replace(/^\/de/,'')||'/'):p);
function twin(to){return (to==='en'?'/en'+b:(to==='de'?(DE.indexOf(b)>=0?'/de'+b:'/de/'):b))+location.search+location.hash;}
var st=null;try{st=localStorage.getItem(K);}catch(e){}
document.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('.langsw a[data-lang]'):null;if(a){try{localStorage.setItem(K,a.getAttribute('data-lang'));}catch(x){}}},true);
if(st==='ru'||st==='en'){if(st!==cur)location.replace(twin(st));return;}
if(st==='de'){if(cur!=='de'&&DE.indexOf(b)>=0)location.replace(twin('de'));return;}
if(cur==='ru'){var l=((navigator.languages&&navigator.languages[0])||navigator.language||'ru').toLowerCase();
if(/^de\b/.test(l)&&DE.indexOf(b)>=0)location.replace(twin('de'));else if(!/^(ru|be|kk|ky|hy|uz|uk|tg|az)\b/.test(l))location.replace(twin('en'));}
})();
''' % ('[' + ','.join("'%s'" % x for x in DE_PAGES) + ']')

# ---------- страница «Методы и инструменты» из шаблона /for/ ----------
def make_methods(lang):
    src = os.path.join(root, 'en/for/index.html' if lang == 'en' else 'for/index.html')
    t = open(src, encoding='utf-8').read(); M = METHODS[lang]
    pf = '/en' if lang == 'en' else ''
    t = re.sub(r'<title>.*?</title>', f'<title>{M["title"]}</title>', t, count=1, flags=re.S)
    t = re.sub(r'<meta content="[^"]*" name="description"/>', f'<meta content="{M["desc"]}" name="description"/>', t, count=1)
    t = re.sub(r'(<meta content="[^"]*" property="og:title"/>)', f'<meta content="{M["title"]}" property="og:title"/>', t, count=1)
    t = re.sub(r'<meta content="[^"]*" property="og:description"/>', f'<meta content="{M["desc"]}" property="og:description"/>', t, count=1)
    head, rest = t.split('</head>', 1)
    head = head.replace('nocvela.ru/en/for/', 'nocvela.ru/en/methods/').replace('nocvela.ru/for/', 'nocvela.ru/methods/')
    head = re.sub(r'<link rel="alternate" hreflang="de"[^>]*>', '', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    rest = re.sub(r'<span class="langsw".*?</span>', lambda m: m.group(0).replace('href="/for/"', 'href="/methods/"').replace('href="/en/for/"', 'href="/en/methods/"').replace('href="/de/for/"', 'href="/de/"'), rest, count=1, flags=re.S)
    rest = rest.replace(' aria-current="page"', '')
    rest = rest.replace(f'<li><a href="{pf}/methods/">', f'<li><a aria-current="page" href="{pf}/methods/">', 1)
    rest = re.sub(r'(<main[^>]*>).*?(</main>)', lambda m: m.group(1) + methods_main(lang) + m.group(2), rest, count=1, flags=re.S)
    out = os.path.join(root, ('en/' if lang == 'en' else '') + 'methods/index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8').write(head + '</head>' + rest)

def pre_rx(t, L):
    """Единые термины до точечных замен: «паспорт проекта/примера/доказательств» → «паспорт актива»; меню — по регулярным выражениям."""
    pf = '/en' if L == 'en' else ''
    if L == 'ru':
        t = re.sub(r'([Пп]аспорт(?:а|у|ом|е)?) (?:проекта|примера)(?![А-Яа-яё])', lambda m: m.group(1) + ' актива', t)
        lab_inv, lab_m = 'Инвестору', 'Методы'
    else:
        t = re.sub(r'\b([Pp])roject passport', lambda m: ('A' if m.group(1) == 'P' else 'a') + 'sset passport', t)
        t = re.sub(r'\b([Ss])ample passport', lambda m: ('A' if m.group(1) == 'S' else 'a') + 'sset passport', t)
        t = t.replace('the full asset passport', 'the full asset passport')
        lab_inv, lab_m = 'For investors', 'Methods'
    # меню: «Инвестору» → страница инвестора; пункт «Методы» после LSM
    t = re.sub(r'(<ul class="menu" id="menu">.*?<li><a(?: aria-current="page")? href=")%s/mvp/(">%s</a>)' % (pf, lab_inv), lambda m: m.group(1) + pf + '/for/investors/' + m.group(2), t, count=1, flags=re.S)
    if f'href="{pf}/methods/">{lab_m}</a>' not in t:
        t = re.sub(r'(<ul class="menu" id="menu">.*?<li><a(?: aria-current="page")? href="%s/mvp/lsm/">LSM</a></li>)' % pf, lambda m: m.group(1) + f'<li><a href="{pf}/methods/">{lab_m}</a></li>', t, count=1, flags=re.S)
    return t

# ---------- проход по файлам ----------
files = 0
for p in sorted(glob.glob(root + '/**/*', recursive=True)):
    if not os.path.isfile(p) or not re.search(r'\.(html|js|txt|css)$', p): continue
    rel = p[len(root) + 1:]
    if rel.startswith('de/') or rel.startswith('assets/de/'): continue
    isen = rel.startswith('en/') or rel.startswith('assets/en/')
    t = open(p, encoding='utf-8').read(); o = t
    if rel.endswith('.css'):
        if rel == 'assets/mvp.css':
            t = t.replace('.lab.f{border-color:#3fa36b;color:#8fe0b0}', '.lab.f{border-color:#4FD69C;color:#4FD69C}').replace('.lab.h{border-color:#b07be0;color:#d2b0f5}', '.lab.h{border-color:#F5C451;color:#F5C451}').replace('.lab.x{border-color:#e06a5a;color:#f5a69b}', '.lab.x{border-color:#FF7D6E;color:#FF7D6E}')
        if rel == 'assets/style.css' and 'аудит 10.11' not in t: t += CSS
    else:
        L = 'en' if isen else 'ru'
        t = pre_rx(t, L)
        t = R(t, (HYP_EN + DEV_EN + PASS_EN) if isen else (HYP_RU + DEV_RU + PASS_RU), L)
        if rel.endswith('.txt') and not isen: t = R(t, TXT_RU, 'txt')
        if rel.endswith('index.html'):
            t = struct(t, rel, L)
            ru_url = '/' + os.path.dirname(rel[3:] if isen else rel); ru_url = ru_url if ru_url.endswith('/') else ru_url + '/'
            t = add_de(t, ru_url)
    if t != o: open(p, 'w', encoding='utf-8').write(t); files += 1
for lang in ('ru', 'en'): make_methods(lang)
for p in (root + '/methods/index.html', root + '/en/methods/index.html'):
    t = open(p, encoding='utf-8').read(); t = add_de(t, '/methods/'); open(p, 'w', encoding='utf-8').write(t)
open(root + '/assets/lang.js', 'w', encoding='utf-8').write(LANGJS)
print('auditfix_b12: files changed', files)
zero = [k for k, v in hits.items() if v == 0]
print('  rules hit', sum(1 for v in hits.values() if v), 'of', len(hits), '; zero-hit:', len(zero))
for k in zero: print('   ZERO', k[0], '|', k[1][:110])
