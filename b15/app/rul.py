# -*- coding: utf-8 -*-
# b15 · «Паспорт проекта»: 11 функций из док. 63 DISCOVERY-2 (FN1–FN11) — продолжение самопроверки LSM, не отдельная версия.
import html
e = html.escape
PATH = 'mvp/lsm/project/'
T = dict(title='Паспорт проекта: от заявления к документу — Nocvela',
 desc='Реестр утверждений, регуляторный маршрут, карта прав, эксперименты с критерием остановки, кандидаты-покупатели, расчёт с источниками, данные, гранты, прогноз и факт, состояние проекта.',
 kicker='LSM — следующий шаг после самопроверки',
 h1='Паспорт проекта: что доказано и что блокирует сделку',
 lead='11 проверок в одном месте. Откройте синтетический пример — увидите блокеры и следующий шаг.',
 ex='Открыть синтетический пример', new='Начать с чистого листа',
 warn='Данные остаются в этом браузере и никуда не отправляются. Не вводите персональные данные и сведения о пациентах.',
 sum_h='Итог паспорта', exp='Скачать паспорт (JSON)', prn='Распечатать или сохранить в PDF',
 back='← К самопроверке LSM', send='Передать паспорт куратору', note='Это гипотезы и подсказки по вашим вводам. Регуляторную и правовую позицию подтверждает специалист, решение о сделке принимает человек.')
CSS = '''
.proj .pchip{display:inline-block;font-size:.78rem;line-height:1.2;padding:.15rem .5rem;border-radius:999px;border:1px solid #ccd;background:#f3f4f8;color:#223;white-space:nowrap}
.proj .pchip.ok{background:#e6f5ea;border-color:#9ccfab;color:#14532d}.proj .pchip.w{background:#fff6e0;border-color:#e8c46a;color:#6b4a00}.proj .pchip.b{background:#fde8e8;border-color:#e8a1a1;color:#7f1d1d}.proj .pchip.n{background:#eef0f4}
.proj .psum{position:sticky;top:64px;z-index:5;background:#fff;border:1px solid #dfe3ee;border-radius:12px;padding:.6rem 1rem;margin:1rem 0;box-shadow:0 2px 8px rgba(0,0,0,.05)}
.proj .psum p{margin:.2rem 0}.proj .psum h3{font-size:1rem;margin:.4rem 0}.proj .psum ul{max-height:9rem;overflow:auto;margin:.2rem 0}
.proj .psec{border:1px solid #e3e6ef;border-radius:12px;margin:.7rem 0;background:#fff}.proj .psec summary{cursor:pointer;padding:.8rem 1rem;list-style:none}.proj .psec summary::-webkit-details-marker{display:none}
.proj .psec summary b{font-size:1.05rem}.proj .psub{display:block;color:#556;font-size:.9rem;margin-top:.2rem}.proj .pform,.proj .pout{padding:0 1rem 1rem}
.proj .ptw{overflow-x:auto}.proj .ptab{border-collapse:collapse;width:100%;font-size:.88rem}.proj .ptab th{text-align:left;font-weight:600;padding:.3rem;border-bottom:1px solid #dde;vertical-align:bottom}.proj .ptab td{padding:.25rem;vertical-align:top}
.proj .ptab input,.proj .ptab select,.proj .pf input,.proj .pf select{width:100%;min-width:7rem;padding:.35rem;border:1px solid #cdd2e0;border-radius:6px;font:inherit;box-sizing:border-box}
.proj .pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:.6rem}.proj .pf span{display:block;font-size:.85rem;color:#334;margin-bottom:.2rem}.proj .pf input[type=checkbox]{width:auto;min-width:0}
.proj .plist{list-style:none;padding:0}.proj .plist li{margin:.3rem 0}.proj .pblk,.proj .piss{padding-left:1.1rem;font-size:.9rem}.proj .pblk li{color:#7f1d1d}.proj .piss li{color:#6b4a00}
.proj .phyp{background:#f4f6fb;border-left:3px solid #6a7bd1;padding:.5rem .7rem}.proj textarea{width:100%;box-sizing:border-box;font:inherit;font-size:.88rem}
.proj .pnote{font-size:.85rem;color:#556}.proj .padd,.proj .pdel{margin-top:.3rem}.proj .pdel{padding:.1rem .5rem}
@media (max-width:700px){.proj .ptab thead{display:none}.proj .ptab tr{display:block;border:1px solid #e3e6ef;border-radius:8px;margin:.4rem 0;padding:.3rem}.proj .ptab td{display:block}.proj .ptab td:before{content:attr(data-l);display:block;font-size:.75rem;color:#556}.proj .psum{position:static}}
@media print{header,footer,.proj .btns,.proj .padd,.proj .pdel,.proj button{display:none!important}.proj .psum{position:static}}
'''
def page(pre):
    body = f'''<section class="rhero"><div class="wrap"><p class="kicker"><span aria-hidden="true">🧭</span> {e(T['kicker'])}</p><h1>{e(T['h1'])}</h1><p class="lead">{e(T['lead'])}</p>
<div class="btns" id="nv-ract"><button class="btn p" type="button" id="nv-pex">{e(T['ex'])}</button><button class="btn s" type="button" id="nv-pnew">{e(T['new'])}</button></div></div></section>
<div class="wrap page proj" id="nv-lsm-in" hidden></div>
<div class="wrap page proj" id="nv-intake"></div>
<div class="wrap page proj" id="nv-proj"><p class="warn">{e(T['warn'])}</p>
<div class="psum" id="nv-psum" aria-live="polite"></div>
<div id="nv-psecs"></div>
<div class="btns"><button class="btn o" type="button" id="nv-pexp">{e(T['exp'])}</button><button class="btn o" type="button" id="nv-pprint">{e(T['prn'])}</button><a class="btn s" href="{pre}/invitation/?goal=passport">{e(T['send'])}</a><a class="btn o" href="{pre}/mvp/lsm/#selfcheck">{e(T['back'])}</a></div>
<p class="small">{e(T['note'])}</p></div>'''
    return body, '<style>' + CSS + '</style><script src="/assets/rul.js" defer></script><script src="/assets/intake.js" defer></script>'
