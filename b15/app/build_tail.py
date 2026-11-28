EXTRA = {
 'ru': dict(gets_h='Что вы получаете', other_h='Другие аудитории', tasks_h='С какой задачей вы приходите?', tasks_sub='Выберите задачу — откроется рабочее действие.', for_h='Для кого витрина Nocvela', show_btn='Открыть витрину',
   steps_h='Как появляется паспорт', steps_th=['Шаг','Что происходит','Кто'], steps=[
   ('Согласие','Разработчик письменно разрешает публикацию. Без согласия карточки на витрине нет.','разработчик'),
   ('Сбор документов','Разработчик передаёт документы по пяти зонам. Чего нет — помечается «нет данных».','разработчик'),
   ('Черновик ИИ','ИИ сверяет утверждения с документами и готовит черновик паспорта.','ИИ, по документам'),
   ('Утверждение','Куратор Nocvela, не участвующий в сделке по этой технологии, сверяет черновик с документами и утверждает метки.','куратор Nocvela'),
   ('Публикация','Разработчик видит выводы до публикации, правит факты и описание, может добавить свой комментарий под карточкой.','разработчик и куратор'),
   ('Пересмотр','Паспорт обновляется при новых документах и событиях; история изменений сохраняется.','куратор Nocvela')]),
 'en': dict(gets_h='What you get', other_h='Other audiences', tasks_h='What task brings you here?', tasks_sub='Pick a task to open your working action.', for_h='Who the Nocvela showcase is for', show_btn='Open the showcase',
   steps_h='How a passport is made', steps_th=['Step','What happens','Who'], steps=[
   ('Consent','The developer gives written permission to publish. No consent, no card on the showcase.','developer'),
   ('Collecting documents','The developer shares documents across the five zones. Anything missing is marked “no data”.','developer'),
   ('AI draft','AI matches claims against documents and prepares a draft passport.','AI, from documents'),
   ('Approval','A Nocvela curator not involved in any deal on this technology checks the draft against documents and approves the labels.','Nocvela curator'),
   ('Publication','The developer sees the conclusions before publication, corrects facts and the description, and may add a comment under the card.','developer and curator'),
   ('Review','The passport is updated when new documents or events appear; the change history is kept.','Nocvela curator')]),
 'de': dict(gets_h='Was Sie bekommen', other_h='Weitere Zielgruppen', tasks_h='Mit welcher Aufgabe kommen Sie?', tasks_sub='Wählen Sie eine Aufgabe – Ihre Aktion öffnet sich.', for_h='Für wen das Nocvela-Schaufenster ist', show_btn='Schaufenster öffnen',
   steps_h='Wie ein Pass entsteht', steps_th=['Schritt','Was passiert','Wer'], steps=[
   ('Einwilligung','Der Entwickler erlaubt die Veröffentlichung schriftlich. Ohne Einwilligung keine Karte im Schaufenster.','Entwickler'),
   ('Dokumente sammeln','Der Entwickler übergibt Dokumente zu den fünf Zonen. Was fehlt, wird als „keine Daten“ markiert.','Entwickler'),
   ('KI-Entwurf','KI gleicht Aussagen mit Dokumenten ab und erstellt einen Pass-Entwurf.','KI, anhand der Dokumente'),
   ('Freigabe','Ein Nocvela-Kurator ohne Beteiligung an einem Deal zu dieser Technologie gleicht den Entwurf mit den Dokumenten ab und gibt die Markierungen frei.','Nocvela-Kurator'),
   ('Veröffentlichung','Der Entwickler sieht die Schlussfolgerungen vorab, korrigiert Fakten und Beschreibung und kann einen Kommentar unter der Karte ergänzen.','Entwickler und Kurator'),
   ('Überprüfung','Der Pass wird bei neuen Dokumenten und Ereignissen aktualisiert; die Änderungshistorie bleibt erhalten.','Nocvela-Kurator')])}
def rolelinks(lang):
    pre = S[lang]['pre']
    return [(r['key'], pre + '/' + r['paths'][0], r['icon'], r['tile'][lang]) for r in ROLES]
def shell(lang, key, title, desc, body, scripts=''):
    s = S[lang]; pre = s['pre']
    items = list(zip(PATHS, s['nav']))  # '', submit, method, invitation
    def a(p, n): return '<a href="%s/%s"%s>%s</a>' % (pre, p, ' aria-current="page"' if p == key else '', e(n))
    dd = '<details class="dd"><summary>%s</summary><div class="ddp">%s<a class="all" href="%s/for/">%s →</a></div></details>' % (e(s['nav_for']),
        ''.join('<a href="%s"%s><i aria-hidden="true">%s</i>%s</a>' % (h, ' aria-current="page"' if h == pre + '/' + key and key else '', ic, e(t)) for _, h, ic, t in rolelinks(lang)), pre, e(s['for_all']))
    nav = a(*items[0]) + dd + a(*items[1]) + a(*items[2]) + a(*items[3])
    langs = ''.join('<a href="%s/%s" hreflang="%s" lang="%s"%s>%s</a>' % (S[l]['pre'], key, l, l, ' aria-current="true"' if l == lang else '', l.upper()) for l in ('ru','de','en'))
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s/%s">' % (l, S[l]['pre'], key) for l in ('ru','de','en'))
    foot_nav = ''.join('<a href="%s/%s">%s</a>' % (pre, p, e(n)) for p, n in items) + '<a href="%s/for/">%s</a>' % (pre, e(s['nav_for']))
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{e(title)}</title><meta name="description" content="{e(desc)}">{alt}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/assets/fonts/manrope-var.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/app.css"></head>
<body><a class="skip" href="#main">{e(s['skip'])}</a>
<header class="top"><div class="wrap"><a class="brand" href="{pre}/" aria-label="Nocvela">{MARK}<span>NOCVELA</span></a><nav class="main" aria-label="Nocvela">{nav}</nav><a class="btn add" id="nv-add" href="{pre}/submit/">+ {e(s['add_btn'])}</a><div class="langs" aria-label="{e(s['langs'])}">{langs}</div></div></header>
<main id="main">{body}</main>
<footer class="site"><div class="wrap"><nav>{foot_nav}</nav><p>{e(s['foot'])}</p><p>© 2026 Nocvela</p></div></footer>
<script>document.addEventListener('click',function(ev){{[].forEach.call(document.querySelectorAll('details.dd[open]'),function(d){{if(!d.contains(ev.target))d.removeAttribute('open');}});}});</script>
{scripts}</body></html>'''
def L_js(lang):
    s = S[lang]
    d = dict(lang=lang, pre=s['pre'], flags=s['flags'], lab=s['lab'], trk=s['trk'], res=s['res'], rel=s['rel'], cheap=s['cheap'],
        dir={k: tr_dir(k, lang) for k in DIR_ORDER}, stage={x: tr_stage(x, lang) for x in STAGES}, pend=s['pend'],
        **{k: s[k] for k in ('c_for','c_pilot','c_stage','c_next','c_res','c_rel','c_why','c_deal','c_mat','c_meth','count','pend_btn','pend_hide','pend_cta','f_doc','i_nocard','i_ok','s_ok','i_send','s_send','i_sending',
           'lens_note','lens_cta','lens_line','th','th_open','f_whom','f_pain','f_ben','f_proof','f_doubt','f_fmt','passport','detail','fmt','card_none','role_note','s2_ok','s2_send')})
    return '<script>window.NVL=' + json.dumps(d, ensure_ascii=False).replace('<', '\\u003c') + ';</script>'
def chips(group, items, lang, allv=True):
    s = S[lang]
    return ('<button type="button" class="chip" data-g="%s" data-v="all" aria-pressed="true">%s</button>' % (group, e(s['f_all'])) if allv else '') + ''.join(
        '<button type="button" class="chip" data-g="%s" data-v="%s" aria-pressed="%s">%s</button>' % (group, e(v), 'true' if (not allv and i == 0) else 'false', e(n)) for i, (v, n) in enumerate(items))
def tiles(lang, cls='rc'):
    return '<ul class="%s">%s</ul>' % (cls, ''.join('<li><a href="%s" data-role="%s"><i aria-hidden="true">%s</i><span>%s</span></a></li>' % (h, k, ic, e(t)) for k, h, ic, t in rolelinks(lang)))
def path4(lang):
    return '<ol class="path4">%s</ol>' % ''.join('<li><i>%d</i>%s</li>' % (i + 1, e(t)) for i, t in enumerate(S[lang]['path']))
def launch(lang):
    s = S[lang]; pre = s['pre']
    return f'''<section class="launch" id="nv-launch"><div><h2>{e(s['launch_h'])}</h2><p>{e(s['launch_t'])}</p>{path4(lang)}</div><a class="btn p" href="{pre}/submit/">{e(s['launch_btn'])}</a></section>'''
ROLE_PAGES = 0
for lang in ('ru','de','en'):
    s = S[lang]; pre = s['pre']; P = (pre[1:] + '/') if pre else ''; x = EXTRA[lang]
    zones = ''.join('<span>%s</span>' % e(n) for _, n in s['flags'])
    hero = f'''<section class="hero"><div class="wrap grid"><div><p class="kicker">{e(s['kicker'])}</p><h1>{e(s['h1'])}</h1><p class="lead">{e(s['lead'])}</p>
<form class="hsearch" id="nv-hform" role="search"><label class="skip" for="nv-hq">{e(s['search_lbl'])}</label><input id="nv-hq" type="search" placeholder="{e(s['search_ph'])}" autocomplete="off"><button class="btn p" type="submit">{e(s['search_btn'])}</button></form>
<div class="btns"><a class="btn p" id="cta-buyer" href="{pre}/invitation/?goal=demo&amp;role=buyer">{e(s['btn1'])}</a><a class="btn s" id="cta-dev" href="{pre}/submit/">{e(s['btn2'])}<small>{e(s['btn2_note'])}</small></a></div></div>
<aside class="ba" aria-labelledby="ba-h"><h2 id="ba-h">{e(s['was_h'])}</h2><div class="row r1"><b>{e(s['was_a'])}</b><span>{e(s['was_at'])}</span></div><div class="row r2"><b>{e(s['was_b'])}</b><span>{e(s['was_bt'])}<span class="zones">{zones}</span></span></div><div class="row r3"><b>{e(s['was_c'])}</b><span>{e(s['was_ct'])}</span></div></aside></div></section>'''
    rc = f'''<section class="roles" id="dlya-kogo"><div class="wrap"><h2>{e(s['rc_h'])}</h2><p class="sub">{e(s['rc_sub'])}</p>{tiles(lang)}</div></section>'''
    dirs = [(k, tr_dir(k, lang)) for k in DIR_ORDER]; stg = [(xx, tr_stage(xx, lang)) for xx in STAGES]; trk = [(k, s['trk'][k]) for k in ('org','clin')]
    docb = ''.join('<button type="button" class="chip" data-g="doc" data-v="%s" aria-pressed="false">%s</button>' % (k, e(n)) for k, n in s['flags'])
    sc = f'''<section class="sc" id="vitrina"><div class="wrap"><h2>{e(s['sc_h'])}</h2><p class="sub">{e(s['sc_sub'])}</p>
<div class="lensbar" id="nv-lens" role="group" aria-label="{e(s['lens_lbl'])}"><span class="lbl">{e(s['lens_lbl'])}</span>{chips('lens', s['lens'], lang, False)}</div>
<p class="lensnote" id="nv-lensnote" hidden></p>
<div class="lensadd" id="nv-lensadd" hidden><span>{e(s['lens_add'])}</span><a class="btn p" id="nv-lensadd-btn" href="{pre}/submit/">{e(s['lens_add_btn'])}</a></div>
<div class="panel" id="nv-filters"><div class="r"><label class="skip" for="nv-q">{e(s['search_lbl'])}</label><input id="nv-q" type="search" placeholder="{e(s['search_ph'])}" autocomplete="off"><button type="button" class="reset" id="nv-reset">{e(s['f_reset'])}</button></div>
<div class="r"><span class="lbl">{e(s['f_dir'])}</span>{chips('dir', dirs, lang)}</div>
<div class="r"><span class="lbl">{e(s['f_stage'])}</span>{chips('stage', stg, lang)}</div>
<div class="r"><span class="lbl">{e(s['f_trk'])}</span>{chips('trk', trk, lang)}<span class="lbl" style="margin-left:12px">{e(s['f_doc'])}</span>{docb}</div></div>
<div class="viewbar" role="group">{chips('view', [('cards', s['view_cards']), ('table', s['view_table'])], lang, False)}<p class="cnt" id="nv-count" aria-live="polite"></p></div>
<p id="nv-none" hidden>{e(s['none'])}</p><ul class="grid-c" id="nv-grid"></ul><p class="note" id="nv-tblnote" hidden>{e(s['tbl_note'])}</p><div class="tblw" id="nv-table" hidden></div>
<p><button type="button" class="btn o" id="nv-pend-btn" aria-expanded="false" aria-controls="nv-pend">{e(s['pend_btn'].replace('{n}', str(len(pend))))}</button></p>
<div class="pend" id="nv-pend" hidden><h3>{e(s['pend_h'])}</h3><p>{e(s['pend_sub'])}</p><ul></ul></div>
{launch(lang)}
<div class="nf" id="nv-notfound"><div><h2>{e(s['nf_h'])}</h2><p>{e(s['nf_t'])}</p></div><a class="btn p" href="{pre}/invitation/?goal=request">{e(s['nf_btn'])}</a></div>
<h2>{e(s['how_h'])}</h2><ol class="how">{''.join('<li><b>%s</b>%s</li>' % (e(a), e(b)) for a, b in s['how'])}</ol></div></section>'''
    wr(P + 'index.html', shell(lang, '', s['title'], s['desc'], hero + rc + sc, L_js(lang) + '<script src="/assets/app.js" defer></script>'))
    # CARD DETAIL
    wr(P + 'card/index.html', shell(lang, 'card/', s['card_title'], s['card_title'], f'<div class="wrap page"><p><a href="{pre}/#vitrina">{e(s["card_back"])}</a></p><div id="nv-detail" aria-live="polite"></div></div>', L_js(lang) + '<script src="/assets/app.js" defer></script>'))
    # INVITATION
    goals = ''.join('<label><input type="radio" name="goal" value="%s"> %s</label>' % (k, e(n)) for k, n in s['goals'])
    goalsx = ''.join('<label class="gx"><input type="radio" name="goal" value="%s"> %s</label>' % (k, e(n)) for k, n in s['goals_x'])
    roles = '<option value="">%s</option>' % e(s['i_role_ph']) + ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in s['roles'])
    dopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in dirs)
    fjs = '<script>window.NVFORM=' + FORMJS + ';</script>' + L_js(lang) + '<script src="/assets/lead.js" defer></script>'
    inv = f'''<div class="wrap page"><h1>{e(s['inv_h1'])}</h1><p class="lead">{e(s['inv_lead'])}</p>
<form class="form" id="nv-form" data-kind="lead" novalidate><p class="warn" id="nv-testnote" hidden>{e(s['i_test'])}</p>
<fieldset><label class="t" for="nv-role">{e(s['i_role'])}</label><select id="nv-role" name="role" required>{roles}</select>
<p class="note" id="nv-rolenote" hidden></p><p class="note" id="nv-dev" hidden>{e(s['i_dev'])} <a href="{pre}/submit/">{e(s['i_dev_link'])}</a></p></fieldset>
<fieldset><legend>{e(s['i_goal'])}</legend><div class="opts" id="nv-goals">{goals}</div><div id="nv-more"><p class="note" style="margin:8px 0 4px">{e(s['i_more'])}:</p><div class="opts">{goalsx}</div></div></fieldset>
<fieldset><span class="t" style="font-weight:700">{e(s['i_card'])}:</span> <span class="ro" id="nv-card">—</span></fieldset>
<fieldset><label class="t" for="nv-dir">{e(s['i_dir'])}</label><select id="nv-dir" name="dir">{dopt}</select></fieldset>
<fieldset><label class="t" for="nv-msg">{e(s['i_msg'])}</label><textarea id="nv-msg" name="message" maxlength="1000" placeholder="{e(s['i_msg_ph'])}"></textarea></fieldset>
<p class="note">{e(s['i_note'])}</p><p class="warn" id="nv-need" hidden>{e(s['i_need'])}</p>
<button class="btn b" type="submit">{e(s['i_send'])}</button><p class="ok" id="nv-ok" role="status" hidden></p></form></div>'''
    wr(P + 'invitation/index.html', shell(lang, 'invitation/', s['inv_title'], s['inv_lead'], inv, fjs))
    # SUBMIT v2
    sopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (e(k), e(n)) for k, n in stg)
    topt = ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in s['s2_trk_opts'])
    sroles = ''.join('<label><input type="radio" name="srole" value="%s"> %s</label>' % (k, e(n)) for k, n in s['s2_roles'])
    fmts = ''.join('<label><input type="checkbox" name="fmt" value="%s"> %s</label>' % (k, e(n)) for k, n in s['fmt'].items())
    dsel = lambda k: '<select id="nv-doc-%s" name="doc_%s">%s</select>' % (k, k, ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if v == 'nod' else '', e(n)) for v, n in s['s2_doc_opts']))
    docs = ''.join('<div class="docrow"><label for="nv-doc-%s">%s</label>%s</div>' % (k, e(n), dsel(k)) for k, n in s['flags'])
    ben = ''.join('<input name="ben%d" maxlength="160" placeholder="%s" aria-label="%s">' % (i + 1, e(p), e(p)) for i, p in enumerate(s['s2_ben_ph']))
    def fld(n, lab, ph, ta=False, req=False):
        r = ' required' if req else ''
        inp = ('<textarea id="nv-%s" name="%s" maxlength="400" placeholder="%s"%s></textarea>' if ta else '<input id="nv-%s" name="%s" maxlength="200" placeholder="%s"%s>') % (n, n, e(ph), r)
        return '<fieldset><label class="t" for="nv-%s">%s</label>%s</fieldset>' % (n, e(lab), inp)
    sub = f'''<div class="wrap page"><h1>{e(s['s2_h1'])}</h1><p class="lead">{e(s['s2_lead'])}</p>{path4(lang)}<p class="status">{e(s['s2_status'])}</p>
<form class="form" id="nv-form" data-kind="submit2" novalidate><p class="warn" id="nv-testnote" hidden>{e(s['i_test'])}</p>
<fieldset><legend>{e(s['s2_role'])}</legend><div class="opts">{sroles}</div></fieldset>
{fld('title', s['s2_title'], s['s2_title_ph'], req=True)}{fld('result', s['s2_result'], s['s2_result_ph'], ta=True, req=True)}{fld('whom', s['s2_whom'], s['s2_whom_ph'])}{fld('pain', s['s2_pain'], s['s2_pain_ph'], ta=True)}
<fieldset><span class="t" style="font-weight:700">{e(s['s2_ben'])}</span><div class="ben3">{ben}</div></fieldset>
<fieldset><label class="t" for="nv-dir">{e(s['s_dir'])}</label><select id="nv-dir" name="dir" required>{dopt}</select></fieldset>
<fieldset><label class="t" for="nv-stage">{e(s['s_stage'])}</label><select id="nv-stage" name="stage">{sopt}</select></fieldset>
<fieldset><label class="t" for="nv-trk">{e(s['s2_trk'])}</label><select id="nv-trk" name="trk">{topt}</select></fieldset>
<fieldset><legend>{e(s['s2_fmt'])}</legend><div class="opts">{fmts}</div></fieldset>
<fieldset><legend>{e(s['s2_docs'])}</legend><div class="docs">{docs}</div></fieldset>
<fieldset><label class="t" for="nv-msg">{e(s['s_text'])}</label><textarea id="nv-msg" name="message" maxlength="1000" placeholder="{e(s['s_text_ph'])}"></textarea></fieldset>
<fieldset><label class="consent"><input type="checkbox" name="consent" id="nv-consent" required> <span>{e(s['s2_consent'])}</span></label>
<label class="consent"><input type="checkbox" name="publish" id="nv-publish" checked> <span>{e(s['s2_publish'])}</span></label></fieldset>
<p class="note">{e(s['s2_nocontact'])}</p><p class="warn" id="nv-need" hidden>{e(s['s2_need'])}</p>
<button class="btn b" type="submit">{e(s['s2_send'])}</button><p class="ok" id="nv-ok" role="status" hidden></p></form></div>'''
    wr(P + 'submit/index.html', shell(lang, 'submit/', s['sub_title'], s['s2_lead'], sub, fjs))
    # ROLE PAGES
    for r in ROLES:
        acts = ''.join('<a class="btn %s" href="%s">%s</a>' % ({'p':'p','s':'s','o':'o'}[st], e(h.replace('{p}', pre)), e(lb[lang])) for lb, h, st in r['act'])
        gets = ''.join('<li>%s</li>' % e(g[lang]) for g in r['gets'])
        others = '<ul class="rc sm">%s</ul>' % ''.join('<li><a href="%s"><i aria-hidden="true">%s</i><span>%s</span></a></li>' % (h, ic, e(t)) for k, h, ic, t in rolelinks(lang) if k != r['key'])
        body = f'''<section class="rhero"><div class="wrap"><p class="kicker"><span aria-hidden="true">{r['icon']}</span> {e(r['tile'][lang])}</p><h1>{e(r['h1'][lang])}</h1><p class="lead">{e(r['lead'][lang])}</p><div class="btns" id="nv-ract">{acts}</div></div></section>
<div class="wrap page"><h2>{e(x['gets_h'])}</h2><ul class="gets">{gets}</ul>{launch(lang) if r['key'] in ('startups','researchers','sciorg','kabinet','lsm','transfer') else ''}<h2>{e(x['other_h'])}</h2>{others}</div>'''
        for pth in r['paths']:
            wr(P + pth + 'index.html', shell(lang, pth, r['h1'][lang] + ' — Nocvela', r['lead'][lang], body)); ROLE_PAGES += 1
    # FOR / TASKS choosers
    for pth, h1, sub_ in (('for/', x['for_h'], s['rc_sub']), ('tasks/', x['tasks_h'], x['tasks_sub'])):
        wr(P + pth + 'index.html', shell(lang, pth, h1 + ' — Nocvela', sub_, f'<div class="wrap page"><h1>{e(h1)}</h1><p class="lead">{e(sub_)}</p>{tiles(lang)}<p><a class="btn o" href="{pre}/#vitrina">{e(x["show_btn"])}</a></p>{launch(lang)}</div>'))
    # METHOD
    body = meth[lang]
    for a_, b_ in (('Не общий балл, а профиль', 'Профиль вместо одного итогового числа'), ('итоговых счётчиков и рейтинга карточек нет', 'итоговых счётчиков и упорядочивания карточек нет'), ('рейтинговых и аналитических компаний', 'аналитических агентств'),
                 ('Not an overall score but a profile', 'A profile instead of a single overall number'), ('will be tested (plan)', 'will be checked (plan)'), ('rating and analytics firms', 'analytics agencies'),
                 ('Wie die Methodik selbst geprüft wird (Plan)', 'Wie die Methodik selbst bewertet werden soll (Plan)'), ('Rating- und Analysehäusern', 'Analysehäusern'), ('Keine Gesamtpunktzahl, sondern ein Profil', 'Ein Profil statt einer Gesamtzahl')):
        body = body.replace(a_, b_)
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
    steps = '<section class="steps6" id="steps"><h2>%s</h2><table class="st6"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></section>' % (e(x['steps_h']), ''.join('<th scope="col">%s</th>' % e(t) for t in x['steps_th']),
        ''.join('<tr><td><b>%d. %s</b></td><td>%s</td><td>%s</td></tr>' % (i + 1, e(a_), e(b_), e(c_)) for i, (a_, b_, c_) in enumerate(x['steps'])))
    wr(P + 'showcase/method/index.html', shell(lang, 'showcase/method/', s['meth_title'], s['meth_title'], '<div class="wrap page">' + steps + '<div class="meth">' + body + '</div></div>'))
# 4) старые адреса → noindex-переадресация
new = set()
for d, _, fs in os.walk(R):
    for f in fs:
        if f.endswith('.html'): new.add(os.path.relpath(os.path.join(d, f), R))
red = 0; redmap = {}
for rel in old_pages:
    if rel in new: continue
    lang = 'en' if rel.startswith('en/') else ('de' if rel.startswith('de/') else 'ru'); pre = S[lang]['pre']
    path = rel[3:] if lang != 'ru' else rel
    path = path[:-len('index.html')] if path.endswith('index.html') else path
    tgt = None
    for k in sorted(REDIR, key=len, reverse=True):
        if path == k or path.startswith(k):
            tgt = REDIR[k]; break
    to = pre + '/' + tgt if tgt else pre + '/#vitrina'
    redmap[rel] = to
    wr(rel, f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta http-equiv="refresh" content="0; url={e(to)}"><link rel="canonical" href="{e(to)}"><title>Nocvela</title><script>location.replace({json.dumps(to)})</script></head><body><p><a href="{e(to)}">{e(S[lang]["redir"])}</a></p></body></html>')
    red += 1
json.dump(redmap, open(os.path.join(os.path.dirname(A), 'qa', 'redirects_b14.json'), 'w'), ensure_ascii=False, indent=1)
wr('robots.txt', '# Nocvela — превью сборки b14. Индексацию закрывает meta robots noindex.\nUser-agent: *\nAllow: /\n')
wr('llms.txt', '# Nocvela — витрина медтех- и биотех-технологий\n\nНайдите технологию для пилота, лицензии или инвестиции. Каждая карточка: результат для покупателя, выгоды, форматы сделки и паспорт документов из 5 зон (права, техника, клиника, регуляторика, продажи) с меткой «есть документ / только слова / нет данных».\n\n- Витрина: /\n- Для кого: /for/\n- Добавить свою технологию (для разработчиков бесплатно): /submit/\n- Методика: /showcase/method/\n- Заявка: /invitation/\n- Данные карточек (обезличены): /assets/cards.json\n\nКарточки обезличены до письменного согласия команды. Связь — по приглашению. © 2026 Nocvela\n')
print('pages new', len(new), 'role pages', ROLE_PAGES, 'redirects', red, 'cards', len(pub), 'pending', len(pend), 'sales', len(SALES), SALES_STATE)
