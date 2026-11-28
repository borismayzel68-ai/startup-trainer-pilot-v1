# -*- coding: utf-8 -*-
# b13 · витрина технологий (паспорт доказательств) + методика. RU и EN. 18.11.2026.
# Данные: tools/showcase_public.json (обезличено; без названий, номеров и чисел из материалов).
import os, re, sys, json, html
R = sys.argv[1]
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import showcase_en as EN
import showcase_de as DE
e = html.escape
def rd(p): return open(os.path.join(R, p), encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(R, p)), exist_ok=True)
    open(os.path.join(R, p), 'w', encoding='utf-8').write(s)
D = json.load(open(os.path.join(T, 'showcase_public.json'), encoding='utf-8'))


SIG5 = ('ip', 'tech', 'clin', 'reg', 'com')
CLS = {'doc': 'nvsc-doc', 'word': 'nvsc-word', 'nod': 'nvsc-nod', 'neg': 'nvsc-neg'}
P_PEND = json.load(open(os.path.join(T, 'showcase_pending.json'), encoding='utf-8'))
WHOM_EN = {'клиник и хирургов':'clinics and surgeons','клиник и лабораторий':'clinics and laboratories','клиник и фармкомпаний':'clinics and pharma companies','клиник, врачей и пациентов':'clinics, doctors and patients','семей, пожилых людей и сервисов ухода':'families, older people and care services','владельцев животных и хозяйств':'animal owners and farms'}
U = {
'ru': dict(pre='', tpl='invitation/index.html',
  lab={'doc':'есть документ','word':'только слова','nod':'нет данных','neg':'документ противоречит'},
  sig={'ip':'Права','tech':'Технические данные','clin':'Клинические данные','reg':'Регуляторный режим','com':'Продажи'},
  cheap={'ip':'Выписка о патенте или договор о передаче прав','tech':'Протокол испытания на внешней выборке','clin':'Протокол и отчёт клинического применения','reg':'Заключение о классе изделия или регуляторном пути','com':'Договор или письмо о пилоте с источником оплаты'},
  step={'ip':'нужна выписка о патенте или договор о передаче прав компании','tech':'нужен протокол проверки на внешней выборке: метод, эталон сравнения, результат','clin':'нужны протокол и отчёт клинического применения','reg':'нужно письменное заключение о классе изделия или регуляторном пути','com':'нужен договор или письмо о пилоте с источником оплаты',None:'нужно сверить имеющиеся документы с заявлениями'},
  trk={'org':'организационный','clin':'клинический'},
  trk_note={'clin':'Клинический пилот — только после проверки назначения, страны и регуляторного статуса.','org':'Организационный пилот: проверка удобства и процесса в клинике; технология не ставит диагноз, не лечит и не рассчитывает дозы.'},
  resv={'положительный':'положительный','смешанный':'смешанный','нейтральный':'нейтральный','отрицательный':'отрицательный','нет данных':'нет данных'},
  relv={'высокая':'высокая','средняя':'средняя','низкая':'низкая','нет данных':'не оценивается'},
  regv={'РФ/ЕАЭС':'РФ/ЕАЭС','ЕС':'ЕС','нет данных':'нет данных'},
  tag='обезличено до согласия разработчика · оценка предварительная, не утверждена',
  crumbs='Путь по разделам', home='Главная', inv='Участие в пилоте', show='Витрина технологий',
  h1='Витрина технологий: паспорт доказательств',
  lead='У каждой технологии — паспорт: что подтверждено документом, чего пока нет и какой документ нужен следующим. Решает всегда человек.',
  h_how='Как составляется паспорт',
  how=[('Паспорт по документам','Карточка собирается из документов разработчика. Нет документа — так и написано: «нет данных». Это не плохая оценка.'),
       ('Запрос информации','Клиника, инвестор или корпорация оставляет запрос. Это просьба рассмотреть, а не сделка.'),
       ('Пилот по назначению','Организационный пилот (расписание, аналитика, процессы) не требует регуляторной проверки. Клинический пилот — только после проверки назначения технологии, страны и регуляторного статуса.')],
  h_read='Как читать карточку',
  read='В карточке две отдельные вещи. <b>Результат</b> — что показывают данные о самой технологии. <b>Надёжность подтверждения</b> — насколько можно доверять этим данным. Документ может надёжно показывать, что польза не выявлена: тогда надёжность высокая, а результат нейтральный или отрицательный. Общего балла, букв и итоговых счётчиков нет.',
  t_res=('Результат','Что значит',[('положительный','независимые данные показывают пользу для заявленного назначения'),('смешанный','данные противоречивы или польза только для части случаев'),('нейтральный','польза не выявлена'),('отрицательный','данные показывают отсутствие пользы или вред'),('нет данных','данных нет; это не оценка «плохо»')]),
  t_rel=('Надёжность подтверждения','Что значит',[('высокая','есть независимые документы, результат воспроизведён'),('средняя','документы есть, пробелы названы'),('низкая','в основном слова разработчика')]),
  t_sig=('Пять признаков','Что проверяем',[('ip','кто разработчик, кому принадлежит технология'),('tech','протоколы испытаний, воспроизводимость'),('clin','применение у пациентов или в клинике, независимое наблюдение'),('reg','назначение, страна, класс риска, статус регистрации'),('com','договоры, платящие клиенты; продажи не заменяют клинических данных')]),
  t_lab=('Метка','Что значит',[('doc','документ получен; это не значит, что технология безопасна или эффективна'),('word','заявление разработчика без документа'),('nod','нет ни документа, ни заявления'),('neg','документ показывает обратное заявленному')]),
  disclaimer='Оценки не означают вероятность успеха и не являются медицинской или инвестиционной рекомендацией.',
  h_cat='Каталог технологий',
  cat_note='Здесь все технологии из потока, с которыми мы работаем. Без письменного согласия разработчика карточка обезличена: нет названия, людей, цифр и узнаваемых деталей. Это не обзор рынка.',
  f_dir='Направление:', f_stage='Стадия:', f_trk='Вид пилота:', all='Все', shown='Показано карточек: ', of=' из ',
  value='Что делает и для кого:', for_='для', reg_h='Регион', trk_h='Вид пилота', stage_h='Стадия',
  res_h='Результат', rel_h='Надёжность подтверждения', legend_a='что значат эти слова',
  th=('Признак','Метка','Самый дешёвый документ, который закроет пробел'), have='—',
  next_h='Следующий шаг:', qs='Три вопроса для решения',
  b_clin='Обсудить пилот →', b_inv='Запросить материалы →', b3='Как составлен паспорт', who='Запрос — это просьба рассмотреть, а не сделка.',
  h_pend='Ещё %d технологий из потока: паспорт пока не составлен',
  pend_note='По этим технологиям документы ещё не разобраны. Все пять признаков — «нет данных»; первый шаг — описание технологии, её назначения и исходные документы.',
  pst={'ранний поток, статус не обновлён':'ранний поток, статус не обновлён','рассмотрение закрыто':'рассмотрение закрыто','на паузе':'на паузе','первичный скрининг':'первичный скрининг'},
  h_human='Что решает человек', human='Начинать ли пилот, запрашивать ли материалы, инвестировать, подписывать, платить. Nocvela готовит материалы и никогда не решает и не подписывает за вас.',
  h_cond='Условия',
  cond=[('Для разработчиков',['Название и детали публикуются только с вашего письменного согласия; до этого карточка обезличена.','Вы правите факты и описание. Выводы паспорта правим мы, а вы можете добавить своё возражение под карточкой.','Если вы снимаете карточку, на её месте остаётся запись «снята по просьбе разработчика» с датой, без оценки.','Паспорт не зависит от оплаты; сейчас участие бесплатно.']),
        ('Для клиник',['Метрику и критерий успеха пилота задаёте вы.','Клинический пилот — после проверки назначения, страны и регуляторного статуса.','Данные пациентов не передаются; контакты основателей скрыты до согласия обеих сторон.']),
        ('Для инвесторов и корпораций',['Закрытые материалы — после согласия разработчика.','Это не предложение ценных бумаг; деньги через сайт не принимаются.','Nocvela не присваивает оценок фонда и не даёт инвестиционных рекомендаций.'])],
  contact='Связь — по приглашению:', contact_a='как устроено участие →',
  title='Витрина технологий: паспорт доказательств', desc='Паспорта доказательств медицинских и биотехнологических разработок: что подтверждено документом, чего не хватает и какой документ нужен следующим.',
  mtitle='Методика «Паспорт технологии»', mdesc='Методика v0.2 целиком: что оценивается, на чём основано, шкалы с пояснениями, порядок составления, пересмотр, независимость, ограничения.',
  roles=[('Клиникам и фарме','Технологии, отобранные для пилота, с подтверждением документами: врачу не нужно самому разбирать каждую заявку.'),
         ('Разработчикам','Прямой выход на клиники, фармкомпании и соинвесторов и профиль технологии: что уже подтверждено документами и какой документ нужен следующим.'),
         ('Соинвесторам','Поток технологий с прозрачными доказательствами: видно, где заканчиваются документы и начинаются слова.')],
  h_steps='Как это работает',
  steps=['Выберите технологию в каталоге по направлению, стадии или виду пилота.','Посмотрите, что подтверждено документами, а что ещё в работе.','Обсудите пилот или запросите материалы — кнопкой на карточке.'],
  cta1='Смотреть каталог →', cta2='Обсудить пилот →', h_proc='Как составляется паспорт и условия участия',
  deal='Обсудить сделку или пилот', goal_h='Выберите цель:', mat='Запросить материалы',
  goals=[('pilot','Пилот у себя'),('partner','Совместный продукт или партнёрство'),('license','Лицензия или покупка технологии'),('distrib','Дистрибуция или коммерческий партнёр'),('investor','Запросить материалы для инвестора')],
  h_work='Как здесь работать',
  work=[('Пилот','Выберите технологию с подходящим видом пилота, посмотрите следующий шаг и обсудите условия пилота у себя.'),('Партнёрство','Найдите технологию, которая дополняет ваш продукт, и предложите совместную разработку.'),('Лицензия','Посмотрите признак «Права» и запросите документы о правах до разговора о лицензии или покупке.'),('Инвестиции','Запросите материалы для инвестора: закрытые документы передаются после согласия разработчика.')],
  h_req='Не нашли нужную технологию?', req='Опишите задачу — мы посмотрим, есть ли подходящая технология в потоке.', req_a='Описать задачу →', sub='Сообщим о новых технологиях:', sub_a='оставить контакт →', share='Поделиться ссылкой', copied='Ссылка скопирована',
  menu_old='<li class="nvs-i"><a href="/mvp/kabinet/#obrazec">Паспорт доказательств</a></li>', menu_add=('Витрина технологий','Методика паспорта'),
  foot_old='<li><a href="/invitation/">Участие в пилоте</a></li></ul><p class="copy">'),
'en': dict(pre='/en', tpl='en/invitation/index.html',
  lab={'doc':'document on file','word':'words only','nod':'no data','neg':'document contradicts'},
  sig={'ip':'Rights','tech':'Technical data','clin':'Clinical data','reg':'Regulatory regime','com':'Sales'},
  cheap={'ip':'Patent register extract or rights assignment','tech':'Test protocol on an external sample','clin':'Clinical use protocol and report','reg':'Device class or regulatory pathway opinion','com':'Pilot agreement or letter with a funding source'},
  step={'ip':'a patent register extract or an agreement assigning rights to the company is needed','tech':'a test protocol on an external sample is needed: method, reference standard, result','clin':'a clinical use protocol and report are needed','reg':'a written opinion on the device class or regulatory pathway is needed','com':'a pilot agreement or letter with a funding source is needed',None:'existing documents need to be matched against the claims'},
  trk={'org':'organisational','clin':'clinical'},
  trk_note={'clin':'A clinical pilot only after the intended use, country and regulatory status are checked.','org':'Organisational pilot: a usability and workflow test in a clinic; the technology does not diagnose, treat or calculate doses.'},
  resv={'положительный':'positive','смешанный':'mixed','нейтральный':'neutral','отрицательный':'negative','нет данных':'no data'},
  relv={'высокая':'high','средняя':'medium','низкая':'low','нет данных':'not assessed'},
  regv={'РФ/ЕАЭС':'Russia/EAEU','ЕС':'EU','нет данных':'no data'},
  tag='de-identified until the developer consents · preliminary assessment, not approved',
  crumbs='Breadcrumbs', home='Home', inv='Joining the pilot', show='Technology showcase',
  h1='Technology showcase: evidence passport',
  lead='Each technology has a passport: what a document supports, what is still missing and which document is needed next. A person always decides.',
  h_how='How a passport is built',
  how=[('Passport from documents','The card is built from the developer’s documents. No document — it says “no data”. That is not a bad mark.'),
       ('Information request','A clinic, investor or company leaves a request. It is a request for review, not a deal.'),
       ('Pilot by intended use','An organisational pilot (scheduling, analytics, workflow) needs no regulatory check. A clinical pilot only after the intended use, country and regulatory status are checked.')],
  h_read='How to read a card',
  read='A card holds two separate things. <b>Result</b> — what the data about the technology show. <b>Strength of support</b> — how far the data can be trusted. A document can reliably show that no benefit was found: then the strength is high and the result neutral or negative. There is no overall score, no letters and no summary counts.',
  t_res=('Result','Meaning',[('положительный','independent data show benefit for the intended use'),('смешанный','data conflict or benefit only in some cases'),('нейтральный','no benefit found'),('отрицательный','data show no benefit or harm'),('нет данных','no data; this is not a “bad” mark')]),
  t_rel=('Strength of support','Meaning',[('высокая','independent documents, result reproduced'),('средняя','documents exist, gaps named'),('низкая','mostly the developer’s words')]),
  t_sig=('Five signals','What we check',[('ip','who the developer is, who owns the technology'),('tech','test protocols, reproducibility'),('clin','use in patients or in a clinic, independent observation'),('reg','intended use, country, risk class, registration status'),('com','contracts, paying customers; sales do not replace clinical data')]),
  t_lab=('Label','Meaning',[('doc','a document was received; this does not mean the technology is safe or effective'),('word','the developer’s claim with no document'),('nod','neither a document nor a claim'),('neg','the document shows the opposite of the claim')]),
  disclaimer='Assessments are not a probability of success and are not medical or investment advice.',
  h_cat='Technology catalogue',
  cat_note='All technologies in the flow we work with are here. Without the developer’s written consent a card is de-identified: no name, people, figures or recognisable details. This is not a market overview.',
  f_dir='Area:', f_stage='Stage:', f_trk='Pilot type:', all='All', shown='Cards shown: ', of=' of ',
  value='What it does and for whom:', for_='for', reg_h='Region', trk_h='Pilot type', stage_h='Stage',
  res_h='Result', rel_h='Strength of support', legend_a='what these words mean',
  th=('Signal','Label','Cheapest document to close the gap'), have='—',
  next_h='Next step:', qs='Three questions before deciding',
  b_clin='Discuss a pilot →', b_inv='Request materials →', b3='How the passport is built', who='A request asks for review; it is not a deal.',
  h_pend='%d more technologies in the flow: passport not yet built',
  pend_note='Documents for these technologies have not been reviewed yet. All five signals are “no data”; the first step is a description of the technology, its intended use and the source documents.',
  pst={'ранний поток, статус не обновлён':'early flow, status not updated','рассмотрение закрыто':'review closed','на паузе':'on pause','первичный скрининг':'initial screening'},
  h_human='What a person decides', human='Whether to start a pilot, request materials, invest, sign or pay. Nocvela prepares the materials and never decides or signs for you.',
  h_cond='Terms',
  cond=[('For developers',['The name and details are published only with your written consent; until then the card is de-identified.','You correct facts and the description. We edit the passport’s conclusions, and you can add your objection under the card.','If you withdraw a card, a dated record “withdrawn at the developer’s request” remains, with no assessment.','The passport does not depend on payment; taking part is currently free.']),
        ('For clinics',['You set the pilot metric and success criterion.','A clinical pilot only after the intended use, country and regulatory status are checked.','Patient data are not transferred; founders’ contacts stay hidden until both sides agree.']),
        ('For investors and companies',['Closed materials only with the developer’s consent.','This is not an offer of securities; no money is accepted through the site.','Nocvela does not assign fund grades or give investment advice.'])],
  contact='Contact is by invitation:', contact_a='how joining works →',
  title='Technology showcase: evidence passport', desc='Evidence passports for medical and biotech developments: what a document supports, what is missing and which document is needed next.',
  mtitle='“Technology passport” method', mdesc='The full v0.2 method: what is assessed, what it is based on, scales explained, how a passport is built, review, independence, limits.',
  roles=[('For clinics and pharma','Technologies selected for a pilot, backed by documents: clinicians do not have to sift every application themselves.'),
         ('For developers','A direct route to clinics, pharma companies and co-investors, plus a technology profile: what documents already support and which document is needed next.'),
         ('For co-investors','A flow of technologies with transparent evidence: you can see where documents end and words begin.')],
  h_steps='How it works',
  steps=['Choose a technology in the catalogue by area, stage or pilot type.','See what documents support and what is still in progress.','Discuss a pilot or request materials with the button on the card.'],
  cta1='Browse the catalogue →', cta2='Discuss a pilot →', h_proc='How a passport is built and terms of taking part',
  deal='Discuss a deal or pilot', goal_h='Choose a goal:', mat='Request materials',
  goals=[('pilot','A pilot at your site'),('partner','Joint product or partnership'),('license','Licence or purchase of the technology'),('distrib','Distribution or commercial partner'),('investor','Request materials for an investor')],
  h_work='How to work here',
  work=[('Pilot','Pick a technology with a suitable pilot type, read the next step and discuss a pilot at your site.'),('Partnership','Find a technology that complements your product and propose joint development.'),('Licence','Look at the “Rights” signal and request the rights documents before talking about a licence or purchase.'),('Investment','Request materials for an investor: closed documents are shared after the developer consents.')],
  h_req='Didn’t find the technology you need?', req='Describe the task — we will look for a suitable technology in the flow.', req_a='Describe the task →', sub='We will let you know about new technologies:', sub_a='leave a contact →', share='Share link', copied='Link copied',
  menu_old='<li class="nvs-i"><a href="/en/mvp/kabinet/#obrazec">Evidence passport</a></li>', menu_add=('Technology showcase','Passport method'),
  foot_old='<li><a href="/en/invitation/">Joining the pilot</a></li></ul><p class="copy">'),
}

U['de'] = dict(pre='/de', tpl='de/invitation/index.html',
  lab={'doc':'Dokument liegt vor','word':'nur Aussagen','nod':'keine Daten','neg':'Dokument widerspricht'},
  sig={'ip':'Rechte','tech':'Technische Daten','clin':'Klinische Daten','reg':'Regulatorischer Status','com':'Verkäufe'},
  cheap={'ip':'Patentregisterauszug oder Vertrag über die Rechteübertragung','tech':'Prüfprotokoll an einer externen Stichprobe','clin':'Protokoll und Bericht zur klinischen Anwendung','reg':'Stellungnahme zur Produktklasse oder zum regulatorischen Weg','com':'Vertrag oder Absichtserklärung zum Pilotprojekt mit Finanzierungsquelle'},
  step={'ip':'benötigt wird ein Patentregisterauszug oder ein Vertrag über die Übertragung der Rechte an das Unternehmen','tech':'benötigt wird ein Prüfprotokoll an einer externen Stichprobe: Methode, Referenzstandard, Ergebnis','clin':'benötigt werden Protokoll und Bericht zur klinischen Anwendung','reg':'benötigt wird eine schriftliche Stellungnahme zur Produktklasse oder zum regulatorischen Weg','com':'benötigt wird ein Vertrag oder eine Absichtserklärung zum Pilotprojekt mit Finanzierungsquelle',None:'die vorhandenen Dokumente müssen mit den Aussagen abgeglichen werden'},
  trk={'org':'organisatorisch','clin':'klinisch'},
  trk_note={'clin':'Ein klinisches Pilotprojekt erst nach Prüfung von Zweckbestimmung, Land und regulatorischem Status.','org':'Organisatorisches Pilotprojekt: Test von Bedienbarkeit und Abläufen in der Klinik; die Technologie stellt keine Diagnose, behandelt nicht und berechnet keine Dosen.'},
  resv={'положительный':'positiv','смешанный':'gemischt','нейтральный':'neutral','отрицательный':'negativ','нет данных':'keine Daten'},
  relv={'высокая':'hoch','средняя':'mittel','низкая':'niedrig','нет данных':'nicht bewertet'},
  regv={'РФ/ЕАЭС':'Russland/EAWU','ЕС':'EU','нет данных':'keine Daten'},
  tag='Beispiel · anonymisiert bis zur Zustimmung des Entwicklers · vorläufige Bewertung, nicht freigegeben',
  crumbs='Navigationspfad', home='Startseite', inv='Teilnahme am Pilotprojekt', show='Technologie-Übersicht',
  h1='Technologie-Übersicht: Nachweispass',
  lead='Jede Technologie hat einen Pass: was durch Dokumente belegt ist, was noch fehlt und welches Dokument als Nächstes nötig ist. Die Entscheidung trifft immer ein Mensch.',
  roles=[('Für Kliniken und Pharma','Technologien für ein Pilotprojekt, mit Belegen durch Dokumente: Ihre Ärztinnen und Ärzte müssen nicht jede Bewerbung selbst sichten.'),
         ('Für Entwickler','Ein direkter Weg zu Kliniken, Pharmaunternehmen und Co-Investoren sowie ein Technologieprofil: was bereits durch Dokumente belegt ist und welches Dokument als Nächstes nötig ist.'),
         ('Für Co-Investoren','Ein Technologiefluss mit transparenten Nachweisen: Sie sehen, wo die Dokumente enden und die Aussagen beginnen.')],
  h_steps='So funktioniert es',
  steps=['Wählen Sie eine Technologie im Katalog nach Bereich, Phase oder Art des Pilotprojekts.','Sehen Sie, was durch Dokumente belegt ist und was noch in Arbeit ist.','Besprechen Sie ein Pilotprojekt oder fordern Sie Unterlagen an – über die Schaltfläche auf der Karte.'],
  cta1='Zum Katalog →', cta2='', h_proc='Wie ein Pass entsteht und Teilnahmebedingungen',
  deal='Kooperation oder Pilotprojekt besprechen', goal_h='Wählen Sie Ihr Ziel:', mat='Unterlagen anfordern',
  goals=[('pilot','Pilotprojekt in Ihrer Einrichtung'),('partner','Gemeinsames Produkt oder Partnerschaft'),('license','Lizenz oder Kauf der Technologie'),('distrib','Vertrieb oder kommerzieller Partner'),('investor','Unterlagen für Investoren anfordern')],
  h_work='So arbeiten Sie hier',
  work=[('Pilotprojekt','Wählen Sie eine Technologie mit passender Art des Pilotprojekts, lesen Sie den nächsten Schritt und besprechen Sie ein Pilotprojekt in Ihrer Einrichtung.'),('Partnerschaft','Finden Sie eine Technologie, die Ihr Produkt ergänzt, und schlagen Sie eine gemeinsame Entwicklung vor.'),('Lizenz','Sehen Sie sich das Merkmal „Rechte“ an und fordern Sie die Rechtedokumente an, bevor Sie über eine Lizenz oder einen Kauf sprechen.'),('Investition','Fordern Sie Unterlagen für Investoren an: vertrauliche Dokumente werden nach Zustimmung des Entwicklers weitergegeben.')],
  h_how='Wie ein Pass entsteht',
  how=[('Pass aus Dokumenten','Die Karte entsteht aus den Dokumenten des Entwicklers. Fehlt ein Dokument, steht dort „keine Daten“. Das ist keine schlechte Bewertung.'),
       ('Anfrage','Eine Klinik, ein Investor oder ein Unternehmen stellt eine Anfrage. Das ist eine Bitte um Prüfung, kein Geschäft.'),
       ('Pilotprojekt nach Zweckbestimmung','Ein organisatorisches Pilotprojekt (Terminplanung, Analytik, Abläufe) braucht keine regulatorische Prüfung. Ein klinisches Pilotprojekt erst nach Prüfung von Zweckbestimmung, Land und regulatorischem Status.')],
  h_read='So lesen Sie eine Karte',
  read='Eine Karte enthält zwei getrennte Dinge. <b>Ergebnis</b> – was die Daten über die Technologie zeigen. <b>Belastbarkeit der Belege</b> – wie sehr man diesen Daten vertrauen kann. Ein Dokument kann belastbar zeigen, dass kein Nutzen gefunden wurde: dann ist die Belastbarkeit hoch und das Ergebnis neutral oder negativ. Es gibt keine Gesamtpunktzahl, keine Buchstaben und keine Summenzähler.',
  t_res=('Ergebnis','Bedeutung',[('положительный','unabhängige Daten zeigen Nutzen für die angegebene Zweckbestimmung'),('смешанный','Daten widersprechen sich oder Nutzen nur in einem Teil der Fälle'),('нейтральный','kein Nutzen festgestellt'),('отрицательный','Daten zeigen fehlenden Nutzen oder Schaden'),('нет данных','keine Daten; das ist keine „schlechte“ Bewertung')]),
  t_rel=('Belastbarkeit der Belege','Bedeutung',[('высокая','unabhängige Dokumente, Ergebnis reproduziert'),('средняя','Dokumente vorhanden, Lücken benannt'),('низкая','überwiegend Aussagen des Entwicklers')]),
  t_sig=('Fünf Merkmale','Was wir ansehen',[('ip','wer der Entwickler ist, wem die Technologie gehört'),('tech','Prüfprotokolle, Reproduzierbarkeit'),('clin','Anwendung bei Patienten oder in der Klinik, unabhängige Beobachtung'),('reg','Zweckbestimmung, Land, Risikoklasse, Zulassungsstatus'),('com','Verträge, zahlende Kunden; Verkäufe ersetzen keine klinischen Daten')]),
  t_lab=('Kennzeichnung','Bedeutung',[('doc','ein Dokument liegt vor; das heißt nicht, dass die Technologie sicher oder wirksam ist'),('word','Aussage des Entwicklers ohne Dokument'),('nod','weder Dokument noch Aussage'),('neg','das Dokument zeigt das Gegenteil der Aussage')]),
  disclaimer='Die Bewertungen sind keine Erfolgswahrscheinlichkeit und keine medizinische oder Anlageempfehlung.',
  h_cat='Technologiekatalog',
  cat_note='Hier stehen alle Technologien aus unserem Fluss. Ohne schriftliche Zustimmung des Entwicklers ist die Karte anonymisiert: kein Name, keine Personen, keine Zahlen, keine erkennbaren Details. Dies ist keine Marktübersicht.',
  f_dir='Bereich:', f_stage='Phase:', f_trk='Art des Pilotprojekts:', all='Alle', shown='Angezeigte Karten: ', of=' von ',
  value='Was sie tut und für wen:', for_='für', reg_h='Region', trk_h='Art des Pilotprojekts', stage_h='Phase',
  res_h='Ergebnis', rel_h='Belastbarkeit der Belege', legend_a='was diese Begriffe bedeuten',
  th=('Merkmal','Kennzeichnung','Günstigstes Dokument, das die Lücke schließt'), have='—',
  next_h='Nächster Schritt:', qs='Drei Fragen vor der Entscheidung',
  b3='Wie der Pass entsteht',
  h_pend='%d weitere Technologien aus dem Fluss: Pass noch nicht erstellt',
  pend_note='Die Dokumente zu diesen Technologien sind noch nicht ausgewertet. Alle fünf Merkmale: „keine Daten“; der erste Schritt ist eine Beschreibung der Technologie, ihrer Zweckbestimmung und die Ausgangsdokumente.',
  pst={'ранний поток, статус не обновлён':'früher Fluss, Status nicht aktualisiert','рассмотрение закрыто':'Prüfung abgeschlossen','на паузе':'pausiert','первичный скрининг':'Erstsichtung'},
  h_human='Was ein Mensch entscheidet', human='Ob Sie ein Pilotprojekt starten, Unterlagen anfordern, investieren, unterschreiben oder zahlen. Nocvela bereitet die Unterlagen vor und entscheidet oder unterschreibt nie für Sie.',
  h_cond='Bedingungen',
  cond=[('Für Entwickler',['Name und Details werden nur mit Ihrer schriftlichen Zustimmung veröffentlicht; bis dahin ist die Karte anonymisiert.','Sie korrigieren Fakten und Beschreibung. Die Schlussfolgerungen des Passes bearbeiten wir; Sie können unter der Karte einen Widerspruch ergänzen.','Ziehen Sie eine Karte zurück, bleibt ein datierter Eintrag „auf Wunsch des Entwicklers zurückgezogen“, ohne Bewertung.','Der Pass hängt nicht von einer Zahlung ab; die Teilnahme ist derzeit kostenlos.']),
        ('Für Kliniken',['Kennzahl und Erfolgskriterium des Pilotprojekts legen Sie fest.','Ein klinisches Pilotprojekt erst nach Prüfung von Zweckbestimmung, Land und regulatorischem Status.','Patientendaten werden nicht übermittelt; Kontakte der Gründer bleiben bis zur Zustimmung beider Seiten verborgen.']),
        ('Für Investoren und Unternehmen',['Vertrauliche Unterlagen nur mit Zustimmung des Entwicklers.','Dies ist kein Angebot von Wertpapieren; über die Website wird kein Geld angenommen.','Nocvela vergibt keine Fondsbewertungen und gibt keine Anlageempfehlungen.'])],
  contact='Kontakt auf Einladung:', contact_a='so funktioniert die Teilnahme →',
  title='Technologie-Übersicht: Nachweispass', desc='Nachweispässe für medizinische und biotechnologische Entwicklungen: was durch Dokumente belegt ist, was fehlt und welches Dokument als Nächstes nötig ist.',
  mtitle='Methodik „Technologiepass“', mdesc='Die vollständige Methodik v0.2: was bewertet wird, worauf sie beruht, Skalen mit Erläuterung, Ablauf, Überprüfung, Unabhängigkeit, Grenzen.',
  h_req='Nicht die passende Technologie gefunden?', req='Beschreiben Sie Ihre Aufgabe – wir sehen nach, ob es im Fluss eine passende Technologie gibt.', req_a='Aufgabe beschreiben →', sub='Wir informieren Sie über neue Technologien:', sub_a='Kontakt hinterlassen →', share='Link teilen', copied='Link kopiert',
  menu_old='<li class="nvs-i"><a href="/en/mvp/kabinet/#obrazec" hreflang="en">Nachweispass<span class="nvm-en"> (EN)</span></a></li>', menu_add=('Technologie-Übersicht','Methodik des Passes'),
  foot_old='<li><a href="/de/invitation/">Teilnahme am Pilotprojekt</a></li></ul><p class="copy">')
HERO = {'ru': {'h1': 'Найдите технологию для клиники, сделки или партнёрства', 'lead': 'Каждая технология — с доказательствами на одной странице: что подтверждено документами и какой шаг следующий.', 'c1': 'Подобрать технологию →', 'c2': 'Предложить свою →', 'how': [('Клиникам и фарме', 'Выберите решение под вашу задачу — сразу видно, что подтверждено документами и что нужно для пилота у вас.'), ('Инвесторам', 'Сократите первичный разбор: патенты, договоры и данные проекта собраны в одном профиле. Связь с основателем — по запросу.'), ('Разработчикам', 'Соберите доказательства технологии в один профиль, делитесь ссылкой в переговорах и получайте запросы на пилоты и партнёрства.')], 'cat': 'Карточки обезличены до согласия разработчика.'}, 'en': {'h1': 'Find a technology for your clinic, deal or partnership', 'lead': 'Every technology comes with its evidence on one page: what documents support and what the next step is.', 'c1': 'Find a technology →', 'c2': 'Propose your own →', 'how': [('Clinics and pharma', 'Choose a solution for your task — you see at once what documents support and what a pilot at your site needs.'), ('Investors', 'Shorten first screening: patents, contracts and project data are gathered in one profile. Contact with the founder on request.'), ('Developers', 'Bring your technology’s evidence into one profile, share the link in negotiations and receive requests for pilots and partnerships.')], 'cat': 'Cards are de-identified until the developer consents.'}, 'de': {'h1': 'Finden Sie eine Technologie für Ihre Klinik, Ihr Geschäft oder Ihre Partnerschaft', 'lead': 'Jede Technologie mit ihren Nachweisen auf einer Seite: was durch Dokumente belegt ist und welcher Schritt als Nächstes folgt.', 'c1': 'Technologie finden →', 'c2': 'Eigene vorschlagen →', 'how': [('Kliniken und Pharma', 'Wählen Sie eine Lösung für Ihre Aufgabe – Sie sehen sofort, was durch Dokumente belegt ist und was für ein Pilotprojekt bei Ihnen nötig ist.'), ('Investoren', 'Verkürzen Sie die Erstprüfung: Patente, Verträge und Projektdaten sind in einem Profil gebündelt. Kontakt zum Gründer auf Anfrage.'), ('Entwickler', 'Bündeln Sie die Nachweise Ihrer Technologie in einem Profil, teilen Sie den Link in Verhandlungen und erhalten Sie Anfragen zu Pilotprojekten und Partnerschaften.')], 'cat': 'Die Karten sind bis zur Zustimmung des Entwicklers anonymisiert.'}}
from showcase_method import METHOD

def build(lang):
    u = U[lang]; P = u['pre']
    tr = (lambda s, d: s) if lang == 'ru' else (lambda s, d: d[s])
    LX = EN if lang != 'de' else DE
    tpl = rd(u['tpl']); i, j = tpl.find('<main'), tpl.find('</main>'); assert 0 < i < j
    HEAD, TAIL = tpl[:i], tpl[j + 7:]
    def chip(k): return '<span class="nvsc-chip %s">%s</span>' % (CLS[k], u['lab'][k])
    def page(title, desc, path, body):
        h = HEAD
        h = re.sub(r'<title>.*?</title>', '<title>%s — Nocvela</title>' % e(title), h, count=1, flags=re.S)
        h = re.sub(r'<meta content="[^"]*" name="description"/>', '<meta content="%s" name="description"/>' % e(desc), h, count=1)
        h = re.sub(r'<link href="https://first\.nocvela\.ru/(en/|de/)?invitation/" rel="canonical"/>', '<link href="https://first.nocvela.ru%s%s" rel="canonical"/>' % (P, path), h, count=1)
        h = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*"/>\n?', '', h)
        h = h.replace('</head>', '<link rel="alternate" hreflang="ru" href="https://first.nocvela.ru%s"/><link rel="alternate" hreflang="en" href="https://first.nocvela.ru/en%s"/><link rel="alternate" hreflang="de" href="https://first.nocvela.ru/de%s"/><link href="/assets/nvshow.css" rel="stylesheet"/></head>' % (path, path, path), 1)
        h = h.replace('href="/invitation/" hreflang="ru"', 'href="%s" hreflang="ru"' % path)
        h = h.replace('href="/en/invitation/" hreflang="en"', 'href="/en%s" hreflang="en"' % path)
        h = h.replace('href="/de/invitation/" hreflang="de"', 'href="/de%s" hreflang="de"' % path)
        return h + '<main id="main" tabindex="-1">' + body + '</main>' + TAIL
    dirs = []
    for x in D:
        if x['dir'] not in [d for d, _ in dirs]: dirs.append((x['dir'], tr(x['dirname'], LX.DIR)))
    stages = [s for s in ['Идея','Исследование','Прототип','Доклиника','Клиническая стадия','Ранние продажи','Продажи'] if any(x['stage'] == s for x in D)]
    ML = '%s/showcase/method/' % P
    cards = []
    for x in D:
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (u['sig'][k], chip(x['f5'][k]), u['have'] if x['f5'][k] == 'doc' else e(u['cheap'][k])) for k in SIG5)
        q = ''.join('<li>%s</li>' % e(tr(t, LX.Q)) for t in x['q'])
        whom = x['whom'] if lang == 'ru' else (WHOM_EN if lang == 'en' else DE.WHOM)[x['whom']]
        desc = tr(x['desc'], LX.DESC)
        pid = x['id'] if lang == 'ru' else x['id'].replace('П-', 'P-')
        cards.append('<li class="nvsc-card" id="%s" data-dir="%s" data-stage="%s" data-trk="%s"><span class="nvsc-tag">%s · %s</span><h3>%s</h3>'
            '<p class="nvsc-value"><b>%s</b> %s %s %s. %s: %s.</p>'
            '<p class="nvsc-meta">%s: %s · %s: %s</p>'
            '<p class="nvsc-rr"><span>%s: <b>%s</b></span> <span>%s: <b>%s</b></span> <a href="%s#scales">%s</a></p>'
            '<div class="nvsc-wrap"><table class="nvsc-tbl"><thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p><b>%s</b> %s.</p><p class="nvsc-meta">%s</p><p><b>%s</b></p><ul>%s</ul>'
            '<details class="nvsc-deal"><summary class="nvm-go">%s</summary><p class="nvsc-meta">%s</p><ul>%s</ul></details><p class="nvsc-act"><a href="%s/invitation/?goal=materials&amp;card=%s">%s</a> · <a href="%s">%s</a> · <button type="button" class="nvsc-share" data-id="%s">%s</button></p></li>' % (
            x['id'].replace('П-', 'p'), x['dir'], e(x['stage']), x['track'], e(pid), u['tag'], e(desc),
            u['value'], e(desc), u['for_'], e(whom), u['reg_h'], e(u['regv'][x['region']]),
            u['trk_h'], u['trk'][x['track']], u['stage_h'], e(tr(x['stage'], LX.STAGE)),
            u['res_h'], e(u['resv'][x['res5']]), u['rel_h'], e(u['relv'][x['rel3']]), ML, u['legend_a'],
            u['th'][0], u['th'][1], u['th'][2], rows,
            u['next_h'], e(u['step'][x['gap5']]).capitalize() if False else e(u['step'][x['gap5']][0].upper() + u['step'][x['gap5']][1:]), u['trk_note'][x['track']], u['qs'], q,
            u['deal'], u['goal_h'], ''.join('<li><a href="%s/invitation/?goal=%s&amp;card=%s">%s</a></li>' % (P, g, e(pid), t) for g, t in u['goals']), P, e(pid), u['mat'], ML, u['b3'], x['id'].replace('П-', 'p'), u['share']))
    pend = ''.join('<li class="nvsc-pend"><span class="nvsc-tag">%s · %s</span> <span class="nvsc-meta">%s</span> <a href="%s">%s</a></li>' % (
        e(x['id'] if lang == 'ru' else x['id'].replace('П-', 'P-')), u['tag'].split(' · ')[0], e(u['pst'][x['status']]), ML, u['b3']) for x in P_PEND)
    def fb(name, items):
        b = ['<button type="button" class="nvsc-f" data-f="%s" data-v="all" aria-pressed="true">%s</button>' % (name, u['all'])]
        b += ['<button type="button" class="nvsc-f" data-f="%s" data-v="%s" aria-pressed="false">%s</button>' % (name, e(v), e(t)) for v, t in items]
        return ''.join(b)
    def tbl(t, keyfmt):
        return '<div class="nvsc-wrap"><table class="nvsc-lgd"><thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (
            t[0], t[1], ''.join('<tr><td>%s</td><td>%s</td></tr>' % (keyfmt(k), e(v)) for k, v in t[2]))
    legend = (tbl(u['t_res'], lambda k: e(u['resv'][k])) + tbl(u['t_rel'], lambda k: e(u['relv'][k])) + tbl(u['t_sig'], lambda k: u['sig'][k]) + tbl(u['t_lab'], chip))
    how = '<ol class="nvsc-how">%s</ol>' % ''.join('<li><b>%s.</b> %s</li>' % (a, b) for a, b in u['how'])
    cond = '<div class="nvsc-use">%s</div>' % ''.join('<div><h3>%s</h3><ul>%s</ul></div>' % (h, ''.join('<li>%s</li>' % e(t) for t in L)) for h, L in u['cond'])
    js = ('<script>(function(){var st={dir:"all",stage:"all",trk:"all"};var g=document.getElementById("nvsc-grid");if(!g)return;'
          'var cs=g.querySelectorAll(".nvsc-card"),cnt=document.getElementById("nvsc-count");'
          'function ap(){var n=0;cs.forEach(function(c){var ok=(st.dir=="all"||c.dataset.dir==st.dir)&&(st.stage=="all"||c.dataset.stage==st.stage)&&(st.trk=="all"||c.dataset.trk==st.trk);c.hidden=!ok;if(ok)n++;});'
          'cnt.textContent=%s+n+%s+cs.length;}'
          'document.querySelectorAll(".nvsc-f").forEach(function(b){b.addEventListener("click",function(){var f=b.dataset.f;st[f]=b.dataset.v;'
          'document.querySelectorAll(\'.nvsc-f[data-f="\'+f+\'"]\').forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false");});ap();});});ap();document.querySelectorAll(".nvsc-share").forEach(function(b){b.addEventListener("click",function(){var url=location.origin+location.pathname+"#"+b.dataset.id;var done=function(){b.textContent=%s;};if(navigator.clipboard){navigator.clipboard.writeText(url).then(done,function(){prompt("",url);});}else{prompt("",url);}});});})();</script>') % (json.dumps(u['shown'], ensure_ascii=False), json.dumps(u['of'], ensure_ascii=False), json.dumps(u['copied'], ensure_ascii=False))
    H = HERO[lang]
    roles = ''
    steps = '<ol class="nvsc-how">%s</ol>' % ''.join('<li><b>%s.</b> %s</li>' % (a, b) for a, b in H['how'])
    work = '<div class="nvsc-use">%s</div>' % ''.join('<div><h3>%s</h3><p>%s</p></div>' % (a, b) for a, b in u['work'])
    cta = '<p class="nvsc-cta"><a class="nvm-go" href="#nvsc-catalog">%s</a> <a class="nvm-go" href="%s/invitation/?goal=submit">%s</a></p>' % (H['c1'], P, H['c2'])
    body = ('<nav aria-label="%s" class="crumbs"><a href="%s/">%s</a> · <a href="%s/invitation/">%s</a></nav><h1>%s</h1><p class="lead">%s</p>'
            '%s<h2>%s</h2>%s%s<h2>%s</h2>%s'
            '<h2>%s</h2><p>%s</p>%s<p class="nvsc-meta"><a href="%s">%s →</a></p>'
            '<h2 id="nvsc-catalog">%s</h2><p class="nvsc-banner" role="note">%s</p>'
            '<div class="nvsc-filters" id="nvsc-filters"><fieldset><legend>%s</legend>%s</fieldset><fieldset><legend>%s</legend>%s</fieldset><fieldset><legend>%s</legend>%s</fieldset></div>'
            '<p class="nvsc-meta" id="nvsc-count" aria-live="polite"></p><ul class="nvsc-grid" id="nvsc-grid">%s</ul>'
            '<h2>%s</h2><p>%s</p><ul class="nvsc-pgrid">%s</ul>'
            '<h2>%s</h2><p>%s <a class="nvm-go" href="%s/invitation/?goal=request">%s</a></p><p class="nvsc-meta">%s <a href="%s/invitation/?goal=subscribe">%s</a></p>'
            '<p class="nvsc-meta"><a href="%s">%s →</a></p><p>%s <a href="%s/invitation/">%s</a></p>%s') % (
            u['crumbs'], P, u['home'], P, u['inv'], H['h1'], H['lead'],
            cta, u['h_steps'], steps, roles, u['h_work'], work,
            u['h_read'], u['read'], legend, ML, u['mtitle'],
            u['h_cat'], H['cat'],
            u['f_dir'], fb('dir', dirs), u['f_stage'], fb('stage', [(s, tr(s, LX.STAGE)) for s in stages]), u['f_trk'], fb('trk', [('org', u['trk']['org']), ('clin', u['trk']['clin'])]),
            ''.join(cards), u['h_pend'] % len(P_PEND), u['pend_note'], pend,
            u['h_req'], u['req'], P, u['req_a'], u['sub'], P, u['sub_a'],
            ML, u['mtitle'], u['contact'], P, u['contact_a'], js)
    wr(P.strip('/') + ('/' if P else '') + 'showcase/index.html', page(u['title'], u['desc'], '/showcase/', body))
    mh = METHOD[lang].format(**{k: chip(k) for k in CLS})
    back = {'ru': '<p><a class="nvm-go" href="/showcase/">Вернуться к витрине →</a> Связь — по приглашению: <a href="/invitation/">участие в пилоте</a>.</p>',
            'en': '<p><a class="nvm-go" href="/en/showcase/">Back to the showcase →</a> Contact is by invitation: <a href="/en/invitation/">joining the pilot</a>.</p>',
            'de': '<p><a class="nvm-go" href="/de/showcase/">Zurück zur Übersicht →</a> Kontakt auf Einladung: <a href="/de/invitation/">Teilnahme am Pilotprojekt</a>.</p>'}[lang]
    mbody = ('<nav aria-label="%s" class="crumbs"><a href="%s/">%s</a> · <a href="%s/showcase/">%s</a></nav><div class="nvsc-method"><h1>%s</h1>%s<h2>%s</h2>%s<h2>%s</h2>%s<p>%s</p>%s</div>') % (
            u['crumbs'], P, u['home'], P, u['show'], u['mtitle'], mh, u['h_cond'], cond, u['h_human'], '<p>%s</p>' % u['human'], u['disclaimer'], back)
    wr(P.strip('/') + ('/' if P else '') + 'showcase/method/index.html', page(u['mtitle'], u['mdesc'], '/showcase/method/', mbody))
    # меню и подвал на страницах этого языка
    new_menu = u['menu_old'] + '<li class="nvs-i"><a href="%s/showcase/">%s</a></li><li class="nvs-i"><a href="%s/showcase/method/">%s</a></li>' % (P, u['menu_add'][0], P, u['menu_add'][1])
    new_foot = '<li><a href="%s/showcase/">%s</a></li>' % (P, u['show']) + u['foot_old']
    nm = nf = 0
    for dp, dn, fn in os.walk(R):
        top = os.path.relpath(dp, R).split(os.sep)[0]
        if (lang == 'ru' and top in ('en', 'de')) or (lang in ('en', 'de') and top != lang): continue
        for f in fn:
            if not f.endswith('.html'): continue
            p = os.path.join(dp, f); s = open(p, encoding='utf-8').read(); o = s
            if u['menu_old'] in s and new_menu not in s: s = s.replace(u['menu_old'], new_menu, 1); nm += 1
            if u['foot_old'] in s and new_foot not in s: s = s.replace(u['foot_old'], new_foot, 1); nf += 1
            if s != o: open(p, 'w', encoding='utf-8').write(s)
    for path in ('/showcase/', '/showcase/method/'):
        rel = (P.strip('/') + '/' if P else '') + path.strip('/') + '/index.html'
        s = rd(rel); s = s.replace('<li class="nvs-i"><a href="%s%s">' % (P, path), '<li class="nvs-i"><a href="%s%s" aria-current="page">' % (P, path), 1); wr(rel, s)
    print('OK showcase %s cards=%d menu=%d foot=%d' % (lang, len(D), nm, nf))

build('ru'); build('en'); build('de')
