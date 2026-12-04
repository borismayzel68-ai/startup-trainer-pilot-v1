/* Разбор текста заявки и перенос из самопроверки LSM в Паспорт проекта.
   Правила: работает в браузере, ничего не отправляет; всё, что найдено, — ПРЕДЛОЖЕНИЕ с меткой «только слова»; документ и независимость отмечает человек.
   Программа ищет слова и отсутствие слов. Она не проверяет, что написанное — правда. */
(function(){
var P=window.NVPROJ; var K='nv-proj-v1';
function T(s){return String(s==null?'':s);}
/*NV-REFINE-BEGIN*/var NVREF=(function(){'use strict';var module={exports:{}};
const MAX_TEXT_CHARS = 20000;
const MAX_FRAGMENT_CHARS = 2000;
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
/*NV-TCHECK-RULES · единицы и числа в тексте посетителя (не публичный текст)*/const UNIT_TOK = /^(тыс|млн|млрд|руб|тенге|долл|евро|usd|eur|кг|г|т|р)/;/*END-NV-TCHECK-RULES*/
const UNIT_KG = { кг: 1, г: 0.001, т: 1000 };
/*NV-TCHECK-RULES · единицы и числа в тексте посетителя (не публичный текст)*/const MULT = [['тыс', 1e3], ['млн', 1e6], ['млрд', 1e9]];/*END-NV-TCHECK-RULES*/
const NEG = new Set(['не', 'нет', 'без', 'ни']);
const STOP = new Set(['и', 'в', 'на', 'с', 'о', 'об', 'по', 'к', 'у', 'а', 'но', 'что', 'это', 'как', 'для', 'из', 'от', 'или', 'же', 'ли', 'бы', 'еще', 'уже', 'также']);
function norm(s) { return String(s).toLowerCase().replace(/ё/g, 'е'); }
function stemIn(tok, list) { for (const e of list) { const st = Array.isArray(e) ? e[0] : e; if (tok.startsWith(st)) return Array.isArray(e) ? e[1] : st; } return null; }
function tokenize(text) {
/*NV-TCHECK-RULES · единицы и числа в тексте посетителя (не публичный текст)*/  const t = norm(text).replace(/(\d)[  ](\d{3})(?!\d)/g, '$1$2').replace(/(\d),(\d)/g, '$1.$2');/*END-NV-TCHECK-RULES*/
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
      if (i > 0 && stemIn(toks[i - 1], MODEL_WORDS)) { f.scope.add('m:' + tk); return; }
      if (!f.num) {
        let v = parseFloat(tk), j = i + 1, unit = '';
        for (const [m, k] of MULT) if (toks[j] && toks[j].startsWith(m)) { v *= k; j++; break; }
        if (toks[j] === '%') unit = '%';
        else if (toks[j] && toks[j] in UNIT_KG) { v *= UNIT_KG[toks[j]]; unit = 'kg'; }
/*NV-TCHECK-RULES · единицы и числа в тексте посетителя (не публичный текст)*/        else if (toks[j] && /^(руб|р$|тенге|usd|eur|долл|евро)/.test(toks[j])) unit = 'money';/*END-NV-TCHECK-RULES*/
        f.num = { v, unit, i };
      }
      return;
    }
    if (/^(числ|количеств)/.test(tk)) hasCountWord = true;
    const sc = stemIn(tk, SCOPE); if (sc) f.scope.add(sc);
    if (stemIn(tk, MODEL_WORDS) && toks[i + 1] && !/^\d/.test(toks[i + 1]) && toks[i + 1].length <= 2) f.scope.add('m:' + toks[i + 1]);
    const cn = stemIn(tk, COUNTED); if (cn) { f.nouns.add(cn); }
    const ob = stemIn(tk, OBJECTS); if (ob) { f.objects.add(ob); f.nouns.add(ob); }
    const mt = stemIn(tk, METRICS); if (mt) f.metrics.add(mt);
    if (/^(один|одн)/.test(tk) || tk.startsWith('единственн')) f.quant.push({ q: 'one', at: i });
    else if (/^нескольк/.test(tk) || tk.startsWith('многих')) f.quant.push({ q: 'many', at: i });
    if (NEG.has(tk)) f.neg++; else if (!STOP.has(tk) && tk.length > 2 && !/^\d/.test(tk)) { f.content.add(tk.slice(0, 5)); if (!UNIT_TOK.test(tk) && !stemIn(tk, MODEL_WORDS)) f.ctx.add(tk.slice(0, 5)); }
  });
  if (f.num) {
    let counted = null;
    for (let j = f.num.i + 1; j <= f.num.i + 3 && j < toks.length; j++) { const c = stemIn(toks[j], COUNTED); if (c) { counted = c; break; } }
    if (!counted && hasCountWord) for (const n of f.nouns) if (COUNTED.includes(n)) { counted = n; break; }
    if (counted) { f.metrics = new Set(['count:' + counted]); f.objects = new Set(); }
  }
  f.quant = f.quant.map(x => { for (let j = x.at + 1; j <= x.at + 2 && j < toks.length; j++) { const c = stemIn(toks[j], COUNTED); if (c) return { q: x.q, noun: c }; } return null; }).filter(Boolean);
  return f;
}
const setEq = (a, b) => a.size === b.size && [...a].every(x => b.has(x));
const inter = (a, b) => [...a].filter(x => b.has(x));
const res = (verdict, reason) => ({ verdict, reason });
function cmpScope(a, b) {
  if (a.size === 0 && b.size === 0) return 'same';
  if (a.size === 0 || b.size === 0) return 'one';
  return setEq(a, b) ? 'same' : 'diff';
}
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
function findContradictions(text) {
  if (String(text).length > MAX_TEXT_CHARS) return { error: TOO_LONG_TEXT, pairs: [] };
  const s = splitSentences(text), facts = s.map(analyze), pairs = [];
  for (let i = 0; i < s.length; i++) for (let j = i + 1; j < s.length; j++) {
    const r = compareFacts(facts[i], facts[j]);
    if (r.verdict !== 'none') pairs.push({ a: s[i], b: s[j], verdict: r.verdict, reason: r.reason });
  }
  return { error: null, pairs };
}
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
module.exports = { refine, classifyOldWhy, isContradiction, findContradictions, MAX_TEXT_CHARS, MAX_FRAGMENT_CHARS, TOO_LONG_TEXT };
var _an=analyze,_m=new Map();analyze=function(t){var k=String(t);if(_m.has(k))return _m.get(k);var r=_an(t);if(_m.size>4000)_m.clear();_m.set(k,r);return r;};
return module.exports;})();/*NV-REFINE-END*/
function E(s){return T(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function sentences(t){return T(t).replace(/\r/g,'').replace(/(\d{4})\s*г\./g,function(m,y){return y+' г․';}).split(/(?<=[.!?…])\s+|\n+/).map(function(x){return x.replace(/․/g,'.').trim();}).filter(function(x){return x.length>=12;});}
function has(s,re){return re.test(s.toLowerCase());}
function cut(s,n){s=T(s).replace(/\s+/g,' ').trim();return s.length>n?s.slice(0,n-1)+'…':s;}
/* словарь: корни русских слов; границы слов не используем (в JS \b и \w не видят кириллицу) */
/*NV-TCHECK-RULES · словарь разбора (корни слов для поиска в тексте заявки; не публичный текст сайта)*/
var R={
 num:/\d/, cmp:/(лучше|выше|ниже|быстрее|точнее|превосход|первый в|единственн|уникальн|не имеет аналог|рекорд)/,
 perf:/(точност|чувствительност|специфичност|эффективност|безопасност|снижени|повышени|увеличени|сокращени)/,
 market:/(рынок|рынка|млрд|млн|выручк|оборот|объем рынка|объём рынка|потенциал)/,
 payer:/(платящ|плательщик|платит|плат[её]ж|оплач|оплат[а-яё]* за|покупател|заказчик|закупк|контракт|договор поставк|выручк|первые продаж|страховщик|страхов[а-яё]* (компани|выплат)|страхова[яй](?![а-яё])|возмещени|insurer|\binsurance\b|versicherung|\bpayer\b)/,
 docw:/(договор|письм[оа] о намерен|протокол|заключени|акт |отчет|отчёт|сертификат|удостоверени|выписк)/,
 pilot:/(пилот|апробаци|внедрен|клиник[аиу]? готов)/,
 patent:/(патент|заявк[аи] на патент|ноу-хау|изобретени)/, code:/(исходн|репозитор|код |программн[а-яё]* код|алгоритм)/, dat:/(датасет|набор данных|выборк|снимк|база данных|реестр пациентов|данные)/,
 owner_uni:/(вуз|университет|институт|академи|нии)/, owner_pers:/(лично|физическ[а-яё]* лиц|сотрудник[а-яё]* принадлеж|автор принадлеж|основател[а-яё]* принадлеж)/, owner_co:/(ооо|оао|ао |юрлиц|принадлежит компани|принадлежат компани|компани[а-яё]* владеет)/,
 reg:/(регистрац|регистрационн|росздравнадзор|класс риска|медицинск[а-яё]* издели|медизделие|сертификац|ce mark|fda|ру )/,
 sw:/(программ|алгоритм|нейросет|искусственн[а-яё]* интеллект|\bии\b|приложени|облачн|по для)/, pd:/(пациент|персональн|медицинск[а-яё]* данн|анамнез|снимк|экг|истори[яи] болезн)/,
 abroad:/(за рубеж|вне рф|aws|amazon|google cloud|облако google|сервер[а-яё]* в (сша|европ|германи|китае)|иностранн[а-яё]* сервер)/, inrf:/(в рф|российск[а-яё]* сервер|на территории россии|отечественн[а-яё]* облак)/,
 train:/(обуч|тренир)/, test:/(провер|тест|валидац|внешн[а-яё]* выборк)/, consent:/(согласи|договор на данные|право на использован|разрешени[ея] на использован)/,
 clin:/(клиническ[а-яё]* исследован|клиническ[а-яё]* испытан|доклиник|пациентов включ)/, drug:/(лекарствен|препарат|молекул|терапевтическ|антител|вакцин)/,
 mfg:/(производств|завод|gmp|сборк[аи]|контрактн[а-яё]* производ)/, lic:/(лицензи|лицензиат|white-label)/, grant:/(грант|фси|сколково|рнф|минпромторг|субсиди)/, clinic:/(клиник|больниц|центр[а-яё]* [а-яё]* медицин|площадк)/,
 body:/(имплант|вживл)/, short:/(кратковременн|накожн|прикладн)/, pain:/(боль|проблем[аы]|задач[аи]|не хватает|нужн[оа] врач)/
};
/*END-NV-TCHECK-RULES*/
/*NV-TCHECK-RULES · признаки отрицания в предложении (не публичный текст)*/
var NEGPRE=/(^|[^а-яё])(нет|без|не|отсутству[а-яё]*|ни)([^а-яё]|$)/,NEGPOST=/(^|[^а-яё])(нет|не\s+(получен[а-яё]*|оформлен[а-яё]*|имеем|имеется|выдан[а-яё]*|заключен[а-яё]*|заключён[а-яё]*|подписан[а-яё]*|назван[а-яё]*|определен[а-яё]*|определён[а-яё]*|найден[а-яё]*|подтвержд[а-яё]*)|отсутству[а-яё]*|пока нет)([^а-яё]|$)/;
/*END-NV-TCHECK-RULES*/
/* слово названо, если хотя бы одно его упоминание не отрицается в своей части предложения («нет лицензии», «платящих клиентов пока нет», «договор не подписан») */
function posHit(t,re){var g=new RegExp(re.source,'g'),m;t=T(t).toLowerCase();while((m=g.exec(t))){var pre=t.slice(0,m.index).split(/[,;:]|\s(?:но|а|однако)\s/).pop(),post=t.slice(m.index).split(/[,;.!?]/)[0].slice(0,60);if(!NEGPRE.test(pre.slice(-25))&&!NEGPOST.test(post))return true;if(m.index===g.lastIndex)g.lastIndex++;}return false;}
var DIRS={dx:'диагностика'};

/* Возможные противоречия между утверждениями из РАЗНЫХ абзацев (документов): единственное ↔ множественное число, отрицание ↔ утверждение, два разных числа при одном существительном. Это гипотеза: проверяет человек по первичным документам. */
var ONE=/(один|одна|одно|одном|одного|одной|единственн|штатн|внутренн)/, MANY=/(нескольк|многоцентров|многие|множеств|\d{2,}\s+(клиент|центр|пациент|сотрудник))/;
var NONMED=/(не (является )?(медицинск|медизделие)|просто помощник|информационн|справочн|вспомогательн|не медизделие)/, MEDF=/(став[ия]т диагноз|диагностическ|назначает терапи|лечит|(проводит|подбира[а-яё]*|назнача[а-яё]*|предназначен[а-яё]* для) лечени)/, EXT=/(внешн[а-яё]* советник|совместител|консультант|частичн[а-яё]* занятост|по контракту)/;
var NEGW=/(^|[^а-яё])(не|нет|без|отсутству[а-яё]*|ни)([^а-яё]|$)/;
function stems(s){var m=s.toLowerCase().match(/[а-яё]{5,}/g)||[];return m.map(function(w){return w.slice(0,5);}).filter(function(w){return STOP.indexOf(w)<0;});}
var STOP=['котор','работ','компа','проек','готов','провод','имеет','были ','будет','можно','после'];
function nums(s){return (s.match(/\d+(?:[.,]\d+)?\s*[а-яё]{0,8}/g)||[]).map(function(x){var m=x.match(/^(\d+(?:[.,]\d+)?)\s*([а-яё]{0,8})/);return [m[1].replace(',','.'),m[2].slice(0,5)];});}
/*NV-TCHECK-RULES · слова-признаки для поиска противоречий (не публичный текст)*/var FINAL=/(закрыт|привлеч[её]н|получен[ыо]? полностью|подписан)/,COND=/(привязан|зависит|при условии|заблокирован|после прохождения|только после)/,MONEY=/(раунд|транш|инвест|финансир|\$|руб|млн)/;
var SCALE=/(масштаб|серийн|промышленн|партии? )/,SPROB=/(деградац|снижени|брак|не удал|проблем|выявил[аио]?)/,PILOTOK=/(пилотн|лаборатор|опытн)[а-яё]* [а-яё ]*(\d+\s*%|выход|стабильн|работает)/;
var RUNW=/(хватит до|хватает до|покроет|покрывает|до первых)\s+([а-яё ]{3,40})/,BUDG=/(стать[иья] бюджет|бюджет[а-яё]* раунда|бюджет:|расходы:)/;
/*END-NV-TCHECK-RULES*/
/* признак «финально» учитывает отрицание в 3 словах перед ним («не был закрыт» — не финально) */
function isFinal(l){var m=FINAL.exec(l);if(!m)return false;var pre=l.slice(Math.max(0,m.index-30),m.index);return !/(^|[^а-яё])(не|нет|без|ни)\s+([а-яё]+\s+){0,2}$/.test(pre);}
/* периоды (годы) предложения; числа сравниваются, только если периоды не заведомо разные */
function years(l){return (l.match(/(?:^|[^0-9])((?:19|20)\d\d)(?=\s*(?:год|г(?![а-яё])))/g)||[]).map(function(x){return x.replace(/\D/g,'');});}
function diffPeriod(la,lb){var ya=years(la),yb=years(lb);return ya.length>0&&yb.length>0&&!ya.some(function(y){return yb.indexOf(y)>=0;});}
function numsNoYear(s){return nums(s).filter(function(x){return !/^(?:19|20)\d\d$/.test(x[0])||!/^г/.test(x[1]);});}
/* тождество объекта: пара сравнивается, только если утверждения об одном и том же (общие слова, без служебных глаголов) */
var VERBG=['отвеч','указа','являе','содер','состо','имеет','входи','назна'];
function allStems(s){return (T(s).toLowerCase().match(/[а-яё]{4,}/g)||[]).map(function(w){return w.slice(0,5);});}
function sharedNG(la,lb){var a=allStems(la),b=allStems(lb);return a.filter(function(x,k){return b.indexOf(x)>=0&&a.indexOf(x)===k&&VERBG.indexOf(x)<0;});}
function topicStems(l){return (l.match(/[а-яё]{4,}/g)||[]).filter(function(w){return !ONE.test(w)&&!MANY.test(w);}).map(function(w){return w.slice(0,5);}).filter(function(x,k,a){return a.indexOf(x)===k;});}
function sameTopic(la,lb){var a=topicStems(la),b=topicStems(lb),d=a.filter(function(x){return b.indexOf(x)<0;}).length+b.filter(function(x){return a.indexOf(x)<0;}).length;return d<=1;}
var NONMEDS=/(не (является )?(медицинск|медизделие)|не медизделие)/,QUAL=/(перв|втор|трет|четвёрт|четверт|пят|нов|стар|друг|ин(ой|ая|ые|ое)|отдельн|прежн)[а-яё]*/g;
function qualDiff(la,lb){var a=(la.match(QUAL)||[]).map(function(w){return w.slice(0,4);}),b=(lb.match(QUAL)||[]).map(function(w){return w.slice(0,4);});return a.length>0&&b.length>0&&!a.some(function(x){return b.indexOf(x)>=0;});}
function qn(l){var w=l.match(/[а-яё]+/g)||[],o=[];w.forEach(function(x,i){if(ONE.test(x)||/^(нескольк|множеств|многи)/.test(x)){for(var k=1;k<=2;k++)if(w[i+k]&&w[i+k].length>=4)o.push(w[i+k].slice(0,5));}if(/^многоцентров/.test(x))o.push('центр');});return o;}
function qnShared(la,lb){var a=qn(la),b=qn(lb);return a.some(function(x){return b.indexOf(x)>=0;});}
function ownerOf(l){var m=l.match(/^(.*?)\s*принадлеж\S*\s+(.+?)[.!?…]*\s*$/);return m?[m[1].trim(),m[2].trim()]:null;}
function ownDiff(la,lb){var x=ownerOf(la),y=ownerOf(lb);return !!(x&&y&&x[0]&&x[0]===y[0]&&x[1]!==y[1]);}
/* медицинская функция: совпадение без отрицания в 3 словах перед ним */
function medF(l){var re=new RegExp(MEDF.source,'g'),m;while((m=re.exec(l))){var pre=l.slice(Math.max(0,m.index-30),m.index);if(!/(^|[^а-яё])(не|нет|без|ни)\s+([а-яё]+\s+){0,2}$/.test(pre))return true;}return false;}
function pairWhy(la,lb){
 if((NONMEDS.test(la)||sharedNG(la,lb).length)&&NONMED.test(la)&&medF(lb))return 'назначение: «не медицинское» ↔ медицинская функция';
 if(/штатн/.test(la)&&((sharedNG(la,lb).length&&(EXT.test(lb)||/внешн[а-яё]* советник/.test(lb)))||/(частичн[а-яё]* занятост|работает в другой)/.test(lb)))return 'штатный ↔ внешний или с частичной занятостью';
 if(isFinal(la)&&COND.test(lb)&&MONEY.test(la)&&MONEY.test(lb))return 'деньги «закрыты» ↔ поступление зависит от условия';
 if(PILOTOK.test(la)&&SCALE.test(lb)&&SPROB.test(lb))return 'результат на пилоте ↔ проблема при масштабе';
 var m=la.match(RUNW);if(m&&BUDG.test(lb)){var k=stems(m[2]).filter(function(x){return x.length>=5;});if(k.length&&!k.some(function(x){return new RegExp('(^|[^а-яё])'+x).test(lb);}))return 'срок денег «до '+m[2].trim()+'» ↔ в статьях бюджета этого нет';}
 return '';}
/* скорость: результаты чистых функций по одной строке запоминаются на время одного разбора (поведение то же) */
var _MC=[];function M(f){var c=new Map();_MC.push(c);return function(x){if(c.has(x))return c.get(x);var r=f(x);c.set(x,r);return r;};}
function kvm(l){return l.match(/([а-яё_]+\.[а-яё_]+):\s*([^.]*)/);}
stems=M(stems);allStems=M(allStems);topicStems=M(topicStems);years=M(years);nums=M(nums);numsNoYear=M(numsNoYear);qn=M(qn);medF=M(medF);ownerOf=M(ownerOf);kvm=M(kvm);var RFC=new Map();
function qualList(l){return (l.match(QUAL)||[]).map(function(w){return w.slice(0,4);});}
qualList=M(qualList);
function qualDiffF(a,b){return a.length>0&&b.length>0&&!a.some(function(x){return b.indexOf(x)>=0;});}
/* признаки предложения считаются один раз; пара проверяет только то, что может сработать (результат тот же, что при полном переборе) */
function feat(l){return {nonmed:NONMED.test(l),nonmeds:NONMEDS.test(l),medf:medF(l),shtat:/штатн/.test(l),ext:EXT.test(l),vnesh:/внешн[а-яё]* советник/.test(l),part:/(частичн[а-яё]* занятост|работает в другой)/.test(l),
 fin:isFinal(l),cond:COND.test(l),money:MONEY.test(l),pilot:PILOTOK.test(l),scale:SCALE.test(l),sprob:SPROB.test(l),runw:RUNW.test(l),budg:BUDG.test(l),
 one:ONE.test(l),many:MANY.test(l),neg:NEGW.test(l),kv:/([а-яё_]+\.[а-яё_]+):/.test(l),yr:years(l).length>0};}
function semMay(x,y){return (x.nonmed&&y.medf)||(x.shtat&&(y.ext||y.vnesh||y.part))||(x.fin&&y.cond&&x.money&&y.money)||(x.pilot&&y.scale&&y.sprob)||(x.runw&&y.budg);}
/* правило «по умолчанию уточните»: слова пары без единиц, чисел, календарных и количественных слов */
var SKIPW=['тысяч','рубле','рубль','рубля','долла','евро','году','года','годов','месяц','недел','дней','часов','проце','штук','грамм','килог','литр','минут','секун','милли','милл'];
function coreStems(l){return (l.match(/[а-яё]{4,}/g)||[]).filter(function(w){return !ONE.test(w)&&!MANY.test(w);}).map(function(w){return w.slice(0,5);}).filter(function(x,k,a){return a.indexOf(x)===k&&SKIPW.indexOf(x)<0;});}
coreStems=M(coreStems);
function sameWords(la,lb){var a=coreStems(la),b=coreStems(lb),sh=a.filter(function(x){return b.indexOf(x)>=0;}).length,d=a.length+b.length-2*sh;return sh>=1&&d<=1;}
function decide(la,lb,rf,code){var r=rf.reason||'';
 if(rf.verdict==='none')return code==='numeric'&&/^(Разные показатели|Разные объекты|Разный этап|Значения совпадают|Разные этапы)/.test(r)?'drop':'clarify';
 if(rf.verdict==='contradiction')return sameWords(la,lb)?'keep':'clarify';
 return 'clarify';}
function clarWhy(rf){var r=rf.reason||'';if(rf.verdict==='contradiction'||/без общего показателя|оставлено решение/.test(r))return 'Числа или количество различаются, но показатель, объект или этап названы не одними словами: уточните, об одном ли и том же речь.';return r;}
/* ТЗ PM 29.11, классы К1–К5: проверка по смыслу (понятия, знаки, числа), а не список готовых фраз. Результат — гипотеза для человека; отправку заявки не блокирует. */
/*NV-TCHECK-RULES: лексика правил противоречий К1–К5 (не публичный текст сайта)*/
var SEMF=/(планиру|будем(\s|$)|будет(\s|$)|после(\s|$)|собира|в планах|намерен|ожидаем|хотим|позже|в будущем|запланир|через\s+\S+\s+(месяц|год|недел))/i;
var SEMO=/(втор[а-яёa-z0-9_]+ продукт|друг[а-яёa-z0-9_]+ (продукт|разработк|проект)|следующ[а-яёa-z0-9_]+ (продукт|разработк)|отдельн[а-яёa-z0-9_]+ (продукт|разработк|проект)|нов[а-яёa-z0-9_]+ продукт)/i;
var K1E=/((^|[^а-яё])иде[яиюей]([^а-яё]|$)|на бумаге|концепц|прототипа нет|нет прототипа|без прототипа|не начинал|не начали|только начина|ранн[а-яёa-z0-9_]+ стади|пока нет (изделия|образца|продукта|прототипа))/i;
var K1L=/((закончил|завершил|прошли|провели)[а-яёa-z0-9_]*[^.;]{0,40}(клиническ|испытан)|клиническ[а-яёa-z0-9_]+ исследован[а-яёa-z0-9_]+[^.;]{0,20}(завершен|завершён|закончен|прошл)|зарегистрирован|серийн[а-яёa-z0-9_]+ (производств|выпуск)|выведен[а-яёa-z0-9_]* на рынок|продается|продаётся|продаем|продаём|(стоит|установлен[а-яёa-z0-9_]*|используется|работает)\s+в\s+\S+\s+клиник|внедр[её]н|коммерческ[а-яёa-z0-9_]+ (продаж|эксплуатац))/i;
var K1R=/(регистраци[а-яёa-z0-9_]+[^.;]{0,25}(через|в течение)\s+\S*\s*(месяц|недел)|выход[а-яёa-z0-9_]* на рынок[^.;]{0,25}(через|в течение)\s+\S*\s*(месяц|недел))/i;
var K3O=/((патент|прав[а-яёa-z0-9_]*|разработк[а-яёa-z0-9_]*)[^.;]{0,25}(наш[а-яёa-z0-9_]*|у нас|принадлежит нам|свободн[а-яёa-z0-9_]+)|мы (владеем|являемся (владельц|правообладател)))/i;
var K3F=/((патент|прав[а-яёa-z0-9_]*|разработк[а-яёa-z0-9_]*)[^.;]{0,30}(принадлежит?|у|переданы?|передан[а-яёa-z0-9_]*)\s*(университет[а-яёa-z0-9_]*|вуз[а-яёa-z0-9_]*|институт[а-яёa-z0-9_]*|партн[её]р[а-яёa-z0-9_]*|третьей|фонд[а-яёa-z0-9_]*|госкорпорац[а-яёa-z0-9_]*)|эксклюзив[а-яёa-z0-9_]* (передан|предоставлен)[а-яёa-z0-9_]*|лицензии нет|лицензи[а-яёa-z0-9_]+ (отсутствует|не получен)|права (переданы|проданы))/i;
var K3X=/(совместн|общее владени|общими правами|лицензия плюс|по лицензии|лицензиат)/i;
var K4P='(?:человек|сотрудник|инженер|разработчик|программист|врач|учен|учён|исследовател|специалист|аналитик|биолог|химик|дизайнер|участник|член)[а-яёa-z0-9_]*';
var K4W='(?:дв[аеуо][а-яё]*|тр[иё][а-яё]*|трех|трёх|четыр[а-яё]*|пят[а-яё]*|шест[а-яё]*|сем[а-яё]*|восьм[а-яё]*|девят[а-яё]*|десят[а-яё]*|[2-9]|\\d{2,})';
var K4S=new RegExp('((^|[^а-яё0-9])(один|одна|1)\\s+(?:[а-яё-]+\\s+)?'+K4P+'|(я|мы|нас)\\s+(?:[а-яё]+\\s+)?(один|одна|вдвоём)(?=\\s*(?:[.,;—-]|$)|\\s+'+K4P+')|(работаю|занимаюсь|делаю)\\s+(один|одна|сам|сама)|единственн[а-яё]+\\s+(?:[а-яё-]+\\s+)?'+K4P+'|(штат|команд)[а-яё]*\\s+(нулев|пуст)|в\\s+штате\\s+(?:нет|никого|ноль)|нет\\s+(?:штатных\\s+)?сотрудник|нулев[а-яё]+\\s+штат)','i');
var K4N=new RegExp('((^|[^а-яё0-9])'+K4W+'\\s+(?:[а-яё-]+\\s+)?'+K4P+'|(команд|штат)[а-яё]*\\s+(?:из\\s+|:\\s*|—\\s*)?'+K4W+'(?=[^а-яё0-9]|$))','i');
var K4X=/(ищем|набираем|планируем нанять|вакан|совместител|по совместительству|нужен|нужны)/i;
var K4L0=/(лаборатори[а-яёa-z0-9_]+ нет|нет (своей )?лаборатори|без (своей )?лаборатори)/i;
var K4L1=/(в своей лаборатори|в нашей лаборатори|наша лаборатори|у нас (есть )?лаборатори|в лаборатории (компании|проекта))/i;
var SMU='(млн|миллион[а-яёa-z0-9_]*|млрд|миллиард[а-яёa-z0-9_]*|тыс[а-яёa-z0-9_]*|к|k)\\.?';
var SMN=new RegExp('(\\d[\\d\\s]*(?:[.,]\\d+)?)\\s*'+SMU+'[^.;\\d]{0,25}?\\s+на\\s+(?:(\\d+)\\s*(месяц[а-яёa-z0-9_]*|мес\\.?|год[а-яёa-z0-9_]*|лет)|(год|полгода|квартал))','i');
var SMM=new RegExp('(\\d[\\d\\s]*(?:[.,]\\d+)?)\\s*'+SMU+'[^.;\\d]{0,25}?\\s+в\\s+месяц','i');
var SMD=/(запуск|выпуск|старт|релиз|выход на рынок|регистраци[а-яёa-z0-9_]+|первые продаж[а-яёa-z0-9_]+)([^.;]{0,40}?)\s(?:в|к|до|на)\s+(январ|феврал|март|апрел|ма[йяе]|июн|июл|август|сентябр|октябр|ноябр|декабр)[а-яёa-z0-9_]*\s+(20\d\d)/i;
var SMP=/(состоял|был[аио]?(\s|$)|прошёл|прошел|запустил|выпустил|уже(\s|$)|произошл|завершил)/i;
var SMON=['январ','феврал','март','апрел','ма','июн','июл','август','сентябр','октябр','ноябр','декабр'];
function mval(n,u){var x=parseFloat(String(n).replace(/\s/g,'').replace(',','.'));if(isNaN(x))return null;u=(u||'').toLowerCase();if(/^(млн|миллион)/.test(u))x*=1e6;else if(/^(млрд|миллиард)/.test(u))x*=1e9;else if(/^(тыс|к|k)/.test(u))x*=1e3;return x;}
function curr(t){return /(\$|долл|usd)/i.test(t)?'usd':/(евро|€|eur)/i.test(t)?'eur':/(руб|₽|rub)/i.test(t)?'rub':'';}
/*END-NV-TCHECK-RULES*/
/* ТЗ PM 29.11 (дополнение), классы К6–К8: условия↔свойства, способ работы, ограничения↔целевая группа. Общие правила по понятиям; результат — гипотеза для человека, отправку не блокирует. */
/*NV-TCHECK-RULES: лексика правил противоречий К6–К8 (не публичный текст сайта)*/
var G6=/(планиру|цел[ьиюе]|добить|добива|стремим|хотим|в планах|намерен|пока не|не удалось|не получается|работаем над тем)/i;
var HY7=/(гибрид|оба режима|два режима|режим[а-я]*\s+(онлайн|офлайн|по выбору)|при наличии (сети|интернет)|при появлении (сети|интернет)|синхронизир[а-я]+\s+(при|после)|опционально|по желанию|по выбору)/i;
var V8=/(верси[яиюй]|модификаци|линейк|отдельн[а-я]+ (модел|продукт)|модел[ьи] для)/i;
var RT6=/(комнатн[а-я]+\s+температур|без\s+(холодильник|холодов[а-я]+ цеп))/i;
var LV6=/(жив[а-я]+\s+(клет|культур|бактер|ткан|штамм|вакцин|микроорганизм)|жизнеспособн)/i;
var NF6=/без\s+(заморозк|замораживани|охлажд|криоконсерв|холодильник)/i;
var LD6=/(год|лет\b|месяц|мес\.|недел|длительн|долг)/i;
var CD6=/(только|обязательно|требует|нужн[а-я]*|необходим[а-я]*|хранит[а-я]*)[^.;]{0,25}(при\s+[-−–]\s*\d+|в\s+(холодильник|морозильник)|заморозк|охлажд[а-я]+|холодов[а-я]+ цеп)/i;
var NR6=/(не\s+(допуска|предусмотрен|рекомендуется|подлежит)|нельзя|запрещен|исключен)/i;
var NC6=/(без\s+(заморозк|охлажд|холод)|не\s+(требует|нужн))/i;
var SU6=/одноразов|однократн[а-я]+\s+(использован|применен)|не подлежит повторн/i;
var RU6=/(многоразов|многократн|повторно использу|повторное использован)/i;
var LC7=/((данные|информаци[а-я]*|результат[а-я]*|снимк[а-я]*|записи)[^.;]{0,25}(не\s+(покидают|уходят|передаются|выходят|отправляются|попадают)|остаются\s+(на|в)\s+(устройств|телефон|компьютер|локальн)|хранятся\s+(только\s+)?(локально|на устройстве))|полностью локальн)/i;
var CL7=/(на\s+(нашем|облачном|удал[её]нном|внешнем)\s+сервер|в\s+облак|на\s+сервер[еа]|отправляются\s+(на|в)\s+(сервер|облак)|передаются\s+(на|в)\s+(сервер|облак)|облачн[а-я]+\s+(обработк|расч|анализ))/i;
var OF7=/(без\s+(доступа к\s+)?интернет|без подключения|офлайн|offline|работает автономно|автономн[а-я]+ работ)/i;
var ON7=/((требует|нужен|нужна|необходим[а-я]*)[^.;]{0,30}(постоянн|онлайн|интернет|вход[^.;]{0,20}(учётн|учетн|аккаунт))|вход[^.;]{0,30}(учётн|учетн|аккаунт)[^.;]{0,20}онлайн|онлайн[^.;]{0,20}(аккаунт|учётн|учетн|авториз)|постоянн[а-я]+\s+(подключен|соединен))/i;
var NO7=/не\s+(требует|нужен|нужна|необходим)/i;
var RA8=/(противопоказан[а-я]*|не\s+(?:предназначен[а-я]*|рекомендован[а-я]*|применя[а-я]+|использу[а-я]+|допускается|разрешен[а-я]*|подходит)|нельзя|запрещен[а-я]*)[^.;]{0,40}?(дет[а-я]*|ребёнк[а-я]*|ребенк[а-я]*|подростк[а-я]*|несовершеннолетн[а-я]*|пациент[а-я]*)\s*(до|младше|моложе)\s*(\d+)\s*(лет|года|год|мес[а-я.]*)?/i;
var TA8=/(педиатри[а-я]*|дет[а-я]+|ребёнк[а-я]*|ребенк[а-я]*|подростк[а-я]*|школьник[а-я]*|пациент[а-я]*|пользовател[а-я]*|аудитори[а-я]*|рынок)[^.;]{0,20}?\s*от\s*(\d+)\s*(лет|года|год|мес[а-я.]*)/i;
var TI8=/(новорожд|младенц|грудн[а-я]+ возраст|дошкольн)/i;
var TC8=/(для|основн|целев|рынок|аудитори|ориентирован|предназначен)/i;
var TN8=/(кроме|исключая|не\s+для|без\s+(дет|пациент))/i;
var PR8=/((только|исключительно|лишь)\s+(для\s+)?(врач|специалист|медицинск[а-я]+\s+(персонал|работник)|медперсонал|профессионал|клиницист|клиник)|(применя[а-я]+|использу[а-я]+|назначает[а-я]*)\s+(только|исключительно)\s+(врач|специалист|медперсонал|медицинск))/i;
var DR8=/((прода[ёе]м|продаж[а-я]*|продаютс[а-я]*|реализу[а-я]+|поставля[а-я]+|продвига[а-я]+|доступен|доступна)[^.;]{0,40}(пациент[а-я]*|потребител[а-я]*|физическ[а-я]+ лиц|населени[а-я]*|розниц[а-я]*|аптек[а-я]*|без рецепт[а-я]*)|b2c)/i;
var ND8=/(не\s+(прода[ёе]м|продаютс[а-я]*|реализу[а-я]+|поставля[а-я]+)|через\s+(врач|клиник|назначен)|по\s+(назначени|рецепт)|только\s+(врач|клиник)|(пациент|потребител)[а-я]*\s+не\s)/i;
var W6='Условия и свойства: заявленное свойство не сочетается с названными условиями',W7='Способ работы: требования к работе продукта исключают друг друга',W8='Ограничение и целевая группа: названная группа попадает под ограничение применения';
/*END-NV-TCHECK-RULES*/
/* Тексты подсказок о противоречиях: RU — как в правилах; EN/DE — перевод по языку страницы. Цитаты пользователя не переводятся. */
var ILG=(document.documentElement&&document.documentElement.lang||'ru').slice(0,2);
var IT={en:{h:'Possible contradictions (hypothesis: check against documents)',said:'Here it says: “',but:'”, and here: “',ask:'”. Please clarify.',note:'This is only a hint; it does not stop you from sending the application.',ok:'All correct',ch:'Clarify (a question about the text, not a finding of contradiction)',today:'Today ',pass:'Passport: stage “',fc:'Statements found',fr:'Rights found',fa:'Participants found',fd:'Data found',ff:'Market figures found',ow:'words only',fo:'owner',nd:'no document',ns:'no bottom-up calculation'},
de:{h:'Mögliche Widersprüche (Hypothese: anhand der Unterlagen prüfen)',said:'Hier steht: „',but:'“, und hier: „',ask:'“. Bitte klären.',note:'Das ist nur ein Hinweis; er hindert Sie nicht daran, die Bewerbung zu senden.',ok:'Alles stimmt',ch:'Bitte klären (eine Frage zum Text, keine Feststellung eines Widerspruchs)',today:'Heute ',pass:'Projektpass: Stufe „',fc:'Gefundene Aussagen',fr:'Gefundene Rechte',fa:'Gefundene Beteiligte',fd:'Gefundene Daten',ff:'Gefundene Marktzahlen',ow:'nur Aussage',fo:'Inhaber',nd:'kein Dokument',ns:'keine Bottom-up-Rechnung'}};
var IW=[
['^Стадия: проект назван и ранним, и поздним','Stage: the project is described as both early and late','Stufe: Das Projekt wird als früh und als spät beschrieben'],
['^Деньги и сроки: сумма не сходится','Money and timing: the amount does not match the monthly spending','Geld und Fristen: Die Summe passt nicht zu den Monatsausgaben'],
['^Деньги и сроки: срок уже в прошлом','Money and timing: the date is already in the past but is stated as future','Geld und Fristen: Der Termin liegt in der Vergangenheit, wird aber als Zukunft genannt'],
['^Права: сказано по-разному','Rights: it is stated differently who owns the result','Rechte: Es wird unterschiedlich angegeben, wem das Ergebnis gehört'],
['^Команда: числа не сходятся','Team: the numbers do not match','Team: Die Zahlen passen nicht zusammen'],
['^Ресурсы: лаборатория','Resources: the laboratory is stated both as absent and as present','Ressourcen: Das Labor wird als nicht vorhanden und als vorhanden genannt'],
['^Заявка и паспорт: стадия','Application and passport: the stage does not match','Bewerbung und Projektpass: Die Stufe stimmt nicht überein'],
['^Условия и свойства','Conditions and properties: the stated property is not compatible with the stated conditions','Bedingungen und Eigenschaften: Die genannte Eigenschaft passt nicht zu den genannten Bedingungen'],
['^Способ работы','Mode of operation: the requirements for how the product works exclude each other','Funktionsweise: Die Anforderungen an den Betrieb des Produkts schließen sich aus'],
['^Ограничение и целевая группа','Restriction and target group: the named group falls under a stated restriction on use','Einschränkung und Zielgruppe: Die genannte Gruppe fällt unter eine genannte Anwendungseinschränkung'],
['^назначение: «не медицинское»','purpose: “non-medical” vs. a medical function','Zweck: „nicht medizinisch“ vs. medizinische Funktion'],
['^штатный ↔ внешний','permanent staff vs. external or part-time','festangestellt vs. extern oder in Teilzeit'],
['^деньги «закрыты»','money “secured” vs. receipt depends on a condition','Geld „gesichert“ vs. Eingang hängt von einer Bedingung ab'],
['^результат на пилоте','pilot result vs. problem at scale','Pilotergebnis vs. Problem bei Skalierung'],
['^один ↔ несколько','one vs. several','eins vs. mehrere'],
['^принадлежность:','ownership: the same object belongs to different owners','Zugehörigkeit: dasselbe Objekt gehört verschiedenen Eigentümern'],
['^есть ↔ нет','present vs. absent','vorhanden vs. nicht vorhanden'],
['^одно поле «(.*)», разные значения','one field “%1”, different values','ein Feld „%1“, verschiedene Werte'],
['^разные числа при «(.*)»: (.*)','different numbers for “%1”: %2','verschiedene Zahlen bei „%1“: %2'],
['^срок денег «до (.*)» ↔','money runway “until %1” vs. this is not in the budget lines','Geldreichweite „bis %1“ vs. im Budget nicht enthalten'],
['^Числа или количество различаются','The numbers or counts differ, but the indicator, object or stage are not named in the same words: please clarify whether it is the same thing.','Die Zahlen oder Mengen unterscheiden sich, aber Kennzahl, Objekt oder Stufe sind nicht mit denselben Worten genannt: Bitte klären Sie, ob es um dasselbe geht.'],
['^Числа разные, но показатель не назван','The numbers differ but the indicator is not named: say what exactly is measured.','Die Zahlen unterscheiden sich, aber die Kennzahl ist nicht genannt: Bitte angeben, was gemessen wird.'],
['^Этап или период назван только в одном','The stage or period is named in only one of the statements: please clarify.','Stufe oder Zeitraum ist nur in einer der Aussagen genannt: Bitte klären.'],
['^Этап назван только в одном','The stage is named in only one statement: “one” and “several” may refer to different stages.','Die Stufe ist nur in einer Aussage genannt: „eins“ und „mehrere“ können sich auf verschiedene Stufen beziehen.'],
['^Разные единицы измерения','Different units of measurement: convert to one.','Unterschiedliche Maßeinheiten: bitte auf eine vereinheitlichen.'],
['^Слово «стоимость»','“Cost” can mean price or cost of production: specify the indicator.','„Kosten“ kann Preis oder Selbstkosten bedeuten: Bitte die Kennzahl angeben.'],
['^Показатели совпадают лишь частично','The indicators only partly match: please clarify.','Die Kennzahlen stimmen nur teilweise überein: Bitte klären.'],
['^Объект назван только в одном','The object is named in only one statement: please clarify.','Das Objekt ist nur in einer Aussage genannt: Bitte klären.'],
['^Фрагмент длиннее','The fragment is too long: split it into separate statements.','Das Fragment ist zu lang: Bitte in einzelne Aussagen aufteilen.'],
['^Одно и несколько названы','“One” and “several” are used in closely related statements: please clarify whether it is the same thing.','„Eins“ und „mehrere“ stehen in thematisch nahen Aussagen: Bitte klären, ob es um dasselbe geht.'],
['^Одно и то же утверждение \\(окружение','The same statement (same context and stage) but different values: $v','Dieselbe Aussage (gleicher Kontext und gleiche Stufe), aber verschiedene Werte: $v'],
['^Один показатель, один объект и этап, но разные значения','One indicator, one object and stage, but different values: $v','Eine Kennzahl, ein Objekt und eine Stufe, aber verschiedene Werte: $v'],
['^Один и тот же объект \\((.*)\\) назван','The same object (%1) is called both single and multiple at one stage.','Dasselbe Objekt (%1) wird auf derselben Stufe als einzeln und als mehrfach bezeichnet.'],
['^Одно и то же утверждение с отрицанием','The same statement with and without negation.','Dieselbe Aussage mit und ohne Verneinung.']];
function tw(w){if(ILG!=='en'&&ILG!=='de')return w;var i=ILG==='en'?1:2;for(var k=0;k<IW.length;k++){var re=new RegExp(IW[k][0]);if(re.test(w)){var o=IW[k][i];if(o.indexOf('$v')>=0){var m=w.match(/:\s*(.*?)\.?$/);return o.replace('$v',m?m[1].replace(/\sи\s/,ILG==='en'?' and ':' und '):'');}return w.replace(new RegExp(IW[k][0]+'[\\s\\S]*'),function(){var g=arguments;return o.replace(/%(\d)/g,function(q,n){return g[n]||'';});});}}return w;}
function tq(q){if(ILG!=='en'&&ILG!=='de')return q;var d=IT[ILG];if(q.indexOf('Сегодня ')===0)return d.today+q.slice(8);if(q.indexOf('Паспорт: стадия «')===0)return d.pass+q.slice(17).replace(/»\s*$/,ILG==='en'?'”':'“');return q;}
function ageYears(n,u){var x=parseFloat(n);return /^мес/i.test(u||'')?x/12:x;}
function multiUse(t){var re=/(использу|применя|эксплуатир)[а-я]*[^.;]{0,30}?(^|\s)(в\s+)?(\d+)\s*раз/gi,m;while((m=re.exec(t))){if(!m[3]&&parseInt(m[4],10)>=2)return true;}return false;}
function clausesOf(s){return s.replace(/(\d),(\d)/g,function(m,a,b){return a+'.'+b;}).split(/\s*[,;:]\s*|\s+(?:и|но|а|однако|хотя|при этом|причём|причем)\s+/i).map(function(x){return x.replace(/^\s+|\s+$/g,'');}).filter(function(x){return x.length>=6;});}
function sem678(S,add){
 var U=[],all=S.join(' ');S.forEach(function(s){clausesOf(s).forEach(function(c){if(U.length<80)U.push(c);});});
 var fired={},hyb=HY7.test(all),ver=V8.test(all);
 function hit(k,w,x,y){if(fired[k])return;fired[k]=1;add(w,x,y);}
 for(var i=0;i<U.length;i++)for(var j=0;j<U.length;j++){if(i===j)continue;var x=U[i],y=U[j];
  if(!G6.test(x)&&!G6.test(y)){
   if(RT6.test(x)&&!NC6.test(x)&&((LV6.test(y)&&NF6.test(y)&&LD6.test(y))||(CD6.test(y)&&!NC6.test(y)&&!RT6.test(y))))hit('k6a',W6,x,y);
   if(SU6.test(x)&&!/не\s+одноразов/i.test(x)&&!/не\s+(стерилизу|использу)/i.test(y)&&!NR6.test(y)&&(RU6.test(y)||multiUse(y)))hit('k6b',W6,x,y);
   if(!hyb){
    if(LC7.test(x)&&CL7.test(y)&&!LC7.test(y))hit('k7a',W7,x,y);
    if(OF7.test(x)&&ON7.test(y)&&!NO7.test(y)&&!OF7.test(y))hit('k7b',W7,x,y);}}
  if(!ver){
   var r=RA8.exec(x);if(r){var lim=ageYears(r[4],r[5]),t=TA8.exec(y);
    if(!RA8.test(y)&&!TN8.test(y)){
     if(t&&ageYears(t[2],t[3])<lim)hit('k8a',W8,x,y);
     else if(!t&&TI8.test(y)&&TC8.test(y)&&lim>=1)hit('k8a',W8,x,y);}}
   if(PR8.test(x)&&!/не\s+только/i.test(x)&&DR8.test(y)&&!ND8.test(y)&&!PR8.test(y))hit('k8b',W8,x,y);}}
}
function inRange(t,m){return /[–—-]\s*$/.test(t.slice(0,m.index))||/^\s*[–—-]\s*\d/.test(t.slice(m.index+m[0].length));}
var STG={'Идея':'e','Исследование':'e','Прототип':'m','Доклиника':'m','Клиническая стадия':'l','Есть продажи':'l'};
function semantic(text,out,pass){
 var S=sentences(text),n=S.length,seen={};
 function add(why,a,b){if(out.contra.length>=8)return;var k=why+'\u0001'+a+'\u0001'+b;if(seen[k])return;seen[k]=1;
  if(out.contra.some(function(o){return (o.a===cut(a,140)&&o.b===cut(b,140))||(o.a===cut(b,140)&&o.b===cut(a,140));}))return;out.contra.push({a:cut(a,140),b:cut(b,140),why:why});}
 var W1='Стадия: проект назван и ранним, и поздним',W2a='Деньги и сроки: сумма не сходится с расходом по месяцам',W2b='Деньги и сроки: срок уже в прошлом, а сказано как о будущем',W3='Права: сказано по-разному, кому принадлежит результат',W4a='Команда: числа не сходятся',W4b='Ресурсы: лаборатория названа и нет, и есть',W5='Заявка и паспорт: стадия не совпадает';
 for(var i=0;i<n;i++)for(var j=i+1;j<n;j++){var a=S[i],b=S[j];
  var ea=K1E.test(a)&&!SEMF.test(a)&&!SEMO.test(a),eb=K1E.test(b)&&!SEMF.test(b)&&!SEMO.test(b),la=K1L.test(a)&&!SEMF.test(a)&&!SEMO.test(a),lb=K1L.test(b)&&!SEMF.test(b)&&!SEMO.test(b);
  if((ea&&lb&&!(K1E.test(b)&&!la))||(eb&&la))add(W1,ea&&lb?a:b,ea&&lb?b:a);
  if(!K3X.test(a)&&!K3X.test(b)&&((K3O.test(a)&&K3F.test(b))||(K3F.test(a)&&K3O.test(b))))add(W3,a,b);
  if(!K4X.test(a)&&!K4X.test(b)&&((K4S.test(a)&&K4N.test(b))||(K4N.test(a)&&K4S.test(b))))add(W4a,a,b);
  if(!SEMF.test(a)&&!SEMF.test(b)&&((K4L0.test(a)&&K4L1.test(b))||(K4L1.test(a)&&K4L0.test(b))))add(W4b,a,b);}
 for(var s3=0;s3<n;s3++){var t3=S[s3].toLowerCase();if(NONMEDS.test(t3)&&medF(t3)){var ca=S[s3],cb=S[s3];clausesOf(S[s3]).forEach(function(c){var cl=c.toLowerCase();if(NONMEDS.test(cl))ca=c;if(medF(cl))cb=c;});add('назначение: «не медицинское» ↔ медицинская функция',ca,cb);}}
 var mn=SMN.exec(text),mm=SMM.exec(text);
 if(mn&&/в\s+месяц/i.test(mn[0]))mn=null;
 if(mn&&mm&&!inRange(text,mn)&&!inRange(text,mm)){var c1=curr(mn[0]),c2=curr(mm[0]);
  if(!(c1&&c2&&c1!==c2)){var need=mval(mn[1],mn[2]),mon=mval(mm[1],mm[2]),k=mn[4]&&/^(год|лет)/.test(mn[4].toLowerCase())?12:1,mths=mn[3]?parseFloat(mn[3])*k:({'год':12,'полгода':6,'квартал':3})[mn[5].toLowerCase()];
   if(need&&mon&&mths){var tot=mon*mths;if(Math.abs(need-tot)/Math.max(need,tot)>0.25)add(W2a,mn[0],mm[0]);}}}
 for(var q=0;q<n;q++){var md=SMD.exec(S[q]);if(md&&!SMP.test(S[q])){var mi=-1;SMON.forEach(function(x,ix){if(md[3].toLowerCase().indexOf(x)===0)mi=ix;});var now=new Date(),yr=parseInt(md[4],10);
   if(mi>=0&&(yr<now.getFullYear()||(yr===now.getFullYear()&&mi<now.getMonth())))add(W2b,S[q],'Сегодня '+('0'+now.getDate()).slice(-2)+'.'+('0'+(now.getMonth()+1)).slice(-2)+'.'+now.getFullYear());}}
 var ps=pass&&pass.grant&&pass.grant.stage,pc=STG[ps];
 if(pc){for(var r=0;r<n;r++){var s2=S[r],early=K1E.test(s2)&&!SEMF.test(s2)&&!SEMO.test(s2),late=(K1L.test(s2)&&!SEMF.test(s2)&&!SEMO.test(s2))||K1R.test(s2);
   if((pc==='e'&&late)||(pc==='l'&&early)||(pc==='m'&&K1R.test(s2)))add(W5,s2,'Паспорт: стадия «'+ps+'»');}}
 try{sem678(S,add);}catch(e){}
}
function contradictions(text){
 _MC.forEach(function(c){c.clear();});RFC.clear();
 var S=sentences(text),n=S.length,out=[],clar=[];
 var L=S.map(function(x){return x.toLowerCase();}),ST=S.map(stems),SS=ST.map(function(a){var o={};a.forEach(function(x){o[x]=1;});return o;}),F=L.map(feat);
 outer: for(var i=0;i<n;i++)for(var j=i+1;j<n;j++){
  if(out.length>=8&&clar.length>=8)break outer;
  var a=S[i],b=S[j],la=L[i],lb=L[j],fa_=F[i],fb_=F[j],why='',code='';
  /* правила по смыслу без общих слов (обычный текст без ключей; результат — гипотеза для проверки человеком) */
  if(semMay(fa_,fb_)||semMay(fb_,fa_)){var sem=pairWhy(la,lb)||pairWhy(lb,la);if(sem){if(out.length<8&&!out.some(function(o){return o.why===sem;}))out.push({a:cut(a,140),b:cut(b,140),why:sem});continue;}}
  var sa=ST[i],sbs=SS[j],shn=0,seen={};for(var k=0;k<sa.length;k++){var x=sa[k];if(sbs[x]&&!seen[x]){seen[x]=1;shn++;}}
  if(shn<1&&!(fa_.kv&&fb_.kv))continue;
  var fa=fa_.kv?kvm(la):null,fb=fb_.kv?kvm(lb):null;
  if(fa&&fb&&fa[1]===fb[1]&&fa[2].trim()!==fb[2].trim()){why='одно поле «'+fa[1]+'», разные значения';}
  else if(((fa_.nonmed&&fb_.medf)||(fa_.medf&&fb_.nonmed))&&((fa_.nonmeds||fb_.nonmeds)||sharedNG(la,lb).length))why='назначение: «не медицинское» ↔ медицинская функция';
  else if(((fa_.shtat&&fb_.ext)||(fa_.ext&&fb_.shtat))&&sharedNG(la,lb).length)why='штатный ↔ внешний или по совместительству';
  else if(((fa_.one&&fb_.many)||(fa_.many&&fb_.one))&&(sameTopic(la,lb)||qnShared(la,lb))){why='один ↔ несколько';code='one_many';}
  else if(ownDiff(la,lb))why='принадлежность: один и тот же объект у разных владельцев';
  else if(fa_.neg!==fb_.neg&&shn>=2)why='есть ↔ нет';
  else if(!diffPeriod(la,lb)&&!qualDiffF(qualList(la),qualList(lb))){var na=numsNoYear(la),nb=numsNoYear(lb);na.forEach(function(x){nb.forEach(function(y){if(x[1]&&x[1]===y[1]&&x[0]!==y[0])why='разные числа при «'+x[1]+'…»: '+x[0]+' ↔ '+y[0];});});if(why)code='numeric';}
  if(!why){if(((fa_.one&&fb_.many)||(fa_.many&&fb_.one))&&shn>=2&&clar.length<8&&!clar.some(function(o){return o.a===cut(a,140)&&o.b===cut(b,140);}))clar.push({a:cut(a,140),b:cut(b,140),why:'Одно и несколько названы в близких по теме фразах: уточните, об одном ли и том же речь.'});continue;}
  if(!code&&out.length>=8)continue;
  /* фильтр только после срабатывания ветки «числа» или «один ↔ несколько»: none — снять, clarify — «уточните», contradiction — оставить.
     Снимаем только при явном различии (другой показатель, объект, этап, равные значения); нет данных для сравнения или год назван лишь в одном утверждении о числе (без порядковых слов) — остаётся прежнее решение. */
  if(code){var rk=a+'\u0001'+b+'\u0001'+code,rf=RFC.has(rk)?RFC.get(rk):NVREF.refine(a,b,code);RFC.set(rk,rf);
   var dv=decide(la,lb,rf,code);
   if(dv==='drop')continue;
   if(dv==='clarify'){if(clar.length<8&&!clar.some(function(o){return o.a===cut(a,140)&&o.b===cut(b,140);}))clar.push({a:cut(a,140),b:cut(b,140),why:clarWhy(rf)});continue;}}
  if(out.length<8)out.push({a:cut(a,140),b:cut(b,140),why:why});}
 out.clar=clar;return out;}

/* ГЛАВНАЯ ФУНКЦИЯ: текст → предложения для паспорта + «не найдено» */
function analyze(text){
 var S=sentences(text),out={contra:[],clarify:[],claims:[],rights:[],exp:[],actors:[],fin:[],data:[],reg:{},grant:{},kill:{},missing:[],notes:[]};
 var seen={};
 function addClaim(s){var k=s.toLowerCase();if(seen[k])return;seen[k]=1;out.claims.push({t:cut(s,220),src:'только слова',doc:'',ind:'нет',who:''});}
 S.forEach(function(s){var L=s.toLowerCase();
  var assertive=R.num.test(L)||R.cmp.test(L)||R.perf.test(L)||R.market.test(L)||R.payer.test(L)||R.pilot.test(L)||R.patent.test(L)||R.reg.test(L)||R.docw.test(L);
  if(assertive){if(out.claims.length<14)addClaim(s);else out._over=(out._over||0)+1;}
  if(R.patent.test(L)||R.code.test(L)||R.dat.test(L)&&/(прав|принадлеж|владе|передан)/.test(L)||/регистрационн[а-яё]* удостоверени/.test(L)||/товарн[а-яё]* знак/.test(L)){
   var a=R.patent.test(L)?(/ноу-хау/.test(L)?'ноу-хау':'патент или заявка'):/регистрационн[а-яё]* удостоверени/.test(L)?'регистрационное удостоверение':/товарн[а-яё]* знак/.test(L)?'товарный знак':R.code.test(L)?'код ПО':'данные';
   var o=R.owner_uni.test(L)?'вуз или институт':R.owner_pers.test(L)?'сотрудник лично':R.owner_co.test(L)?'юрлицо проекта':'неизвестно';
   if(!out.rights.some(function(r){return r.a===a&&r.o===o;}))out.rights.push({a:a,o:o,d:'нет'});}
  if(R.dat.test(L)&&(R.pd.test(L)||R.train.test(L)||R.test.test(L)||R.abroad.test(L)||R.inrf.test(L))&&out.data.length<5){
   var u=R.train.test(L)&&R.test.test(L)?'обучение и проверка':R.train.test(L)?'обучение':R.test.test(L)?'проверка':'обучение';
   out.data.push({n:cut(s,90),src:'',r:R.consent.test(L)?'согласие или договор есть':'нет документа',pd:R.pd.test(L)?'да':'нет',st:R.abroad.test(L)?'вне РФ':R.inrf.test(L)?'в РФ':'неизвестно',dp:/обезличен/.test(L)?'да':'нет',u:u});}
  var kinds=[];if(R.clinic.test(L)||R.pilot.test(L))kinds.push('клиника-площадка');if(R.payer.test(L))kinds.push('покупатель');if(R.mfg.test(L))kinds.push('производитель');if(R.lic.test(L)&&posHit(L,R.lic))kinds.push('лицензиат');if(R.grant.test(L))kinds.push('грантовый оператор');
  kinds.forEach(function(k){if(!out.actors.some(function(a){return a.k===k;}))out.actors.push({k:k,n:'',why:cut(s,120),s:'',due:'',ans:'нет ответа'});});
  if(R.market.test(L)&&R.num.test(L)&&out.fin.length<3)out.fin.push({p:cut(s,120),b:'',w:'',src:'НЕТ ДАННЫХ'});
  if(!out.kill.pain&&R.pain.test(L))out.kill.pain=cut(s,160);
 });
 /* не обрезать молча */
 if(out._over)out.notes.push('Найдено больше утверждений, чем помещается в разбор: предложены первые 14, ещё '+out._over+' — внесите вручную в раздел 1.');
 if(T(text).length>NVREF.MAX_TEXT_CHARS){out.contra=[];out.clarify=[];out.too_long=1;out.notes.push(NVREF.TOO_LONG_TEXT);}
 else{var cr=contradictions(text);out.clarify=cr.clar||[];out.contra=cr.slice();try{semantic(text,out,P&&P.get?P.get():null);}catch(e){}}
 var all=T(text).toLowerCase();
 // регуляторика: поля заполняем только тем, что названо в тексте
 if(/(диагностик)/.test(all))out.reg.p='диагностика';else if(/(лечени|терапи)/.test(all))out.reg.p='лечение';else if(/(мониторинг)/.test(all))out.reg.p='мониторинг';else if(/(профилактик|реабилитац)/.test(all))out.reg.p='профилактика или реабилитация';
 if(R.sw.test(all))out.reg.sw='да';if(R.body.test(all))out.reg.body='имплантируемый';else if(R.short.test(all))out.reg.body='кратковременный';if(R.drug.test(all)&&!R.sw.test(all))out.reg.drug='да';if(R.pd.test(all))out.reg.pd='да';
 var stg=[['продаж','Есть продажи'],['клиническ[а-яё]* (исследован|испытан|стад)','Клиническая стадия'],['доклиник','Доклиника'],['прототип','Прототип'],['(исследован|лаборатор)','Исследование'],['(идея|концепц)','Идея']];
 for(var i=0;i<stg.length;i++){if(new RegExp(stg[i][0]).test(all)){out.grant.stage=stg[i][1];break;}}
 if(/(гипотез|не имеет аналог|нужна проверка)/.test(all)===false&&out.claims.length)out.kill.q='';
 // ПРОБЕЛЫ: что в тексте не найдено (это и есть главный результат разбора)
 if(!posHit(all,R.payer))out.missing.push('Платящий не назван или нет письма, договора, оплаты — путь к первому покупателю не подтверждён.');
  else if(!posHit(all,R.docw))out.missing.push('Платящий назван, но нет письма, договора или оплаты — путь к первому покупателю не подтверждён.');
 if(!R.reg.test(all))out.missing.push('Нет регуляторной позиции: не сказано, медицинское ли это изделие и кто это подтвердил.');
 if(!(R.patent.test(all)||R.owner_co.test(all)||R.owner_uni.test(all)))out.missing.push('Не сказано, кому принадлежат права на код, данные и патент.');
 if(!(R.test.test(all)&&/(независим|внешн|другой клиник|сторонн)/.test(all)))out.missing.push('Нет проверки на независимых данных: не сказано, чем проверка отличается от обучения.');
 if(!/(контрольн[а-яё]* точк|веха|через \d+ месяц|за \d+ месяц|к \d{1,2}\.\d{1,2}\.\d{4})/.test(all))out.missing.push('Не названа контрольная точка: что измеримо докажете за следующие 12 месяцев.');
 if(R.market.test(all)&&!/(снизу|покупател[а-яё]* [а-яё]* единиц|на одного покупател)/.test(all))out.notes.push('Рынок назван, но расчёта «снизу вверх» нет — цифра остаётся заявлением.');
 if(R.pd.test(all)&&!R.consent.test(all))out.notes.push('Есть данные пациентов, а права на их использование не названы.');
 if(R.abroad.test(all))out.notes.push('Упомянуто хранение вне РФ: для персональных медицинских данных нужна проверка специалистом.');
 if(R.train.test(all)&&R.test.test(all)&&!/(другой|независим|внешн)/.test(all))out.notes.push('Обучение и проверка упомянуты рядом без указания, что данные разные.');
 if(R.clin.test(all)&&R.sw.test(all)&&!R.reg.test(all))out.notes.push('Программа с клиническим применением без слов о регистрации: вопрос о статусе медицинского изделия остаётся открытым.');
 return out;}
function merge(st,a){var add=0;
 function dup(arr,key,v){return arr.some(function(r){return T(r[key]).toLowerCase()===T(v).toLowerCase();});}
 a.claims.forEach(function(c){if(!dup(st.claims,'t',c.t)){st.claims.push(c);add++;}});
 a.rights.forEach(function(r){if(!st.rights.some(function(x){return x.a===r.a&&x.o===r.o;})){st.rights.push(r);add++;}});
 a.data.forEach(function(r){if(!dup(st.data,'n',r.n)){st.data.push(r);add++;}});
 a.actors.forEach(function(r){if(!st.actors.some(function(x){return x.k===r.k&&!x.n&&!x.s;})&&!st.actors.some(function(x){return x.k===r.k&&x.why===r.why;})){st.actors.push(r);add++;}});
 a.fin.forEach(function(r){if(!dup(st.fin,'p',r.p)){st.fin.push(r);add++;}});
 // для первых утверждений с числом или сравнением — заготовка эксперимента: критерий человек пишет сам
 a.claims.filter(function(c){return R.num.test(c.t.toLowerCase())||R.cmp.test(c.t.toLowerCase());}).slice(0,3).forEach(function(c){if(!dup(st.exp,'h',c.t)){st.exp.push({h:c.t,x:'',c:'',np:'',cost:'НЕТ ДАННЫХ',due:'',ind:'нет',r:'нет результата'});add++;}});
 a.contra.forEach(function(c){var h='Возможное противоречие ('+c.why+'): «'+c.a+'» ↔ «'+c.b+'»';if(!dup(st.exp,'h',h)){st.exp.push({h:h,x:'Запросить первичный документ по каждому из двух утверждений',c:'',np:'',cost:'НЕТ ДАННЫХ',due:'',ind:'нет',r:'нет результата'});add++;}});
 (a.clarify||[]).forEach(function(c){var h='Уточнить ('+c.why+'): «'+c.a+'» ↔ «'+c.b+'»';if(!dup(st.exp,'h',h)){st.exp.push({h:h,x:'Уточнить формулировку в тексте или приложить документ',c:'',np:'',cost:'НЕТ ДАННЫХ',due:'',ind:'нет',r:'нет результата'});add++;}});
 Object.keys(a.reg).forEach(function(k){if(!st.reg[k]){st.reg[k]=a.reg[k];add++;}});
 if(a.grant.stage&&!st.grant.stage){st.grant.stage=a.grant.stage;add++;}
 if(a.kill.pain&&!st.kill.pain){st.kill.pain=a.kill.pain;add++;}
 // состояние проекта: ограничение и следующий шаг — из самого главного пробела
 if(a.missing[0]&&!st.rul.lim){st.rul.lim=cut(a.missing[0].replace(/\s*\(FN\d+\)\.?$/,''),140);add++;}
 return add;}
/* самопроверка LSM → паспорт: зона «только слова» → утверждение без документа; «есть документ» → утверждение, документ называет человек; «нет данных» → пробел в состоянии проекта */
function fromLsm(st,s){/* b22.8: паспорт привязывается к id проекта; паспорт другого проекта не смешиваем (-1) */if(s&&s.pid){if(st.pid&&st.pid!==s.pid)return -1;st.pid=s.pid;}var add=0,names={ip:'Права',tech:'Техника',clin:'Клиника',reg:'Регуляторика',com:'Продажи'},gaps=[];
 Object.keys(names).forEach(function(k){var v=(s.z||{})[k];
  var has=function(t){return st.claims.some(function(c){return T(c.t)===t;});};
  if(v==='word'){var t1='Зона «'+names[k]+'»: заявлено без документа (из самопроверки LSM)';if(has(t1))return;st.claims.push({t:t1,src:'только слова',doc:'',ind:'нет',who:''});add++;}
  else if(v==='doc'){var t2='Зона «'+names[k]+'»: документ по вашей отметке, без независимой проверки (из самопроверки LSM)';if(has(t2))return;st.claims.push({t:t2,src:'есть документ',doc:'',ind:'нет',who:''});add++;}
  else if(v==='nod'){gaps.push(names[k]);}});
 if(s.dir==='dx'&&!st.reg.p){st.reg.p='диагностика';add++;}
 if(s.stage&&!st.grant.stage&&['Идея','Исследование','Прототип','Доклиника','Клиническая стадия'].indexOf(s.stage)>=0){st.grant.stage=s.stage;add++;}
 else if(s.stage==='Ранние продажи'||s.stage==='Продажи'){if(!st.grant.stage){st.grant.stage='Есть продажи';add++;}}
 if(gaps.length&&!st.rul.lim){st.rul.lim='Нет данных по зонам: '+gaps.join(', ');add++;}
 if(s.title&&!st.rul.goal){st.rul.goal='Следующий документ по плану LSM для «'+cut(s.title,80)+'»';add++;}
 return add;}
var FD={fc:'Найденные утверждения',fr:'Найденные права',fa:'Найденные участники',fd:'Найденные данные',ff:'Найденные цифры рынка',ow:'только слова',fo:'владелец',nd:'документа нет',ns:'расчёта снизу вверх нет'};
function render(a){
 var n=a.contra.length+(a.clarify?a.clarify.length:0)+a.claims.length+a.rights.length+a.data.length+a.actors.length+a.fin.length;
 var h='<h3>Что нашёл разбор</h3><p class="small" id="nv-in-sum">Предложено строк: '+n+'. Все утверждения — «только слова» до тех пор, пока вы не назовёте документ.</p>';
 function lst(id,k,items){return items.length?'<h4>'+((IT[ILG]&&IT[ILG][k])||FD[k])+'</h4><ul class="plist" id="'+id+'">'+items.map(function(x){return '<li>'+x+'</li>';}).join('')+'</ul>':'';}
 h+=lst('nv-in-claims','fc',a.claims.map(function(c){return E(c.t)+' — '+((IT[ILG]&&IT[ILG].ow)||FD.ow);}));
 h+=lst('nv-in-rights','fr',a.rights.map(function(r){return E(r.a)+' — '+((IT[ILG]&&IT[ILG].fo)||FD.fo)+': '+E(r.o)+' — '+((IT[ILG]&&IT[ILG].nd)||FD.nd);}));
 h+=lst('nv-in-actors','fa',a.actors.map(function(x){return E(x.k)+(x.why?' — «'+E(x.why)+'»':'');}));
 h+=lst('nv-in-data','fd',a.data.map(function(x){return E(x.n);}));
 h+=lst('nv-in-fin','ff',a.fin.map(function(x){return E(x.p)+' — '+((IT[ILG]&&IT[ILG].ns)||FD.ns);}));
 h+='<h4>Чего в тексте нет</h4>'+(a.missing.length?'<ul class="piss" id="nv-in-miss">'+a.missing.map(function(x){return '<li>⚠️ '+E(x)+'</li>';}).join('')+'</ul>':'<p class="pnote">Основные темы в тексте названы. Это не значит, что они подтверждены документами.</p>');
 if(a.contra.length){var D=IT[ILG]||{h:'Возможные противоречия (гипотеза: проверьте по документам)',said:'Здесь сказано: «',but:'», а здесь: «',ask:'». Уточните.',note:'Это подсказка, она не мешает отправить заявку.',ok:'Всё верно'};
  h+='<h4>'+D.h+'</h4><ul class="piss" id="nv-in-contra">'+a.contra.map(function(c){return '<li>⚠️ '+E(tw(c.why))+'. '+D.said+E(tq(c.a))+D.but+E(tq(c.b))+D.ask+'</li>';}).join('')+'</ul><p class="small" id="nv-in-contra-ok-row">'+D.note+' <button type="button" class="btn o" id="nv-in-contra-ok">'+D.ok+'</button></p>';}
 if(a.clarify&&a.clarify.length)h+='<h4>'+((IT[ILG]||{ch:'Уточните (это вопрос к тексту, а не вывод о противоречии)'}).ch)+'</h4><ul class="piss" id="nv-in-clar">'+a.clarify.map(function(c){return '<li>❓ '+E(tw(c.why))+' «'+E(c.a)+'» ↔ «'+E(c.b)+'»</li>';}).join('')+'</ul>';
 if(a.notes.length)h+='<ul class="piss" id="nv-in-notes">'+a.notes.map(function(x){return '<li>⚠️ '+E(x)+'</li>';}).join('')+'</ul>';
 h+='<p><button type="button" class="btn p" id="nv-in-add">Добавить в паспорт проекта</button></p>';return h;}
function ui(){
 var host=document.getElementById('nv-intake');if(!host||!P)return;var last=null;
 host.innerHTML='<h2>Разобрать текст заявки</h2><p class="small">Вставьте текст заявки или описания проекта (только обезличенный или синтетический). Разбор работает в вашем браузере и ничего не отправляет. Он ищет в тексте утверждения, права, данные, участников и то, чего не хватает. Всё найденное — предложение: проверьте и дополните.</p>'
 +'<label class="t" for="nv-in-text">Текст заявки</label><textarea id="nv-in-text" rows="7" maxlength="200000" aria-describedby="nv-in-lim"></textarea><p class="small" id="nv-in-lim">Противоречия проверяются в тексте до 20 000 знаков. Если текст длиннее, разбор скажет об этом и предложит разбить его на части.</p>'
 +'<p><button type="button" class="btn s" id="nv-in-run">Разобрать</button></p><div id="nv-in-out" aria-live="polite"></div>';
 host.addEventListener('click',function(ev){var t=ev.target;
  if(t.id==='nv-in-run'){last=analyze(document.getElementById('nv-in-text').value);document.getElementById('nv-in-out').innerHTML=render(last);}
  else if(t.id==='nv-in-contra-ok'){var cu=document.getElementById('nv-in-contra'),cr2=document.getElementById('nv-in-contra-ok-row');if(cu)cu.hidden=true;if(cr2)cr2.hidden=true;var ch=cu&&cu.previousElementSibling;if(ch&&ch.tagName==='H4')ch.hidden=true;}
  else if(t.id==='nv-in-add'&&last){var st=P.get();var n=merge(st,last);P.set(st);var o=document.getElementById('nv-in-out');o.insertAdjacentHTML('beforeend','<p class="done" id="nv-in-done">Добавлено строк: '+n+'. Проверьте разделы паспорта ниже.</p>');t.disabled=true;}});
 // перенос из самопроверки LSM
 var from=/[?&]from=lsm/.test(location.search),raw=null;try{raw=JSON.parse(sessionStorage.getItem('nvlsm')||'null');}catch(e){}
 var lh=document.getElementById('nv-lsm-in');
 if(lh){if(raw){lh.hidden=false;lh.innerHTML='<p><b>Есть результат вашей самопроверки LSM'+(raw.title?' — «'+E(cut(raw.title,80))+'»':'')+'.</b> <button type="button" class="btn p" id="nv-lsm-take">Перенести в паспорт проекта</button></p>';
   lh.addEventListener('click',function(ev){if(ev.target.id!=='nv-lsm-take')return;var st=P.get();var n=fromLsm(st,raw);if(n<0){ev.target.disabled=true;lh.insertAdjacentHTML('beforeend','<p class="piss" id="nv-lsm-other">⚠️ Паспорт в этом браузере заполнен для другого проекта. Скачайте его кнопкой «Скачать паспорт (JSON)», начните новый паспорт и перенесите самопроверку снова.</p>');return;}P.set(st);ev.target.disabled=true;lh.insertAdjacentHTML('beforeend','<p class="done" id="nv-lsm-done">Перенесено строк: '+n+'. Зоны с отметкой «есть документ» остаются заявлением, пока вы не назовёте сам документ.</p>');});
   if(from){var b=document.getElementById('nv-lsm-take');if(b)b.focus();}}}
}
window.NVINTAKE={analyze:analyze,merge:merge,fromLsm:fromLsm,tw:tw,tq:tq};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ui);else ui();
})();
