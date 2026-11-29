"""Сборка 12: убрать «учебн*» (RU) и «training/educational» (EN) из публичных текстов. Данные остаются помеченными как вымышленные.
Запуск — последним шагом (после EN-зеркала): RU-файлы и EN-файлы обрабатываются отдельными словарями."""
import sys, re, glob, os
root = sys.argv[1]
RU = [
 ('<p>«Открыть учебный файл».</p>', ''), (' · «Открыть учебный файл»', ''), ('«Открыть учебный файл».  ', ''), ('«Открыть учебный файл».', ''), ('Типовые учебные примеры', 'Типовые примеры'),
 ('ВЫМЫШЛЕННЫЙ УЧЕБНЫЙ ПРИМЕР', 'ВЫМЫШЛЕННЫЙ ПРИМЕР'), ('УЧЕБНАЯ ГИПОТЕЗА', 'ГИПОТЕЗА ПРИМЕРА'), ('УЧЕБНЫЙ ПРИМЕР', 'ВЫМЫШЛЕННЫЙ ПРИМЕР'),
 ('Учебная программа развития', 'Программа развития'), ('Учебная экономика лицензирования', 'Экономика лицензирования'),
 ('Учебный паспорт: основания следующего шага', 'Паспорт актива: основания следующего шага'),
 ('Четыре учебных пути', 'Четыре вымышленных пути'), ('Инвестиционная веха — учебная карточка', 'Инвестиционная веха — карточка-пример'),
 ('Как пользоваться учебной программой', 'Как пользоваться программой'), ('Как пользоваться учебным паспортом', 'Как пользоваться паспортом примера'),
 ('Как читать учебную модель', 'Как читать модель'), ('Как читать учебный расчёт', 'Как читать модельный расчёт'),
 ('Учебная демонстрация утра управляющего', 'Демонстрация утра управляющего (вымышленный пример)'),
 ('Что видно в учебном примере', 'Что видно в вымышленном примере'), ('Поля учебного сценария', 'Поля сценария'),
 ('ни учебный расчёт', 'ни модельный расчёт'), ('как в учебном методе', 'как в методе'),
 ('Учебная карточка инвестиционной вехи', 'Карточка инвестиционной вехи'), ('Загружен учебный пример', 'Загружен вымышленный пример'),
 ('«Сравнить учебные варианты»', '«Сравнить варианты»'), ('«Сохранить учебную программу»', '«Сохранить программу»'),
 ('«Печать учебного результата»', '«Печать результата»'), ('«Разобрать учебные значения»', '«Разобрать значения»'),
 ('«Сохранить учебный файл»', '«Сохранить файл примера»'), ('«Разобрать учебные утверждения»', '«Разобрать утверждения»'),
 ('В учебном паспорте FlashDx-GBS', 'В паспорте вымышленного примера FlashDx-GBS'), ('В учебном примере', 'В вымышленном примере'),
 ('В учебном сценарии', 'В вымышленном сценарии'), ('Весь учебный паспорт', 'Весь паспорт примера'),
 ('Все примеры учебные;', 'Все примеры вымышленные;'), ('учебный/модельный пример', 'вымышленный модельный пример'),
 ('учебную картину портфеля', 'модельную картину портфеля'), ('Учебная картина портфеля', 'Модельная картина портфеля'),
 ('Выберите учебный маршрут', 'Выберите маршрут'), ('маршрут LSM или учебный паспорт', 'маршрут LSM или паспорт примера'),
 ('«учебное допущение»', '«допущение примера»'), ('текущего учебного сценария', 'текущего сценария'),
 ('учебный протокол серии 1', 'вымышленный протокол серии 1'), ('Учебный протокол серии 1 (вымышленный', 'Протокол серии 1 (вымышленный'),
 ('Доступный учебный ресурс', 'Доступный ресурс'), ('Подставляет учебные допущения', 'Подставляет допущения примера'),
 ('открытой учебной версии', 'открытой версии'), ('Кнопки ведут к учебным инструментам', 'Кнопки ведут к инструментам'),
 ('учебные примеры не подтверждают', 'примеры не подтверждают'), ('учебный инвестиционный сценарий', 'модельный инвестиционный сценарий'),
 ('Открытые учебные инструменты работают', 'Открытые инструменты работают'), ('Открыть полный учебный паспорт', 'Открыть полный паспорт примера'),
 ('Открыть учебный паспорт', 'Открыть паспорт примера'), ('Открыть учебный расчёт', 'Открыть модельный расчёт'),
 ('Посмотреть учебные карточки', 'Посмотреть карточки-примеры'), ('Посмотреть учебный пример', 'Посмотреть вымышленный пример'),
 ('Посмотрите учебный пример', 'Посмотрите вымышленный пример'), ('Прочитайте учебный вывод', 'Прочитайте вывод'),
 ('Разберите учебные утверждения', 'Разберите вымышленные утверждения'), ('Рассчитать учебную выручку', 'Рассчитать модельную выручку'),
 ('Рассчитать учебный сценарий', 'Рассчитать модельный сценарий'), ('все карточки — учебные', 'все карточки — вымышленные'),
 ('Смена учебного статуса', 'Смена статуса в примере'), ('Смена учебной подписи', 'Смена подписи в примере'),
 ('карточки: учебный пример', 'карточки: вымышленный пример'), ('У учебной карточки', 'У карточки-примера'),
 ('Это учебная витрина', 'Это витрина примеров'), ('Учебная витрина', 'Витрина примеров'), ('Учебная карточка', 'Карточка-пример'),
 ('Учебная лицензия', 'Лицензия (пример)'), ('Учебная модель рынка', 'Модель рынка'), ('Учебная модель, не', 'Модель, не'),
 ('Учебная цифра', 'Модельная цифра'), ('Учебное изменение экрана', 'Изменение экрана в примере'), ('Учебный объект', 'Вымышленный объект'),
 ('Учебный паспорт FlashDx-GBS', 'Паспорт FlashDx-GBS (вымышленный пример)'), ('Учебный паспорт', 'Паспорт примера'),
 ('Учебный пример', 'Вымышленный пример'), ('Учебный расчёт', 'Модельный расчёт'), ('Цифры учебные', 'Цифры модельные'),
 ('пояснение учебного примера', 'пояснение вымышленного примера'), ('Это учебная модель выручки', 'Это модель выручки на вымышленных данных'),
 ('Это учебное приближение', 'Это модельное приближение'), ('Это учебные инструменты, а не', 'Это инструменты на вымышленных данных, а не'),
 ('учебные расчёты для вашей задачи', 'модельные расчёты для вашей задачи'),
]
EN = [
 ('<p>“Open a training file”.</p>', ''), (' · “Open a training file”', ''),
 ('FICTIONAL TRAINING EXAMPLE', 'FICTIONAL EXAMPLE'), ('TRAINING HYPOTHESIS', 'SAMPLE HYPOTHESIS'),
 ('the open training version', 'the open version'), ('The open training tools work', 'The open tools work'),
 ('training calculations for your task', 'model calculations for your task'),
 ('Training passport', 'Sample passport'), ('training passport', 'sample passport'),
 ('Training example loaded', 'Fictional example loaded'), ('A training example', 'A fictional example'),
 ('Training example', 'Fictional example'), ('training examples', 'fictional examples'), ('training example', 'fictional example'),
 ('training assumption', 'sample assumption'), ('A training calculation', 'A model calculation'), ('training calculation', 'model calculation'),
 ('All cards are training cards for now', 'All cards are fictional for now'), ('A training card', 'A sample card'),
 ('Training card', 'Sample card'), ('training card', 'sample card'),
 ('A training change on screen', 'A change on screen in the sample'), ('A training figure', 'A model figure'),
 ('A training investment scenario', 'A model investment scenario'), ('A training market model', 'A market model'),
 ('A training model, not', 'A model, not'), ('This is a training revenue model', 'This is a revenue model on fictional data'),
 ('the training model', 'the model'), ('A training picture', 'A model picture'), ('a training picture', 'a model picture'),
 ('A training showcase', 'A sample showcase'), ('a training showcase', 'a sample showcase'), ('Training showcase', 'Sample showcase'),
 ('All examples are for training;', 'All examples are fictional;'), ('Available training resources', 'Available resources'),
 ('the training claims', 'the fictional claims'), ('Calculate a training scenario', 'Calculate a model scenario'),
 ('Calculate training revenue', 'Calculate model revenue'), ('Changing a training label', 'Changing a label in the sample'),
 ('Changing a training status', 'Changing a status in the sample'), ('Choose a training route', 'Choose a route'),
 ('training protocol for batch 1', 'fictional protocol for batch 1'), ('Training protocol for batch 1 (a fictional', 'Protocol for batch 1 (a fictional'),
 ('Four training paths', 'Four fictional paths'), ('the training programme', 'the programme'),
 ('In the training scenario', 'In the fictional scenario'), ('The current training scenario', 'The current scenario'),
 ('Training scenario fields', 'Scenario fields'), ('Read the training conclusion', 'Read the conclusion'),
 ('Training demo of a fund manager', 'Demo (fictional example) of a fund manager'), ('Training development programme', 'Development programme'),
 ('Training licence', 'Sample licence'), ('Training licensing economics', 'Licensing economics'), ('Training object', 'Fictional object'),
 ('open training tools in your browser', 'open tools in your browser'), ('These are training tools,', 'These are tools on fictional data,'),
 ('The figures are for training.', 'The figures are model figures.'), ('training approximation', 'model approximation'),
 ('a training/model example', 'a fictional model example'), ('the training values', 'the values'),
 ('Compare training options', 'Compare options'), ('Print the training result', 'Print the result'), ('Save the training file', 'Save the sample file'),
 ('training scenario', 'model scenario'), ('A training revenue calculation', 'A model revenue calculation'), ('educational', 'fictional'), ('demo version', 'open version'),
]
RUX = re.compile(r'учебн', re.I); ENX = re.compile(r'(?i)учебн|training (version|mode|file|tool|example|passport|card|scenario|calculation|model|assumption)|for training|educational|demo version|TRAINING')
cnt = 0; files = 0; left = []
for p in sorted(glob.glob(root + '/**/*', recursive=True)):
    if not os.path.isfile(p) or not re.search(r'\.(html|js|txt)$', p): continue
    rel = p[len(root) + 1:]; isen = rel.startswith('en/') or rel.startswith('assets/en/')
    t = open(p, encoding='utf-8').read(); o = t
    for a, b in ((EN + RU) if isen else RU):
        n = t.count(a)
        if n: t = t.replace(a, b); cnt += n
    if t != o: open(p, 'w', encoding='utf-8').write(t); files += 1
    for m in (ENX if isen else RUX).finditer(t): left.append((rel, t[max(0, m.start() - 50):m.end() + 50].replace('\n', ' ')))
print('deteach_b12: replacements', cnt, 'in', files, 'files; left', len(left))
for l in left[:30]: print('  LEFT', l)
