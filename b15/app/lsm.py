# -*- coding: utf-8 -*-
# b14 · LSM: самопроверка → карта пробелов → план закрытия (рост стоимости актива) + единый путь и три входа главной.
import html
import contact as CTC
import fund as FD, json
e = html.escape
ZONES = ('ip', 'tech', 'clin', 'reg', 'com')
EARLY = ['Идея', 'Исследование', 'Прототип', 'Доклиника', 'Клиническая стадия']   # tools/b14_cards_fix.py
PRIO_EARLY = ['tech', 'clin', 'reg', 'ip', 'com']; PRIO_LATE = ['com', 'reg', 'tech', 'clin', 'ip']
# формат сделки → зоны, которые покупатель этого формата смотрит первыми (те же, что фокус «Смотреть как» в app.js)
UNLOCK = {'pilot': ['clin', 'reg'], 'license': ['ip', 'reg'], 'investor': ['ip', 'com'], 'joint': ['tech', 'clin'], 'sales': ['com', 'reg']}
FMT_ORDER = ['pilot', 'license', 'investor', 'joint', 'sales']
LS = {
'ru': dict(nav='Рост стоимости',
 kicker='Витрина медтех- и биотех-технологий для сделок',
 h1='Найдите технологию для сделки — или поднимите стоимость своей',
 lead='Покупатели выбирают технологии по документам, разработчики поднимают их стоимость по плану LSM, инвесторы запрашивают материалы.',
 ent=[('buyer', '🔎', 'Найти технологию', 'Пилот, лицензия, совместный проект. Ищите по задаче, направлению, стадии и документам.', 'Открыть витрину', '#vitrina', 'Подключить для фонда или клиники', '/invitation/?goal=demo&role=buyer'),
      ('dev', '📈', 'Повысить стоимость своей технологии', 'Отметьте документы по 5 зонам — получите карту пробелов и план LSM: какой документ закрыть первым. Бесплатно для стартапов, разработчиков и исследователей.', 'Пройти самопроверку LSM', '/mvp/lsm/', 'Сразу добавить технологию', '/submit/'),
      ('inv', '💼', 'Инвестировать / получить материалы', 'Паспорт документов по каждой карточке, сводная таблица, материалы и знакомство с командой по заявке.', 'Запросить материалы', '/invitation/?goal=investor&role=investor', 'Сводная таблица', '/?lens=investor&view=table#vitrina')],
 vp_h='Один путь: от документа к сделке',
 vp=[('Добавить технологию', 'Карточка и согласие на просмотр', '/submit/'), ('Паспорт документов', '5 зон: права, техника, клиника, регуляторика, продажи', '/showcase/method/'),
     ('LSM: план закрытия пробелов', 'Какой документ первым и в каком порядке', '/mvp/lsm/'), ('Витрина', 'Карточка продаёт результат покупателю', '/#vitrina'), ('Сделка', 'Пилот, лицензия, инвестиция, совместный проект', '/invitation/?goal=pilot')],
 mech='Каждый закрытый пробел → новый документ → больше форматов сделки для покупателя.',
 tile='LSM — рост стоимости актива',
 p_h1='Повысьте стоимость технологии: закройте пробелы в документах',
 p_lead='Отметьте свои документы — получите карту пробелов и план: что закрыть первым и какие сделки это откроет.',
 p_act=[('Пройти самопроверку', '/mvp/lsm/#selfcheck', 'p'), ('Добавить свою технологию', '/submit/?from=lsm', 's'), ('Паспорт проекта: 11 проверок', '/mvp/lsm/project/', 'o'), ('Методика паспорта', '/showcase/method/', 'o')],
 m_h='Как растёт стоимость актива',
 m=[('Пробел → документ', 'Закройте зону документом — покупатель видит основание вместо слов.'), ('Документ → формат сделки', 'Каждая закрытая зона открывает разговор о новом формате: пилот, лицензия, инвестиция, совместный проект, партнёрские продажи.'), ('Формат → стоимость', 'Больше доступных форматов — больше покупателей за столом и сильнее позиция в переговорах.')],
 t_h='Создать, развить и реализовать стоимость',
 t=[('Создать стоимость', 'Найдите применение, новый продукт или рынок. Подтвердите ценность для будущего покупателя.'), ('Развить стоимость', 'Ведите научное, регуляторное, правовое, производственное и коммерческое развитие с учётом затрат, времени и риска.'), ('Реализовать стоимость', 'Сравните продажу, лицензирование, опцион, собственные продажи, совместную разработку, создание компании и привлечение инвестиций.')],
 sc_h='Самопроверка: какие документы у вас есть', sc_sub='Отметьте всё, что есть на руках. Карта и план строятся сразу в вашем браузере.',
 f_title='Рабочее название технологии', f_title_ph='Например: ИИ-модуль для эндоскопии', f_stage='Стадия', f_dir='Направление',
 zq={'ip': 'Кому принадлежат права и можно ли их передать?', 'tech': 'Чем подтверждён результат на внешних данных?', 'clin': 'Что показало применение в клинике?', 'reg': 'Какой регуляторный путь и класс?', 'com': 'Кто платит и есть ли пилот?'},
 docs={'ip': ['Выписка о патенте или договор о передаче прав', 'Заявка на патент или ноу-хау, оформленное приказом', 'Заключение о патентной чистоте', 'Другой документ о правах'],
       'tech': ['Протокол испытания на внешней выборке', 'Технический отчёт с методом и результатами', 'Публикация с данными', 'Другой технический документ'],
       'clin': ['Протокол и отчёт клинического применения', 'Одобрение этического комитета', 'Письмо клиники о результатах применения', 'Другой клинический документ'],
       'reg': ['Заключение о классе изделия или регуляторном пути', 'Регистрационное удостоверение', 'План регистрации с перечнем испытаний', 'Другой регуляторный документ'],
       'com': ['Договор или письмо о пилоте с источником оплаты', 'Счёт, акт или договор продажи', 'Письмо о намерениях покупателя', 'Другой документ о продажах']},
 claim='Есть только заявление, без документа',
 build='Построить карту и план', example='Заполнить пример', reset='Очистить',
 map_h='Карта пробелов', plan_h='План LSM: в каком порядке закрывать пробелы', first='Самый дешёвый следующий шаг', step='Шаг', opens='Открывает разговор о', confirm='Подтвердите заявление документом',
 now_h='Документы уже готовы для разговора о', now_none='Начните с шага 1 — он откроет первый формат сделки.', after_h='После всего плана', done='Все 5 зон закрыты документами — переходите к витрине и сделке.', more='откроет следующий шаг',
 prio_note='Порядок — по методике паспорта: на стадиях до продаж первыми идут техника и клиника, на стадии продаж — продажи и регуляторика.',
 send_h='Отправьте самопроверку аналитику', send_t='Аналитик сверит план с вашими материалами и предложит встречу. Карточка выходит на витрину после согласования.',
 msg='Комментарий для аналитика (по желанию)', msg_ph='Что уже в работе, какой документ готовите', consent='Согласен(на) на просмотр самопроверки аналитиком Nocvela.',
 send='Отправить на просмотр аналитику', need='Постройте карту и отметьте согласие.', sending='Отправляем…', ok='Отправлено: заявка {id}, подтверждение после проверки. Аналитик ответит по указанному контакту. Следующий шаг — добавьте карточку технологии.', ok_link='Добавить карточку технологии →',
 cyc_h='LSM ведёт актив весь цикл', cyc=['Цель', 'Возможности', 'Программа работ', 'Исполнители и бюджет', 'Результаты', 'Проверка', 'Обновлённое состояние', 'Пересмотр стратегии'],
 cyc_t='Отчёт фиксирует состояние на день выдачи. LSM ведёт актив непрерывно: каждый новый результат обновляет план, риски и варианты реализации стоимости.',
 small='Самопроверка считается в браузере; аналитику уходит только то, что вы отправите. Для ответа форма просит контакт (почта или Telegram) и согласие на его обработку; контакт нужен только для ответа на эту заявку. Рост оценки и сделку мы не обещаем: стоимость растёт вместе с документами, которые видит покупатель.',
 card_h='Как поднять стоимость: следующий документ', card_link='Построить свой план LSM', card_done='Все 5 зон с документами — следующий шаг: сделка.',
 launch2='Сначала поднять стоимость: план LSM', sub_note='Сначала пройдите самопроверку LSM — карточка выйдет с планом закрытия пробелов.', sub_note_link='Самопроверка LSM', sub_after='Ваш план LSM: какой документ закрыть первым →',
 ex_title='Модуль подсветки участков при эндоскопии (пример)'),
'en': dict(nav='Grow value',
 kicker='Medtech and biotech technology showcase for deals',
 h1='Find a technology for a deal, or raise yours',
 lead='Buyers choose technologies by documents, developers raise their value with an LSM plan, investors request materials.',
 ent=[('buyer', '🔎', 'Find a technology', 'Pilot, licence, joint project. Search by task, field, stage and documents.', 'Open the showcase', '#vitrina', 'Connect for a fund or clinic', '/invitation/?goal=demo&role=buyer'),
      ('dev', '📈', 'Raise the value of your technology', 'Mark your documents across 5 zones — get a gap map and an LSM plan: which document to close first. Free for startups, developers and researchers.', 'Take the LSM self-check', '/mvp/lsm/', 'Add your technology now', '/submit/'),
      ('inv', '💼', 'Invest / get materials', 'A document passport for every card, a summary table, materials and an introduction to the team on request.', 'Request materials', '/invitation/?goal=investor&role=investor', 'Summary table', '/?lens=investor&view=table#vitrina')],
 vp_h='One path: from document to deal',
 vp=[('Add a technology', 'Card and consent to review', '/submit/'), ('Document passport', '5 zones: rights, technology, clinical, regulatory, sales', '/showcase/method/'),
     ('LSM: plan to close gaps', 'Which document first and in what order', '/mvp/lsm/'), ('Showcase', 'The card sells the result to buyers', '/#vitrina'), ('Deal', 'Pilot, licence, investment, joint project', '/invitation/?goal=pilot')],
 mech='Every closed gap → a new document → more deal formats for buyers.',
 tile='LSM — growing asset value',
 p_h1='Raise your technology’s value: close document gaps',
 p_lead='Mark your documents and get a gap map and a plan: what to close first and which deals it opens.',
 p_act=[('Take the self-check', '/mvp/lsm/#selfcheck', 'p'), ('Add your technology', '/submit/?from=lsm', 's'), ('Passport methodology', '/showcase/method/', 'o')],
 m_h='How asset value grows',
 m=[('Gap → document', 'Close a zone with a document — buyers see grounds instead of words.'), ('Document → deal format', 'Each closed zone opens a conversation about a new format: pilot, licence, investment, joint project, partner sales.'), ('Format → value', 'More available formats — more buyers at the table and a stronger negotiating position.')],
 t_h='Create, develop and realise value',
 t=[('Create value', 'Find an application, a new product or market. Confirm the value for a future buyer.'), ('Develop value', 'Run scientific, regulatory, legal, manufacturing and commercial development with cost, time and risk in view.'), ('Realise value', 'Compare a sale, licensing, an option, own sales, joint development, a new company and raising investment.')],
 sc_h='Self-check: which documents you have', sc_sub='Tick everything you hold. The map and plan are built right in your browser.',
 f_title='Working name of the technology', f_title_ph='For example: AI module for endoscopy', f_stage='Stage', f_dir='Field',
 zq={'ip': 'Who owns the rights and can they be transferred?', 'tech': 'What supports the result on external data?', 'clin': 'What did clinical use show?', 'reg': 'What is the regulatory pathway and class?', 'com': 'Who pays, and is there a pilot?'},
 docs={'ip': ['Patent extract or rights assignment agreement', 'Patent application or know-how formalised by order', 'Freedom-to-operate opinion', 'Other rights document'],
       'tech': ['Test protocol on an external sample', 'Technical report with method and results', 'Publication with data', 'Other technical document'],
       'clin': ['Clinical use protocol and report', 'Ethics committee approval', 'Clinic letter on results of use', 'Other clinical document'],
       'reg': ['Opinion on device class or regulatory pathway', 'Registration certificate', 'Registration plan with list of trials', 'Other regulatory document'],
       'com': ['Pilot agreement or letter naming who pays', 'Invoice, acceptance act or sales contract', 'Buyer letter of intent', 'Other sales document']},
 claim='Only a claim, no document yet',
 build='Build map and plan', example='Fill in an example', reset='Clear',
 map_h='Gap map', plan_h='LSM plan: the order to close gaps', first='Cheapest next step', step='Step', opens='Opens a conversation about', confirm='Back the claim with a document',
 now_h='Your documents already support a conversation about', now_none='Start with step 1 — it opens the first deal format.', after_h='After the full plan', done='All 5 zones are closed with documents — move on to the showcase and a deal.', more='opens the next step',
 prio_note='Order follows the passport methodology: before sales, technology and clinical come first; at the sales stage, sales and regulatory come first.',
 send_h='Send your self-check to an analyst', send_t='The analyst matches the plan against your materials and proposes a meeting. The card goes on the showcase once agreed.',
 msg='Comment for the analyst (optional)', msg_ph='What is in progress, which document you are preparing', consent='I agree to a Nocvela analyst reviewing my self-check.',
 send='Send to an analyst for review', need='Build the map and tick consent.', sending='Sending…', ok='Sent: request {id}, confirmation after review. An analyst will reply to the contact you provided. Next step — add your technology card.', ok_link='Add a technology card →',
 cyc_h='LSM leads the asset through the whole cycle', cyc=['Goal', 'Opportunities', 'Work programme', 'People and budget', 'Results', 'Review', 'Updated state', 'Strategy review'],
 cyc_t='A report freezes the state on the day it is issued. LSM leads the asset continuously: each new result updates the plan, risks and options for realising value.',
 small='The self-check runs in your browser; only what you send goes to the analyst. To reply, the form asks for a contact (email or Telegram) and consent to process it; the contact is used only to reply to this request. We make no promise of a valuation increase or a deal: value grows with the documents a buyer can see.',
 card_h='How to raise value: next document', card_link='Build your own LSM plan', card_done='All 5 zones have documents — next step: the deal.',
 launch2='Raise value first: LSM plan', sub_note='Take the LSM self-check first — your card will come with a plan to close gaps.', sub_note_link='LSM self-check', sub_after='Your LSM plan: which document to close first →',
 ex_title='Module highlighting areas during endoscopy (example)'),
'de': dict(nav='Wert steigern',
 kicker='Medtech- und Biotech-Schaufenster für Deals',
 h1='Technologie für einen Deal finden — oder eigene aufwerten',
 lead='Käufer wählen Technologien nach Dokumenten, Entwickler steigern ihren Wert per LSM-Plan, Investoren fordern Unterlagen an.',
 ent=[('buyer', '🔎', 'Technologie finden', 'Pilot, Lizenz, gemeinsames Projekt. Suche nach Aufgabe, Bereich, Phase und Dokumenten.', 'Schaufenster öffnen', '#vitrina', 'Für Fonds oder Klinik freischalten', '/invitation/?goal=demo&role=buyer'),
      ('dev', '📈', 'Wert der eigenen Technologie steigern', 'Markieren Sie Ihre Dokumente in 5 Zonen — Sie erhalten eine Lückenkarte und einen LSM-Plan: welches Dokument zuerst. Kostenlos für Start-ups, Entwickler und Forschende.', 'LSM-Selbstcheck starten', '/mvp/lsm/', 'Technologie gleich hinzufügen', '/submit/'),
      ('inv', '💼', 'Investieren / Unterlagen erhalten', 'Dokumentenpass zu jeder Karte, Übersichtstabelle, Unterlagen und Kontakt zum Team auf Anfrage.', 'Unterlagen anfordern', '/invitation/?goal=investor&role=investor', 'Übersichtstabelle', '/?lens=investor&view=table#vitrina')],
 vp_h='Ein Weg: vom Dokument zum Deal',
 vp=[('Technologie hinzufügen', 'Karte und Einwilligung zur Sichtung', '/submit/'), ('Dokumentenpass', '5 Zonen: Rechte, Technik, Klinik, Regulatorik, Vertrieb', '/showcase/method/'),
     ('LSM: Plan zum Schließen der Lücken', 'Welches Dokument zuerst, in welcher Reihenfolge', '/mvp/lsm/'), ('Schaufenster', 'Die Karte verkauft das Ergebnis an Käufer', '/#vitrina'), ('Deal', 'Pilot, Lizenz, Investition, gemeinsames Projekt', '/invitation/?goal=pilot')],
 mech='Jede geschlossene Lücke → ein neues Dokument → mehr Dealformate für Käufer.',
 tile='LSM — Wertsteigerung des Assets',
 p_h1='Steigern Sie den Technologiewert: Dokumentenlücken schließen',
 p_lead='Markieren Sie Ihre Dokumente und erhalten Sie Lückenkarte und Plan: was zuerst zu schließen ist und welche Deals es öffnet.',
 p_act=[('Selbstcheck starten', '/mvp/lsm/#selfcheck', 'p'), ('Eigene Technologie hinzufügen', '/submit/?from=lsm', 's'), ('Passmethodik', '/showcase/method/', 'o')],
 m_h='Wie der Wert eines Assets wächst',
 m=[('Lücke → Dokument', 'Schließen Sie eine Zone mit einem Dokument — Käufer sehen Grundlagen statt Worte.'), ('Dokument → Dealformat', 'Jede geschlossene Zone öffnet das Gespräch über ein neues Format: Pilot, Lizenz, Investition, gemeinsames Projekt, Partnervertrieb.'), ('Format → Wert', 'Mehr verfügbare Formate — mehr Käufer am Tisch und eine stärkere Verhandlungsposition.')],
 t_h='Wert schaffen, entwickeln und realisieren',
 t=[('Wert schaffen', 'Finden Sie eine Anwendung, ein neues Produkt oder einen Markt. Bestätigen Sie den Nutzen für einen künftigen Käufer.'), ('Wert entwickeln', 'Steuern Sie wissenschaftliche, regulatorische, rechtliche, Produktions- und kommerzielle Entwicklung mit Blick auf Kosten, Zeit und Risiko.'), ('Wert realisieren', 'Vergleichen Sie Verkauf, Lizenzierung, Option, Eigenvertrieb, gemeinsame Entwicklung, Firmengründung und Investition.')],
 sc_h='Selbstcheck: welche Dokumente Sie haben', sc_sub='Kreuzen Sie alles an, was vorliegt. Karte und Plan entstehen direkt in Ihrem Browser.',
 f_title='Arbeitstitel der Technologie', f_title_ph='Zum Beispiel: KI-Modul für die Endoskopie', f_stage='Phase', f_dir='Bereich',
 zq={'ip': 'Wem gehören die Rechte und sind sie übertragbar?', 'tech': 'Was belegt das Ergebnis an externen Daten?', 'clin': 'Was hat die klinische Anwendung gezeigt?', 'reg': 'Welcher regulatorische Weg und welche Klasse?', 'com': 'Wer zahlt, und gibt es einen Pilot?'},
 docs={'ip': ['Patentauszug oder Vertrag über Rechteübertragung', 'Patentanmeldung oder per Anordnung festgehaltenes Know-how', 'Gutachten zur Patentfreiheit', 'Anderes Dokument zu Rechten'],
       'tech': ['Prüfprotokoll an externer Stichprobe', 'Technischer Bericht mit Methode und Ergebnissen', 'Publikation mit Daten', 'Anderes technisches Dokument'],
       'clin': ['Protokoll und Bericht zur klinischen Anwendung', 'Votum der Ethikkommission', 'Schreiben der Klinik zu Anwendungsergebnissen', 'Anderes klinisches Dokument'],
       'reg': ['Gutachten zu Produktklasse oder regulatorischem Weg', 'Registrierungsbescheinigung', 'Registrierungsplan mit Liste der Studien', 'Anderes regulatorisches Dokument'],
       'com': ['Pilotvertrag oder Schreiben mit Kostenträger', 'Rechnung, Abnahmeprotokoll oder Kaufvertrag', 'Absichtserklärung eines Käufers', 'Anderes Vertriebsdokument']},
 claim='Nur eine Aussage, noch kein Dokument',
 build='Karte und Plan erstellen', example='Beispiel ausfüllen', reset='Leeren',
 map_h='Lückenkarte', plan_h='LSM-Plan: Reihenfolge zum Schließen der Lücken', first='Günstigster nächster Schritt', step='Schritt', opens='Öffnet das Gespräch über', confirm='Belegen Sie die Aussage mit einem Dokument',
 now_h='Ihre Dokumente tragen bereits ein Gespräch über', now_none='Beginnen Sie mit Schritt 1 — er öffnet das erste Dealformat.', after_h='Nach dem ganzen Plan', done='Alle 5 Zonen sind mit Dokumenten geschlossen — weiter zu Schaufenster und Deal.', more='öffnet den nächsten Schritt',
 prio_note='Reihenfolge nach der Passmethodik: vor dem Vertrieb zuerst Technik und Klinik, in der Vertriebsphase zuerst Vertrieb und Regulatorik.',
 send_h='Senden Sie Ihren Selbstcheck an einen Analysten', send_t='Der Analyst gleicht den Plan mit Ihren Unterlagen ab und schlägt einen Termin vor. Die Karte erscheint nach Abstimmung im Schaufenster.',
 msg='Kommentar für den Analysten (optional)', msg_ph='Was läuft, welches Dokument Sie vorbereiten', consent='Ich bin einverstanden, dass ein Nocvela-Analyst meinen Selbstcheck sichtet.',
 send='Zur Sichtung an den Analysten senden', need='Erstellen Sie die Karte und bestätigen Sie die Einwilligung.', sending='Wird gesendet…', ok='Gesendet: Anfrage {id}, Bestätigung nach Prüfung. Ein Analyst antwortet über den angegebenen Kontakt. Nächster Schritt — fügen Sie Ihre Technologiekarte hinzu.', ok_link='Technologiekarte hinzufügen →',
 cyc_h='LSM begleitet das Asset durch den ganzen Zyklus', cyc=['Ziel', 'Möglichkeiten', 'Arbeitsprogramm', 'Beteiligte und Budget', 'Ergebnisse', 'Bewertung', 'Aktualisierter Stand', 'Strategieüberprüfung'],
 cyc_t='Ein Bericht hält den Stand am Ausgabetag fest. LSM begleitet das Asset fortlaufend: Jedes neue Ergebnis aktualisiert Plan, Risiken und Optionen zur Wertrealisierung.',
 small='Der Selbstcheck läuft im Browser; an den Analysten geht nur, was Sie senden. Für die Antwort fragt das Formular nach einem Kontakt (E-Mail oder Telegram) und der Einwilligung zur Verarbeitung; der Kontakt dient nur der Antwort auf diese Anfrage. Eine Wertsteigerung oder einen Deal versprechen wir nicht: Der Wert wächst mit den Dokumenten, die ein Käufer sieht.',
 card_h='Wert steigern: nächstes Dokument', card_link='Eigenen LSM-Plan erstellen', card_done='Alle 5 Zonen mit Dokumenten — nächster Schritt: der Deal.',
 launch2='Zuerst Wert steigern: LSM-Plan', sub_note='Machen Sie zuerst den LSM-Selbstcheck — Ihre Karte kommt mit einem Plan zum Schließen der Lücken.', sub_note_link='LSM-Selbstcheck', sub_after='Ihr LSM-Plan: welches Dokument zuerst →',
 ex_title='Modul zur Hervorhebung von Bereichen bei der Endoskopie (Beispiel)'),
}
# b15 П2/П3 (док. 70 §3): регуляторный шаг по направлению, основание E по зоне, «Чего карта не доказывает», «Скопировать план»
EXTRA = {
'ru': dict(reg_dir={'care': 'Письменная позиция специалиста: относится ли сервис к медицинской деятельности или к медизделиям и какие документы нужны',
                    'vet': 'Письменная позиция специалиста по ветеринарному регулированию: нужна ли регистрация и в каком порядке'},
  e_lab={'doc': 'документ по вашей отметке, без независимой проверки', 'word': 'только слова, документа нет', 'nod': 'нет данных'}, e_pre='основание:',
  e_note='Строка «основание» показывает, чем подкреплена зона, а не оценку технологии. Выше уровня «документ по вашей отметке» карта не поднимает: независимую проверку документа отмечает человек.',
  np_h='Чего карта не доказывает',
  np=['Отметка «есть документ» — ваша; подлинность и содержание документа здесь никто не смотрел.', 'Карта не показывает, что технология работает, безопасна или нужна покупателю.', 'Регуляторный и правовой вывод делает специалист; здесь — только порядок шагов.', 'Форматы сделки — темы для разговора, а не обещание сделки.'],
  to_pass='Перенести в паспорт проекта', copy='Скопировать план', copied='Скопировано', copy_h='План LSM', copy_t='Технология', copy_st='Стадия', copy_dir='Направление'),
'en': dict(reg_dir={'care': 'Written specialist opinion: is the service a medical activity or a medical device, and which documents it needs',
                    'vet': 'Written opinion of a veterinary regulatory specialist: is registration needed and by which procedure'},
  e_lab={'doc': 'a document as you marked it, no independent check', 'word': 'words only, no document', 'nod': 'no data'}, e_pre='support:',
  e_note='The «support» line shows what backs a zone, not an assessment of the technology. The map never goes above «a document as you marked it»: an independent check of the document is marked by a person.',
  np_h='What the map does not prove',
  np=['“Document on file” is your own mark; nobody here has looked at the document or its content.', 'The map does not show that the technology works, is safe or is needed by a buyer.', 'Regulatory and legal conclusions are made by a specialist; here you only get the order of steps.', 'Deal formats are topics for a conversation, not a promise of a deal.'],
  to_pass='Transfer to the project passport (Russian tool)', copy='Copy plan', copied='Copied', copy_h='LSM plan', copy_t='Technology', copy_st='Stage', copy_dir='Field'),
'de': dict(reg_dir={'care': 'Schriftliche Stellungnahme einer Fachperson: Ist der Dienst eine medizinische Tätigkeit oder ein Medizinprodukt, und welche Unterlagen braucht er?',
                    'vet': 'Schriftliche Stellungnahme einer Fachperson für Veterinärrecht: Ist eine Zulassung nötig und nach welchem Verfahren?'},
  e_lab={'doc': 'Dokument laut Ihrer Angabe, ohne unabhängige Prüfung', 'word': 'nur Worte, kein Dokument', 'nod': 'keine Daten'}, e_pre='Beleg:',
  e_note='Die Zeile «Beleg» zeigt, womit eine Zone belegt ist, kein Urteil über die Technologie. Höher als «Dokument laut Ihrer Angabe» stuft die Karte nie ein: eine unabhängige Prüfung des Dokuments vermerkt ein Mensch.',
  np_h='Was die Karte nicht belegt',
  np=['„Dokument vorhanden“ ist Ihre eigene Angabe; niemand hat hier das Dokument oder seinen Inhalt gesehen.', 'Die Karte zeigt nicht, dass die Technologie funktioniert, sicher ist oder von Käufern gebraucht wird.', 'Regulatorische und rechtliche Schlüsse zieht eine Fachperson; hier steht nur die Reihenfolge der Schritte.', 'Dealformate sind Gesprächsthemen, kein Versprechen eines Deals.'],
  to_pass='In den Projektpass übernehmen (Werkzeug auf Russisch)', copy='Plan kopieren', copied='Kopiert', copy_h='LSM-Plan', copy_t='Technologie', copy_st='Phase', copy_dir='Bereich'),
}
def js_data(lang, s):
    x = LS[lang]
    return dict(early=EARLY, prio_early=PRIO_EARLY, prio_late=PRIO_LATE, unlock=UNLOCK, fmt_order=FMT_ORDER, docs=x['docs'],
        **{k: x[k] for k in ('card_h', 'card_link', 'card_done', 'opens', 'confirm', 'map_h', 'plan_h', 'first', 'step', 'now_h', 'now_none', 'after_h', 'done', 'more', 'need', 'sending', 'ok', 'send', 'sub_after')}, **EXTRA[lang])
def pfx(pre, h):
    return h if h.startswith('#') else pre + h
def vpath(lang, pre, cls='vpath'):
    x = LS[lang]
    return '<div class="%s"><h2>%s</h2><ol>%s</ol><p class="mech">%s</p></div>' % (cls, e(x['vp_h']), ''.join(
        '<li><a href="%s"><i>%d</i><b>%s</b><span>%s</span></a></li>' % (e(pfx(pre, h)), i + 1, e(t), e(d)) for i, (t, d, h) in enumerate(x['vp'])), e(x['mech']))
def hero(lang, s, pre):
    x = LS[lang]
    srch = f'''<form class="hsearch" id="nv-hform" role="search"><label class="skip" for="nv-hq">{e(s['search_lbl'])}</label><input id="nv-hq" type="search" placeholder="{e(s['search_ph'])}" autocomplete="off"><button class="btn s" type="submit">{e(s['search_btn'])}</button></form>'''
    ids = {'buyer': ('cta-buyer', 'cta-find'), 'dev': ('cta-dev', 'cta-lsm'), 'inv': ('cta-inv2', 'cta-inv')}
    ent = ''
    for k, ic, t, d, b1, h1, b2, h2 in x['ent']:
        ent += f'''<li class="ent ent-{k}" data-entry="{k}"><h2><i aria-hidden="true">{ic}</i>{e(t)}</h2><p>{e(d)}</p>{srch if k == 'buyer' else ''}<div class="eb"><a class="btn {'p' if k == 'buyer' else 's'}" id="{ids[k][1]}" href="{e(pfx(pre, h1))}">{e(b1)}</a><a class="lnk" id="{ids[k][0]}" href="{e(pfx(pre, h2))}">{e(b2)} →</a></div></li>'''
    return f'''<section class="hero hero3"><div class="wrap"><p class="kicker">{e(x['kicker'])}</p><h1>{e(x['h1'])}</h1><p class="lead">{e(x['lead'])}</p>
<ul class="entries" id="nv-entries">{ent}</ul>{vpath(lang, pre, 'vpath dark')}{FD.nowait(lang)}</div></section>'''
def page(lang, s, pre, dirs, stg, formjs, ldjs):
    x = LS[lang]
    acts = ''.join('<a class="btn %s" href="%s">%s</a>' % (st, e(pfx(pre, h)), e(t)) for t, h, st in x['p_act'])
    mech = ''.join('<li><b>%s</b><span>%s</span></li>' % (e(a), e(b)) for a, b in x['m'])
    tri = ''.join('<li><b>%d. %s</b><span>%s</span></li>' % (i + 1, e(a), e(b)) for i, (a, b) in enumerate(x['t']))
    zones = ''
    for k, n in s['flags']:
        boxes = ''.join('<label><input type="checkbox" name="d_%s" value="%d"> %s</label>' % (k, i, e(dn)) for i, dn in enumerate(x['docs'][k]))
        zones += f'''<fieldset class="zone" data-z="{k}"><legend>{e(n)}</legend><p class="zq">{e(x['zq'][k])}</p><div class="opts">{boxes}<label class="cl"><input type="checkbox" name="c_{k}" value="1"> {e(x['claim'])}</label></div></fieldset>'''
    sopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (e(k), e(n)) for k, n in stg)
    dopt = '<option value="">—</option>' + ''.join('<option value="%s">%s</option>' % (k, e(n)) for k, n in dirs)
    cyc = ''.join('<li><i>%d</i>%s</li>' % (i + 1, e(c)) for i, c in enumerate(x['cyc']))
    body = f'''<section class="rhero"><div class="wrap"><p class="kicker"><span aria-hidden="true">🧭</span> {e(x['tile'])}</p><h1>{e(x['p_h1'])}</h1><p class="lead">{e(x['p_lead'])}</p><div class="btns" id="nv-ract">{acts}</div></div></section>
<div class="wrap page lsm">{vpath(lang, pre)}
<h2>{e(x['m_h'])}</h2><ul class="mech3">{mech}</ul>
{FD.asset_block(lang)}<section class="selfcheck" id="selfcheck"><h2>{e(x['sc_h'])}</h2><p class="sub">{e(x['sc_sub'])}</p>
<form class="form" id="nv-lsm" novalidate><p class="warn" id="nv-testnote" hidden>{e(s['i_test'])}</p>
<div class="row3"><fieldset><label class="t" for="nv-ltitle">{e(x['f_title'])}</label><input id="nv-ltitle" name="title" maxlength="160" placeholder="{e(x['f_title_ph'])}"></fieldset>
<fieldset><label class="t" for="nv-lstage">{e(x['f_stage'])}</label><select id="nv-lstage" name="stage">{sopt}</select></fieldset>
<fieldset><label class="t" for="nv-ldir">{e(x['f_dir'])}</label><select id="nv-ldir" name="dir">{dopt}</select></fieldset></div>
<div class="zones">{zones}</div>
<div class="btns"><button class="btn b" type="button" id="nv-lbuild">{e(x['build'])}</button><button class="btn o" type="button" id="nv-lex">{e(x['example'])}</button><button class="btn o" type="reset" id="nv-lreset">{e(x['reset'])}</button></div>
{FD.nowait(lang)}<div class="lout" id="nv-lout" aria-live="polite" hidden></div>
<div class="lsend" id="nv-lsend" hidden><h3>{e(x['send_h'])}</h3><p>{e(x['send_t'])}</p>
<label class="t" for="nv-lmsg">{e(x['msg'])}</label><textarea id="nv-lmsg" name="message" maxlength="600" placeholder="{e(x['msg_ph'])}"></textarea>{FD.nopd(lang)}
<label class="consent"><input type="checkbox" id="nv-lconsent" name="consent"> <span>{e(x['consent'])}</span></label>
{CTC.field(lang)}<p class="warn" id="nv-lneed" hidden>{e(x['need'])}</p><button class="btn p" type="submit" id="nv-lsubmit">{e(x['send'])}</button>
<p class="ok" id="nv-lok" role="status" hidden></p><p id="nv-lnext" hidden><a class="btn s" href="{pre}/submit/?from=lsm">{e(x['ok_link'])}</a></p></div>
</form><p class="note">{e(x['prio_note'])}</p></section>
<h2>{e(x['t_h'])}</h2><ol class="tri">{tri}</ol>
<h2>{e(x['cyc_h'])}</h2><ol class="cyc">{cyc}</ol><p>{e(x['cyc_t'])}</p>
<p class="small">{e(x['small'])}</p></div>'''
    ex = json.dumps(dict(title=x['ex_title'], stage='Прототип', dir='dx', d={'ip': [1], 'tech': [1], 'com': [2]}, c={'clin': 1}), ensure_ascii=False)
    scripts = formjs + ldjs + '<script>window.NVLSMEX=' + ex.replace('<', '\\u003c') + ';</script><script src="/assets/lsm.js" defer></script>'
    return body, scripts
