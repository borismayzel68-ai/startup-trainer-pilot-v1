# -*- coding: utf-8 -*-
# b15 · то, что взято из витрины Claude для фонда (CLAUDE_FUND_DIFF.md, TAKE/ADAPT), в формате Nocvela: без уровней, букв, баллов и сроков.
import html, json
e = lambda x: html.escape(str(x), quote=True)
FX = {
'ru': dict(
 pv_h='Так покупатель увидит вашу карточку', pv_pill='Черновик · не опубликовано', pv_ph='Результат для покупателя появится здесь',
 pv_lsm='Каждая зона «нет данных» — это следующий документ в плане LSM. Закроете его — карточка откроет больше форматов сделки.',
 pub_h='Публикация', pub=[('yes','Хочу опубликовать. После просмотра аналитиком и встречи карточка выходит на витрину, когда я скажу «да».'),('after_meeting','Решу после встречи. Карточка остаётся черновиком.'),('no','Не публиковать. Карточку видит только аналитик Nocvela.')],
 pub_note='Публикация только после вашего письменного «да». Снять карточку можно в любой момент.',
 doctor='Врач, который создаёт инструмент',
 asset_h='Технология и актив', asset='Технология отвечает на вопрос, что она делает. Актив отвечает на вопрос, что с ней можно сделать в сделке: передать, лицензировать, вложить. Для этого нужны права, данные и разрешённый путь к рынку. Пять зон паспорта показывают, насколько технология уже стала активом. План LSM показывает, какой документ сделает её активом быстрее.',
 nowait='Карточка выходит на витрину, когда паспорт готов и вы согласны. Закрывать все пробелы до этого не нужно: план LSM продолжает поднимать стоимость и после публикации.',
 share='Поделиться:', copy='Скопировать ссылку', copied='Скопировано', share_t='Технология {id} на витрине Nocvela: {h}',
 opt_goal='Опцион на права (лицензию)', terr='Территория прав', terr_opts=['Город','Регион','Страна','Группа стран (например, ЕАЭС, ЕС)','Весь мир'], terr_txt='Какая именно территория',
 term='Срок опциона', term_opts=[('discuss','Обсудим'),('6m','6 месяцев'),('12m','12 месяцев'),('24m','24 месяца')],
 opt_note='Это запрос условий, не оферта. Права принадлежат разработчику; Nocvela их не продаёт.',
 nopd='Данные пациентов сюда не вносите.',
 link='Ссылка на сайт или презентацию (по желанию)', link_note='видно только аналитику до вашего согласия',
 ph_role={'investor':'Как вы себя определяете: частный инвестор, фонд, корпорация','clinic':'Специальность или профиль клиники, например онкология','pharma':'Интересующая область, например доставка лекарств'},
 dev2='План LSM: из технологии в актив'),
'en': dict(
 pv_h='This is how a buyer will see your card', pv_pill='Draft · not published', pv_ph='The buyer result will appear here',
 pv_lsm='Every “no data” zone is the next document in your LSM plan. Close it and the card opens more deal formats.',
 pub_h='Publication', pub=[('yes','Publish it. After the analyst review and a meeting, the card goes live once I say “yes”.'),('after_meeting','I’ll decide after the meeting. The card stays a draft.'),('no','Don’t publish. Only the Nocvela analyst sees the card.')],
 pub_note='Publication only after your written “yes”. You can withdraw the card at any time.',
 doctor='Doctor building a tool',
 asset_h='Technology vs asset', asset='A technology answers what it does. An asset answers what can be done with it in a deal: transfer, license, invest. That takes rights, data and a permitted route to market. The five passport zones show how far the technology has already become an asset; the LSM plan shows which document gets it there faster.',
 nowait='Your card goes live once the passport is ready and you agree. You don’t need to close every gap first: the LSM plan keeps raising the value after publication.',
 share='Share:', copy='Copy link', copied='Copied', share_t='Technology {id} on the Nocvela showcase: {h}',
 opt_goal='Option on rights (licence)', terr='Territory of rights', terr_opts=['City','Region','Country','Group of countries (e.g. EAEU, EU)','Worldwide'], terr_txt='Which territory exactly',
 term='Option term', term_opts=[('discuss','Let’s discuss'),('6m','6 months'),('12m','12 months'),('24m','24 months')],
 opt_note='This is a request for terms, not an offer. The rights belong to the developer; Nocvela does not sell them.',
 nopd='Do not enter patient data here.',
 link='Link to website or deck (optional)', link_note='visible only to the analyst until you consent',
 ph_role={'investor':'How you describe yourself: private, fund, corporate','clinic':'Specialty or clinic profile, e.g. oncology','pharma':'Area of interest, e.g. drug delivery'},
 dev2='LSM plan: from technology to asset'),
'de': dict(
 pv_h='So sieht ein Käufer Ihre Karte', pv_pill='Entwurf · nicht veröffentlicht', pv_ph='Das Ergebnis für den Käufer erscheint hier',
 pv_lsm='Jede Zone „keine Daten“ ist das nächste Dokument in Ihrem LSM-Plan. Schließen Sie es, öffnet die Karte mehr Deal-Formate.',
 pub_h='Veröffentlichung', pub=[('yes','Veröffentlichen. Nach Prüfung durch den Analysten und einem Termin geht die Karte online, sobald ich „ja“ sage.'),('after_meeting','Ich entscheide nach dem Termin. Die Karte bleibt ein Entwurf.'),('no','Nicht veröffentlichen. Nur der Nocvela-Analyst sieht die Karte.')],
 pub_note='Veröffentlichung nur nach Ihrem schriftlichen „Ja“. Sie können die Karte jederzeit zurückziehen.',
 doctor='Ärztin/Arzt mit eigenem Werkzeug',
 asset_h='Technologie und Asset', asset='Eine Technologie beantwortet, was sie tut. Ein Asset beantwortet, was man im Deal damit tun kann: übertragen, lizenzieren, investieren. Dafür braucht es Rechte, Daten und einen zulässigen Marktzugang. Die fünf Zonen des Passes zeigen, wie weit die Technologie schon ein Asset ist; der LSM-Plan zeigt, welches Dokument sie schneller dorthin bringt.',
 nowait='Die Karte geht online, sobald der Pass fertig ist und Sie zustimmen. Nicht alle Lücken müssen vorher geschlossen sein: Der LSM-Plan steigert den Wert auch nach der Veröffentlichung.',
 share='Teilen:', copy='Link kopieren', copied='Kopiert', share_t='Technologie {id} im Nocvela-Schaufenster: {h}',
 opt_goal='Option auf Rechte (Lizenz)', terr='Gebiet der Rechte', terr_opts=['Stadt','Region','Land','Ländergruppe (z. B. EAWU, EU)','Weltweit'], terr_txt='Welches Gebiet genau',
 term='Optionsdauer', term_opts=[('discuss','Besprechen wir'),('6m','6 Monate'),('12m','12 Monate'),('24m','24 Monate')],
 opt_note='Dies ist eine Anfrage nach Konditionen, kein Angebot. Die Rechte gehören dem Entwickler; Nocvela verkauft sie nicht.',
 nopd='Bitte hier keine Patientendaten eintragen.',
 link='Link zu Website oder Präsentation (optional)', link_note='nur für den Analysten sichtbar bis zu Ihrer Zustimmung',
 ph_role={'investor':'Wie Sie sich einordnen: privat, Fonds, Konzern','clinic':'Fachrichtung oder Klinikprofil, z. B. Onkologie','pharma':'Interessensgebiet, z. B. Wirkstofftransport'},
 dev2='LSM-Plan: von der Technologie zum Asset'),
}
TERR_V = ['city', 'region', 'country', 'group', 'world']
def asset_block(lang):
    x = FX[lang]; return '<div class="asset" id="asset"><p><b>%s.</b> %s</p></div>' % (e(x['asset_h']), e(x['asset']))
def nowait(lang): return '<p class="nowait">%s</p>' % e(FX[lang]['nowait'])
def nopd(lang): return '<p class="note nopd">%s</p>' % e(FX[lang]['nopd'])
def publish(lang):
    x = FX[lang]
    r = ''.join('<label><input type="radio" name="publish" value="%s"%s> %s</label>' % (v, ' checked' if v == 'after_meeting' else '', e(t)) for v, t in x['pub'])
    return '<fieldset class="pub"><legend>%s</legend><div class="opts col">%s</div><p class="note">%s</p></fieldset>' % (e(x['pub_h']), r, e(x['pub_note']))
def link(lang):
    x = FX[lang]
    return '<fieldset><label class="t" for="nv-link">%s</label><input id="nv-link" name="link" type="url" maxlength="300" inputmode="url" placeholder="https://"><p class="note">%s</p></fieldset>' % (e(x['link']), e(x['link_note']))
def preview(lang):
    x = FX[lang]
    return '<aside class="pv" id="nv-preview" aria-live="polite"><h3>%s</h3><div class="pvcard"><span class="pill">%s</span><div id="nv-pvbody"><h4 class="ph">%s</h4></div><p class="pvlsm">%s</p></div></aside>' % (e(x['pv_h']), e(x['pv_pill']), e(x['pv_ph']), e(x['pv_lsm']))
def option(lang):
    x = FX[lang]
    to = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (v, e(t)) for v, t in zip(TERR_V, x['terr_opts']))
    tm = ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if v == 'discuss' else '', e(t)) for v, t in x['term_opts'])
    return ('<fieldset class="optbox" id="nv-opt" hidden><label class="t" for="nv-terr">%s</label><select id="nv-terr" name="territory">%s</select>'
            '<input id="nv-terrtxt" name="territory_text" maxlength="160" placeholder="%s" aria-label="%s">'
            '<label class="t" for="nv-term">%s</label><select id="nv-term" name="option_term">%s</select><p class="note">%s</p></fieldset>') % (
            e(x['terr']), to, e(x['terr_txt']), e(x['terr_txt']), e(x['term']), tm, e(x['opt_note']))
def js_data(lang):
    x = FX[lang]; return {k: x[k] for k in ('pv_ph', 'share', 'copy', 'copied', 'share_t', 'ph_role', 'dev2')}
CSS = '''
/* b15 fund */
/* b15 · первый экран главной на мобильных: H1, подзаголовок и «Открыть витрину» без прокрутки (390×844, 360×740) */
@media (max-width:560px){.hero.hero3{padding-top:12px}.hero3 .kicker{font-size:12px;margin:0 0 4px;line-height:1.3}.hero3 h1{font-size:22px;line-height:1.2;margin:0 0 6px}
.hero3 .lead{display:block;font-size:14.5px;line-height:1.4;margin:0 0 10px}
.ent-buyer{display:flex;flex-direction:column}.ent-buyer>h2{order:1}.ent-buyer>.eb{order:2;margin-top:4px}.ent-buyer>p{order:3;margin-top:8px}.ent-buyer>.hsearch{order:4}.ent-buyer>*{order:5}}

.asset{background:#eef3ff;border-left:4px solid var(--acc);border-radius:8px;padding:10px 14px;margin:14px 0}.asset p{margin:0}
.nowait{font-size:14.5px;color:#1f3b2a;background:#eaf7ef;border-radius:8px;padding:8px 12px;margin:10px 0}
.hero .nowait{background:rgba(255,255,255,.08);color:#dfe8f5}
.opts.col{flex-direction:column;align-items:flex-start}.optbox select,.optbox input,#nv-link{width:100%;box-sizing:border-box;font:inherit;padding:9px 11px;border:1px solid #c5d0dc;border-radius:9px;background:#fff;margin:4px 0 8px}
.pv{background:#f4f7fb;border:1px dashed #9fb1c9;border-radius:12px;padding:12px;margin:12px 0}.pv h3{margin:0 0 8px;font-size:16px}
.pvcard{background:#fff;border:1px solid #d6deea;border-radius:12px;padding:12px;min-width:0;overflow-wrap:anywhere}
.pvcard .pill{display:inline-block;font-size:12px;font-weight:700;background:#fff4dc;color:#7a5200;border-radius:999px;padding:2px 10px;margin-bottom:6px}
.pvcard .pp{display:inline-block;font-size:12px;background:#eef2f8;border-radius:999px;padding:2px 8px;margin:0 4px 4px 0}
.pvcard h4{margin:4px 0 6px;font-size:16px}.pvcard h4.ph{color:#8796ab}.pvcard p{margin:4px 0;font-size:14px}.pvcard ul{margin:4px 0;padding-left:18px;font-size:14px}
.pvcard .z{list-style:none;padding:0;display:grid;gap:2px}.pvcard .z b{display:inline-block;min-width:110px}.pvlsm{color:#475569;font-size:13px!important;border-top:1px solid #e2e8f0;padding-top:6px}
@media(min-width:1024px){.form.sub2{max-width:1160px;display:grid;grid-template-columns:minmax(0,1fr) 360px;column-gap:24px}.form.sub2>*{grid-column:1}.form.sub2>#nv-preview{grid-column:2;grid-row:1/span 60;align-self:start;position:sticky;top:84px;margin-top:0}}
.share{font-size:13.5px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:6px 0}.share a,.share button{font:inherit;font-size:13.5px;color:var(--acc);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline}
'''

# ---- методика 0.3 (пункты 8–12 CLAUDE_FUND_DIFF) ----
M = {
'ru': dict(
 pos='документы не от разработчика показывают улучшение по названному показателю по сравнению с названным сравнением, для заявленного назначения. В карточке указаны назначение, условия применения, показатель, сравнение, число наблюдений, источник финансирования и ссылка. Без этого «положительный» не ставится. Клиническую значимость определяют врач и регулятор, не мы.',
 high='нужны все четыре условия: данные получены независимо от разработчика (не им написаны и не им оплачены); описаны метод, сравнение и число наблюдений; результат повторён на другой выборке; нет противоречащих документов.',
 mid='документы есть, пробелы названы; все документы от разработчика или результат не повторён',
 s4='Назначенный куратор Nocvela, не участвующий в сделке по этой технологии, сверяет черновик с документами и утверждает метки. Внешнего независимого органа пока нет, поэтому мы не называем проверку «независимой».',
 who='назначенный куратор', h7='7. Конфликт интересов', li7_b='Утверждение без интереса.', li7='Утверждает назначенный куратор, не участвующий в сделке и в инвестиционных решениях по этой технологии. Внешнего независимого органа пока нет.',
 second='Возражение разработчика рассматривает второй специалист, не тот, кто утверждал паспорт; возражение остаётся под карточкой, разногласие записывается в журнал.',
 prog='Участие разработчика в других программах Nocvela или партнёров не влияет на паспорт.',
 ver='Версия 0.3 · 18.11.2026.', ver_old='Версия 0.2 · 18.11.2026.', ver2=('Методика версии 0.2', 'Методика версии 0.3'),
 chg_h='Что изменилось с версии 0.2', chg='строже определения «положительный», «высокая» и «средняя»; шаг утверждения описан честно: назначенный куратор, внешнего независимого органа пока нет; возражение рассматривает второй специалист; добавлены «Технология и актив», «Порядок действий» и «Термины».',
 ord_h='13. Порядок действий', ord_th=('Ситуация', 'Что делаем'), ord=[
  ('Пришла заявка', 'Подтверждаем получение; в подтверждении называем срок содержательного ответа.'),
  ('Разработчик нашёл ошибку в факте', 'Сверяем с документом, исправляем карточку, записываем в историю.'),
  ('Разработчик оспаривает вывод', 'Пересматривает второй специалист; возражение остаётся под карточкой.'),
  ('Разработчик просит снять карточку', 'Снимаем; остаётся запись «снята по просьбе разработчика» с датой.')],
 gl_h='14. Термины', gl_th=('Слово', 'Что значит'), gl=[
  ('ИИ в паспорте', 'Программа сверяет утверждения с документами и готовит черновик; метки и выводы ставит человек.'),
  ('Метрика', 'Показатель, по которому измеряют результат, например время до диагноза или доля ошибок.'),
  ('Клинический пилот', 'Ограниченное применение в клинике по заранее заданной цели и критерию успеха.'),
  ('Назначение', 'Для чего разработчик заявляет технологию: какое состояние, кому, где применять.'),
  ('Документ не от разработчика', 'Исследование, отчёт или заключение, которое подготовил и оплатил не разработчик: клиника, лаборатория, орган регистрации, научная публикация.'),
  ('Результат воспроизведён', 'Тот же вывод получен второй раз другими людьми или в другом месте.'),
  ('Класс риска', 'Группа, в которую регулятор относит медицинское изделие по возможному вреду.'),
  ('Регуляторный статус', 'Есть ли регистрация для применения в конкретной стране и для какого назначения.'),
  ('Лицензиат', 'Компания, которая по договору получает право производить или продавать чужую технологию.'),
  ('Ранняя стадия', 'Лаборатория или доклиника: испытаний на людях ещё нет.'),
  ('Калибровка методики', 'Проверка, что разные оценщики по одним документам ставят одинаковые метки; пока не проведена.')]),
'en': dict(
 pos='documents not from the developer show improvement on a named measure against a named comparison, for the stated purpose. The card states purpose, conditions of use, measure, comparison, number of observations, funding source and a link. Without these, “positive” is not assigned. Clinical significance is decided by the doctor and the regulator, not by us.',
 high='all four conditions are required: data obtained independently of the developer (not written or paid for by them); method, comparison and number of observations described; result repeated in another sample; no contradicting documents.',
 mid='documents exist, gaps named; all documents come from the developer or the result has not been repeated',
 s4='An assigned Nocvela curator not involved in any deal for this technology checks the draft against documents and approves the labels. There is no external independent body yet, so we do not call the review “independent”.',
 who='assigned curator', h7='7. Conflicts of interest', li7_b='Approval without an interest.', li7='The approver is an assigned curator who takes no part in any deal or investment decision on this technology. There is no external independent body yet.',
 second='A developer’s objection is reviewed by a second specialist, not the one who approved the passport; the objection stays under the card and the disagreement is logged.',
 prog='Taking part in other Nocvela or partner programmes does not affect the passport.',
 ver='Version 0.3 · 18.11.2026.', ver_old='Version 0.2 · 18.11.2026.', ver2=('Method version 0.2', 'Method version 0.3'),
 chg_h='What changed since version 0.2', chg='stricter definitions of “positive”, “high” and “medium”; the approval step is described honestly: an assigned curator, no external independent body yet; objections are reviewed by a second specialist; added “Technology vs asset”, “What we do when” and “Terms”.',
 ord_h='13. What we do when', ord_th=('Situation', 'What we do'), ord=[
  ('A request arrives', 'We confirm receipt; the confirmation names when a substantive answer will follow.'),
  ('The developer finds a factual error', 'We check it against the document, correct the card and record it in the history.'),
  ('The developer disputes a conclusion', 'A second specialist reviews it; the objection stays under the card.'),
  ('The developer asks to withdraw the card', 'We withdraw it; a dated record “withdrawn at the developer’s request” remains.')],
 gl_h='14. Terms', gl_th=('Word', 'What it means'), gl=[
  ('AI in the passport', 'Software checks claims against documents and prepares a draft; a person sets the labels and conclusions.'),
  ('Metric', 'The measure used to assess a result, for example time to diagnosis or error rate.'),
  ('Clinical pilot', 'Limited use in a clinic with a goal and success criterion set in advance.'),
  ('Intended use', 'What the developer claims the technology is for: which condition, for whom, where.'),
  ('Document not from the developer', 'A study, report or opinion prepared and paid for by someone other than the developer: a clinic, lab, registration authority or scientific publication.'),
  ('Result reproduced', 'The same conclusion obtained a second time by other people or in another place.'),
  ('Risk class', 'The group a regulator assigns a medical device to according to possible harm.'),
  ('Regulatory status', 'Whether there is a registration for use in a given country and for which intended use.'),
  ('Licensee', 'A company that by contract gets the right to make or sell someone else’s technology.'),
  ('Early stage', 'Lab or preclinical: no human trials yet.'),
  ('Method calibration', 'A check that different assessors give the same labels on the same documents; not yet done.')]),
'de': dict(
 pos='Dokumente, die nicht vom Entwickler stammen, zeigen eine Verbesserung bei einer benannten Kennzahl gegenüber einem benannten Vergleich, für den angegebenen Zweck. Die Karte nennt Zweck, Anwendungsbedingungen, Kennzahl, Vergleich, Zahl der Beobachtungen, Finanzierungsquelle und Link. Ohne diese Angaben wird „positiv“ nicht vergeben. Über die klinische Relevanz entscheiden Ärztin/Arzt und Regulator, nicht wir.',
 high='alle vier Bedingungen sind nötig: Daten unabhängig vom Entwickler gewonnen (nicht von ihm verfasst oder bezahlt); Methode, Vergleich und Zahl der Beobachtungen beschrieben; Ergebnis in einer anderen Stichprobe wiederholt; keine widersprechenden Dokumente.',
 mid='Dokumente vorhanden, Lücken benannt; alle Dokumente stammen vom Entwickler oder das Ergebnis wurde nicht wiederholt',
 s4='Ein benannter Nocvela-Kurator, der an keinem Deal zu dieser Technologie beteiligt ist, gleicht den Entwurf mit den Dokumenten ab und gibt die Markierungen frei. Eine externe unabhängige Stelle gibt es noch nicht, daher nennen wir die Prüfung nicht „unabhängig“.',
 who='benannter Kurator', h7='7. Interessenkonflikte', li7_b='Freigabe ohne Interesse.', li7='Frei gibt ein benannter Kurator, der an keinem Deal und keiner Investitionsentscheidung zu dieser Technologie beteiligt ist. Eine externe unabhängige Stelle gibt es noch nicht.',
 second='Einen Einwand des Entwicklers prüft eine zweite Fachperson, nicht die, die den Pass freigegeben hat; der Einwand bleibt unter der Karte, die Abweichung wird protokolliert.',
 prog='Die Teilnahme an anderen Programmen von Nocvela oder Partnern beeinflusst den Pass nicht.',
 ver='Version 0.3 · 18.11.2026.', ver_old='Version 0.2 · 18.11.2026.', ver2=('Methodik Version 0.2', 'Methodik Version 0.3'),
 chg_h='Was sich seit Version 0.2 geändert hat', chg='strengere Definitionen von „positiv“, „hoch“ und „mittel“; der Freigabeschritt ist ehrlich beschrieben: ein benannter Kurator, eine externe unabhängige Stelle gibt es noch nicht; Einwände prüft eine zweite Fachperson; neu sind „Technologie und Asset“, „Was wir tun, wenn“ und „Begriffe“.',
 ord_h='13. Was wir tun, wenn', ord_th=('Situation', 'Was wir tun'), ord=[
  ('Eine Anfrage kommt an', 'Wir bestätigen den Eingang; die Bestätigung nennt, wann eine inhaltliche Antwort folgt.'),
  ('Der Entwickler findet einen Faktenfehler', 'Wir gleichen mit dem Dokument ab, korrigieren die Karte und halten es in der Historie fest.'),
  ('Der Entwickler bestreitet eine Schlussfolgerung', 'Eine zweite Fachperson prüft erneut; der Einwand bleibt unter der Karte.'),
  ('Der Entwickler möchte die Karte zurückziehen', 'Wir ziehen sie zurück; ein datierter Eintrag „auf Wunsch des Entwicklers zurückgezogen“ bleibt.')],
 gl_h='14. Begriffe', gl_th=('Wort', 'Was es bedeutet'), gl=[
  ('KI im Pass', 'Software gleicht Aussagen mit Dokumenten ab und erstellt einen Entwurf; Markierungen und Schlussfolgerungen setzt ein Mensch.'),
  ('Kennzahl', 'Die Größe, an der ein Ergebnis gemessen wird, z. B. Zeit bis zur Diagnose oder Fehlerquote.'),
  ('Klinischer Pilot', 'Begrenzte Anwendung in einer Klinik mit vorab festgelegtem Ziel und Erfolgskriterium.'),
  ('Zweckbestimmung', 'Wofür der Entwickler die Technologie angibt: welcher Zustand, für wen, wo.'),
  ('Dokument nicht vom Entwickler', 'Studie, Bericht oder Gutachten, das nicht der Entwickler erstellt und bezahlt hat: Klinik, Labor, Zulassungsbehörde, wissenschaftliche Publikation.'),
  ('Ergebnis reproduziert', 'Dieselbe Schlussfolgerung ein zweites Mal von anderen Personen oder an einem anderen Ort gewonnen.'),
  ('Risikoklasse', 'Die Gruppe, der eine Behörde ein Medizinprodukt nach möglichem Schaden zuordnet.'),
  ('Regulatorischer Status', 'Ob eine Zulassung für die Anwendung in einem bestimmten Land und für welche Zweckbestimmung besteht.'),
  ('Lizenznehmer', 'Ein Unternehmen, das vertraglich das Recht erhält, fremde Technologie herzustellen oder zu verkaufen.'),
  ('Frühe Phase', 'Labor oder Präklinik: noch keine Studien am Menschen.'),
  ('Kalibrierung der Methodik', 'Prüfung, ob verschiedene Bewertende auf denselben Dokumenten dieselben Markierungen setzen; noch nicht durchgeführt.')]),
}
POS = {'ru': ('положительный', 'средняя', 'высокая'), 'en': ('positive', 'medium', 'high'), 'de': ('positiv', 'mittel', 'hoch')}
def _tbl(h, th, rows, cid):
    return '<h2 id="%s">%s</h2><table><thead><tr><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table>' % (
        cid, e(h), e(th[0]), e(th[1]), ''.join('<tr><td><b>%s</b></td><td>%s</td></tr>' % (e(a), e(b)) for a, b in rows))
def steps4(lang, st):
    st = list(st); st[3] = (st[3][0], M[lang]['s4'], M[lang]['who']); return st
def meth03(lang, body):
    import re
    m = M[lang]; p, md, hi = POS[lang]; n = 0
    def rep(a, b):
        nonlocal body; assert a in body, ('meth03', lang, a[:70]); body = body.replace(a, b)
    rep(m['ver_old'], m['ver'] + '</p><p class="chg"><b>' + e(m['chg_h']) + ':</b> ' + e(m['chg']))
    rep(m['ver2'][0], m['ver2'][1])
    for lab, txt in ((p, m['pos']), (hi, m['high']), (md, m['mid'])):
        body, k = re.subn(r'<tr><td>%s</td><td>[^<]*</td></tr>' % re.escape(lab), '<tr><td>%s</td><td>%s</td></tr>' % (lab, e(txt)), body, count=1); assert k, ('row', lab)
    body, k = re.subn(r'(<tr><td>4\.[^<]*</td><td>)[^<]*(</td><td>)[^<]*(</td></tr>)', lambda g: g.group(1) + e(m['s4']) + g.group(2) + e(m['who']) + g.group(3), body, count=1)
    if not k: open('/tmp/meth_%s.html' % lang, 'w').write(body); raise AssertionError('step4')
    body, k = re.subn(r'<h2>7\.[^<]*</h2>', '<h2>%s</h2>' % e(m['h7']), body, count=1); assert k
    body, k = re.subn(r'<li><b>(Независимое утверждение|Independent approval|Unabhängige Freigabe)\.</b>[^<]*</li>', '<li><b>%s</b> %s</li><li>%s</li><li>%s</li>' % (e(m['li7_b']), e(m['li7']), e(m['second']), e(m['prog'])), body, count=1); assert k
    body, k = re.subn(r'(<h2>9\.[^<]*</h2><p>[^<]*?\.)', lambda g: g.group(1) + ' ' + e(m['second']), body, count=1); assert k
    body, k = re.subn(r'(<h2>2\.)', asset_block(lang).replace('\\', '\\\\') + r'\1', body, count=1); assert k
    body += _tbl(m['ord_h'], m['ord_th'], m['ord'], 'order') + _tbl(m['gl_h'], m['gl_th'], m['gl'], 'terms')
    return body
