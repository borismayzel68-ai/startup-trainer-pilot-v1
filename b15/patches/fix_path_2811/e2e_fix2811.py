# -*- coding: utf-8 -*-
# Самопроверка интегратора (НЕ приёмка): сценарии E2E-R1, Y1, Y3, Y4, Y6, Y7, Y9, G1…G6 из audit_cabinets_2811/scenarios.md.
# usage: python3 e2e_fix2811.py BASE OUT.json   (все POST на docs.google.com/forms перехватываются, заявки не уходят; синтетика)
import sys, json, re, urllib.parse, os
from playwright.sync_api import sync_playwright
U = sys.argv[1].rstrip('/'); OUT = sys.argv[2]; R = {}
PREV = '/workspace/b15/preview'
def ok(k, v, ev=''): R[k] = {'pass': bool(v), 'ev': str(ev)[:300]}; print('PASS' if v else 'FAIL', k, str(ev)[:200])
POSTS = []
def route_forms(ctx):
    def h(r):
        POSTS.append(r.request.post_data or ''); r.fulfill(status=200, body='ok')
    ctx.route(re.compile(r'https://docs\.google\.com/forms/.*'), h)
def body_vals(s): return dict(urllib.parse.parse_qsl(s))
def allvals(s): return ' '.join(v for _, v in urllib.parse.parse_qsl(s))
FORB = [r'Artgen', r'Rounds', r'Inpart', r'\bE[0-4]\b', r'(?i)gpt|claude|gemini|grok|openai|anthropic']
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); route_forms(ctx); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    # ---------- E2E-R1
    pg.goto(U + '/mvp/lsm/project/', wait_until='networkidle'); pg.click('#nv-pex'); pg.wait_for_timeout(400)
    pg.click('a[href="/invitation/?goal=passport"]'); pg.wait_for_selector('#nv-form'); pg.wait_for_timeout(600)
    msg = pg.input_value('textarea[name=message]'); role = pg.input_value('select[name=role]')
    ok('R1_message_has_passport', '[passport_summary v1]' in msg and 'Утверждения' in msg and len(msg) > 300, f'{len(msg)} знаков')
    ok('R1_role_prefilled', role == 'developer', role)
    ok('R1_note_visible', pg.locator('#nv-passnote').is_visible() and 'уйдёт куратору' in pg.inner_text('#nv-passnote'), pg.inner_text('#nv-passnote')[:80])
    ok('R1_download_btn', pg.locator('#nv-passdl').is_visible(), '')
    with pg.expect_download() as d: pg.click('#nv-passdl')
    j = json.load(open(d.value.path())); ok('R1_download_json', 'claims' in j and 'rul' in j, list(j)[:4])
    pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])')
    ok('R1_post_contains_passport', len(POSTS) == n0 + 1 and '[passport_summary v1]' in allvals(POSTS[-1]) and 'synthetic@example.test' in allvals(POSTS[-1]) and 'passport' in allvals(POSTS[-1]), len(POSTS[-1]))
    ok('R1_success_says_attached', 'приложена' in pg.inner_text('#nv-ok'), pg.inner_text('#nv-ok')[:160])
    # R1b: слишком большой паспорт — не приложен, честно сказано
    pg.evaluate("""()=>{var s=JSON.parse(localStorage.getItem('nv-proj-v1'));for(var i=0;i<40;i++)s.claims.push({t:'Утверждение '+i+' '+'x'.repeat(200),src:'только слова',doc:'',ind:'нет',who:''});localStorage.setItem('nv-proj-v1',JSON.stringify(s));}""")
    pg.goto(U + '/invitation/?goal=passport', wait_until='networkidle'); pg.wait_for_timeout(500)
    ok('R1b_big_not_attached', '[passport_summary' not in pg.input_value('textarea[name=message]') and 'НЕ приложен' in pg.inner_text('#nv-passnote') and pg.locator('#nv-passdl').is_visible(), pg.inner_text('#nv-passnote')[:100])
    pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])')
    ok('R1b_success_honest', 'НЕ приложен' in pg.inner_text('#nv-ok') and '[passport_summary' not in allvals(POSTS[-1]), pg.inner_text('#nv-ok')[:160])
    # R1c: пустой паспорт
    pg.evaluate("localStorage.removeItem('nv-proj-v1')"); pg.goto(U + '/invitation/?goal=passport', wait_until='networkidle'); pg.wait_for_timeout(500)
    ok('R1c_empty_says_so', 'пуст' in pg.inner_text('#nv-passnote') and pg.locator('#nv-passdl').count() == 0, pg.inner_text('#nv-passnote')[:100])
    pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])')
    ok('R1c_success_honest', 'не приложен' in pg.inner_text('#nv-ok'), pg.inner_text('#nv-ok')[:120])
    # R1d: пользователь удалил сводку
    pg.goto(U + '/mvp/lsm/project/', wait_until='networkidle'); pg.click('#nv-pex'); pg.wait_for_timeout(300); pg.goto(U + '/invitation/?goal=passport', wait_until='networkidle'); pg.wait_for_timeout(400)
    pg.fill('textarea[name=message]', 'просто вопрос'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])')
    ok('R1d_deleted_honest', 'НЕ приложен' in pg.inner_text('#nv-ok') and '[passport_summary' not in allvals(POSTS[-1]), pg.inner_text('#nv-ok')[:120])
    # R1e: другая цель — сводки нет
    pg.goto(U + '/invitation/?goal=pilot&role=clinic', wait_until='networkidle'); ok('R1e_other_goal_no_box', pg.locator('#nv-passbox').count() == 0 or not pg.locator('#nv-passbox').is_visible(), '')
    # ---------- Y3
    pg.goto(U + '/#vitrina', wait_until='networkidle'); pg.fill('#nv-q', 'xyz'); pg.wait_for_timeout(300)
    a = pg.locator('#nv-none a'); ok('Y3_none_link', pg.locator('#nv-none').is_visible() and a.count() == 1 and a.get_attribute('href') == '/invitation/?goal=request' and 'Описать задачу' in a.inner_text(), pg.inner_text('#nv-none')[:120])
    # ---------- Y4
    for u in ('/card/?id=XXX', '/card/'):
        pg.goto(U + u, wait_until='networkidle'); pg.wait_for_selector('#nv-detail .cardnone'); t = pg.inner_text('main')
        l1 = pg.locator('#nv-detail a[href="/submit/"]'); l2 = pg.locator('#nv-detail a[href="/#vitrina"]')
        ok('Y4_card_' + u, 'Карточка не найдена' in t and l1.count() == 1 and 'Описать задачу' in l1.inner_text() and l2.count() == 1 and 'Вернуться к витрине' in l2.inner_text(), t[:100].replace('\n', ' '))
    for pre, lab in (('/en', 'Card not found'), ('/de', 'Karte nicht gefunden')):
        pg.goto(U + pre + '/card/?id=XXX', wait_until='networkidle'); pg.wait_for_selector('#nv-detail .cardnone'); ok('Y4_card' + pre, lab in pg.inner_text('#nv-detail') and pg.locator('#nv-detail a[href="%s/submit/"]' % pre).count() == 1, pg.inner_text('#nv-detail')[:80].replace('\n', ' '))
    # ---------- Y6
    pg.goto(U + '/submit/', wait_until='networkidle'); pg.fill('[name=title]', 'Синтетический тест'); pg.fill('[name=result]', 'Синтетический результат'); pg.select_option('[name=dir]', index=2)
    pg.check('[name=consent]'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]')
    leg = pg.inner_text('fieldset:has(input[name=srole]) legend'); n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_timeout(400)
    ok('Y6_role_starred', '*' in leg, leg)
    ok('Y6_role_highlighted', pg.locator('fieldset.nv-bad:has(input[name=srole])').count() == 1 and pg.locator('fieldset.nv-bad:has(input[name=srole]) .nv-ferr').count() == 1 and pg.locator('#nv-need').is_visible(), pg.inner_text('#nv-need')[:80])
    ok('Y6_no_post', len(POSTS) == n0, '')
    ok('Y6_only_role_marked', pg.locator('fieldset.nv-bad').count() == 1, pg.locator('fieldset.nv-bad').count())
    pg.check('input[name=srole][value=startup]'); ok('Y6_highlight_clears', pg.locator('fieldset.nv-bad').count() == 0, '')
    pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])'); ok('Y6_submit_ok_after_role', len(POSTS) == n0 + 1, '')
    # invitation: роль обязательна
    pg.goto(U + '/invitation/?goal=pilot', wait_until='networkidle'); lab = pg.inner_text('label[for=nv-role]'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_timeout(300)
    ok('Y6b_invitation_role', '*' in lab and pg.locator('fieldset.nv-bad:has(select[name=role])').count() == 1 and len(POSTS) == n0, lab)
    # ---------- Y7
    pg.goto(U + '/invitation/?goal=pilot&role=clinic', wait_until='networkidle'); ph = {}
    for v in ['+49 151 12345678', '+7 999 123-45-67', '8 (999) 123-45-67']:
        pg.fill('[name=contact]', v); pg.check('[name=pdconsent]'); n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_timeout(250)
        t = pg.inner_text('#nv-cneed'); ph[v] = t
        ok('Y7_phone ' + v, pg.locator('#nv-cneed').is_visible() and 'Телефон мы не принимаем' in t and 'Telegram' in t and 'почт' in t and len(POSTS) == n0, t[:90])
    pg.fill('[name=contact]', 'x@y'); pg.click('button[type=submit]'); pg.wait_for_timeout(250); t = pg.inner_text('#nv-cneed'); ok('Y7_bad_email_generic', 'Телефон' not in t and 'Укажите почту или Telegram' in t, t[:90])
    pg.fill('[name=contact]', '12'); pg.click('button[type=submit]'); pg.wait_for_timeout(250); t = pg.inner_text('#nv-cneed'); ok('Y7_short_generic', 'Телефон' not in t, t[:60])
    pg.fill('[name=contact]', '@synthetic_tg'); n0 = len(POSTS); pg.click('button[type=submit]'); pg.wait_for_selector('#nv-ok:not([hidden])'); ok('Y7_telegram_ok', len(POSTS) == n0 + 1, '')
    for pre, key in (('/en', 'phone numbers'), ('/de', 'Telefonnummern')):
        pg.goto(U + pre + '/invitation/?goal=pilot&role=clinic', wait_until='networkidle'); pg.fill('[name=contact]', '+49 151 12345678'); pg.check('[name=pdconsent]'); pg.click('button[type=submit]'); pg.wait_for_timeout(250)
        ok('Y7_phone' + pre, key in pg.inner_text('#nv-cneed'), pg.inner_text('#nv-cneed')[:80])
    # ---------- Y1 EN/DE
    for pre, note, lnk in (('/en', 'The tool is currently available in Russian', 'Open the Russian version'), ('/de', 'Das Werkzeug ist derzeit auf Russisch verfügbar', 'Russische Version öffnen')):
        pg.goto(U + pre + '/mvp/lsm/project/', wait_until='networkidle'); t = pg.inner_text('main'); a = pg.locator('#nv-ract a[hreflang=ru]')
        menu = pg.locator('header.top nav a[href*="lsm/project"], header.top .ddp a[href*="lsm/project"]').count()
        ok('Y1_stub' + pre, note in t and a.count() == 1 and a.get_attribute('href') == '/mvp/lsm/project/' and lnk in a.inner_text(), t[:140].replace('\n', ' '))
        ok('Y1_not_in_menu' + pre, menu == 0, menu)
    for pre in ('/en', '/de'):
        pg.goto(U + pre + '/', wait_until='networkidle'); ok('Y1_home_menu_no_passport' + pre, pg.locator('header.top a[href*="lsm/project"]').count() == 0, '')
    # ---------- Мой план
    for pre, word in (('', 'Мой план'), ('/en', 'My plan'), ('/de', 'Mein Plan')):
        pg.goto(U + pre + '/mvp/kabinet/', wait_until='networkidle'); h1 = pg.inner_text('h1'); dd = pg.inner_text('header.top .ddp') if pg.locator('header.top .ddp').count() else ''
        pg.locator('header.top details.dd summary').click(); dd = pg.inner_text('header.top .ddp')
        ok('plan_h1' + pre, h1.startswith(word) and re.search(r'(?i)кабинет|cabinet|kabinett', h1) is None, h1)
        ok('plan_menu' + pre, word in dd and re.search(r'(?i)кабинет|cabinet|kabinett', dd) is None, dd.replace('\n', ' ')[:200])
        ok('plan_url_kept' + pre, pg.locator('header.top .ddp a[href="%s/mvp/kabinet/"]' % pre).count() == 1, '')
        t = pg.inner_text('main'); ok('plan_page_no_kabinet' + pre, re.search(r'(?i)кабинет|cabinet|kabinett', t) is None, re.findall(r'(?i).{20}(?:кабинет|cabinet|kabinett).{20}', t)[:2])
    # ---------- G1 (RU, 1280)
    def g1(pgx, tag):
        pgx.goto(U + '/', wait_until='domcontentloaded'); pgx.evaluate('localStorage.clear();sessionStorage.clear()')
        pgx.goto(U + '/for/startups/', wait_until='networkidle'); pgx.click('a[href="/submit/?role=startup"]'); pgx.wait_for_selector('#nv-form')
        okr = pgx.locator('input[name=srole][value=startup]').is_checked()
        pgx.fill('[name=title]', 'Синтетическая технология G1'); pgx.fill('[name=result]', 'Синтетический результат G1'); pgx.select_option('[name=dir]', index=3); pgx.select_option('[name=stage]', index=3); pgx.select_option('[name=doc_tech]', 'doc')
        pgx.check('[name=consent]'); pgx.fill('[name=contact]', 'synthetic@example.test'); pgx.check('[name=pdconsent]'); n0 = len(POSTS); pgx.click('button[type=submit]'); pgx.wait_for_selector('#nv-ok:not([hidden])')
        ok1 = okr and len(POSTS) == n0 + 1 and re.search(r'NV-\d{8}-\d{4}', pgx.inner_text('#nv-ok')) is not None
        pgx.click('#nv-tolsm a'); pgx.wait_for_load_state('networkidle'); ok2 = '/mvp/lsm/?from=submit' in pgx.url and pgx.input_value('[name=title]') == 'Синтетическая технология G1'
        pgx.click('a[href="/mvp/lsm/project/?from=lsm"]'); pgx.wait_for_load_state('networkidle'); pgx.wait_for_timeout(300)
        pgx.wait_for_selector('#nv-lsm-take', timeout=8000); pgx.click('#nv-lsm-take'); pgx.wait_for_timeout(600)
        st = pgx.evaluate("localStorage.getItem('nv-proj-v1')") or ''
        ok(tag, ok1 and ok2 and 'Синтетическая технология G1' in st, f'submit={ok1} lsm={ok2} passport_has_title={"Синтетическая технология G1" in st}')
    g1(pg, 'G1_desktop')
    mctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); route_forms(mctx); mp = mctx.new_page(); merrs = []; mp.on('pageerror', lambda e: merrs.append(str(e)))
    g1(mp, 'G1_mobile390'); ok('G1_no_js_errors', not errs and not merrs, (errs + merrs)[:3])
    # ---------- G2
    n = 0; good = 0; bad = []
    for pre in ('', '/en', '/de'):
        for goal, role in (('investor', 'fund'), ('pilot', 'clinic'), ('license', 'pharma'), ('expert', 'expert'), ('data', 'researcher'), ('transfer', 'expert')):
            n += 1; pg.goto(U + pre + '/invitation/?goal=%s&role=%s' % (goal, role), wait_until='networkidle'); pg.wait_for_timeout(150)
            g_ok = pg.locator('input[name=goal][value=%s]' % goal).is_checked() and pg.input_value('[name=role]') == role
            if goal == 'license': g_ok = g_ok and pg.locator('[name=territory]').is_visible() and pg.locator('[name=territory_text]').is_visible() and pg.locator('[name=option_term]').is_visible()
            pg.fill('[name=message]', 'Синтетика G2'); pg.fill('[name=contact]', 'synthetic@example.test'); pg.check('[name=pdconsent]'); n0 = len(POSTS); pg.click('button[type=submit]')
            try: pg.wait_for_selector('#nv-ok:not([hidden])', timeout=4000)
            except Exception: g_ok = False
            g_ok = g_ok and len(POSTS) == n0 + 1
            good += g_ok
            if not g_ok: bad.append((pre, goal))
    ok('G2_18_variants', good == n == 18, f'{good}/{n} {bad}')
    # ---------- G3
    cards = json.load(open(PREV + '/assets/cards.json'))['cards']; good = 0; bad = []
    for c in cards:
        pg.goto(U + '/card/?id=' + urllib.parse.quote(c['id']), wait_until='domcontentloaded'); pg.wait_for_selector('#nv-detail .grid-c, #nv-detail .cardnone', timeout=8000)
        if pg.locator('#nv-detail .cardnone').count() == 0 and pg.locator('#nv-detail a[href^="/invitation/"]').count() >= 1: good += 1
        else: bad.append(c['id'])
    ok('G3_cards_59', good == len(cards) == 59, f'{good}/{len(cards)} {bad[:3]}')
    # ---------- G4
    red = json.load(open('/workspace/b15/qa/redirects_b15.json')); good = 0; bad = []
    for stub, tgt in red.items():
        path = '/' + stub[:-len('index.html')] if stub.endswith('index.html') else '/' + stub
        pg.goto(U + path, wait_until='load'); pg.wait_for_timeout(120)
        cur = pg.url.replace(U, '')
        t0 = tgt.split('#')[0]
        exists = os.path.exists(PREV + t0.split('?')[0] + ('index.html' if t0.split('?')[0].endswith('/') else '')) or t0 == '/'
        if cur.split('#')[0] == t0 and exists: good += 1
        else: bad.append((stub, cur, tgt))
    ok('G4_redirects_94', good == len(red) == 94, f'{good}/{len(red)} {bad[:2]}')
    # ---------- G5 (390, 30 страниц)
    pages = ['/', '/for/', '/for/startups/', '/for/researchers/', '/for/experts/', '/for/funds/', '/for/investors/', '/for/licensees/', '/for/technology-buyers/', '/for/scientific-organizations/', '/transfer/', '/mvp/kabinet/', '/mvp/', '/mvp/lsm/', '/mvp/lsm/project/', '/submit/', '/invitation/', '/invitation/?goal=passport', '/showcase/method/', '/card/?id=XXX', '/card/?id=%D0%9F-01', '/mission/', '/tasks/', '/en/', '/en/submit/', '/en/mvp/lsm/', '/en/invitation/', '/de/', '/de/submit/', '/de/mvp/lsm/', '/en/mvp/lsm/project/', '/de/mvp/lsm/project/', '/en/mvp/kabinet/', '/de/mvp/kabinet/']
    ov = []
    for p_ in pages:
        mp.goto(U + p_, wait_until='networkidle'); mp.wait_for_timeout(150)
        sw = mp.evaluate('document.documentElement.scrollWidth')
        if sw > 390: ov.append((p_, sw))
    # проблемные состояния на 390
    mp.goto(U + '/#vitrina', wait_until='networkidle'); mp.fill('#nv-q', 'xyz'); mp.wait_for_timeout(200); sw = mp.evaluate('document.documentElement.scrollWidth'); 
    if sw > 390: ov.append(('vitrina-empty', sw))
    mp.goto(U + '/submit/', wait_until='networkidle'); mp.click('button[type=submit]'); mp.wait_for_timeout(300); sw = mp.evaluate('document.documentElement.scrollWidth')
    if sw > 390: ov.append(('submit-errors', sw))
    mp.goto(U + '/mvp/lsm/project/', wait_until='networkidle'); mp.click('#nv-pex'); mp.wait_for_timeout(300); mp.goto(U + '/invitation/?goal=passport', wait_until='networkidle'); mp.wait_for_timeout(500); sw = mp.evaluate('document.documentElement.scrollWidth')
    if sw > 390: ov.append(('invitation-passport', sw))
    ok('G5_390_no_hscroll', not ov, f'{len(pages)+3} страниц/состояний; переполнение: {ov}')
    # ---------- G6 запретные слова (видимый текст)
    hits = []
    for p_ in pages + ['/404.html', '/catalog/brands/lsm/', '/en/for/', '/de/for/']:
        pg.goto(U + p_, wait_until='networkidle'); t = pg.inner_text('body')
        for rx in FORB:
            for m in re.finditer(rx, t): hits.append((p_, m.group(0)))
    hits += [('cards.json', m) for m in re.findall(r'Artgen|Rounds|Inpart|\bE[0-4]\b', open(PREV + '/assets/cards.json', encoding='utf-8').read())]
    ok('G6_forbidden_clean', not hits, hits[:5])
    # ---------- Y9 (локально отдаётся файл /404.html; на живом Surge — реальный 404)
    r = pg.goto(U + '/nonexistent-page/', wait_until='networkidle'); t = pg.inner_text('body'); st_ = r.status if r else 0
    ok('Y9_404_page', 'Страница не найдена' in t and 'surge.sh' not in t.lower() and pg.locator('a[href="/#vitrina"]').count() >= 1 and pg.locator('a[href="/submit/"]').count() >= 1, f'status={st_} {t[:80]!r}')
    r2 = pg.goto(U + '/404.html', wait_until='networkidle'); ok('Y9_404_file', 'Страница не найдена' in pg.inner_text('main') and pg.locator('header.top nav.main a').count() >= 4, r2.status)
    ok('no_js_errors_total', not errs, errs[:3])
    b.close()
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
f = [k for k, v in R.items() if not v['pass']]
print('TOTAL %d / %d' % (len(R) - len(f), len(R)), 'FAILED:', f)
