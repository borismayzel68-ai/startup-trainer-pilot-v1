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
// Детерминированный смысловой слой: словари взаимоисключающих категорий по измерениям. Без сети и моделей.
// «противоречие» только если обе фразы попадают в НЕСОВМЕСТИМЫЕ категории ОДНОГО измерения про один объект
// и этап/период не назван с обеих сторон разным. Если объект или этап назван с обеих сторон и различается -> «уточните».
// Фраза с несколькими категориями одного измерения («дети и взрослые») считается широкой: пересечение наборов -> совместимо.
// ---------------------------------------------------------------------------------------------
const SEM_V = { C: 'противоречие', Q: 'уточните', N: 'не найдено' };
const semRe = (...p) => new RegExp(p.join('|'));
const SEM_FUTURE = semRe('планиру', 'будет', 'будут', 'в будущем', 'после ', 'собираемся', 'намерен', 'к 20\\d\\d');

// Категории измерения: [код, regexp, ...]. Категории одного измерения взаимоисключающи.
// NEGATED: если задан, из текста сначала вырезается совпадение (отрицание), чтобы «не запатентован» не давал «запатентован».
const SEM_DIMS = [
  { dim: 'возрастная группа пациентов', cats: [
    ['новорождённые/младенцы', semRe('новорожден', 'младенц', 'грудн[а-я]+ возраст', 'неонатал')],
    ['дети', semRe('детей', 'детск', 'ребен', 'подрост', 'педиатр', 'школьник')],
    ['взрослые', semRe('взросл', 'трудоспособн[а-я]+ возраст', 'от 18', 'старше 18')],
    ['пожилые', semRe('пожил', 'старше 65', 'старше 60', 'гериатр', 'старческ')],
  ] },
  { dim: 'путь введения', cats: [
    ['пероральный', semRe('перорал', 'таблетк', 'капсул', 'внутрь', 'принимается через рот')],
    ['внутривенный/инъекционный', semRe('внутривенн', 'инъекц', 'инфузи', 'капельниц', 'уколом', 'подкожн', 'внутримышечн')],
    ['накожный', semRe('накожн', 'трансдермал', 'пластыр', 'нанос[а-я]+ на кож', 'мазь', 'крем ')],
    ['ингаляционный', semRe('ингаляц', 'аэрозол', 'вдыха')],
  ] },
  { dim: 'зрелость проекта', cats: [
    ['идея', semRe('на стадии идеи', 'только идея', 'идея проекта', 'концепци[а-я]+ без', 'прототипа нет', 'нет прототипа', 'нет рабочего прототипа', 'прототип отсутствует', 'без прототипа'), 0],
    ['доклиника', semRe('доклиническ', 'на животных', 'in vitro', 'лабораторн[а-я]+ прототип', 'экспериментальн[а-я]+ образец'), 1],
    ['клиника', semRe('(^|[^а-я])клиническ[а-я]+ (испытан|исследован)', 'проходит клиник', 'ii фаз', 'iii фаз', '2 фаз', '3 фаз'), 2],
    ['рынок', semRe('выручк[а-я]+ \\d', 'выручк[а-я]+ состав', 'выручк[а-я]+ за', 'уже продае', 'продаем', 'продажи идут', 'продажи \\d', 'продажи состав', 'регулярн[а-я]+ продаж', 'серийн[а-я]+ продаж', 'коммерческ[а-я]+ продаж', 'платящих клиентов', 'есть клиенты платящ'), 3],
  ], ranked: true },
  { dim: 'интеллектуальная собственность', cats: [
    ['защиты нет / раскрыто', semRe('нет патент', 'не запатентов', 'без патент', 'патент не подан', 'патент[а-я]* не оформл', 'не защищ', 'опубликован', 'публикаци', 'открыт[а-я]+ исходн', 'open source', 'раскрыт[а-я]+ публично', 'в открытом доступе'), 'strip'],
    ['эксклюзивная защита', semRe('эксклюзивн[а-я]+ (патент|прав|лиценз)', 'патент[а-я]* (получен|выдан|оформлен|зарегистрирован)', 'защищ[а-я]+ патент', 'запатентован', 'есть патент', 'патент на'), 'strip'],
  ] },
  { dim: 'производство', cats: [
    ['нет промышленного производства', semRe('без gmp', 'нет gmp', 'не gmp', 'gmp (нет|отсутств)', 'без iso', 'iso (нет|отсутств)', 'нет сертификат[а-я]+ производ', 'кустарн', 'ручн[а-я]+ (сборк|изготовлен|производств)', 'малые партии', 'единичн[а-я]+ образц', 'производств[а-я]+ нет', 'нет производств', 'нет собственного производств')],
    ['серийное стерильное производство', semRe('серийн[а-я]+ (стерильн[а-я]+ )?(выпуск|производств)', 'gmp-сертифиц', 'сертифицирован[а-я]+ по gmp', 'сертифицирован[а-я]+ по iso', 'промышленн[а-я]+ (выпуск|производств)', 'массов[а-я]+ (выпуск|производств)', 'стерильн[а-я]+ (выпуск|производств)', 'чистые помещения gmp', 'запущен[а-я]+ производств'), 'later'],
  ] },
  { dim: 'мишень/ткань против показания', special: 'organ' },
  { dim: 'дизайн исследования', cats: [
    ['открытое/одноцентровое/без контроля', semRe('открыт[а-я]+ (исследован|дизайн|нерандомиз)', 'одноцентров', 'без контрольн', 'несравнительн', 'одногруппов', 'без рандомизац', 'без слепого', 'нерандомизирован', 'без группы сравнения')],
    ['слепое рандомизированное контролируемое', semRe('двойн[а-я]+ слеп', 'рандомизирован[а-я]+ контролируем', 'плацебо-контрол', '(^|[^а-я])рки([^а-я]|$)', 'многоцентров', 'слепо[а-я]+ исследован'), 'strip_rct'],
  ] },
];

// Мишень/ткань -> органная система; показание -> органная система.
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

const SEM_OBJ = ['препарат', 'пластыр', 'лекарств', 'устройств', 'датчик', 'прибор', 'метод', 'исследован', 'платформ', 'сервис', 'вакцин', 'молекул', 'продукт'];
const SEM_STAGE = semRe('перв[а-я]+ (этап|фаз)', 'втор[а-я]+ (этап|фаз)', 'на этапе', 'позже', 'затем', 'в \\d{4}', 'через \\d+ (год|лет|месяц)', 'в 20\\d\\d', 'ранее', 'раньше');

const semNorm = (s) => String(s).toLowerCase().replace(/ё/g, 'е');
function semCats(dimDef, t) {
  // возвращает {codes:Set, ranks:[]} для измерения
  const codes = new Set(); const ranks = [];
  for (const c of dimDef.cats) {
    let text = t;
    if (c[2] === 'strip_rct') text = t;
    if (dimDef.dim === 'интеллектуальная собственность' && c[0] === 'эксклюзивная защита') {
      // вырезаем отрицания, чтобы «не запатентован» не стало «запатентован»
      text = t.replace(/(нет|не|без)\s+(запатентов[а-я]*|патент[а-я]*)/g, ' ').replace(/патент[а-я]*\s+не\s+(подан[а-я]*|оформл[а-я]*)/g, ' ');
    }
    if (c[1].test(text)) { codes.add(c[0]); if (typeof c[2] === 'number') ranks.push(c[2]); }
  }
  return { codes, ranks };
}
function semOrgan(t, table) { const r = new Set(); for (const [k, re] of table) if (re.test(t)) r.add(k); return r; }
function semObjects(t) { return new Set(SEM_OBJ.filter((w) => t.includes(w))); }
function semOverlap(x, y) { for (const v of x) if (y.has(v)) return true; return false; }

const SEM_UNIT_MONTHS = [['дн', 1 / 30], ['сут', 1 / 30], ['недел', 1 / 4.345], ['мес', 1], ['год', 12], ['лет', 12]];
function semDuration(t, anchor) {
  const i = t.search(anchor); if (i < 0) return null;
  const m = /(\d+(?:[.,]\d+)?)\s*(дн|сут|недел|месяц|мес|год|лет)/.exec(t.slice(i));
  if (!m) return null;
  const n = parseFloat(m[1].replace(',', '.'));
  for (const [u, k] of SEM_UNIT_MONTHS) if (m[2].startsWith(u)) return n * k;
  return null;
}
function semRubles(t) {
  const i = t.indexOf('бюджет'); if (i < 0) return null;
  const m = /(\d+(?:[.,]\d+)?)\s*(тыс[а-я]*|млн|млрд)?\.?\s*(руб|₽|р(?![а-я]))/.exec(t.slice(i));
  if (!m) return null;
  let n = parseFloat(m[1].replace(',', '.'));
  if (m[2]) n *= m[2].startsWith('тыс') ? 1e3 : m[2] === 'млн' ? 1e6 : 1e9;
  return n;
}
function semScale(t) {
  if (semRe('многоцентров', 'iii фаз', '3 фаз', 'регистрационн[а-я]+ исследован').test(t)) return true;
  const m = /(\d[\d\s]*)\s*пациент/.exec(t);
  return !!(m && parseInt(m[1].replace(/\s/g, ''), 10) >= 300);
}

function semantic(a, b) {
  const res = (v, dimension, reason) => ({ verdict: v, dimension: dimension || null, reason });
  if (typeof a !== 'string' || typeof b !== 'string' || !a.trim() || !b.trim()) return res(SEM_V.N, null, 'Пустой фрагмент.');
  if (a.length > MAX_FRAGMENT_CHARS || b.length > MAX_FRAGMENT_CHARS) return res(SEM_V.Q, null, TOO_LONG_TEXT);
  const x = semNorm(a); const y = semNorm(b);
  // Расхождение контекста: объект или этап названы с обеих сторон и различаются -> максимум «уточните».
  const ox = semObjects(x); const oy = semObjects(y);
  const objDiffer = ox.size > 0 && oy.size > 0 && !semOverlap(ox, oy);
  const sx = SEM_STAGE.exec(x); const sy = SEM_STAGE.exec(y);
  const stageDiffer = !!(sx && sy && sx[0] !== sy[0]);
  const hedge = (dimension, reason) => {
    if (objDiffer) return res(SEM_V.Q, dimension, reason + ' Но речь, похоже, о разных объектах: уточните.');
    if (stageDiffer) return res(SEM_V.Q, dimension, reason + ' Но этапы/периоды названы разные: уточните.');
    return res(SEM_V.C, dimension, reason);
  };
  let clarify = null;
  for (const d of SEM_DIMS) {
    if (d.special === 'organ') {
      const tx = semOrgan(x, SEM_ORGAN_TARGET); const iy = semOrgan(y, SEM_ORGAN_IND);
      const ty = semOrgan(y, SEM_ORGAN_TARGET); const ix = semOrgan(x, SEM_ORGAN_IND);
      const pairs = [[tx, iy], [ty, ix]];
      for (const [t, i] of pairs) {
        if (t.size && i.size && !semOverlap(t, i)) {
          return hedge(d.dim, 'Мишень/ткань («' + [...t].join('/') + '») не соответствует показанию («' + [...i].join('/') + '»).');
        }
      }
      continue;
    }
    const cx = semCats(d, x); const cy = semCats(d, y);
    if (!cx.codes.size || !cy.codes.size) continue;
    if (semOverlap(cx.codes, cy.codes)) continue; // совместимо (общая категория или широкая формулировка)
    if (d.ranked) {
      // зрелость: «текущее состояние»; планы на будущее не считаем заявлением о текущем состоянии
      if (SEM_FUTURE.test(x) || SEM_FUTURE.test(y)) { clarify = clarify || res(SEM_V.Q, d.dim, 'Одна из фраз про планы: уточните, что есть сейчас.'); continue; }
      const gap = Math.min(...cx.ranks.flatMap((r) => cy.ranks.map((q) => Math.abs(r - q))));
      if (gap >= 2) return hedge(d.dim, 'Зрелость проекта: «' + [...cx.codes].join('/') + '» несовместимо с «' + [...cy.codes].join('/') + '».');
      clarify = clarify || res(SEM_V.Q, d.dim, 'Соседние стадии зрелости: уточните, что есть сейчас.');
      continue;
    }
    if (d.dim === 'производство' && (SEM_FUTURE.test(x) || SEM_FUTURE.test(y))) { clarify = clarify || res(SEM_V.Q, d.dim, 'Одна из фраз про планы: уточните.'); continue; }
    return hedge(d.dim, d.dim[0].toUpperCase() + d.dim.slice(1) + ': «' + [...cx.codes].join('/') + '» несовместимо с «' + [...cy.codes].join('/') + '».');
  }
  // срок годности > подтверждённой стабильности
  for (const [p, q] of [[x, y], [y, x]]) {
    const stab = semDuration(p, /стабильн/); const shelf = semDuration(q, /срок[а-я]* годност|годност/);
    if (stab != null && shelf != null && !/стабильн/.test(q.split(/срок[а-я]* годност|годност/)[0] || '')) {
      if (shelf > stab * 1.0001) return hedge('стабильность и срок годности', 'Срок годности (' + Math.round(shelf * 10) / 10 + ' мес.) больше подтверждённой стабильности (' + Math.round(stab * 10) / 10 + ' мес.).');
      return res(SEM_V.N, 'стабильность и срок годности', 'Срок годности не превышает подтверждённую стабильность.');
    }
  }
  // бюджет ↔ масштаб исследований
  for (const [p, q] of [[x, y], [y, x]]) {
    const bud = semRubles(p);
    if (bud != null && semScale(q)) {
      if (bud <= 10e6) return hedge('бюджет и масштаб исследования', 'Бюджет ' + (bud / 1e6) + ' млн руб. не соответствует масштабу исследования (многоцентровое/III фаза/сотни пациентов).');
      return res(SEM_V.N, 'бюджет и масштаб исследования', 'Бюджет сопоставим с масштабом.');
    }
  }
  return clarify || res(SEM_V.N, null, 'Смысловых противоречий по известным измерениям не найдено.');
}

module.exports = { semantic, refine, classifyOldWhy, isContradiction, findContradictions, MAX_TEXT_CHARS, MAX_FRAGMENT_CHARS, TOO_LONG_TEXT };
