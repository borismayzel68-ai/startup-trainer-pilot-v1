# -*- coding: utf-8 -*-
# Самопроверка автора (НЕ приёмка): экран «Заявка отправлена» — ссылки «куда дальше» (Вариант А). Заявки на Google Forms перехватываются, синтетика.
# usage: python3 e2e_variant_a_submit.py BASE OUT.json
import sys, json, re
from playwright.sync_api import sync_playwright
U = sys.argv[1].rstrip('/'); OUT = sys.argv[2]; R = {}; POSTS = []
def ok(k, v, ev=''): R[k] = {'pass': bool(v), 'ev': str(ev)[:300]}; print('PASS' if v else 'FAIL', k, str(ev)[:160])
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); mode = {'fail': False}
    def h(r):
        if mode['fail']: r.abort()
        else: POSTS.append(1); r.fulfill(status=200, body='ok')
    ctx.route(re.compile(r'https://docs\.google\.com/forms/.*'), h); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for lg, pre, bk, plan in (('ru', '', 'Вернуться на витрину', 'Открыть «Мой план»'), ('en', '/en', 'Back to the showcase', 'Open "My plan"'), ('de', '/de', 'Zurück zur Vitrine', '„Mein Plan“ öffnen')):
        pg.goto(U + pre + '/invitation/', wait_until='networkidle'); pg.wait_for_timeout(300)
        ok('N1_%s_hidden_before' % lg, pg.query_selector('#nv-next') is not None and not pg.is_visible('#nv-next'), '')
        sel = pg.query_selector('select[name=role]')
        if sel: pg.select_option('select[name=role]', index=1)
        pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]')
        for n in ('goal', 'srole'):
            pass
        n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_timeout(900)
        sent = len(POSTS) == n0 + 1
        ok('N2_%s_shown_after_send' % lg, sent and pg.is_visible('#nv-next'), 'posts+%d' % (len(POSTS) - n0))
        if sent:
            hs = pg.eval_on_selector_all('#nv-next a', 'a=>a.map(x=>[x.getAttribute("href"),x.textContent.trim()])')
            ok('N3_%s_two_links' % lg, hs == [[pre + '/#vitrina', bk], [pre + '/mvp/kabinet/', plan]], hs)
    # переходы по ссылкам живые
    pg.goto(U + '/invitation/', wait_until='networkidle'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]')
    if pg.query_selector('select[name=role]'): pg.select_option('select[name=role]', index=1)
    pg.click('button[type=submit]'); pg.wait_for_timeout(800); pg.click('#nv-next a:nth-child(3)'); pg.wait_for_load_state('networkidle')
    ok('N4_link_to_my_plan_opens', '/mvp/kabinet/' in pg.url and pg.query_selector('#nv-rcards') is not None, pg.url)
    # ошибка сети: ссылки не показываются как будто всё ушло
    mode['fail'] = True
    pg.goto(U + '/invitation/', wait_until='networkidle'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]')
    if pg.query_selector('select[name=role]'): pg.select_option('select[name=role]', index=1)
    pg.click('button[type=submit]'); pg.wait_for_timeout(1200)
    ok('N5_hidden_on_network_error', not pg.is_visible('#nv-next'), '')
    mode['fail'] = False
    # форма «submit» (с самопроверкой): обе ссылки + прежняя ссылка на самопроверку
    pg.goto(U + '/submit/', wait_until='networkidle'); ok('N6_submit_has_next_block', pg.query_selector('#nv-next') is not None and pg.query_selector('#nv-tolsm') is not None, '')
    ok('N7_no_js_errors', not errs, errs)
    b.close()
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); f = [k for k, v in R.items() if not v['pass']]
print('ИТОГО: %d/%d' % (len(R) - len(f), len(R)), 'не прошли:', f); sys.exit(1 if f else 0)
