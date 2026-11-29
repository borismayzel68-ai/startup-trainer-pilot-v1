# -*- coding: utf-8 -*-
# b14 «рабочая витрина»: перестраивает дерево сайта. Аргумент: корень preview (после make_b14 базовых шагов).
import os, re, sys, json, html, shutil
R = sys.argv[1]
A = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(os.path.dirname(A), 'tools'); sys.path.insert(0, A); sys.path.insert(0, T)
from strings import S
import showcase_en as EN, showcase_de as DE
e = html.escape
WHOM_EN = {'клиник и хирургов':'clinics and surgeons','клиник и лабораторий':'clinics and laboratories','клиник и фармкомпаний':'clinics and pharma companies','клиник, врачей и пациентов':'clinics, doctors and patients','семей, пожилых людей и сервисов ухода':'families, older people and care services','владельцев животных и хозяйств':'animal owners and farms'}
CFG = json.load(open(os.path.join(os.path.dirname(A), 'form_patch', 'form_config.json'), encoding='utf-8'))
GOALMAP = {'pilot':'pilot','investor':'investment_interest','joint':'partnership','license':'license_or_acquisition','sales':'distribution','demo':'b2b_demo','request':'request_technology','submit':'submit_technology'}
cards = json.load(open(os.path.join(T, 'cards_b14.json'), encoding='utf-8'))
pend = json.load(open(os.path.join(T, 'showcase_pending.json'), encoding='utf-8'))
DIRS = {}; 
for c in cards: DIRS[c['dir']] = c['dirname']
DIR_ORDER = ['dig','dev','dx','bio','care','vet']
STAGES = ['Идея','Исследование','Прототип','Доклиника','Клиническая стадия','Ранние продажи','Продажи']
def tr_dir(k, lang): n = DIRS[k]; return n if lang=='ru' else (EN.DIR if lang=='en' else DE.DIR)[n]
def tr_stage(s, lang): return s if lang=='ru' else (EN.STAGE if lang=='en' else DE.STAGE)[s]

# 1) сохранить тело методики до очистки
meth = {}
for lang, pre in (('ru',''),('en','en/'),('de','de/')):
    p = os.path.join(R, pre+'showcase/method/index.html'); h = open(p, encoding='utf-8').read()
    m = re.search(r'<main[^>]*>(.*?)</main>', h, re.S); meth[lang] = m.group(1)
old_pages = []
for d, _, fs in os.walk(R):
    for f in fs:
        if f.endswith('.html'): old_pages.append(os.path.relpath(os.path.join(d, f), R))
# 2) очистить дерево: оставить шрифты, логотипы, favicon
for x in os.listdir(R):
    p = os.path.join(R, x)
    if x in ('assets', 'favicon.svg', 'CNAME'): continue
    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
for x in os.listdir(os.path.join(R, 'assets')):
    if x in ('fonts', 'logos'): continue
    p = os.path.join(R, 'assets', x); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
for x in os.listdir(os.path.join(R, 'assets', 'logos')):
    if x != 'nocvela-mark-light.svg': os.remove(os.path.join(R, 'assets', 'logos', x))
def wr(rel, s):
    p = os.path.join(R, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
shutil.copy(os.path.join(A, 'app.css'), os.path.join(R, 'assets/app.css'))
shutil.copy(os.path.join(A, 'app.js'), os.path.join(R, 'assets/app.js'))
shutil.copy(os.path.join(A, 'lead.js'), os.path.join(R, 'assets/lead.js'))
# 3) данные карточек
pub = []
for c in cards:
    pub.append(dict(id=c['id'], dir=c['dir'], stage=c['stage'], track=c['track'], f5=c['f5'], gap5=c['gap5'] or '', res5=c['res5'], rel3=c['rel3'], why=c.get('why'),
        desc=dict(ru=c['desc'], en=EN.DESC[c['desc']], de=DE.DESC[c['desc']]),
        whom=dict(ru=c['whom'], en=WHOM_EN[c['whom']], de=DE.WHOM[c['whom']])))
wr('assets/cards.json', json.dumps(dict(version='b14-app-2026-11-18', note='Обезличенные карточки; источник — справки проектов, сверка 18.11.2026', cards=pub, pending=[dict(id=p['id'], status=p['status']) for p in pend]), ensure_ascii=False))
FORMJS = json.dumps(dict(form_action=CFG['form_action'], entries=CFG['entries'], goal_map=GOALMAP, test_id=CFG.get('test_technology_id','P-TEST')), ensure_ascii=False)

MARK = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="#9AA6CF" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4L5 19h14Z"/><path d="M12 4l2 9 5 6"/><circle cx="12" cy="4" r="1.8" fill="#F2B65A" stroke="#F2B65A"/><circle cx="5" cy="19" r="1.8" fill="#F2B65A" stroke="#F2B65A"/><circle cx="19" cy="19" r="1.8" fill="#F2B65A" stroke="#F2B65A"/><circle cx="14" cy="13" r="1.5" fill="#F2B65A" stroke="#F2B65A"/></svg>'
PATHS = ('', 'submit/', 'showcase/method/', 'invitation/')
def shell(lang, key, title, desc, body, scripts=''):
    s = S[lang]; pre = s['pre']
    nav = ''.join('<a href="%s/%s"%s>%s</a>' % (pre, p, ' aria-current="page"' if p == key else '', e(n)) for p, n in zip(PATHS, s['nav']))
    langs = ''.join('<a href="%s/%s" hreflang="%s" lang="%s"%s>%s</a>' % (S[l]['pre'], key, l, l, ' aria-current="true"' if l == lang else '', l.upper()) for l in ('ru','de','en'))
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s/%s">' % (l, S[l]['pre'], key) for l in ('ru','de','en'))
    foot_nav = ''.join('<a href="%s/%s">%s</a>' % (pre, p, e(n)) for p, n in zip(PATHS, s['nav']))
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{e(title)}</title><meta name="description" content="{e(desc)}">{alt}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/assets/fonts/manrope-var.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/app.css"></head>
<body><a class="skip" href="#main">{e(s['skip'])}</a>
<header class="top"><div class="wrap"><a class="brand" href="{pre}/" aria-label="Nocvela">{MARK}<span>NOCVELA</span></a><nav class="main" aria-label="Nocvela">{nav}</nav><div class="langs" aria-label="{e(s['langs'])}">{langs}</div></div></header>
<main id="main">{body}</main>
<footer class="site"><div class="wrap"><nav>{foot_nav}</nav><p>{e(s['foot'])}</p><p>© 2026 Nocvela</p></div></footer>
{scripts}</body></html>'''
def L_js(lang):
    s = S[lang]
    d = dict(lang=lang, pre=s['pre'], flags=s['flags'], lab=s['lab'], trk=s['trk'], res=s['res'], rel=s['rel'], cheap=s['cheap'],
        dir={k: tr_dir(k, lang) for k in DIR_ORDER}, stage={x: tr_stage(x, lang) for x in STAGES}, pend=s['pend'],
        **{k: s[k] for k in ('c_for','c_pilot','c_stage','c_next','c_res','c_rel','c_why','c_deal','c_mat','c_meth','count','pend_btn','pend_hide','pend_cta','f_doc','i_nocard','i_ok','s_ok','i_send','s_send','i_sending')})
    return '<script>window.NVL=' + json.dumps(d, ensure_ascii=False).replace('<', '\\u003c') + ';</script>'
def chips(group, items, lang):
    s = S[lang]
    return '<button type="button" class="chip" data-g="%s" data-v="all" aria-pressed="true">%s</button>' % (group, e(s['f_all'])) + ''.join(
        '<button type="button" class="chip" data-g="%s" data-v="%s" aria-pressed="false">%s</button>' % (group, e(v), e(n)) for v, n in items)
for lang in ('ru','de','en'):
    s = S[lang]; pre = s['pre']; P = (pre[1:] + '/') if pre else ''
    # HOME
    zones = ''.join('<span>%s</span>' % e(n) for _, n in s['flags'])
    hero = f'''<section class="hero"><div class="wrap grid"><div><p class="kicker">{e(s['kicker'])}</p><h1>{e(s['h1'])}</h1><p class="lead">{e(s['lead'])}</p>
<div class="btns"><a class="btn p" id="cta-buyer" href="{pre}/invitation/?goal=demo&amp;role=buyer">{e(s['btn1'])}</a><a class="btn s" id="cta-dev" href="{pre}/submit/">{e(s['btn2'])}<small>{e(s['btn2_note'])}</small></a></div>
<form class="hsearch" id="nv-hform" role="search"><label class="skip" for="nv-hq">{e(s['search_lbl'])}</label><input id="nv-hq" type="search" placeholder="{e(s['search_ph'])}" autocomplete="off"><button class="btn p" type="submit">{e(s['search_btn'])}</button></form></div>
<aside class="ba" aria-labelledby="ba-h"><h2 id="ba-h">{e(s['was_h'])}</h2><div class="row r1"><b>{e(s['was_a'])}</b><span>{e(s['was_at'])}</span></div><div class="row r2"><b>{e(s['was_b'])}</b><span>{e(s['was_bt'])}<span class="zones">{zones}</span></span></div><div class="row r3"><b>{e(s['was_c'])}</b><span>{e(s['was_ct'])}</span></div></aside></div></section>'''
    dirs = [(k, tr_dir(k, lang)) for k in DIR_ORDER]; stg = [(x, tr_stage(x, lang)) for x in STAGES]; trk = [(k, s['trk'][k]) for k in ('org','clin')]
    docb = ''.join('<button type="button" class="chip" data-g="doc" data-v="%s" aria-pressed="false">%s</button>' % (k, e(n)) for k, n in s['flags'])
    sc = f'''<section class="sc" id="vitrina"><div class="wrap"><h2>{e(s['sc_h'])}</h2><p class="sub">{e(s['sc_sub'])}</p>
<div class="panel" id="nv-filters"><div class="r"><label class="skip" for="nv-q">{e(s['search_lbl'])}</label><input id="nv-q" type="search" placeholder="{e(s['search_ph'])}" autocomplete="off"><button type="button" class="reset" id="nv-reset">{e(s['f_reset'])}</button></div>
<div class="r"><span class="lbl">{e(s['f_dir'])}</span>{chips('dir', dirs, lang)}</div>
<div class="r"><span class="lbl">{e(s['f_stage'])}</span>{chips('stage', stg, lang)}</div>
<div class="r"><span class="lbl">{e(s['f_trk'])}</span>{chips('trk', trk, lang)}<span class="lbl" style="margin-left:12px">{e(s['f_doc'])}</span>{docb}</div></div>
<p class="cnt" id="nv-count" aria-live="polite"></p><p id="nv-none" hidden>{e(s['none'])}</p><ul class="grid-c" id="nv-grid"></ul>
<p><button type="button" class="btn o" id="nv-pend-btn" aria-expanded="false" aria-controls="nv-pend">{e(s['pend_btn'].replace('{n}', str(len(pend))))}</button></p>
<div class="pend" id="nv-pend" hidden><h3>{e(s['pend_h'])}</h3><p>{e(s['pend_sub'])}</p><ul></ul></div>
<div class="nf" id="nv-notfound"><div><h2>{e(s['nf_h'])}</h2><p>{e(s['nf_t'])}</p></div><a class="btn p" href="{pre}/invitation/?goal=request">{e(s['nf_btn'])}</a></div>
<h2>{e(s['how_h'])}</h2><ol class="how">{''.join('<li><b>%s</b>%s</li>' % (e(a), e(b)) for a, b in s['how'])}</ol></div></section>'''
    wr(P + 'index.html', shell(lang, '', s['title'], s['desc'], hero + sc, L_js(lang) + '<script src="/assets/app.js" defer></script>'))
    # INVITATION
    goals = ''.join('<label><input type="radio" name="goal" value="%s"> %s</label>' % (k, e(n)) for k, n in s['goals'])
    goalsx = ''.join('<label><input type="radio" name="goal" value="%s"> %s</label>' % (k, e(n)) for k, n in s['goals_x'])
    roles = '<option value="">%s</option>' % e(s['i_role_ph']) + ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in s['roles'])
    dopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in dirs)
    fjs = '<script>window.NVFORM=' + FORMJS + ';</script>' + L_js(lang) + '<script src="/assets/lead.js" defer></script>'
    inv = f'''<div class="wrap page"><h1>{e(s['inv_h1'])}</h1><p class="lead">{e(s['inv_lead'])}</p>
<form class="form" id="nv-form" data-kind="lead" novalidate><p class="warn" id="nv-testnote" hidden>{e(s['i_test'])}</p>
<fieldset><legend>{e(s['i_goal'])}</legend><div class="opts" id="nv-goals">{goals}</div><p class="note" style="margin:8px 0 4px">{e(s['i_more'])}:</p><div class="opts">{goalsx}</div></fieldset>
<fieldset><label class="t" for="nv-role">{e(s['i_role'])}</label><select id="nv-role" name="role" required>{roles}</select>
<p class="note" id="nv-dev" hidden>{e(s['i_dev'])} <a href="{pre}/submit/">{e(s['i_dev_link'])}</a></p></fieldset>
<fieldset><span class="t" style="font-weight:700">{e(s['i_card'])}:</span> <span class="ro" id="nv-card">—</span></fieldset>
<fieldset><label class="t" for="nv-dir">{e(s['i_dir'])}</label><select id="nv-dir" name="dir">{dopt}</select></fieldset>
<fieldset><label class="t" for="nv-msg">{e(s['i_msg'])}</label><textarea id="nv-msg" name="message" maxlength="1000" placeholder="{e(s['i_msg_ph'])}"></textarea></fieldset>
<p class="note">{e(s['i_note'])}</p><p class="warn" id="nv-need" hidden>{e(s['i_need'])}</p>
<button class="btn b" type="submit">{e(s['i_send'])}</button><p class="ok" id="nv-ok" role="status" hidden></p></form></div>'''
    wr(P + 'invitation/index.html', shell(lang, 'invitation/', s['inv_title'], s['inv_lead'], inv, fjs))
    # SUBMIT
    sopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (e(k), e(n)) for k, n in stg)
    seek = ''.join('<label><input type="checkbox" name="seek" value="%s"> %s</label>' % (k, e(n)) for k, n in s['goals'])
    steps = ''.join('<li><i>%s</i><b>%s</b>%s</li>' % (e(a), e(b), e(c)) for a, b, c in s['s_steps'])
    sub = f'''<div class="wrap page"><h1>{e(s['sub_h1'])}</h1><p class="lead">{e(s['sub_lead'])}</p><ol class="steps">{steps}</ol>
<form class="form" id="nv-form" data-kind="submit" novalidate><p class="warn" id="nv-testnote" hidden>{e(s['i_test'])}</p>
<fieldset><label class="t" for="nv-dir">{e(s['s_dir'])}</label><select id="nv-dir" name="dir" required>{dopt}</select></fieldset>
<fieldset><label class="t" for="nv-stage">{e(s['s_stage'])}</label><select id="nv-stage" name="stage">{sopt}</select></fieldset>
<fieldset><legend>{e(s['s_seek'])}</legend><div class="opts">{seek}</div></fieldset>
<fieldset><label class="t" for="nv-msg">{e(s['s_text'])}</label><textarea id="nv-msg" name="message" maxlength="1500" required placeholder="{e(s['s_text_ph'])}"></textarea></fieldset>
<fieldset><label class="consent"><input type="checkbox" name="consent" id="nv-consent" required> <span>{e(s['s_consent'])}</span></label></fieldset>
<p class="note">{e(s['s_files'])}</p><p class="warn" id="nv-need" hidden>{e(s['s_need'])}</p>
<button class="btn b" type="submit">{e(s['s_send'])}</button><p class="ok" id="nv-ok" role="status" hidden></p></form></div>'''
    wr(P + 'submit/index.html', shell(lang, 'submit/', s['sub_title'], s['sub_lead'], sub, fjs))
    # METHOD (тело прежней страницы v0.2, ссылки на старые разделы ведут на витрину)
    body = meth[lang]
    for a, b in (('Не общий балл, а профиль', 'Профиль вместо одного итогового числа'), ('итоговых счётчиков и рейтинга карточек нет', 'итоговых счётчиков и упорядочивания карточек нет'), ('рейтинговых и аналитических компаний', 'аналитических агентств'),
                 ('Not an overall score but a profile', 'A profile instead of a single overall number'), ('will be tested (plan)', 'will be checked (plan)'), ('rating and analytics firms', 'analytics agencies'),
                 ('Wie die Methodik selbst geprüft wird (Plan)', 'Wie die Methodik selbst bewertet werden soll (Plan)'), ('Rating- und Analysehäusern', 'Analysehäusern'), ('Keine Gesamtpunktzahl, sondern ein Profil', 'Ein Profil statt einer Gesamtzahl')):
        body = body.replace(a, b)
    REFUTE = {'ru': 'Документ может подтвердить заявление или опровергнуть его; опровержение показывается в «Результате» (отрицательный или смешанный) с короткой причиной на карточке.',
              'en': 'A document can confirm a claim or refute it; a refutation is shown in “Result” (negative or mixed) with a short reason on the card.',
              'de': 'Ein Dokument kann eine Aussage bestätigen oder widerlegen; eine Widerlegung erscheint im „Ergebnis“ (negativ oder gemischt) mit kurzer Begründung auf der Karte.'}[lang]
    m = re.search(r'<tr><td><span class="nvsc-chip nvsc-neg">.*?</tr>', body, re.S)
    assert m, 'no neg row in method ' + lang
    body = body[:m.start()] + body[m.end():]
    q = body.find('</table>', m.start()) + len('</table>')
    body = body[:q] + '<p class="refute"><b>' + e(REFUTE) + '</b></p>' + body[q:]
    assert 'nvsc-neg' not in body
    body = re.sub(r'href="(/(?:en/|de/)?)showcase/(?:#[^"]*)?"', r'href="\1#vitrina"', body)
    wr(P + 'showcase/method/index.html', shell(lang, 'showcase/method/', s['meth_title'], s['meth_title'], '<div class="wrap page"><div class="meth">' + body + '</div></div>'))
# 4) старые адреса → noindex-переадресация на витрину
new = set(); 
for d, _, fs in os.walk(R):
    for f in fs:
        if f.endswith('.html'): new.add(os.path.relpath(os.path.join(d, f), R))
red = 0
for rel in old_pages:
    if rel in new: continue
    lang = 'en' if rel.startswith('en/') else ('de' if rel.startswith('de/') else 'ru'); to = S[lang]['pre'] + '/#vitrina'
    wr(rel, f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"><title>Nocvela</title><script>location.replace("{to}")</script></head><body><p><a href="{to}">{e(S[lang]["redir"])}</a></p></body></html>')
    red += 1
wr('robots.txt', '# Nocvela — превью сборки b14. Индексацию закрывает meta robots noindex.\nUser-agent: *\nAllow: /\n')
wr('llms.txt', '# Nocvela — витрина медтех- и биотех-технологий\n\nНайдите технологию для пилота, лицензии или инвестиции. Каждая карточка: ценность, вид пилота, стадия, паспорт доказательств из 5 зон (права, техника, клиника, регуляторика, продажи) с меткой «есть документ / только слова / нет данных» и следующий шаг.\n\n- Витрина: /\n- Подать технологию (для разработчиков бесплатно): /submit/\n- Методика: /showcase/method/\n- Заявка: /invitation/\n- Данные карточек (обезличены): /assets/cards.json\n\nКарточки обезличены до письменного согласия команды. Связь — по приглашению. © 2026 Nocvela\n')
print('pages new', len(new), 'redirects', red, 'cards', len(pub), 'pending', len(pend))
