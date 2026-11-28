'use strict';
/**
 * Правило противоречий для разбора текста проекта (intake). Чистый JS: без DOM, сети, зависимостей.
 * Refs #114. Авторская самопроверка, не приёмка.
 *
 * isContradiction(a, b) -> {verdict: "contradiction"|"clarify"|"none", reason}
 *
 * «contradiction» только если совпали ТРИ вещи: показатель, объект, этап/период.
 *   - показатель: лексикон (себестоимость, цена, аренда, вес...) или «число/N <кого считаем>»;
 *   - объект: что измеряется (датчик/упаковка/устройство...) либо считаемое существительное (клиника, пациент...);
 *   - этап: порядковые (первый/второй), «этап/пилот/фаза», год, «последний/следующий».
 * Если с одной стороны что-то названо, а с другой нет -> «clarify». Если названо и различается -> «none».
 * Допущение: если этап/объект не назван ни там, ни там, считаем их общими (текст про одно и то же «сейчас»).
 */

const MAX_TEXT_CHARS = 20000;   // предел для findContradictions (≈250 предложений, ≈31 тыс. пар)
const MAX_FRAGMENT_CHARS = 2000; // предел для одного фрагмента в isContradiction
const TOO_LONG_TEXT = 'Текст слишком длинный для автоматической проверки противоречий (больше ' +
  MAX_TEXT_CHARS + ' знаков). Разбейте его на части или проверьте вручную.';

const COUNTED = ['клиник', 'лаборатор', 'пациент', 'сотрудник', 'клиент', 'пользовател', 'врач', 'больниц', 'партнер', 'площадк'];
const OBJECTS = ['устройств', 'датчик', 'упаковк', 'прибор', 'продукт', 'изделие', 'платформ', 'сервис'];
const METRICS = [
  ['себестоим', 'cost'], ['розничн', 'price'], ['цен', 'price'], ['зарплат', 'salary'], ['аренд', 'rent'],
  ['вес', 'weight'], ['масс', 'weight'], ['чек', 'avg_check'], ['подписк', 'subscription'], ['выручк', 'revenue'],
  ['прибыл', 'profit'], ['маржинальн', 'margin'], ['затрат', 'expenses'], ['расход', 'expenses'], ['стоимост', 'generic'],
];
const SCOPE = [['перв', 'ord1'], ['втор', 'ord2'], ['трет', 'ord3'], ['четверт', 'ord4'], ['последн', 'last'],
  ['следующ', 'next'], ['этап', 'phase'], ['пилот', 'phase'], ['фаз', 'phase'],
  ['ежемесячн', 'per_month'], ['ежегодн', 'per_year'], ['ежеквартальн', 'per_quarter'], ['еженедельн', 'per_week'],
  ['ежедневн', 'per_day'], ['квартал', 'quarter'], ['январ', 'm01'], ['феврал', 'm02'], ['март', 'm03'], ['апрел', 'm04'],
  ['июн', 'm06'], ['июл', 'm07'], ['август', 'm08'], ['сентябр', 'm09'], ['октябр', 'm10'], ['ноябр', 'm11'], ['декабр', 'm12']];
const MODEL_WORDS = ['модел', 'верси', 'вариант'];
const UNIT_TOK = /^(тыс|млн|млрд|руб|тенге|долл|евро|usd|eur|кг|г|т|р)/;
const UNIT_KG = { кг: 1, г: 0.001, т: 1000 };
const MULT = [['тыс', 1e3], ['млн', 1e6], ['млрд', 1e9]];
const NEG = new Set(['не', 'нет', 'без', 'ни']);
const STOP = new Set(['и', 'в', 'на', 'с', 'о', 'об', 'по', 'к', 'у', 'а', 'но', 'что', 'это', 'как', 'для', 'из', 'от', 'или', 'же', 'ли', 'бы', 'еще', 'уже', 'также']);

function norm(s) { return String(s).toLowerCase().replace(/ё/g, 'е'); }
function stemIn(tok, list) { for (const e of list) { const st = Array.isArray(e) ? e[0] : e; if (tok.startsWith(st)) return Array.isArray(e) ? e[1] : st; } return null; }

function tokenize(text) {
  const t = norm(text).replace(/(\d)[  ](\d{3})(?!\d)/g, '$1$2').replace(/(\d),(\d)/g, '$1.$2');
  return t.match(/\d+(?:\.\d+)?|\p{L}+|%/gu) || [];
}

function analyze(text) {
  const toks = tokenize(text);
  const f = { toks, num: null, metrics: new Set(), objects: new Set(), nouns: new Set(), scope: new Set(), quant: [], neg: 0, content: new Set() };
  let hasCountWord = false;
  f.ctx = new Set();
  toks.forEach((tk, i) => {
    if (/^\d/.test(tk)) {
      if (/^(19|20)\d\d$/.test(tk)) { f.scope.add('y' + tk); return; }
      if (i > 0 && stemIn(toks[i - 1], MODEL_WORDS)) { f.scope.add('m:' + tk); return; } // «модель 2»: это имя, не значение
      if (!f.num) {
        let v = parseFloat(tk), j = i + 1, unit = '';
        for (const [m, k] of MULT) if (toks[j] && toks[j].startsWith(m)) { v *= k; j++; break; }
        if (toks[j] === '%') unit = '%';
        else if (toks[j] && toks[j] in UNIT_KG) { v *= UNIT_KG[toks[j]]; unit = 'kg'; }
        else if (toks[j] && /^(руб|р$|тенге|usd|eur|долл|евро)/.test(toks[j])) unit = 'money';
        f.num = { v, unit, i };
      }
      return;
    }
    if (/^(числ|количеств)/.test(tk)) hasCountWord = true;
    const sc = stemIn(tk, SCOPE); if (sc) f.scope.add(sc);
    if (stemIn(tk, MODEL_WORDS) && toks[i + 1] && !/^\d/.test(toks[i + 1]) && toks[i + 1].length <= 2) f.scope.add('m:' + toks[i + 1]); // «модель А»
    const cn = stemIn(tk, COUNTED); if (cn) { f.nouns.add(cn); }
    const ob = stemIn(tk, OBJECTS); if (ob) { f.objects.add(ob); f.nouns.add(ob); }
    const mt = stemIn(tk, METRICS); if (mt) f.metrics.add(mt);
    if (/^(один|одн)/.test(tk) || tk.startsWith('единственн')) f.quant.push({ q: 'one', at: i });
    else if (/^нескольк/.test(tk) || tk.startsWith('многих')) f.quant.push({ q: 'many', at: i });
    if (NEG.has(tk)) f.neg++; else if (!STOP.has(tk) && tk.length > 2 && !/^\d/.test(tk)) { f.content.add(tk.slice(0, 5)); if (!UNIT_TOK.test(tk) && !stemIn(tk, MODEL_WORDS)) f.ctx.add(tk.slice(0, 5)); }
  });
  // что считается: существительное сразу после числа или любое считаемое при «число/количество»
  if (f.num) {
    let counted = null;
    for (let j = f.num.i + 1; j <= f.num.i + 3 && j < toks.length; j++) { const c = stemIn(toks[j], COUNTED); if (c) { counted = c; break; } }
    if (!counted && hasCountWord) for (const n of f.nouns) if (COUNTED.includes(n)) { counted = n; break; }
    if (counted) { f.metrics = new Set(['count:' + counted]); f.objects = new Set(); }
  }
  // количественные слова привязываем к ближайшему считаемому существительному справа
  f.quant = f.quant.map(x => { for (let j = x.at + 1; j <= x.at + 2 && j < toks.length; j++) { const c = stemIn(toks[j], COUNTED); if (c) return { q: x.q, noun: c }; } return null; }).filter(Boolean);
  return f;
}

const setEq = (a, b) => a.size === b.size && [...a].every(x => b.has(x));
const inter = (a, b) => [...a].filter(x => b.has(x));
const res = (verdict, reason) => ({ verdict, reason });

function cmpScope(a, b) { // same | one | diff
  if (a.size === 0 && b.size === 0) return 'same';
  if (a.size === 0 || b.size === 0) return 'one';
  return setEq(a, b) ? 'same' : 'diff';
}

// Показатель не назван ни там, ни там: сравниваем окружение (слова вокруг числа) и этап.
function compareUnnamed(a, b) {
  const sc = cmpScope(a.scope, b.scope);
  if (sc === 'diff') return res('none', 'Разный этап/период/модель.');
  const shared = inter(a.ctx, b.ctx).length, uni = new Set([...a.ctx, ...b.ctx]).size, mn = Math.min(a.ctx.size, b.ctx.size);
  const ratio = sc === 'same' ? shared / (uni || 1) : shared / (mn || 1);
  if (mn < 2 || ratio < 0.75) {
    return inter(a.nouns, b.nouns).length ? res('clarify', 'Числа разные, но показатель не назван: уточните, что именно измеряется.') : res('none', 'Разные числа без общего показателя и объекта.');
  }
  if (sc === 'one') return res('clarify', 'Этап или период назван только в одном из утверждений: уточните.');
  if (a.num.unit && b.num.unit && a.num.unit !== b.num.unit) return res('clarify', 'Разные единицы измерения: приведите к одной.');
  if (a.num.v === b.num.v) return res('none', 'Значения совпадают.');
  return res('contradiction', 'Одно и то же утверждение (окружение совпадает, этап не различается), но разные значения: ' + a.num.v + ' и ' + b.num.v + '.');
}

function compareNumeric(a, b) {
  const ma = a.metrics, mb = b.metrics;
  if (ma.size === 0 && mb.size === 0) return compareUnnamed(a, b);
  if (ma.size === 0 || mb.size === 0) {
    return inter(a.nouns, b.nouns).length ? res('clarify', 'Числа разные, но показатель не назван: уточните, что именно измеряется.') : res('none', 'Разные числа без общего показателя и объекта.');
  }
  if (inter(ma, mb).length === 0) {
    if (ma.has('generic') || mb.has('generic')) return res('clarify', 'Слово «стоимость» может означать и цену, и себестоимость: уточните показатель.');
    return res('none', 'Разные показатели (' + [...ma] + ' и ' + [...mb] + ').');
  }
  if (!setEq(ma, mb)) return res('clarify', 'Показатели совпадают лишь частично: уточните.');
  if (![...ma][0].startsWith('count:')) {
    if (a.objects.size && b.objects.size && !setEq(a.objects, b.objects)) return res('none', 'Разные объекты: ' + [...a.objects] + ' и ' + [...b.objects] + '.');
    if (a.objects.size !== b.objects.size) return res('clarify', 'Объект назван только в одном из утверждений: уточните.');
  }
  const sc = cmpScope(a.scope, b.scope);
  if (sc === 'diff') return res('none', 'Разный этап/период/порядковый номер.');
  if (sc === 'one') return res('clarify', 'Этап или период назван только в одном из утверждений: уточните.');
  if (a.num.unit && b.num.unit && a.num.unit !== b.num.unit) return res('clarify', 'Разные единицы измерения: приведите к одной.');
  if (a.num.v === b.num.v) return res('none', 'Значения совпадают.');
  return res('contradiction', 'Один показатель, один объект и этап, но разные значения: ' + a.num.v + ' и ' + b.num.v + '.');
}

function compareQuant(a, b) {
  for (const qa of a.quant) for (const qb of b.quant) {
    if (qa.noun !== qb.noun || qa.q === qb.q) continue;
    const sc = cmpScope(a.scope, b.scope);
    if (sc === 'diff') return res('none', 'Разные этапы: «один» и «несколько» относятся к разным стадиям.');
    if (sc === 'one') return res('clarify', 'Этап назван только в одном из утверждений: «один» и «несколько» могут относиться к разным стадиям.');
    return res('contradiction', 'Один и тот же объект (' + qa.noun + ') назван и единственным, и множественным на одном этапе.');
  }
  return null;
}

function comparePolarity(a, b) {
  if (a.content.size < 2 || b.content.size < 2 || (a.neg > 0) === (b.neg > 0)) return null;
  const i = inter(a.content, b.content).length, u = new Set([...a.content, ...b.content]).size;
  return i / u >= 0.75 ? res('contradiction', 'Одно и то же утверждение с отрицанием и без него.') : null;
}

function compareFacts(a, b) {
  if (a.num && b.num) return compareNumeric(a, b);
  return compareQuant(a, b) || comparePolarity(a, b) || res('none', 'Явного противоречия не найдено.');
}

function isContradiction(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string') return res('none', 'Нужны два текстовых утверждения.');
  if (a.length > MAX_FRAGMENT_CHARS || b.length > MAX_FRAGMENT_CHARS) return res('clarify', 'Фрагмент длиннее ' + MAX_FRAGMENT_CHARS + ' знаков: разбейте его на отдельные утверждения.');
  return compareFacts(analyze(a), analyze(b));
}

function splitSentences(text) { return String(text).split(/(?<=[.!?;])\s+|\n+/).map(s => s.trim()).filter(s => s.length > 3); }

/** Все пары предложений, где вердикт не «none». Длинный текст -> понятная строка, без расчёта. */
function findContradictions(text) {
  if (String(text).length > MAX_TEXT_CHARS) return { error: TOO_LONG_TEXT, pairs: [] };
  const s = splitSentences(text), facts = s.map(analyze), pairs = [];
  for (let i = 0; i < s.length; i++) for (let j = i + 1; j < s.length; j++) {
    const r = compareFacts(facts[i], facts[j]);
    if (r.verdict !== 'none') pairs.push({ a: s[i], b: s[j], verdict: r.verdict, reason: r.reason });
  }
  return { error: null, pairs };
}

// --- refine: фильтр поверх старого разбора -------------------------------------------------------
// Старые правила главные. Модуль проверяет только две их ветки (ложные K01/K02/K03/K08/K12):
//   «numeric»  — разные числа при одном слове;  «one_many» — один ↔ несколько.
// Любая другая причина (oldWhy) проходит без изменений: «contradiction».
// Ветка определяется по тексту oldWhy (регистр не важен) либо по явному коду 'numeric' / 'one_many'.
function classifyOldWhy(oldWhy) {
  const w = norm(oldWhy == null ? '' : (typeof oldWhy === 'object' ? (oldWhy.kind || oldWhy.why || '') : oldWhy));
  if (/нескольк|one.?many|several|множествен|единственн/.test(w)) return 'one_many';
  if (/числ|number|numeric/.test(w)) return 'numeric';
  return null;
}

function refine(a, b, oldWhy) {
  const pass = (why) => res('contradiction', why);
  const kind = classifyOldWhy(oldWhy);
  if (!kind) return pass('Смысловое правило прежнего разбора: оставлено без изменений.');
  if (typeof a !== 'string' || typeof b !== 'string') return pass('Нет двух текстовых утверждений: оставлено решение прежнего правила.');
  if (a.length > MAX_FRAGMENT_CHARS || b.length > MAX_FRAGMENT_CHARS) return res('clarify', 'Фрагмент длиннее ' + MAX_FRAGMENT_CHARS + ' знаков: разбейте его на отдельные утверждения.');
  const fa = analyze(a), fb = analyze(b);
  if (kind === 'numeric') {
    if (!fa.num || !fb.num) return pass('Числа не удалось разобрать: оставлено решение прежнего правила.');
    return compareNumeric(fa, fb);
  }
  return compareQuant(fa, fb) || pass('«Один/несколько»: объект не распознан, оставлено решение прежнего правила.');
}


// ---------------------------------------------------------------------------------------------
// semantic(a, b) -> {verdict: "противоречие"|"уточните"|"не найдено", dimension, reason}
// Детерминированный смысловой слой без сети и моделей. Общий движок из четырёх механизмов:
//  1) EXCL  — измерение = набор взаимоисключающих свойств (полюсов); противоречие, если наборы полюсов двух фраз не пересекаются;
//  2) PRES  — понятие «есть / нет» (отрицание учитывается): «+» в одной фразе и «−» в другой;
//  3) числа с единицами — возраст (интервалы), срок (часы…годы), деньги (валюты); сравнение после приведения к общей единице;
//  4) органная пара «мишень ↔ показание».
// Отрицание («не», «нет», «без», «отсутствует»…) снимает совпадение, а не превращает его в противоположное.
// «противоречие» не выдаётся, если объект/этап/действующее лицо названы с обеих сторон и различаются -> «уточните».
// В видимом тексте причин нет чисел, сумм и цен (правило сайта): тест это проверяет.
// ---------------------------------------------------------------------------------------------
const SEM_V = { C: 'противоречие', Q: 'уточните', N: 'не найдено' };
const semRe = (...p) => new RegExp(p.join('|'));
const SEM_FUTURE = semRe('планиру', 'будет', 'будут', 'в будущем', 'после ', 'собираемся', 'намерен', 'к 20\\d\\d');
const SEM_ONLY = /только|исключительно|лишь|единственн|всего\s/;

// --- отрицание -------------------------------------------------------------------------------
const NEG_BEFORE = /(?:^|[\s,;:(—-])(?:не|нет|без|отсутств[а-я]*|никак[а-я]*|ни)\s+(?:[^\s,;.:]+\s+){0,2}$/;
const NEG_AFTER = /^[\s,]*(?:[^\s,;.:]+\s+)?(?:нет(?![а-я])|отсутств[а-я]+|не\s+(?:подан|оформл|получен|выдан|предусмотр|требу|провод|был|имеет|являет)[а-я]*)/;
function semHits(re, t) { // {pos, neg}: есть ли утверждающее / отрицаемое вхождение
  const g = new RegExp(re.source, 'g'); let pos = false, neg = false, m;
  while ((m = g.exec(t))) {
    if (m[0] === '') { g.lastIndex++; continue; }
    const before = t.slice(Math.max(0, m.index - 30), m.index);
    const after = t.slice(m.index + m[0].length, m.index + m[0].length + 30);
    if (NEG_BEFORE.test(before) || NEG_AFTER.test(after)) neg = true; else pos = true;
  }
  return { pos, neg };
}

// --- EXCL: измерения как наборы взаимоисключающих свойств --------------------------------------
// ranked: у категории есть ранг (стадия); needsOnly: контрастность только при слове «только/исключительно» хотя бы в одной фразе
// (иначе обе фразы могут быть верны одновременно); ctx: обе фразы должны быть про этот контекст.
const SEM_DIMS = [
  { dim: 'возрастная группа пациентов', special: 'age' },
  { dim: 'путь введения', cats: [
    ['пероральный', semRe('перорал', 'таблетк', 'капсул', 'внутрь', 'через рот', 'сироп')],
    ['внутривенный/инъекционный', semRe('внутривенн', 'инъекц', 'инфузи', 'капельниц', 'уколом', 'подкожн', 'внутримышечн')],
    ['накожный', semRe('накожн', 'трансдермал', 'пластыр', 'нанос[а-я]+ на кож', 'мазь', 'крем(?![а-я])')],
    ['ингаляционный', semRe('ингаляц', 'аэрозол', 'вдыха')],
    ['глазной', semRe('глазн[а-я]+ капл', 'в глаз', 'закапыва[а-я]+ в глаз', 'офтальмолог[а-я]+ раствор', 'интравитреал')],
    ['назальный', semRe('назальн', 'интраназальн', 'в нос', 'капли в нос')],
    ['ректальный', semRe('ректальн', 'свеч')],
    ['сублингвальный', semRe('сублингвальн', 'под язык')],
  ] },
  { dim: 'зрелость проекта', cats: [
    ['идея', semRe('на стадии идеи', 'только идея', 'идея проекта', 'концепци[а-я]+ без', 'прототипа нет', 'нет прототипа', 'нет рабочего прототипа', 'прототип отсутствует', 'без прототипа'), 0],
    ['доклиника', semRe('доклиническ', 'на животных', 'in vitro', 'лабораторн[а-я]+ прототип', 'экспериментальн[а-я]+ образец'), 1],
    ['клиника', semRe('(^|[^а-я])клиническ[а-я]+ (испытан|исследован)', 'проходит клиник', 'ii фаз', 'iii фаз', '2 фаз', '3 фаз'), 2],
    ['рынок', semRe('выручк', 'продаж', 'продаем', 'уже продае', 'платящ[а-я]+ клиент', 'есть клиенты платящ'), 3],
  ], ranked: true },
  { dim: 'интеллектуальная собственность', cats: [
    ['защиты нет / раскрыто', semRe('нет патент', 'не запатентов', 'без патент', 'патент не подан', 'патент[а-я]* не (оформл|получен|выдан|зарегистрирован)', 'не защищ', 'опубликован', 'публикаци', 'открыт[а-я]+ исходн', 'open source', 'раскрыт[а-я]+ публично', 'в открытом доступе')],
    ['эксклюзивная защита', semRe('эксклюзивн[а-я]+ (патент|прав|лиценз)', 'патент[а-я]* (получен|выдан|оформлен|зарегистрирован)', 'защищ[а-я]+ патент', 'запатентов', 'есть патент', 'патент на')],
  ] },
  { dim: 'производство', cats: [
    ['нет промышленного производства', semRe('без gmp', 'нет gmp', 'не gmp', 'gmp (нет|отсутств)', 'без iso', 'iso (нет|отсутств)', 'нет сертификат[а-я]+ производ', 'кустарн', 'ручн[а-я]+ (сборк|изготовлен|производств)', 'малые партии', 'единичн[а-я]+ образц', 'производств[а-я]+ нет', 'нет производств', 'нет собственного производств')],
    ['серийное стерильное производство', semRe('серийн[а-я]+ (стерильн[а-я]+ )?(выпуск|производств)', 'gmp-сертифиц', 'сертифицирован[а-я]+ по gmp', 'сертифицирован[а-я]+ по iso', 'промышленн[а-я]+ (выпуск|производств)', 'массов[а-я]+ (выпуск|производств)', 'стерильн[а-я]+ (выпуск|производств)', 'чистые помещения gmp', 'запущен[а-я]+ производств')],
  ] },
  { dim: 'мишень/ткань против показания', special: 'organ' },
  { dim: 'дизайн исследования', cats: [
    ['открытое/одноцентровое/без контроля', semRe('открыт[а-я]+ (исследован|дизайн|нерандомиз)', 'одноцентров', 'без контрольн', 'несравнительн', 'одногруппов', 'без рандомизац', 'без слепого', 'нерандомизирован', 'без группы сравнения')],
    ['слепое рандомизированное контролируемое', semRe('двойн[а-я]+ слеп', 'рандомизирован[а-я]+ контролируем', 'плацебо-контрол', '(^|[^а-я])рки([^а-я]|$)', 'многоцентров', 'слепо[а-я]+ исследован')],
  ] },
  { dim: 'кратность использования изделия', cats: [
    ['одноразовое', semRe('одноразов', 'разов[а-я]+ использован', 'утилизиру[а-я]+ после')],
    ['многоразовое', semRe('многоразов', 'повторн[а-я]+ использован', 'стерилизу[а-я]+ для повторн')],
  ] },
  { dim: 'на ком проверяется', cats: [
    ['животные', semRe('животн', '(^|[^а-я])мыш', 'крыс', 'кролик', 'ветеринар', 'приматах')],
    ['люди', semRe('на людях', 'добровольц', 'пациент', 'на человек', 'клиническ[а-я]+ испытан')],
  ] },
  { dim: 'подключение к сети', cats: [
    ['автономно', semRe('автономн', 'офлайн', 'offline', 'без интернет', 'без подключен', 'не требует (подключен|интернет)', 'локальн[а-я]+ (работ|режим)')],
    ['через сеть', semRe('облачн[а-я]+ (сервис|платформ|решен|верси)', 'только (через|в) облак', 'работает онлайн', 'требует (постоянн[а-я]+ )?(подключен|интернет)', 'через интернет', 'постоянн[а-я]+ подключен', 'к сети')],
  ] },
  { dim: 'режим лицензии', cats: [
    ['неисключительная', semRe('неисключительн', 'не эксклюзивн', 'нескольк[а-я]+ лицензиат', 'нескольк[а-я]+ (партнер|дистрибьютор)')],
    ['исключительная', semRe('(^|[^а-я])(исключительн|эксклюзивн)', 'единственн[а-я]+ (лицензиат|партнер|дистрибьютор|поставщик)', 'только одн[а-я]+ (партнер|лицензиат)')],
  ] },
  { dim: 'тип покупателя', needsOnly: true, cats: [
    ['государственные закупки', semRe('госзакуп', '44-фз', '223-фз', 'тендер', 'государственн[а-я]+ (заказчик|учрежден)', 'бюджетн[а-я]+ учрежден')],
    ['частные лица', semRe('частн[а-я]+ (лиц|покупател|потребител)', 'физическ[а-я]+ лиц', 'b2c', 'розничн[а-я]+ покупател')],
  ] },
  { dim: 'кратность применения', cats: [
    ['однократно', semRe('однократн', 'один раз', 'единовременн', 'разов[а-я]+ (доз|введен|прием|применен)')],
    ['многократно', semRe('ежедневн', 'каждый день', 'ежечасн', 'еженедельн', 'ежемесячн', 'многократн')],
  ] },
  { dim: 'площадка проверки', cats: [
    ['одна внутренняя площадка', semRe('в одной (больниц|клиник|лаборатор|центр)', 'одноцентров', 'единственн[а-я]+ (больниц|клиник)', 'на данных (одной|нашей|собственн)', 'внутренн[а-я]+ выборк')],
    ['внешние независимые площадки', semRe('внешн[а-я]+ (выборк|валидац)', 'независим[а-я]+ (выборк|центр)', 'нескольк[а-я]+ (больниц|клиник|центр)', 'многоцентров', 'сторонн[а-я]+ (клиник|данн)')],
  ] },
  { dim: 'тип биоматериала', ctx: semRe('тест', 'анализ', 'образц', 'материал', 'забор', 'проб', 'определя', 'измеря'), cats: [
    ['слюна', semRe('слюн')], ['кровь', semRe('кров', 'сыворотк', 'плазм')], ['моча', semRe('(^|[^а-я])моч')],
  ] },
];

const SEM_ORGAN_TARGET = [
  ['печень', semRe('печен', 'гепатоцит')], ['почки', semRe('почк', 'нефрон')], ['сердце', semRe('сердц', 'кардиомиоцит', 'миокард')],
  ['лёгкие', semRe('легк', 'бронх', 'альвеол')], ['кожа', semRe('кож', 'эпидермис', 'дерм')], ['глаз', semRe('сетчатк', 'роговиц', 'глаз', 'хрусталик')],
  ['кость', semRe('костн', 'хрящ', 'кости ')], ['мозг', semRe('мозг', 'нейрон', 'гипокамп')],
];
const SEM_ORGAN_IND = [
  ['печень', semRe('гепатит', 'цирроз', 'жировая болезнь печен', 'фиброз печен')], ['почки', semRe('нефропатия', 'почечн[а-я]+ недостаточ', 'гломерулонефрит', 'пиелонефрит')],
  ['сердце', semRe('инфаркт', 'сердечн[а-я]+ недостаточ', 'ишемическ[а-я]+ болезн[а-я]+ сердц', 'кардиомиопат', 'аритми', 'стенокарди')],
  ['лёгкие', semRe('астм', 'пневмони', 'хобл', 'бронхит', 'фиброз легк', 'муковисцидоз')], ['кожа', semRe('псориаз', 'дерматит', 'экзем', 'акне', 'ожог')],
  ['глаз', semRe('ретинопат', 'глауком', 'катаракт', 'макулярн')], ['кость', semRe('остеопороз', 'перелом', 'артроз', 'остеоартрит')],
  ['мозг', semRe('инсульт', 'паркинсон', 'альцгеймер', 'эпилепси', 'деменци')],
];

// --- PRES: понятия «есть / нет». [regexp, mode]: 'both' — утверждение и отрицание; 'negOnly' — считается только отрицание.
const SEM_PRES = [
  { name: 'персональные данные', cues: [[semRe('персональн[а-я]+ данн', 'пдн'), 'both'], [semRe('(^|[^а-я])фио', 'паспортн[а-я]+ данн', 'снилс', 'номер[а-я]* телефон'), 'both']] },
  { name: 'постановка диагноза', cues: [[semRe('ставит диагноз', 'диагностирует', 'выставля[а-я]+ диагноз', 'определя[а-я]+ диагноз'), 'both']] },
  { name: 'статус медицинского изделия', cues: [[semRe('медицинск[а-я]+ издели', 'медиздели', 'регистрационн[а-я]+ удостоверен'), 'both']] },
  { name: 'штатные врачи', cues: [[semRe('штатн[а-я]+ врач', 'в штате\\s+(?:[^\\s,.;]+\\s+){0,2}врач', 'врач[а-я]*\\s+в штате', 'собственн[а-я]+ врач'), 'both'], [semRe('врач'), 'negOnly']] },
  { name: 'юридическое лицо', cues: [[semRe('юрлиц', 'юридическ[а-я]+ лиц', 'зарегистрированн[а-я]+ компан'), 'both'], [semRe('отчетност', 'сдаем отчетност', 'сдает отчетност'), 'both']] },
  { name: 'выручка и продажи', cues: [[semRe('выручк', 'продаж', 'платящ[а-я]+ клиент'), 'both']] },
  { name: 'экспрессия мишени', cues: [[semRe('экспресс[а-я]+'), 'both']] },
  { name: 'клинические данные', cues: [[semRe('клиническ[а-я]+ данн', 'данн[а-я]+ клиническ'), 'both']] },
  { name: 'согласие участников', cues: [[semRe('информированн[а-я]+ согласи', 'согласи[а-я]+ пациент', 'согласи[а-я]+ участник'), 'both']] },
];
const SEM_AGENT = /врач|специалист|пользовател|оператор|эксперт|клиницист/;

const SEM_OBJ = ['препарат', 'пластыр', 'лекарств', 'устройств', 'датчик', 'прибор', 'метод', 'исследован', 'платформ', 'сервис', 'вакцин', 'молекул', 'продукт', 'оплат', 'плата ', 'платеж', 'подписк', 'доз'];
const SEM_STAGE = semRe('перв[а-я]+ (этап|фаз)', 'втор[а-я]+ (этап|фаз)', 'на этапе', 'позже', 'затем', 'в \\d{4}', 'через \\d+ (год|лет|месяц)', 'в 20\\d\\d', 'ранее', 'раньше');

const SEM_GEO = /росси|(^|[^а-я])рф([^а-я]|$)|казахстан|беларус|еаэс|(^|[^а-я])ес([^а-я]|$)|европ|сша|америк|китай|кита[ея]|индии|германи|за рубеж/g;
const semGeo = (t) => new Set(t.match(SEM_GEO) || []);
const semNorm = (s) => String(s).toLowerCase().replace(/ё/g, 'е');
function semCats(dimDef, t) {
  const codes = new Set(); const ranks = [];
  for (const c of dimDef.cats) {
    if (semHits(c[1], t).pos) { codes.add(c[0]); if (typeof c[2] === 'number') ranks.push(c[2]); }
  }
  return { codes, ranks };
}
function semOrgan(t, table) { const r = new Set(); for (const [k, re] of table) if (re.test(t)) r.add(k); return r; }
function semObjects(t) { return new Set(SEM_OBJ.filter((w) => t.includes(w))); }
function semOverlap(x, y) { for (const v of x) if (y.has(v)) return true; return false; }
function semPresence(c, t) {
  let pos = false, neg = false;
  for (const [re, mode] of c.cues) { const h = semHits(re, t); if (h.neg) neg = true; if (h.pos && mode !== 'negOnly') pos = true; }
  return pos && neg ? 'mixed' : pos ? '+' : neg ? '-' : null;
}

// --- возраст: числовые интервалы (лет) вместо словарей ---------------------------------------------
const SEM_AGE_CTX = /новорожден|младенц|подрост|ребен|школьник|гериатр|старческ|трудоспособн|пациент|возраст|дет|взросл|пожил|участник|аудитори|пользовател/;
const SEM_AGE_KW = [['новорожден', 0, 1], ['младенц', 0, 2], ['грудн', 0, 2], ['(^|[^а-я])дет', 0, 17], ['ребен', 0, 17], ['подрост', 12, 17], ['школьник', 6, 17], ['взросл', 18, 120], ['трудоспособн', 18, 64], ['пожил', 65, 120], ['гериатр', 65, 120], ['старческ', 65, 120]];
function semAge(t) {
  if (!SEM_AGE_CTX.test(t)) return null;
  const iv = []; let m;
  const num = (s) => parseInt(s, 10);
  const ok = (n) => n >= 0 && n <= 120;
  const r1 = /(\d{1,3})\s*[-–—]\s*(\d{1,3})\s*(?:лет|года)/g; while ((m = r1.exec(t))) if (ok(num(m[1])) && ok(num(m[2]))) iv.push([num(m[1]), num(m[2])]);
  const r2 = /от\s+(\d{1,3})\s+до\s+(\d{1,3})/g; while ((m = r2.exec(t))) if (ok(num(m[1])) && ok(num(m[2]))) iv.push([num(m[1]), num(m[2])]);
  const r3 = /(?:старше|от)\s+(\d{1,3})(?!\s*(?:-|–|—|до)\s*\d)\s*(?:лет|года|и старше)?|(\d{1,3})\s*\+|(\d{1,3})\s+(?:лет|года)\s+и\s+старше/g;
  while ((m = r3.exec(t))) { const n = num(m[1] || m[2] || m[3]); if (ok(n)) iv.push([n, 120]); }
  const r4 = /(?:младше|до)\s+(\d{1,3})\s*(?:лет|года)/g; while ((m = r4.exec(t))) if (ok(num(m[1]))) iv.push([0, num(m[1])]);
  if (!iv.length) { const r5 = /(\d{1,3})\s*(?:лет|года)(?![а-я])/g; while ((m = r5.exec(t))) if (ok(num(m[1]))) iv.push([num(m[1]), num(m[1])]); }
  if (iv.length) return iv;
  for (const [k, lo, hi] of SEM_AGE_KW) if (semHits(new RegExp(k), t).pos) iv.push([lo, hi]);
  return iv.length ? iv : null;
}
function semIvOverlap(a, b) { return a.some(([l1, h1]) => b.some(([l2, h2]) => l1 <= h2 && l2 <= h1)); }

// --- срок: часы … годы ---------------------------------------------------------------------------
const SEM_UNIT = [['мин', 1 / 43200], ['час', 1 / 720], ['ч', 1 / 720], ['дн', 1 / 30], ['сут', 1 / 30], ['недел', 1 / 4.345], ['мес', 1], ['год', 12], ['лет', 12]];
function semDuration(t, anchor) {
  const i = t.search(anchor); if (i < 0) return null;
  const m = /(\d+(?:[.,]\d+)?)\s*(мин[а-я]*|час[а-я]*|ч(?![а-я])|дн[а-я]*|сут[а-я]*|недел[а-я]*|месяц[а-я]*|мес(?![а-я])|год[а-я]*|лет)/.exec(t.slice(i));
  if (!m) return null;
  const n = parseFloat(m[1].replace(',', '.'));
  for (const [u, k] of SEM_UNIT) if (u === 'ч' ? m[2] === 'ч' : m[2].startsWith(u)) return n * k;
  return null;
}

// --- деньги: валюты приводятся к рублям по ГРУБЫМ константам (допущение; нужен только порядок величины) ----------
const SEM_FX = { rub: 1, usd: 90, eur: 100, cny: 12 };
function semCurrency(s) {
  if (!s) return null;
  if (/руб|₽|^р$/.test(s)) return 'rub';
  if (/долл|\$|usd/.test(s)) return 'usd';
  if (/евро|€|eur/.test(s)) return 'eur';
  if (/юан|¥|cny/.test(s)) return 'cny';
  return null;
}
function semMoney(t) {
  const i = t.search(/бюджет|финансирован|грант/); if (i < 0) return null;
  const g = /(?:(\$|€|₽|¥)\s*)?(\d[\d\s ]*(?:[.,]\d+)?)\s*(тыс[а-я]*\.?|млн|млрд|k|к(?![а-я]))?\s*(руб[а-я]*|₽|р(?![а-я])|долл[а-я]*|\$|usd|евро|€|eur|юан[а-я]*|¥|cny)?/g;
  const s = t.slice(i); let m;
  while ((m = g.exec(s))) {
    const cur = semCurrency(m[1] || m[4]); if (!cur) continue;
    let n = parseFloat(m[2].replace(/[\s ]/g, '').replace(',', '.'));
    if (m[3]) n *= /^(тыс|k|к)/.test(m[3]) ? 1e3 : m[3] === 'млн' ? 1e6 : 1e9;
    return n * SEM_FX[cur];
  }
  return null;
}
function semScale(t) {
  if (semRe('многоцентров', 'iii фаз', '3 фаз', 'регистрационн[а-я]+ исследован').test(t)) return true;
  const m = /(\d[\d\s ]*)\s*пациент/.exec(t);
  return !!(m && parseInt(m[1].replace(/[\s ]/g, ''), 10) >= 300);
}

function semantic(a, b) {
  const res = (v, dimension, reason) => ({ verdict: v, dimension: dimension || null, reason });
  if (typeof a !== 'string' || typeof b !== 'string' || !a.trim() || !b.trim()) return res(SEM_V.N, null, 'Пустой фрагмент.');
  if (a.length > MAX_FRAGMENT_CHARS || b.length > MAX_FRAGMENT_CHARS) return res(SEM_V.Q, null, TOO_LONG_TEXT);
  const x = semNorm(a); const y = semNorm(b);
  const ox = semObjects(x); const oy = semObjects(y);
  const objDiffer = ox.size > 0 && oy.size > 0 && !semOverlap(ox, oy);
  const sx = SEM_STAGE.exec(x); const sy = SEM_STAGE.exec(y);
  const stageDiffer = !!(sx && sy && sx[0] !== sy[0]);
  const gx = semGeo(x); const gy = semGeo(y);
  const geoDiffer = gx.size > 0 && gy.size > 0 && !semOverlap(gx, gy);
  const hedge = (dimension, reason) => {
    if (objDiffer) return res(SEM_V.Q, dimension, reason + ' Но речь, похоже, о разных объектах: уточните.');
    if (stageDiffer) return res(SEM_V.Q, dimension, reason + ' Но этапы/периоды названы разные: уточните.');
    if (geoDiffer) return res(SEM_V.Q, dimension, reason + ' Но названы разные страны/территории: уточните.');
    return res(SEM_V.C, dimension, reason);
  };
  let clarify = null;
  for (const d of SEM_DIMS) {
    if (d.special === 'age') {
      const ax = semAge(x); const ay = semAge(y);
      if (ax && ay && !semIvOverlap(ax, ay)) return hedge(d.dim, 'Возрастные группы двух фраз не пересекаются.');
      continue;
    }
    if (d.special === 'organ') {
      const tx = semOrgan(x, SEM_ORGAN_TARGET); const iy = semOrgan(y, SEM_ORGAN_IND);
      const ty = semOrgan(y, SEM_ORGAN_TARGET); const ix = semOrgan(x, SEM_ORGAN_IND);
      for (const [t, i] of [[tx, iy], [ty, ix]]) {
        if (t.size && i.size && !semOverlap(t, i)) return hedge(d.dim, 'Мишень/ткань («' + [...t].join('/') + '») не соответствует показанию («' + [...i].join('/') + '»).');
      }
      continue;
    }
    if (d.ctx && !(d.ctx.test(x) && d.ctx.test(y))) continue;
    const cx = semCats(d, x); const cy = semCats(d, y);
    if (!cx.codes.size || !cy.codes.size) continue;
    if (semOverlap(cx.codes, cy.codes)) continue;
    if (d.needsOnly && !(SEM_ONLY.test(x) || SEM_ONLY.test(y))) { clarify = clarify || res(SEM_V.Q, d.dim, 'Возможно, верны обе фразы сразу: уточните, «только» это или «в том числе».'); continue; }
    if (d.ranked) {
      if (SEM_FUTURE.test(x) || SEM_FUTURE.test(y)) { clarify = clarify || res(SEM_V.Q, d.dim, 'Одна из фраз про планы: уточните, что есть сейчас.'); continue; }
      const gap = Math.min(...cx.ranks.flatMap((r) => cy.ranks.map((q) => Math.abs(r - q))));
      if (gap >= 2) return hedge(d.dim, 'Зрелость проекта: «' + [...cx.codes].join('/') + '» несовместимо с «' + [...cy.codes].join('/') + '».');
      clarify = clarify || res(SEM_V.Q, d.dim, 'Соседние стадии зрелости: уточните, что есть сейчас.');
      continue;
    }
    if (d.dim === 'производство' && (SEM_FUTURE.test(x) || SEM_FUTURE.test(y))) { clarify = clarify || res(SEM_V.Q, d.dim, 'Одна из фраз про планы: уточните.'); continue; }
    return hedge(d.dim, d.dim[0].toUpperCase() + d.dim.slice(1) + ': «' + [...cx.codes].join('/') + '» несовместимо с «' + [...cy.codes].join('/') + '».');
  }
  // «есть ↔ нет» по одному понятию (с учётом отрицания)
  for (const c of SEM_PRES) {
    const px = semPresence(c, x); const py = semPresence(c, y);
    if ((px === '+' && py === '-') || (px === '-' && py === '+')) {
      const agents = (t) => new Set(['врач', 'специалист', 'пользовател', 'оператор', 'эксперт', 'клиницист'].filter((w) => t.includes(w) && c.name !== 'штатные врачи'));
      const ag1 = agents(x); const ag2 = agents(y);
      const agDiff = [...ag1].some((w) => !ag2.has(w)) || [...ag2].some((w) => !ag1.has(w));
      if (agDiff) { clarify = clarify || res(SEM_V.Q, c.name, 'Понятие «' + c.name + '» утверждается и отрицается, но действующее лицо названо не в обеих фразах: уточните.'); continue; }
      if (SEM_FUTURE.test(x) || SEM_FUTURE.test(y)) { clarify = clarify || res(SEM_V.Q, c.name, 'Одна из фраз про планы: уточните, что есть сейчас.'); continue; }
      return hedge(c.name, 'Одна фраза утверждает наличие («' + c.name + '»), другая его отрицает.');
    }
  }
  // срок годности больше подтверждённой стабильности (любые единицы)
  for (const [p, q] of [[x, y], [y, x]]) {
    const stab = semDuration(p, /стабильн/); const shelf = semDuration(q, /срок[а-я]* годност|годност/);
    if (stab != null && shelf != null && !/стабильн/.test(q.split(/срок[а-я]* годност|годност/)[0] || '')) {
      if (shelf > stab * 1.0001) return hedge('стабильность и срок годности', 'Заявленный срок годности больше подтверждённой стабильности.');
      return res(SEM_V.N, 'стабильность и срок годности', 'Срок годности не превышает подтверждённую стабильность.');
    }
  }
  // бюджет ↔ масштаб исследований (любые валюты, рубли как общая единица)
  for (const [p, q] of [[x, y], [y, x]]) {
    const bud = semMoney(p);
    if (bud != null && semScale(q)) {
      if (bud <= 10e6) return hedge('бюджет и масштаб исследования', 'Заявленный бюджет не соответствует масштабу исследования (многоцентровое, поздняя фаза или сотни пациентов).');
      return res(SEM_V.N, 'бюджет и масштаб исследования', 'Бюджет сопоставим с масштабом.');
    }
  }
  return clarify || res(SEM_V.N, null, 'Смысловых противоречий по известным измерениям не найдено.');
}

module.exports = { semantic, refine, classifyOldWhy, isContradiction, findContradictions, MAX_TEXT_CHARS, MAX_FRAGMENT_CHARS, TOO_LONG_TEXT };
