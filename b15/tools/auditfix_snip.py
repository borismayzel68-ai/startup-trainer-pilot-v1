"""Сборка 12 · аудит 10.11: фрагменты HTML (RU/EN) для единой схемы пути основателя, ролей, страницы «Методы и инструменты»."""
import html as H

PATH = {
 'ru': dict(
  eyebrow='Путь основателя · вымышленный пример FlashDx-GBS',
  title='Один путь: от входа до обновления паспорта актива',
  sub='Один и тот же путь для каждого проекта. Каждый шаг даёт результат, с которым идут к следующему.',
  steps=[
   ('Вход', 'Вход через Google по приглашению закрытого пилота.', 'Учётная запись участника', 'кабинет пилота', None),
   ('Кабинет', 'Роль выбирается при первом входе. Меню основателя: Проекты · Алгоритмы · Дорожная карта · Паспорт актива · Профиль · Сообщить о проблеме.', 'Свой кабинет с понятным меню', 'кабинет пилота', ('/mvp/kabinet/#role', 'Роли в кабинете')),
   ('Проект', 'Если проектов нет, сразу открывается паспорт проекта — анкета, которую основатель заполняет сам.', 'Карточка проекта: тип продукта, страна, этап', 'на сайте: пример', ('/mvp/lsm/', 'Шаги 0–1 на странице LSM')),
   ('Алгоритм', 'Пошаговое решение одной задачи: вопрос — ответ — следующий шаг. Четыре алгоритма основателя — ниже.', 'Сохранённые ответы с источниками', 'на сайте: пример', ('#algos', 'Четыре алгоритма')),
   ('Паспорт актива', 'Снимок на сегодня: что подтверждено и чем, где пробелы, какой следующий шаг. Инвестор и покупатель видят его по приглашению основателя.', 'Один документ для разговора с инвестором', 'на сайте: пример', ('/mvp/kabinet/#obrazec', 'Паспорт актива FlashDx-GBS')),
   ('LSM — дорожная карта', 'Этапы до рынка. Каждый этап снимает один риск и повышает ценность актива.', 'Следующий проверяемый результат и условие остановки', 'на сайте: пример', ('/mvp/lsm/', 'Дорожная карта LSM')),
   ('Обновление', 'Новый документ или ответ — и карта с паспортом пересчитываются. Видно, что изменилось.', 'Актуальный паспорт после каждой проверки', 'кабинет пилота', None),
  ],
  step='Шаг', what='Что происходит', res='Результат',
  algo_h='Что такое алгоритм',
  algo_p='Алгоритм — пошаговое решение одной задачи пользователя, как АРИЗ в ТРИЗ. На каждом шаге есть вопрос и место для ответа. Ответы сохраняются: можно остановиться и продолжить с того же шага. На любом шаге можно попросить помощь ИИ, в том числе платного навыка; черновик ИИ человек принимает или правит. Какие шаги показать, зависит от страны и типа продукта.',
  algos_h='Четыре алгоритма основателя',
  algos=[
   ('Паспорт проекта', 'Название, направление (медтех или биотех), тип продукта, назначение, страна, этап, деньги на счету и расход в месяц.', 'Карточку проекта. От неё зависят шаги остальных алгоритмов.', '/mvp/lsm/', 'Открыть шаги 0–1', 'первым'),
   ('Рынок', 'Восемь шагов: пациенты, целевая группа, конкуренты, путь и год выхода, цена, кто платит, защита от копий, прогноз. У каждой цифры — источник или пометка «допущение».', 'Выручку в трёх сценариях: низкий, базовый, высокий.', '/life-science/market-potential/', 'Открыть расчёт рынка', '8 шагов'),
   ('Лицензия и опцион', 'Стадия, вероятность успеха, пиковая выручка, сроки, роялти, аванс, ставка.', 'Модельную оценку лицензии сейчас и права заключить её позже (опцион). Это не цена и не оферта.', '/catalog/brands/licvera/calculator/', 'Открыть калькулятор', 'LICVERA'),
   ('LSM: дорожная карта', 'Территория, этапы (срок, деньги, шанс успеха, источник), десять итоговых вопросов LSM, выбранные навыки.', 'Дорожную карту: этапы до рынка, следующий проверяемый результат, условие остановки.', '/mvp/lsm/', 'Открыть дорожную карту', 'LSM'),
  ],
  gives='Вводите', gets='Получаете',
  final_h='Итог',
  final_p='Основатель проходит четыре алгоритма и получает дорожную карту и паспорт актива. Их можно показать инвестору одной ссылкой по приглашению, а не пересказывать на встрече.',
  note='Порядок: паспорт проекта — первым, остальные в любом порядке. На этом сайте всё считается в браузере на вымышленных данных и ничего не сохраняется; в кабинете пилота ответы хранятся у проекта.',
  more='Все методы, навыки и расчёты', short_h='Путь основателя',
 ),
 'en': dict(
  eyebrow='Founder path · fictional example FlashDx-GBS',
  title='One path: from sign-in to an updated asset passport',
  sub='The same path for every project. Each step gives a result you take to the next one.',
  steps=[
   ('Sign-in', 'Sign in with Google by invitation to the closed pilot.', 'A participant account', 'pilot workspace', None),
   ('Workspace', 'You choose your role at first sign-in. Founder menu: Projects · Algorithms · Roadmap · Asset passport · Profile · Report a problem.', 'Your own workspace with a clear menu', 'pilot workspace', ('/mvp/kabinet/#role', 'Roles in the workspace')),
   ('Project', 'With no projects yet, the project passport opens straight away: a form the founder fills in.', 'A project card: product type, country, stage', 'on the site: example', ('/mvp/lsm/', 'Steps 0–1 on the LSM page')),
   ('Algorithm', 'A step-by-step solution to one task: question, answer, next step. The four founder algorithms are below.', 'Saved answers with sources', 'on the site: example', ('#algos', 'Four algorithms')),
   ('Asset passport', 'A snapshot as of today: what is confirmed and by what, where the gaps are, what the next step is. Investors and buyers see it by the founder\'s invitation.', 'One document for the investor conversation', 'on the site: example', ('/mvp/kabinet/#obrazec', 'FlashDx-GBS asset passport')),
   ('LSM roadmap', 'Stages to market. Each stage removes one risk and raises the value of the asset.', 'The next verifiable result and the stop condition', 'on the site: example', ('/mvp/lsm/', 'LSM roadmap')),
   ('Update', 'A new document or answer, and the roadmap and passport are recalculated. You can see what changed.', 'An up-to-date passport after every check', 'pilot workspace', None),
  ],
  step='Step', what='What happens', res='Result',
  algo_h='What an algorithm is',
  algo_p='An algorithm is a step-by-step solution to one user task, like ARIZ in TRIZ. Each step has a question and a place for the answer. Answers are saved, so you can stop and continue from the same step. At any step you can ask for AI help, including a paid skill; a person accepts or edits the AI draft. Which steps are shown depends on the country and the product type.',
  algos_h='Four founder algorithms',
  algos=[
   ('Project passport', 'Name, field (medtech or biotech), product type, intended use, country, stage, cash on hand and monthly spend.', 'A project card. The steps of the other algorithms depend on it.', '/mvp/lsm/', 'Open steps 0–1', 'first'),
   ('Market', 'Eight steps: patients, target group, competitors, route and year of launch, price, who pays, protection from copies, forecast. Every figure has a source or the label “assumption”.', 'Revenue in three scenarios: low, base, high.', '/life-science/market-potential/', 'Open the market calculation', '8 steps'),
   ('Licence and option', 'Stage, probability of success, peak revenue, timing, royalty, upfront payment, discount rate.', 'A model value of a licence now and of the right to sign it later (an option). Not a price and not an offer.', '/catalog/brands/licvera/calculator/', 'Open the calculator', 'LICVERA'),
   ('LSM roadmap', 'Territory, stages (time, money, chance of success, source), ten final LSM questions, chosen skills.', 'A roadmap: stages to market, the next verifiable result, the stop condition.', '/mvp/lsm/', 'Open the roadmap', 'LSM'),
  ],
  gives='You enter', gets='You get',
  final_h='Outcome',
  final_p='The founder goes through four algorithms and gets a roadmap and an asset passport. They can be shown to an investor with one invitation link instead of being retold at a meeting.',
  note='Order: the project passport comes first, the others in any order. On this site everything is calculated in your browser on fictional data and nothing is saved; in the pilot workspace answers are kept with the project.',
  more='All methods, skills and calculations', short_h='Founder path',
 ),
}

def pre(lang, u):
    if lang == 'en' and u.startswith('/'): return '/en' + u
    return u

def path_html(lang, sec_id='founder-path', h2_id='fp-h', h2_prefix='', cls='band', full=True):
    P = PATH[lang]; e = H.escape
    o = [f'<section aria-labelledby="{h2_id}" class="{cls} nvp" id="{sec_id}">']
    o.append(f'<p class="eyebrow">{e(P["eyebrow"])}</p><h2 id="{h2_id}">{h2_prefix}{e(P["title"])}</h2><p class="nvp-sub">{e(P["sub"])}</p>')
    o.append('<ol class="nvp-tl">')
    for i, (t, w, r, pill, link) in enumerate(P['steps'], 1):
        kind = 'ok' if pill.startswith(('на сайте', 'on the site')) else 'acc'
        lu = None if not link else (link[0] if (full or not link[0].startswith('#')) else '/' + link[0])
        lk = f' <a href="{pre(lang, lu)}">{e(link[1])} →</a>' if link else ''
        o.append(f'<li class="nvp-st"><p class="nvp-l"><span class="nvp-n">{i}</span><span class="nvp-k">{e(P["step"])} {i}</span></p>'
                 f'<div class="nvp-r"><div class="nvp-h"><h3>{e(t)}</h3><span class="nvp-pill {kind}">{e(pill)}</span></div>'
                 f'<p>{e(w)}{lk}</p><p class="nvp-res"><b>{e(P["res"])}:</b> {e(r)}</p></div></li>')
    o.append('</ol>')
    if full:
        o.append(f'<div class="nvp-algo" id="algos"><h3>{e(P["algo_h"])}</h3><p>{e(P["algo_p"])}</p></div>')
        o.append(f'<h3 class="nvp-ah">{e(P["algos_h"])}</h3><ul class="nvp-cards">')
        for i, (t, inp, out, u, ul, pill) in enumerate(P['algos'], 1):
            o.append(f'<li class="nvp-card"><div class="nvp-h"><h4><span class="nvp-n">{i}</span>{e(t)}</h4><span class="nvp-pill acc">{e(pill)}</span></div>'
                     f'<p><b>{e(P["gives"])}:</b> {e(inp)}</p><p><b>{e(P["gets"])}:</b> {e(out)}</p><p><a href="{pre(lang, u)}">{e(ul)} →</a></p></li>')
        o.append('</ul>')
        o.append(f'<div class="nvp-final"><p class="nvp-fh">{e(P["final_h"])}</p><p>{e(P["final_p"])}</p></div>')
        o.append(f'<p class="muted">{e(P["note"])} <a href="{pre(lang, "/methods/")}">{e(P["more"])} →</a></p>')
    else:
        o.append(f'<p class="muted"><a href="{pre(lang, "/#founder-path")}">{e(P["algos_h"])} →</a> · <a href="{pre(lang, "/methods/")}">{e(P["more"])} →</a></p>')
    o.append('</section>')
    return ''.join(o)

def path_inline(lang):
    if lang == 'ru': return 'вход → кабинет → проект → алгоритм → паспорт актива → дорожная карта LSM → обновление'
    return 'sign-in → workspace → project → algorithm → asset passport → LSM roadmap → update'

# — роли (главная) —
ROLES = {
 'ru': [('/for/researchers/', 'Исследователь или аспирант', 'найти применение результату'), ('/for/startups/', 'Основатель', 'развить проект до актива'),
        ('/for/scientific-organizations/', 'Научная организация', 'портфель результатов'), ('/for/publishers/', 'Издатель', 'прикладной продукт из публикаций'),
        ('/example/experts/', 'Эксперт', 'проверка и заключение по договору'), ('/for/funds/', 'Фонд', 'портфель и вехи'),
        ('/for/investors/', 'Инвестор', 'основания следующего вложения'), ('/for/technology-buyers/', 'Покупатель технологии', 'решение своей задачи'),
        ('/catalog/brands/licvera/vitrina/', 'Лицензиат', 'лицензия и опцион на технологию')],
 'en': [('/for/researchers/', 'Researcher or PhD student', 'find an application for a result'), ('/for/startups/', 'Founder', 'grow a project into an asset'),
        ('/for/scientific-organizations/', 'Research organisation', 'a portfolio of results'), ('/for/publishers/', 'Publisher', 'an applied product from publications'),
        ('/example/experts/', 'Expert', 'review and opinion under contract'), ('/for/funds/', 'Fund', 'portfolio and milestones'),
        ('/for/investors/', 'Investor', 'grounds for the next investment'), ('/for/technology-buyers/', 'Technology buyer', 'a solution to your own task'),
        ('/catalog/brands/licvera/vitrina/', 'Licensee', 'a licence or option on a technology')],
}
def roles_html(lang):
    e = H.escape
    return '<ul class="nvr">' + ''.join(f'<li><a href="{pre(lang, u)}"><b>{e(t)}</b><span>{e(s)}</span></a></li>' for u, t, s in ROLES[lang]) + '</ul>'

# — /for/: эксперт и лицензиат —
FOR_CARDS = {
 'ru': '<li class="card"><h3>Эксперт</h3><p>Проверяете утверждения проекта и даёте заключение по договору. Поиск новых возможностей помогает найти новые области применения вашего метода.</p><p><a class="more" href="/example/experts/">Пример работы эксперта →</a></p></li>'
       '<li class="card"><h3>Лицензиат</h3><p>Берёте технологию по лицензии или опциону: сравниваете условия, аванс, роялти и вехи до переговоров.</p><p><a class="more" href="/catalog/brands/licvera/vitrina/">Витрина лицензий и опционов →</a> · <a class="more" href="/catalog/brands/licvera/calculator/">Калькулятор →</a></p></li>',
 'en': '<li class="card"><h3>Expert</h3><p>You check a project\'s claims and give an opinion under contract. The search for new opportunities helps you find new fields where your method applies.</p><p><a class="more" href="/en/example/experts/">An expert\'s work, example →</a></p></li>'
       '<li class="card"><h3>Licensee</h3><p>You take a technology under a licence or option: compare terms, upfront payment, royalty and milestones before negotiating.</p><p><a class="more" href="/en/catalog/brands/licvera/vitrina/">Licence and option showcase →</a> · <a class="more" href="/en/catalog/brands/licvera/calculator/">Calculator →</a></p></li>',
}

# — /example/: примеры по ролям —
EX_ROLES = {
 'ru': ('Примеры по ролям', [('/example/startups/', 'Основатель'), ('/example/investors/', 'Инвестор'), ('/example/researchers/', 'Исследователь или аспирант'), ('/example/experts/', 'Эксперт'), ('/example/funds/', 'Фонд'), ('/example/technology-buyers/', 'Покупатель технологии'), ('/example/publishers/', 'Издатель')],
        'Все примеры вымышленные. В кабинете — те же роли на одном примере:', '/mvp/kabinet/#role', '8 ролей в кабинете'),
 'en': ('Examples by role', [('/example/startups/', 'Founder'), ('/example/investors/', 'Investor'), ('/example/researchers/', 'Researcher or PhD student'), ('/example/experts/', 'Expert'), ('/example/funds/', 'Fund'), ('/example/technology-buyers/', 'Technology buyer'), ('/example/publishers/', 'Publisher')],
        'All examples are fictional. The same roles on one example in the workspace:', '/mvp/kabinet/#role', '8 roles in the workspace'),
}
def exroles_html(lang):
    h, items, note, u, ul = EX_ROLES[lang]; e = H.escape
    return (f'<section aria-labelledby="exr-h" class="nvx" id="roles-examples"><h2 id="exr-h">{e(h)}</h2><ul class="nvx-l">' +
            ''.join(f'<li><a href="{pre(lang, a)}">{e(b)} →</a></li>' for a, b in items) +
            f'</ul><p class="muted">{e(note)} <a href="{pre(lang, u)}">{e(ul)} →</a></p></section>')

CSS = r'''
/* — аудит 10.11: путь основателя, роли, методы (только цвета бренда) — */
.nvp-sub{color:var(--muted,#BACECB);max-width:62ch}
.nvp-tl{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:10px}
.nvp-st{display:grid;grid-template-columns:92px 1fr;gap:14px;border:1px solid rgba(59,76,133,.55);border-radius:14px;background:#070E24;padding:14px}
.nvp-l{margin:0;display:flex;flex-direction:column;align-items:flex-start;gap:4px}
.nvp-n{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:#F2B65A;color:#041029;font-weight:800;margin-right:8px;flex:0 0 auto}
.nvp-k{font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:#F2B65A}
.nvp-r p{margin:6px 0 0}.nvp-r h3,.nvp-card h4{margin:0;font-size:1.05rem}
.nvp-h{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.nvp-pill{flex:0 0 auto;font-size:.75rem;font-weight:700;border-radius:999px;padding:3px 10px;border:1px solid;white-space:nowrap}
.nvp-pill.ok{color:#4FD69C;border-color:#4FD69C}.nvp-pill.acc{color:#F2B65A;border-color:#F2B65A}.nvp-pill.warn{color:#F5C451;border-color:#F5C451}
.nvp-res{color:var(--muted,#BACECB);font-size:.95rem}.nvp-res b{color:#F2B65A}
.nvp-algo{margin:18px 0 0;border-left:3px solid #F2B65A;padding:4px 0 4px 14px}
.nvp-ah{margin:18px 0 8px}
.nvp-cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px}
.nvp-card{border:1px solid rgba(59,76,133,.55);border-radius:14px;background:#070E24;padding:14px}.nvp-card p{margin:8px 0 0}
.nvp-card h4{display:flex;align-items:center}
.nvp-final{margin:16px 0 8px;border:2px solid #F2B65A;border-radius:16px;padding:14px 16px;background:#041029}
.nvp-final p{margin:4px 0 0}.nvp-fh{font-weight:800;color:#F2B65A;text-transform:uppercase;letter-spacing:.08em;font-size:.8rem}
@media (max-width:560px){.nvp-st{grid-template-columns:1fr;gap:6px}.nvp-l{flex-direction:row;align-items:center}}
.nvr{list-style:none;margin:14px 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:8px}
.nvr a{display:block;border:1px solid rgba(59,76,133,.55);border-radius:12px;padding:10px 12px;background:#070E24;text-decoration:none;min-height:44px}
.nvr b{display:block;color:#F2B65A}.nvr span{color:var(--muted,#BACECB);font-size:.92rem}
.nvx{margin:18px 0}.nvx-l{list-style:none;margin:8px 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.nvx-l a{display:inline-block;border:1px solid #F2B65A;border-radius:999px;padding:8px 14px;text-decoration:none;min-height:44px;line-height:26px}
.nvm-sec{margin:26px 0}.nvm-pns{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}.nvm-pns li{border:2px solid #F2B65A;border-radius:14px;background:#041029;padding:14px}.nvm-pns p{margin:4px 0 0}.nvm-k{font-weight:800;color:#F2B65A;font-size:1.15rem}.nvm-q{font-weight:700}.nvm-kind{display:inline-block;margin:0 0 4px;padding:2px 10px;border:1px solid #F2B65A;border-radius:999px;color:#F2B65A;font-size:.85rem;font-weight:700}.nvm-sec>h2 .nvp-n{vertical-align:middle}
.nvm-cards{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}
.nvm-card{border:1px solid rgba(59,76,133,.55);border-radius:14px;background:#070E24;padding:14px}
.nvm-card p{margin:6px 0 0}.nvm-card .nvm-who{color:var(--muted,#BACECB);font-size:.92rem}
/* меню на телефоне: пункты — отдельной строкой, кнопка закрытия остаётся в шапке справа */
@media (max-width:960px){header.site .nav>nav{flex:1 0 100%;order:5}header.site .menubtn{margin-left:auto}}
'''

# — страница «Методы и инструменты» —
METHODS = {
 'ru': dict(
  title='Методы и инструменты — Nocvela', desc='Алгоритмы, навыки, расчёты и методы Nocvela: что делает каждый инструмент, для какой роли и какой результат даёт.',
  crumbs='Главная', h1='Методы и инструменты',
  lead='Всё, чем работает Nocvela: алгоритмы, навыки, расчёты и методы. У каждого — для кого он, какой результат даёт и где его открыть. Открытые инструменты работают в браузере на вымышленных данных.',
  who='Для кого', res='Результат', st_pilot='в пилоте', st_site='на сайте', st_prep='готовится',
  pns_h='Три разные вещи: продукт, навык, инструмент',
  pns=[('Продукт', 'что получает заказчик', 'Паспорт актива, оценка рынка, условия лицензии и опциона, дорожная карта LSM. Это результат работы, который остаётся у вас.', '#m1', 'Алгоритмы, которые ведут к продукту'),
       ('Навык', 'каким проверяемым методом', 'Готовая методика на конкретном шаге: каждый вывод опирается на источник, решение принимает человек.', '#m2', 'Навыки и методы'),
       ('Инструмент', 'что можно попробовать', 'Калькуляторы и пример кабинета в браузере, на вымышленных данных. Без регистрации.', '#m3', 'Расчёты и модели')],
  kind=['Продукт — к нему ведёт алгоритм', 'Навык', 'Инструмент — можно попробовать', 'Навык — методика'],
  secs=[
   ('Алгоритмы', 'Пошаговое решение одной задачи, как АРИЗ в ТРИЗ: вопросы, сохранённые ответы, помощь ИИ по желанию.', [
     ('Паспорт проекта', 'основатель', 'карточка проекта: тип продукта, страна, этап', '/mvp/lsm/', 'site'),
     ('Рынок', 'основатель, инвестор', 'выручка в трёх сценариях, у каждой цифры — источник', '/life-science/market-potential/', 'site'),
     ('Лицензия и опцион', 'основатель, покупатель, лицензиат', 'модельная оценка лицензии сейчас и опциона на потом', '/catalog/brands/licvera/calculator/', 'site'),
     ('LSM: дорожная карта', 'основатель, инвестор, фонд', 'этапы до рынка, следующий проверяемый результат, условие остановки', '/mvp/lsm/', 'site'),
   ]),
   ('Навыки', 'Помощь ИИ на конкретном шаге по готовой методике. Навык может быть платным; вывод принимает человек.', [
     ('Открытие новых рынков и проектирование ценности', 'исследователь или аспирант, научная организация, основатель', 'новые применения, покупатели и варианты продукта — с проверкой спроса', '/#new-opportunities', 'prep'),
     ('Регуляторный маршрут ЕАЭС', 'основатель', 'шаги, документы и открытые вопросы регистрации', '/mvp/lsm/#skills', 'pilot'),
     ('Научно-клинические доказательства', 'основатель, инвестор, эксперт', 'карта доказательств: что подтверждено, что заявлено, чего нет', '/mvp/lsm/#skills', 'pilot'),
     ('Патенты и права', 'основатель, покупатель, лицензиат', 'список подтверждённых и непроверенных прав', '/mvp/lsm/#skills', 'pilot'),
     ('Качество и производство', 'основатель', 'перечень требований к качеству и пробелов', '/mvp/lsm/#skills', 'pilot'),
     ('Доступ на рынок', 'основатель, покупатель', 'карта покупателя и плательщика', '/mvp/lsm/#skills', 'pilot'),
     ('Экономика этапа', 'основатель, фонд', 'смета этапа с допущениями', '/mvp/lsm/#skills', 'pilot'),
     ('Управление проектом', 'основатель', 'план вех и условия пересмотра', '/mvp/lsm/#skills', 'pilot'),
     ('Экспертная проверка и обновление паспорта', 'эксперт, основатель', 'заключение эксперта и новая версия паспорта актива', '/mvp/lsm/#skills', 'pilot'),
   ]),
   ('Расчёты и модели', 'Калькуляторы внутри алгоритмов. Считают в вашем браузере; допущения видны.', [
     ('Калькулятор лицензии и опциона (LICVERA)', 'основатель, покупатель, лицензиат', 'диапазон стоимости лицензии и опциона', '/catalog/brands/licvera/calculator/', 'site'),
     ('Рыночный потенциал в ЕАЭС', 'основатель, инвестор', 'сценарий выручки с источниками', '/life-science/market-potential/', 'site'),
     ('Инвестиционная веха', 'инвестор, фонд', 'за что платит этап и какой риск он снимает', '/mvp/#vekha', 'site'),
     ('Паспорт актива и уровни доказательств E0–E4', 'все роли', 'что подтверждено и чем, где пробелы', '/mvp/kabinet/#obrazec', 'site'),
     ('Витрина лицензий и опционов', 'покупатель, лицензиат', 'сравнение условий на вымышленных карточках', '/catalog/brands/licvera/vitrina/', 'site'),
   ]),
   ('Методы', 'Методики, на которых стоят алгоритмы и навыки. Подробно — в каталоге.', [
     ('Проверка источников', 'все роли', 'что источник подтверждает, а что нет', '/catalog/methods/evidence-review/', 'site'),
     ('Воспроизводимость', 'исследователь, эксперт, инвестор', 'как проверить, что результат повторяется', '/catalog/evidence/reproducibility/', 'site'),
     ('Права и лицензии', 'основатель, научная организация, покупатель', 'кому принадлежит результат и что можно передать', '/catalog/development/rights-and-licenses/', 'site'),
     ('Уровни готовности', 'основатель, инвестор', 'на каком этапе проект и что дальше', '/catalog/development/readiness-levels/', 'site'),
     ('Как подтвердить спрос', 'основатель, исследователь', 'от интереса к письму и заказу', '/catalog/guides/confirm-demand/', 'site'),
     ('TRIZOS', 'основатель, покупатель технологии', 'метод работы со сложными противоречиями: найти решение и проверить его малым опытом', '/catalog/brands/trizos/', 'site'),
   ]),
  ],
  final_h='Итог', final_p='Продукт — то, что вы получаете: паспорт актива и дорожная карта. Навык — проверяемый метод, которым это сделано. Инструмент — то, что можно попробовать сейчас.',
  next='Дальше', b1=('/#founder-path', 'Путь основателя'), b2=('/for/', 'Выбрать свою роль'),
 ),
 'en': dict(
  title='Methods and tools — Nocvela', desc='Nocvela algorithms, skills, calculations and methods: what each tool does, for which role and what result it gives.',
  crumbs='Home', h1='Methods and tools',
  lead='Everything Nocvela works with: algorithms, skills, calculations and methods. For each: who it is for, what result it gives and where to open it. The open tools run in your browser on fictional data.',
  who='For', res='Result', st_pilot='in the pilot', st_site='on the site', st_prep='in preparation',
  pns_h='Three different things: product, skill, tool',
  pns=[('Product', 'what the client receives', 'An asset passport, a market estimate, licence and option terms, an LSM roadmap. The result of the work, which stays with you.', '#m1', 'Algorithms that lead to the product'),
       ('Skill', 'by which verifiable method', 'A ready method for a specific step: every conclusion rests on a source, a person makes the decision.', '#m2', 'Skills and methods'),
       ('Tool', 'what you can try', 'Calculators and a sample workspace in your browser, on fictional data. No registration.', '#m3', 'Calculations and models')],
  kind=['Product — an algorithm leads to it', 'Skill', 'Tool — you can try it', 'Skill — a method'],
  secs=[
   ('Algorithms', 'A step-by-step solution to one task, like ARIZ in TRIZ: questions, saved answers, optional AI help.', [
     ('Project passport', 'founder', 'a project card: product type, country, stage', '/mvp/lsm/', 'site'),
     ('Market', 'founder, investor', 'revenue in three scenarios, every figure with a source', '/life-science/market-potential/', 'site'),
     ('Licence and option', 'founder, buyer, licensee', 'a model value of a licence now and of an option for later', '/catalog/brands/licvera/calculator/', 'site'),
     ('LSM roadmap', 'founder, investor, fund', 'stages to market, the next verifiable result, the stop condition', '/mvp/lsm/', 'site'),
   ]),
   ('Skills', 'AI help at a specific step, following a ready method. A skill may be paid; a person accepts the result.', [
     ('Discovering new markets and designing value', 'researcher or PhD student, research organisation, founder', 'new applications, buyers and product options, with a demand check', '/#new-opportunities', 'prep'),
     ('EAEU regulatory route', 'founder', 'registration steps, documents and open questions', '/mvp/lsm/#skills', 'pilot'),
     ('Scientific and clinical evidence', 'founder, investor, expert', 'an evidence map: what is confirmed, what is claimed, what is missing', '/mvp/lsm/#skills', 'pilot'),
     ('Patents and rights', 'founder, buyer, licensee', 'a list of confirmed and unchecked rights', '/mvp/lsm/#skills', 'pilot'),
     ('Quality and manufacturing', 'founder', 'a list of quality requirements and gaps', '/mvp/lsm/#skills', 'pilot'),
     ('Market access', 'founder, buyer', 'a map of buyer and payer', '/mvp/lsm/#skills', 'pilot'),
     ('Stage economics', 'founder, fund', 'a stage budget with assumptions', '/mvp/lsm/#skills', 'pilot'),
     ('Project management', 'founder', 'a milestone plan and review conditions', '/mvp/lsm/#skills', 'pilot'),
     ('Expert review and passport update', 'expert, founder', 'an expert opinion and a new version of the asset passport', '/mvp/lsm/#skills', 'pilot'),
   ]),
   ('Calculations and models', 'Calculators inside the algorithms. They run in your browser; assumptions stay visible.', [
     ('Licence and option calculator (LICVERA)', 'founder, buyer, licensee', 'a value range for a licence and an option', '/catalog/brands/licvera/calculator/', 'site'),
     ('Market potential in the EAEU', 'founder, investor', 'a revenue scenario with sources', '/life-science/market-potential/', 'site'),
     ('Investment milestone', 'investor, fund', 'what a stage pays for and which risk it removes', '/mvp/#vekha', 'site'),
     ('Asset passport and evidence levels E0–E4', 'all roles', 'what is confirmed and by what, where the gaps are', '/mvp/kabinet/#obrazec', 'site'),
     ('Licence and option showcase', 'buyer, licensee', 'terms compared on fictional cards', '/catalog/brands/licvera/vitrina/', 'site'),
   ]),
   ('Methods', 'The methods behind the algorithms and skills. Details are in the catalogue.', [
     ('Source review', 'all roles', 'what a source confirms and what it does not', '/catalog/methods/evidence-review/', 'site'),
     ('Reproducibility', 'researcher, expert, investor', 'how to check that a result repeats', '/catalog/evidence/reproducibility/', 'site'),
     ('Rights and licences', 'founder, research organisation, buyer', 'who owns the result and what can be transferred', '/catalog/development/rights-and-licenses/', 'site'),
     ('Readiness levels', 'founder, investor', 'which stage the project is at and what comes next', '/catalog/development/readiness-levels/', 'site'),
     ('How to confirm demand', 'founder, researcher', 'from interest to a letter and an order', '/catalog/guides/confirm-demand/', 'site'),
     ('TRIZOS', 'founder, technology buyer', 'a method for hard contradictions: find a solution and check it with a small experiment', '/catalog/brands/trizos/', 'site'),
   ]),
  ],
  final_h='Outcome', final_p='A product is what you receive: an asset passport and a roadmap. A skill is the verifiable method used to make it. A tool is what you can try right now.',
  next='Next', b1=('/#founder-path', 'Founder path'), b2=('/for/', 'Choose your role'),
 ),
}
def methods_main(lang):
    M = METHODS[lang]; e = H.escape; o = []
    o.append(f'<nav aria-label="{"Путь по разделам" if lang=="ru" else "Breadcrumbs"}" class="crumbs"><a href="{pre(lang,"/")}">{e(M["crumbs"])}</a></nav><h1>{e(M["h1"])}</h1><p class="lead">{e(M["lead"])}</p>')
    o.append(f'<section aria-labelledby="pns-h" class="nvm-sec" id="pns"><h2 id="pns-h">{e(M["pns_h"])}</h2><ul class="nvm-pns">')
    for k, q, d, a, al in M['pns']:
        o.append(f'<li><p class="nvm-k">{e(k)}</p><p class="nvm-q">{e(q)}</p><p>{e(d)}</p><p><a href="{a}">{e(al)} →</a></p></li>')
    o.append('</ul></section>')
    for i, (h, p, items) in enumerate(M['secs'], 1):
        o.append(f'<section aria-labelledby="m{i}-h" class="nvm-sec" id="m{i}"><h2 id="m{i}-h"><span class="nvp-n">{i}</span>{e(h)}</h2><p class="nvm-kind">{e(M["kind"][i-1])}</p><p class="muted">{e(p)}</p><ul class="nvm-cards">')
        for t, who, res, u, st in items:
            kind = {'site': 'ok', 'pilot': 'acc', 'prep': 'warn'}[st]; lab = M['st_' + st]
            o.append(f'<li class="nvm-card"><div class="nvp-h"><h3><a href="{pre(lang,u)}">{e(t)}</a></h3><span class="nvp-pill {kind}">{e(lab)}</span></div>'
                     f'<p class="nvm-who">{e(M["who"])}: {e(who)}</p><p><b>{e(M["res"])}:</b> {e(res)}</p></li>')
        o.append('</ul></section>')
    o.append(f'<div class="nvp-final"><p class="nvp-fh">{e(M["final_h"])}</p><p>{e(M["final_p"])}</p></div>')
    o.append(f'<h2>{e(M["next"])}</h2><div class="actions"><a class="btn" href="{pre(lang,M["b1"][0])}">{e(M["b1"][1])}</a><a class="btn ghost" href="{pre(lang,M["b2"][0])}">{e(M["b2"][1])}</a></div>')
    return ''.join(o)
