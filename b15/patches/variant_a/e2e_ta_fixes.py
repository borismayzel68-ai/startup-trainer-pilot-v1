# -*- coding: utf-8 -*-
# Самопроверка автора (НЕ приёмка): ТЗ PM от 29.11 — R1 (паспорт в заявке), Y7 (телефон), CONTRA (К1–К5). Только синтетика.
# usage: python3 e2e_ta_fixes.py BASE OUT.json
import sys, json, re
from playwright.sync_api import sync_playwright
U = sys.argv[1].rstrip('/'); OUT = sys.argv[2]; R = {}
def ok(k, v, ev=''): R[k] = {'pass': bool(v), 'ev': str(ev)[:300]}; print('PASS' if v else 'FAIL', k, str(ev)[:160])
OWN = {'claims': [], 'rights': [], 'exp': [{'h': 'Собственная гипотеза', 'x': 'Свой тест', 'cost': '15000 руб', 'due': '2026-12-20'}], 'actors': [], 'fin': [], 'data': [], 'fc': [],
       'reg': {}, 'grant': {'stage': 'Своя стадия XYZ', 'topic': 'своя тема QWE'}, 'rul': {'goal': 'Своя цель', 'act': 'Свой шаг', 'due': '2026-12-31', 'cost': '15000 руб'}, 'kill': {}, 'reg_hash': {}, '_u': 1}
PRE = {'ru': '', 'en': '/en', 'de': '/de'}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--no-sandbox'])
    def newpage(w=1280):
        c = b.new_context(viewport={'width': w, 'height': 900}); p = c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); return c, p, errs
    def msg(p): return p.eval_on_selector('[name=message]', 'e=>e.value')
    def to_form(p, lg):
        p.goto(U + PRE[lg] + '/invitation/?goal=passport', wait_until='networkidle'); p.wait_for_timeout(400)
    # ---- R1-1: путь А (пример), пометка «пример», сводка полная; RU/EN/DE
    for lg in ('ru', 'en', 'de'):
        c, p, errs = newpage()
        p.goto(U + '/mvp/lsm/project/?example=1', wait_until='networkidle'); p.wait_for_timeout(400)
        to_form(p, lg); m = msg(p)
        ok('R1-1_%s' % lg, all(x in m for x in ('Стадия:', 'Что нужно:', 'Следующий шаг:', 'Срок шага:', 'Цена шага:')) and p.is_visible('#nv-passex'), 'len=%d ex=%s' % (len(m), p.is_visible('#nv-passex')))
        ok('R1-6_%s' % lg, not re.search(r'(?<![A-Za-z0-9])E[0-4](?![A-Za-z0-9])', m) and 'ind=' not in m.replace('ind=нет', '').replace('ind=да', '') , 'no E0-E4')
        ok('R1-no_js_errors_%s' % lg, not errs, errs[:1]); c.close()
    # ---- R1-2: путь Б — только свои данные; потом правка паспорта обновляет заявку
    c, p, errs = newpage()
    p.goto(U + '/mvp/lsm/project/?example=1', wait_until='networkidle'); p.wait_for_timeout(300)
    p.evaluate("o=>localStorage.setItem('nv-proj-v1',JSON.stringify(o))", OWN)
    to_form(p, 'ru'); m = msg(p)
    ok('R1-2_own_only', 'Своя стадия XYZ' in m and 'Клиника А (синтетика)' not in m and 'пример (синтетика)' not in m and not p.is_visible('#nv-passex'), m[:120].replace('\n', ' | '))
    OWN2 = dict(OWN); OWN2['grant'] = {'stage': 'Новая стадия 777', 'topic': 'своя тема QWE'}
    p.evaluate("o=>localStorage.setItem('nv-proj-v1',JSON.stringify(o))", OWN2)
    p.evaluate("()=>window.dispatchEvent(new Event('pageshow'))"); p.wait_for_timeout(200)
    m2 = msg(p); ok('R1-2_updates_after_change', 'Новая стадия 777' in m2 and 'Своя стадия XYZ' not in m2, m2[:80].replace('\n', ' | '))
    # ---- R1-4: правка человека не теряется при перезагрузке
    p.fill('[name=message]', msg(p) + '\n\nМОЯ_ПРАВКА_42'); p.wait_for_timeout(100)
    p.reload(wait_until='networkidle'); p.wait_for_timeout(400); m3 = msg(p)
    ok('R1-4_edit_survives_reload', 'МОЯ_ПРАВКА_42' in m3 and m3.count('[passport_summary v1]') == 1, 'count=%d' % m3.count('[passport_summary v1]')); c.close()
    # ---- R1-3: путь В — паспорта нет
    for lg, phrase, b1, b2 in (('ru', 'Паспорт ещё не создан', 'Создать паспорт', 'Открыть пример'), ('en', 'has not been created yet', 'Create a passport', 'Open the example'), ('de', 'noch nicht erstellt', 'Pass erstellen', 'Beispiel öffnen')):
        c, p, errs = newpage(); to_form(p, lg); t = p.inner_text('#nv-passbox') if p.query_selector('#nv-passbox') else ''
        ok('R1-3_%s' % lg, msg(p) == '' and phrase in t and b1 in t and b2 in t and not errs, t[:100].replace('\n', ' | ')); c.close()
    # ---- R1-5: телефон 390px, текст не обрезан
    for lg in ('ru', 'en', 'de'):
        c, p, errs = newpage(390); p.goto(U + '/mvp/lsm/project/?example=1', wait_until='networkidle'); to_form(p, lg)
        ov = p.evaluate("()=>document.documentElement.scrollWidth-window.innerWidth")
        ok('R1-5_%s_390px_no_hscroll' % lg, ov <= 1, 'overflow=%s' % ov); c.close()
    # ---- Y7: телефон отклоняется; email и Telegram проходят; номер нигде не сохраняется
    for lg in ('ru', 'en', 'de'):
        c, p, errs = newpage(); posts = []
        c.route(re.compile(r'https://docs\.google\.com/forms/.*'), lambda r: (posts.append(r.request.post_data or ''), r.fulfill(status=200, body='ok')))
        p.goto(U + PRE[lg] + '/invitation/', wait_until='networkidle'); p.wait_for_timeout(300)
        if p.query_selector('select[name=role]'): p.select_option('select[name=role]', index=1)
        p.check('[name=pdconsent]')
        for ph in ('+49 89 1234567', '8 (912) 345-67-89', '0049 89 1234567'):
            p.fill('[name=contact]', ph); n0 = len(posts); p.click('button[type=submit]'); p.wait_for_timeout(300)
            ok('Y7-1_%s_%s' % (lg, ph[:6]), len(posts) == n0 and p.is_visible('#nv-cneed'), p.inner_text('#nv-cneed')[:60] if p.query_selector('#nv-cneed') else '')
        ok('Y7-2_%s_msg_lang' % lg, {'ru': 'Телефон', 'en': 'phone', 'de': 'Telefonnummern'}[lg] in p.inner_text('#nv-cneed'), p.inner_text('#nv-cneed')[:70])
        for good in ('synthetic@example.test', '@synthetic_user', 'https://t.me/synthetic_user'):
            p.goto(U + PRE[lg] + '/invitation/', wait_until='networkidle'); p.wait_for_timeout(200)
            if p.query_selector('select[name=role]'): p.select_option('select[name=role]', index=1)
            p.check('[name=pdconsent]'); p.fill('[name=contact]', good); n0 = len(posts); p.click('button[type=submit]'); p.wait_for_timeout(500)
            ok('Y7-3_%s_%s' % (lg, good[:8]), len(posts) == n0 + 1, 'posts+%d' % (len(posts) - n0))
        ok('Y7-4_%s_phone_not_sent_or_stored' % lg, not any(re.search(r'1234567|345-67-89', x) for x in posts) and not p.evaluate("()=>JSON.stringify(localStorage)+JSON.stringify(sessionStorage)").count('1234567'), ''); c.close()
    # ---- CONTRA (UI): подсказка с цитатами и классом, «Всё верно», отправка не блокируется
    c, p, errs = newpage()
    p.goto(U + '/mvp/lsm/project/', wait_until='networkidle'); p.wait_for_timeout(300)
    p.fill('#nv-in-text', 'Команда из одного человека, работаю один. Наши пять инженеров собрали стенд.'); p.click('#nv-in-run'); p.wait_for_timeout(300)
    t = p.inner_text('#nv-in-contra') if p.query_selector('#nv-in-contra') else ''
    ok('C-3_ui_hint_cites_both_and_class', 'Команда' in t and 'одного человека' in t and 'пять инженеров' in t and 'Уточните' in t, t[:160].replace('\n', ' '))
    ok('C-4_hint_does_not_block', p.is_visible('#nv-in-contra-ok') and p.is_enabled('#nv-in-add'), '')
    p.click('#nv-in-contra-ok'); p.wait_for_timeout(100)
    ok('C-ok_button_hides_hint', not p.is_visible('#nv-in-contra'), '')
    p.fill('#nv-in-text', 'Мы делаем прибор. Результаты тестов лежат в отчёте.'); p.click('#nv-in-run'); p.wait_for_timeout(300)
    ok('C-2_no_false_hint_on_clean_text', p.query_selector('#nv-in-contra') is None, ''); ok('C-no_js_errors', not errs, errs[:1]); c.close()
    c, p, errs = newpage(390)
    p.goto(U + '/mvp/lsm/project/', wait_until='networkidle'); p.fill('#nv-in-text', 'Нужно 2 млн на 12 месяцев. Тратим 400 тыс. в месяц.'); p.click('#nv-in-run'); p.wait_for_timeout(300)
    ok('C-5_390px_no_hscroll', p.evaluate("()=>document.documentElement.scrollWidth-window.innerWidth") <= 1, ''); c.close()
    b.close()
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
f = [k for k, v in R.items() if not v['pass']]; print('ИТОГО: %d/%d' % (len(R) - len(f), len(R)), 'FAIL:', f)
sys.exit(1 if f else 0)
