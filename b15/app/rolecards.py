# -*- coding: utf-8 -*-
# b15 · рабочий блок на страницах ролей: подходящие технологии / открытые вопросы экспертам / кабинет с планом LSM.
import html, json
e = lambda x: html.escape(str(x), quote=True)
T = lambda ru, en, de: {'ru': ru, 'en': en, 'de': de}
# mode -> фильтр, цель заявки, роль, ссылка «все на витрине»
MODES = {
 'buyers':    dict(f='trk:org',  goal='pilot',    role='clinic',   all='/?lens=clinic&trk=org#vitrina',
                   h=T('Технологии для организационного пилота','Technologies for an organisational pilot','Technologien für einen organisatorischen Pilot'),
                   cta=T('Обсудить пилот','Discuss a pilot','Pilot besprechen')),
 'licensees': dict(f='doc:ip',   goal='license',  role='pharma',   all='/?lens=pharma&doc=ip#vitrina',
                   h=T('Технологии с документом по правам','Technologies with a rights document','Technologien mit Rechtedokument'),
                   cta=T('Обсудить лицензию','Discuss a licence','Lizenz besprechen')),
 'investors': dict(f='doc:com',  goal='investor', role='investor', all='/?lens=investor&doc=com#vitrina',
                   h=T('Проекты с документом по продажам','Projects with a sales document','Projekte mit Vertriebsdokument'),
                   cta=T('Запросить материалы','Request materials','Unterlagen anfragen')),
 'funds':     dict(f='all',      goal='investor', role='fund',     all='/?lens=investor&view=table#vitrina',
                   h=T('Проекты витрины в едином формате паспорта','Showcase projects in one passport format','Projekte im einheitlichen Passformat'),
                   cta=T('Запросить материалы','Request materials','Unterlagen anfragen')),
 'transfer':  dict(f='doc:reg',  goal='transfer', role='other',    all='/?doc=reg#vitrina',
                   h=T('Технологии с документом по регуляторике','Technologies with a regulatory document','Technologien mit Regulatorikdokument'),
                   cta=T('Обсудить трансфер','Discuss a transfer','Transfer besprechen')),
 'experts':   dict(f='gap',      goal='expert',   role='expert',   all='/?view=table#vitrina',
                   h=T('Открытые вопросы для экспертов','Open questions for experts','Offene Fragen für Experten'),
                   cta=T('Взять вопрос','Take the question','Frage übernehmen')),
}
UI = {
 'ru': dict(all='Все на витрине →', more='Показать ещё', none='По этому фильтру карточек пока нет.', need='Нужен документ', zone='Зона вопроса',
            next_h='Что будет после заявки', next=['Заявка с номером уходит куратору', 'Куратор открывает материалы по согласию разработчика', 'Знакомство с командой', 'Пилот, лицензия или сделка'],
            exp_sub='Выберите зону — увидите карточки, где не хватает документа. Одно заключение закрывает один пробел и двигает следующий шаг карточки.',
            k_h='Ваш план LSM в этом браузере', k_none='Плана пока нет. Пройдите самопроверку LSM — карта пробелов и план появятся здесь.',
            k_go='Пройти самопроверку LSM', k_cont='Открыть план LSM', k_sub='Добавить эту технологию', k_untitled='Технология без названия', k_note='План хранится только в этой вкладке браузера и никуда не отправляется.'),
 'en': dict(all='All on the showcase →', more='Show more', none='No cards for this filter yet.', need='Document needed', zone='Question zone',
            next_h='What happens after your request', next=['The numbered request goes to the curator', 'The curator opens materials with the developer’s consent', 'Introduction to the team', 'Pilot, licence or deal'],
            exp_sub='Pick a zone to see cards missing a document there. One opinion closes one gap and moves the card’s next step.',
            k_h='Your LSM plan in this browser', k_none='No plan yet. Take the LSM self-check — the gap map and plan will appear here.',
            k_go='Take the LSM self-check', k_cont='Open the LSM plan', k_sub='Add this technology', k_untitled='Untitled technology', k_note='The plan is kept only in this browser tab and is not sent anywhere.'),
 'de': dict(all='Alle im Schaufenster →', more='Mehr zeigen', none='Für diesen Filter gibt es noch keine Karten.', need='Benötigtes Dokument', zone='Fragezone',
            next_h='Was nach Ihrer Anfrage passiert', next=['Die nummerierte Anfrage geht an den Kurator', 'Der Kurator öffnet Unterlagen mit Zustimmung des Entwicklers', 'Vorstellung des Teams', 'Pilot, Lizenz oder Deal'],
            exp_sub='Wählen Sie eine Zone — Sie sehen Karten, denen dort ein Dokument fehlt. Ein Gutachten schließt eine Lücke und bewegt den nächsten Schritt der Karte.',
            k_h='Ihr LSM-Plan in diesem Browser', k_none='Noch kein Plan. Machen Sie den LSM-Selbstcheck — Lückenkarte und Plan erscheinen hier.',
            k_go='LSM-Selbstcheck starten', k_cont='LSM-Plan öffnen', k_sub='Diese Technologie hinzufügen', k_untitled='Technologie ohne Titel', k_note='Der Plan bleibt nur in diesem Browser-Tab und wird nirgends gesendet.'),
}
# Вариант А, п. 5: «Срок и стоимость следующего шага» на странице «Мой план». Только на этой странице, поэтому строки лежат
# не в UI (он встроен в 24 страницы), а в data-est раздела. Своих цифр нет: срок и стоимость берутся из паспорта проекта
# самого посетителя; без записи или без источника — «НЕТ ДАННЫХ». Слова «проверено/подтверждено/доказано», уровни E и обещания не используются.
KEST = {
 'ru': dict(h='Срок и стоимость следующего шага — гипотеза', step='Следующий шаг по плану', zone='зона',
            nostep='По вашей карте все пять зон закрыты документами — следующего шага по плану нет.',
            term='Срок', cost='Стоимость',
            nd_term='НЕТ ДАННЫХ — срок не назван', nd_cost='НЕТ ДАННЫХ — стоимость не названа',
            nd_src='НЕТ ДАННЫХ — у цифры нет источника, поэтому она не показана',
            own='ваша запись в паспорте проекта, документов к ней мы не видели', cost_for='шаг паспорта',
            note='Nocvela не называет сроки и цены сама: цифра без источника не показывается. Это гипотеза для разговора, а не обещание и не прайс. Срок и стоимость называет исполнитель шага или специалист, письменно.',
            fill='Заполнить в паспорте проекта', ask='Попросить специалиста назвать срок и цену'),
 'en': dict(h='Time and cost of the next step — a hypothesis', step='Next step in your plan', zone='zone',
            nostep='On your map all five zones are covered by documents — there is no next step in the plan.',
            term='Time', cost='Cost',
            nd_term='NO DATA — no date given', nd_cost='NO DATA — no cost given',
            nd_src='NO DATA — the figure has no source, so it is not shown',
            own='your entry in the project passport; we have not seen documents for it', cost_for='passport step',
            note='Nocvela does not name times or prices itself: a figure without a source is not shown. This is a hypothesis for a conversation, not a promise and not a price list. The time and cost are named in writing by whoever carries out the step, or by a specialist.',
            fill='Fill in the project passport', ask='Ask a specialist to name the time and price'),
 'de': dict(h='Zeit und Kosten des nächsten Schritts — eine Hypothese', step='Nächster Schritt im Plan', zone='Zone',
            nostep='Auf Ihrer Karte sind alle fünf Zonen durch Dokumente belegt — im Plan gibt es keinen nächsten Schritt.',
            term='Zeit', cost='Kosten',
            nd_term='KEINE DATEN — kein Termin genannt', nd_cost='KEINE DATEN — keine Kosten genannt',
            nd_src='KEINE DATEN — die Zahl hat keine Quelle und wird deshalb nicht gezeigt',
            own='Ihr Eintrag im Projektpass; Dokumente dazu haben wir nicht gesehen', cost_for='Pass-Schritt',
            note='Nocvela nennt Zeiten und Preise nicht selbst: eine Zahl ohne Quelle wird nicht gezeigt. Das ist eine Hypothese für ein Gespräch, kein Versprechen und keine Preisliste. Zeit und Kosten nennt schriftlich, wer den Schritt ausführt, oder eine Fachperson.',
            fill='Projektpass ausfüllen', ask='Fachperson um Zeit und Preis bitten'),
}
ROLEKEY = {'buyers': 'buyers', 'licensees': 'licensees', 'investors': 'investors', 'funds': 'funds', 'transfer': 'transfer', 'experts': 'experts', 'kabinet': 'kabinet'}
def section(key, lang, pre):
    if key not in ROLEKEY: return ''
    u = UI[lang]
    if key == 'kabinet':
        est = e(json.dumps(KEST[lang], ensure_ascii=False))
        return f'<section class="rcards" id="nv-rcards" data-mode="kabinet" data-est="{est}"><h2>{e(u["k_h"])}</h2><div id="nv-kab"><p>{e(u["k_none"])}</p><p><a class="btn s" href="{pre}/mvp/lsm/#selfcheck">{e(u["k_go"])}</a></p></div></section>'
    m = MODES[key]
    nxt = '' if key == 'experts' else '<h3>%s</h3><ol class="rnext">%s</ol>' % (e(u['next_h']), ''.join('<li>%s</li>' % e(x) for x in u['next']))
    sub = '<p class="lead2">%s</p><div class="chips" id="nv-rzones"></div>' % e(u['exp_sub']) if key == 'experts' else ''
    return (f'<section class="rcards" id="nv-rcards" data-mode="{key}"><h2>{e(m["h"][lang])}</h2>{sub}<div class="rgrid" id="nv-rgrid"></div>'
            f'<p class="rmore"><button type="button" class="btn o" id="nv-rmore" hidden>{e(u["more"])}</button> <a id="nv-rall" href="{e(pre + m["all"])}"></a></p>{nxt}</section>')
def js(lang):
    d = dict(ui=UI[lang], modes={k: dict(f=v['f'], goal=v['goal'], role=v['role'], cta=v['cta'][lang]) for k, v in MODES.items()})
    return '<script>window.NVRC=' + json.dumps(d, ensure_ascii=False).replace('<', '\\u003c') + ';</script><script src="/assets/rolecards.js" defer></script>'
CSS = '''
/* b15 rolecards */
.rcards{margin:8px 0 28px}.rcards h3{margin:22px 0 8px;font-size:17px}.rcards .lead2{color:#334;margin:4px 0 10px}
.rgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}
.rcard{background:#fff;border:1px solid #d6deea;border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:6px;min-width:0}
.rcard .rid{font-size:12px;color:#5a6b85;font-weight:700}.rcard h4{margin:0;font-size:16px;line-height:1.3}
.rcard p{margin:0;font-size:14px;color:#233;overflow-wrap:anywhere}.rcard .ract{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto;padding-top:6px}
.rcard .ract .btn{padding:8px 12px;font-size:14px}.rcard .ract a.lk{font-size:14px;align-self:center}
.rmore{margin:12px 0 0}.rmore a{font-weight:700}.rnext{margin:0;padding-left:20px}.rnext li{margin:3px 0}
#nv-rzones{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}#nv-rzones .chip[aria-pressed=true]{background:#0f1b2d;color:#fff}
#nv-kab .zl{list-style:none;padding:0;margin:8px 0;display:grid;gap:4px}#nv-kab .zl b{display:inline-block;min-width:120px}
'''
CSS += '''
/* b15 contact */
.form fieldset.contact,.lsend fieldset.contact{border:0;padding:0;margin:10px 0}
#nv-contact{width:100%;box-sizing:border-box;font:inherit;padding:9px 11px;border:1px solid #c5d0dc;border-radius:9px;background:#fff;margin:4px 0 8px}
#nv-contact[aria-invalid=true]{border-color:#c0392b}
'''
CSS += '''
/* b15 first screen */
header.top .btn.add{background:transparent;color:#F2B65A;border:1.5px solid #F2B65A}
header.top .btn.add:hover{background:rgba(242,182,90,.12)}
.rcard .ract .btn.s{border:1.5px solid #0f1b2d}
.launch .btn.o{color:#fff;border-color:#fff}
.ent .btn.s,.hsearch .btn.s{border:1.5px solid #0f1b2d}
.topcta{margin:0 0 12px}@media(min-width:701px){.topcta{display:none!important}}
'''
