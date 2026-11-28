# -*- coding: utf-8 -*-
# b15 · «Что означает парусник»: миссия и образ Nocvela. Источники смысла — MISSION_SOURCES.md (бриф бренда 13.10.2026, сводное ТЗ 11.11.2026, «00 · ИСТИНА», задание «04 · СРОЧНО» 11.11.2026, задание к роликам 13.10.2026).
import html
e = lambda x: html.escape(str(x), quote=True)
T = {
'ru': dict(
 cap='Путеводный парус в ночи: звёзды — ориентиры по документам, парус — путь к сделке.', more='Что означает парусник',
 title='Что означает парусник Nocvela', kicker='Миссия и образ Nocvela', h1='Путеводный парус для ваших сделок',
 lead='Сделка с технологией часто идёт вслепую. Nocvela даёт ориентир: видно, на чём стоит каждое утверждение и куда двигаться дальше.',
 cta='Открыть витрину',
 name_h='Откуда имя', name='Nocvela — от латинских слов nox (ночь) и Vela — созвездие Парусов, по которому моряки находили дорогу в темноте.',
 map_h='Что означает каждый элемент', map=[
  ('Ночь', 'Неясность: в сделке с технологией трудно понять, чему верить и что делать дальше.'),
  ('Звёзды', 'Ориентиры — факты с документом. В паспорте у каждого утверждения пометка: есть документ, только слова или нет данных.'),
  ('Парус', 'Движение к коммерческому результату: пилот, лицензия, инвестиция или продажа технологии.'),
  ('Курс', 'План LSM: какой документ закрыть первым, чтобы технология стоила больше и открыла больше форматов сделки.'),
  ('Кто решает', 'Система показывает ориентиры; решение — за человеком.')],
 mis_h='Миссия', mis='Помогаем владельцам научных и технологических разработок находить новые применения, развивать стоимость технологии и готовить её к пилоту, лицензии, инвестиции или продаже.',
 you_h='Что это даёт вам', you=[
  ('Клинике и фарме', 'Выбираете технологию для пилота или лицензии и видите, на чём стоит каждое утверждение.', '/for/technology-buyers/'),
  ('Инвестору и фонду', 'Сравниваете проекты по документам и видите, каких документов не хватает до сделки.', '/for/investors/'),
  ('Разработчику и учёному', 'Знаете, какой документ закрыть первым, чтобы технология стала активом и открыла больше форматов сделки.', '/mvp/lsm/')],
 back='На главную'),
'en': dict(
 cap='A guiding sail in the night: the stars are landmarks backed by documents, the sail is the way to a deal.', more='What the sailboat means',
 title='What the Nocvela sailboat means', kicker='Nocvela mission and image', h1='Your guiding sail through every deal',
 lead='Technology deals often run blind. Nocvela gives a landmark: what each claim rests on and where to go next.',
 cta='Open the showcase',
 name_h='Where the name comes from', name='Nocvela comes from the Latin nox (night) and Vela, the constellation of the Sails that sailors used to find their way in the dark.',
 map_h='What each element means', map=[
  ('Night', 'Uncertainty: in a technology deal it is hard to tell what to trust and what to do next.'),
  ('Stars', 'Landmarks — facts backed by a document. In the passport every claim is labelled: document on file, words only or no data.'),
  ('Sail', 'Movement towards a commercial result: a pilot, a licence, an investment or a sale of the technology.'),
  ('Course', 'The LSM plan: which document to close first so the technology is worth more and opens more deal formats.'),
  ('Who decides', 'The system shows the landmarks; the decision stays with a person.')],
 mis_h='Mission', mis='We help owners of scientific and technological developments find new applications, raise the value of their technology and prepare it for a pilot, licence, investment or sale.',
 you_h='What it gives you', you=[
  ('Clinics and pharma', 'Pick a technology for a pilot or licence and see what each claim rests on.', '/for/technology-buyers/'),
  ('Investors and funds', 'Compare projects by their documents and see which documents are missing before a deal.', '/for/investors/'),
  ('Developers and researchers', 'Know which document to close first so the technology becomes an asset and opens more deal formats.', '/mvp/lsm/')],
 back='Back to home'),
'de': dict(
 cap='Ein Leitsegel in der Nacht: Sterne sind Orientierungspunkte mit Dokumenten, das Segel ist der Weg zum Deal.', more='Was das Segelboot bedeutet',
 title='Was das Nocvela-Segelboot bedeutet', kicker='Mission und Bild von Nocvela', h1='Ihr Leitsegel für jeden Deal',
 lead='Technologie-Deals laufen oft im Blindflug. Nocvela gibt Orientierung: Sie sehen, worauf jede Aussage beruht und wohin es weitergeht.',
 cta='Schaufenster öffnen',
 name_h='Woher der Name kommt', name='Nocvela kommt vom lateinischen nox (Nacht) und Vela, dem Sternbild Segel, nach dem Seeleute im Dunkeln ihren Weg fanden.',
 map_h='Was jedes Element bedeutet', map=[
  ('Nacht', 'Unklarheit: Bei einem Technologie-Deal ist schwer zu erkennen, wem man glauben kann und was als Nächstes zu tun ist.'),
  ('Sterne', 'Orientierungspunkte — Fakten mit Dokument. Im Pass trägt jede Aussage eine Kennzeichnung: Dokument liegt vor, nur Worte oder keine Daten.'),
  ('Segel', 'Bewegung zu einem kommerziellen Ergebnis: Pilot, Lizenz, Investition oder Verkauf der Technologie.'),
  ('Kurs', 'Der LSM-Plan: welches Dokument zuerst geschlossen wird, damit die Technologie mehr wert ist und mehr Deal-Formate öffnet.'),
  ('Wer entscheidet', 'Das System zeigt die Orientierungspunkte; die Entscheidung trifft ein Mensch.')],
 mis_h='Mission', mis='Wir helfen Inhabern wissenschaftlicher und technologischer Entwicklungen, neue Anwendungen zu finden, den Wert ihrer Technologie zu steigern und sie auf Pilot, Lizenz, Investition oder Verkauf vorzubereiten.',
 you_h='Was es Ihnen bringt', you=[
  ('Kliniken und Pharma', 'Sie wählen eine Technologie für Pilot oder Lizenz und sehen, worauf jede Aussage beruht.', '/for/technology-buyers/'),
  ('Investoren und Fonds', 'Sie vergleichen Projekte nach Dokumenten und sehen, welche Dokumente bis zum Deal fehlen.', '/for/investors/'),
  ('Entwickler und Forschende', 'Sie wissen, welches Dokument zuerst zu schließen ist, damit die Technologie zum Asset wird und mehr Deal-Formate öffnet.', '/mvp/lsm/')],
 back='Zur Startseite'),
}
def caption(lang, pre):
    x = T[lang]
    return '<p class="hvcap">%s <a href="%s/mission/">%s →</a></p>' % (e(x['cap']), pre, e(x['more']))
def page(lang, pre):
    x = T[lang]
    mp = ''.join('<li><b>%s</b><span>%s</span></li>' % (e(a), e(b)) for a, b in x['map'])
    yu = ''.join('<li><a href="%s%s"><b>%s</b></a><span>%s</span></li>' % (pre, u, e(a), e(b)) for a, b, u in x['you'])
    return ('<div class="wrap page mission"><p class="kicker">%s</p><h1>%s</h1><p class="lead">%s</p><p class="fcta"><a class="btn p" href="%s/#vitrina">%s</a></p>'
            '<figure class="mfig"><img src="/assets/media/nv-sail-hero.webp" alt="" width="960" height="540" loading="lazy"></figure>'
            '<h2>%s</h2><p>%s</p><h2>%s</h2><ul class="mmap">%s</ul><h2>%s</h2><p>%s</p><h2>%s</h2><ul class="mmap you">%s</ul><p><a href="%s/">← %s</a></p></div>') % (
            e(x['kicker']), e(x['h1']), e(x['lead']), pre, e(x['cta']), e(x['name_h']), e(x['name']), e(x['map_h']), mp, e(x['mis_h']), e(x['mis']), e(x['you_h']), yu, pre, e(x['back']))
CSS = '''
/* b15 mission */
.hvcap{font-size:13.5px;line-height:1.45;color:#d6e0f0;margin:-4px 0 12px}.hvcap a{color:#F2B65A;font-weight:700;white-space:nowrap}
.mission .mfig{margin:8px 0 16px;border-radius:16px;overflow:hidden;max-width:720px;aspect-ratio:16/9}.mission .mfig img{width:100%;height:100%;object-fit:cover;object-position:46% 58%;display:block}
.mmap{list-style:none;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));margin:8px 0 18px}
.mmap li{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:4px}.mmap li b{font-size:16px}.mmap li span{font-size:14.5px;color:#334155}
'''
