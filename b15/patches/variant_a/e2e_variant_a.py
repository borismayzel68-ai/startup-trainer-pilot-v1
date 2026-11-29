# -*- coding: utf-8 -*-
# Самопроверка автора правки (НЕ приёмка): «Мой план» — срок и стоимость следующего шага (Вариант А, п. 5).
# usage: python3 e2e_variant_a.py BASE OUT.json      BASE — адрес раздачи b15/preview, например http://localhost:8766
import sys, json, re
from playwright.sync_api import sync_playwright
U = sys.argv[1].rstrip('/'); OUT = sys.argv[2]; R = {}
def ok(k, v, ev=''):
    R[k] = {'pass': bool(v), 'ev': str(ev)[:300]}; print('PASS' if v else 'FAIL', k, str(ev)[:160])
PLANS = {  # состояние самопроверки LSM (sessionStorage nvlsm)
 'early_clin': dict(title='Тест', stage='Прототип', dir='dig', z=dict(ip='nod', tech='doc', clin='word', reg='nod', com='nod')),
 'late_com':   dict(title='Тест', stage='Продажи', dir='dig', z=dict(ip='nod', tech='nod', clin='nod', reg='nod', com='nod')),
 'care_reg':   dict(title='Тест', stage='Прототип', dir='care', z=dict(ip='doc', tech='doc', clin='doc', reg='nod', com='doc')),
 'all_doc':    dict(title='Тест', stage='Прототип', dir='dig', z=dict(ip='doc', tech='doc', clin='doc', reg='doc', com='doc')),
}
FORB = [r'\bE[0-4]\b', r'(?i)гарантир\w*|guarantee\w*|garantier\w*', r'(?<!не )подтвержд[её]н\w*', r'доказан\w*', r'(?i)вероятност\w* успех\w*', r'(?i)gpt|claude|gemini|grok|openai|anthropic']
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    def setup(plan=None, passport=None, path='/mvp/kabinet/'):
        pg.goto(U + '/mvp/lsm/', wait_until='domcontentloaded')   # тот же origin
        pg.evaluate('([p,q])=>{sessionStorage.clear();localStorage.clear();if(p)sessionStorage.setItem("nvlsm",JSON.stringify(p));if(q)localStorage.setItem("nv-proj-v1",JSON.stringify(q));}', [PLANS.get(plan), passport])
        pg.goto(U + path, wait_until='networkidle'); pg.wait_for_timeout(250)
    def est(): return pg.inner_text('#nv-est') if pg.query_selector('#nv-est') else None
    # K1: плана нет — блока нет, кнопка пройти самопроверку остаётся
    setup(None); ok('K1_no_plan_no_block', est() is None and 'Пройти самопроверку' in pg.inner_text('#nv-kab'), '')
    # K2: план есть, паспорта нет — шаг назван, срок и стоимость «НЕТ ДАННЫХ», ни одной цифры
    setup('early_clin'); t = est() or ''
    ok('K2_block_present', 'Срок и стоимость следующего шага — гипотеза' in t, t[:90].replace('\n', ' '))
    ok('K2_first_open_step_is_clin', 'Клиника' in t and 'Протокол и отчёт клинического применения' in t, '')
    ok('K2_term_nodata', 'НЕТ ДАННЫХ — срок не назван' in t, ''); ok('K2_cost_nodata', 'НЕТ ДАННЫХ — стоимость не названа' in t, '')
    ok('K2_no_digits_invented', not re.search(r'\d', t), 'цифр в блоке: %d' % len(re.findall(r'\d', t)))
    ok('K2_disclaimer', 'цифра без источника не показывается' in t and 'не обещание и не прайс' in t, '')
    ok('K2_links', pg.query_selector('#nv-est a[href="/mvp/lsm/project/"]') is not None and pg.query_selector('#nv-est a[href="/invitation/?goal=lsm&role=developer"]') is not None, '')
    # K3: стадия «Продажи» — другой порядок зон (как в NVPLAN)
    setup('late_com'); t = est() or ''; ok('K3_late_stage_first_is_com', 'Следующий шаг по плану: Продажи' in t, t[:140].replace('\n', ' '))
    # K4: для ухода/ветеринарии регуляторный шаг без «класса изделия»
    setup('care_reg'); t = est() or ''; ok('K4_care_reg_text', 'Письменная позиция специалиста' in t and 'класс' not in t.lower().replace('классификац', ''), t[:200].replace('\n', ' '))
    # K5: все зоны закрыты — следующего шага нет, срока и стоимости нет
    setup('all_doc'); t = est() or ''; ok('K5_all_docs_no_step', 'следующего шага по плану нет' in t and pg.query_selector('#nv-est-term') is None and pg.query_selector('#nv-est-cost') is None, t[:120].replace('\n', ' '))
    # K6: запись посетителя с источником показывается как его запись
    setup('early_clin', {'rul': {'due': '2026-12-20'}, 'exp': [{'h': 'Протокол на внешней выборке', 'cost': 'смета исполнителя в письме, 3 недели'}]}); t = est() or ''
    ok('K6_due_shown', '2026-12-20' in t and 'ваша запись в паспорте проекта' in t, ''); ok('K6_cost_shown_with_source', 'смета исполнителя в письме, 3 недели' in t and 'шаг паспорта: Протокол на внешней выборке' in t, '')
    # K7: цифра без источника не показывается
    setup('early_clin', {'exp': [{'h': 'Шаг', 'cost': '500000'}]}); t = est() or ''
    ok('K7_figure_without_source_hidden', '500000' not in t and 'у цифры нет источника' in t, t[-260:].replace('\n', ' '))
    # K8: «НЕТ ДАННЫХ» в паспорте не превращается в цифру; следующая строка с источником подхватывается
    setup('early_clin', {'exp': [{'h': 'A', 'cost': 'НЕТ ДАННЫХ'}, {'h': 'B', 'cost': 'договор, два месяца'}]}); t = est() or ''; ok('K8_skip_nodata_take_next', 'договор, два месяца' in t and 'шаг паспорта: B' in t, '')
    # K9: разметка из паспорта не исполняется
    setup('early_clin', {'rul': {'due': '2026-12-20'}, 'exp': [{'h': '<b id=hh>h</b>', 'cost': '<img src=x onerror="window.__x=1"> смета подрядчика'}]})
    ok('K9_no_html_injection', pg.query_selector('#nv-est img') is None and pg.query_selector('#hh') is None and pg.evaluate('window.__x') is None, '')
    # K10: неверная дата не показывается
    setup('early_clin', {'rul': {'due': 'завтра'}}); t = est() or ''; ok('K10_bad_date_ignored', 'завтра' not in t and 'НЕТ ДАННЫХ — срок не назван' in t, '')
    # K11: сломанный JSON в хранилище не ломает страницу
    pg.goto(U + '/mvp/lsm/', wait_until='domcontentloaded'); pg.evaluate('()=>{sessionStorage.setItem("nvlsm",JSON.stringify({title:"T",stage:"Прототип",dir:"dig",z:{ip:"nod",tech:"nod",clin:"nod",reg:"nod",com:"nod"}}));localStorage.setItem("nv-proj-v1","{не json");}')
    pg.goto(U + '/mvp/kabinet/', wait_until='networkidle'); ok('K11_broken_passport_json', (est() or '').count('НЕТ ДАННЫХ') >= 2, '')
    # K12: тексты на всех языках, ссылки с префиксом языка
    for lg, h, nd, pre in (('en', 'Time and cost of the next step — a hypothesis', 'NO DATA — no date given', '/en'), ('de', 'Zeit und Kosten des nächsten Schritts — eine Hypothese', 'KEINE DATEN — kein Termin genannt', '/de')):
        setup('early_clin', None, '/%s/mvp/kabinet/' % lg); t = est() or ''
        ok('K12_%s_texts' % lg, h in t and nd in t, t[:100].replace('\n', ' '))
        ok('K12_%s_links_prefixed' % lg, pg.query_selector('#nv-est a[href="%s/mvp/lsm/project/"]' % pre) is not None and pg.query_selector('#nv-est a[href="%s/invitation/?goal=lsm&role=developer"]' % pre) is not None, '')
    # K13: запретные формулировки в блоке (все три языка, разные состояния)
    bad = []
    for lg in ('', '/en', '/de'):
        for plan in ('early_clin', 'late_com', 'care_reg', 'all_doc'):
            setup(plan, {'rul': {'due': '2026-12-20'}, 'exp': [{'h': 'X', 'cost': 'смета, 2 недели'}]}, lg + '/mvp/kabinet/'); t = est() or ''
            for rx in FORB:
                m = re.search(rx, t)
                if m: bad.append((lg, plan, m.group(0)))
    ok('K13_forbidden_terms_clean', not bad, bad)
    # K14: 390 px без горизонтальной прокрутки
    ctx2 = b.new_context(viewport={'width': 390, 'height': 800}); p2 = ctx2.new_page()
    p2.goto(U + '/mvp/lsm/', wait_until='domcontentloaded'); p2.evaluate('p=>{sessionStorage.setItem("nvlsm",JSON.stringify(p));localStorage.setItem("nv-proj-v1",JSON.stringify({rul:{due:"2026-12-20"},exp:[{h:"Очень длинное название шага паспорта для проверки переноса строк",cost:"смета исполнителя в письме на несколько страниц текста"}]}));}', PLANS['early_clin'])
    p2.goto(U + '/mvp/kabinet/', wait_until='networkidle'); p2.wait_for_timeout(250)
    sw = p2.evaluate('document.documentElement.scrollWidth'); ok('K14_390_no_hscroll', sw <= 391 and p2.query_selector('#nv-est') is not None, 'scrollWidth=%s' % sw)
    ok('K15_no_js_errors', not errs, errs)
    b.close()
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
f = [k for k, v in R.items() if not v['pass']]
print('ИТОГО: %d/%d' % (len(R) - len(f), len(R)), 'не прошли:', f); sys.exit(1 if f else 0)
