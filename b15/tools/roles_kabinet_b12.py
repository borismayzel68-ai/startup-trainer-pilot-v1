#!/usr/bin/env python3
"""Сборка 12: роли кабинета (исследователь/аспирант, организация, издатель, фонд,
покупатель, эксперт) и явное упоминание аспиранта на /for/researchers/ и карточке /for/.
Запускать после deteach_b12.py, чтобы правки воспроизводились make_b12.sh."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "preview")

ROLES_RU = [
    ("founder", "Основатель"),
    ("investor", "Инвестор"),
    ("researcher", "Исследователь / аспирант"),
    ("org", "Научная организация"),
    ("publisher", "Издатель"),
    ("fund", "Фонд"),
    ("buyer", "Покупатель технологий"),
    ("expert", "Эксперт"),
]
ROLES_EN = [
    ("founder", "Founder"),
    ("investor", "Investor"),
    ("researcher", "Researcher / PhD student"),
    ("org", "Research organisation"),
    ("publisher", "Publisher"),
    ("fund", "Fund"),
    ("buyer", "Technology buyer"),
    ("expert", "Expert"),
]

# Compact role views on the same fictional example (FlashDx-GBS).
# No «учебн*», «гипотез*», «витк*», «голубой океан», «уникальный», «функции не работают».
VIEWS = {
    "ru": {
        "fict": "ВЫМЫШЛЕННЫЙ ПРИМЕР",
        "example": "FlashDx-GBS",
        "views": {
            "founder": {
                "title": "Основатель",
                "text": "Собираете основания следующего шага: что заявлено, чем подтверждено, какая веха и о чём говорить с инвестором или покупателем.",
                "links": [
                    ("/for/startups/", "Страница роли"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "investor": {
                "title": "Инвестор",
                "text": "Читаете тот же паспорт как основание вложения: что подтверждено документом, какой риск снимается и какая следующая проверка.",
                "links": [
                    ("/for/investors/", "Страница роли"),
                    ("/mvp/", "Веха инвестора"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "researcher": {
                "title": "Исследователь / аспирант",
                "text": "В этом вымышленном примере вы оформляете результат: что наблюдали, в каких границах и какой опыт нужен дальше. Компанию создавать не обязательно. Здесь же видно путь к лицензии и карту развития LSM.",
                "links": [
                    ("/for/researchers/", "Страница роли"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "org": {
                "title": "Научная организация",
                "text": "Смотрите на тот же результат как на часть портфеля: чьи права, готов ли объект к передаче, нужна ли отдельная компания. Не каждый результат должен стать стартапом.",
                "links": [
                    ("/for/scientific-organizations/", "Страница роли"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "publisher": {
                "title": "Издатель",
                "text": "Публикация может войти в доказательства проекта: что именно статья подтверждает в примере FlashDx-GBS, а чего в ней ещё нет, и как это связано с правами авторов.",
                "links": [
                    ("/for/publishers/", "Страница роли"),
                    ("/mvp/kabinet/#obrazec", "Паспорт примера"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "fund": {
                "title": "Фонд",
                "text": "По мандату фонда проверяете, подходит ли проект к отбору: что уже подтверждено, какой риск снимает следующая работа, и не рано ли решение.",
                "links": [
                    ("/for/funds/", "Страница роли"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "buyer": {
                "title": "Покупатель технологий",
                "text": "Смотрите права и форму сделки по примеру: лицензия или опцион, что уже можно принимать, чего не хватает до пилота.",
                "links": [
                    ("/for/technology-buyers/", "Страница роли"),
                    ("/catalog/brands/licvera/calculator/", "Лицензия и опцион"),
                    ("/life-science/market-potential/", "Рынок"),
                    ("/mvp/lsm/", "LSM"),
                ],
            },
            "expert": {
                "title": "Эксперт",
                "text": "Вам нужен один согласованный вопрос по примеру — и ответ в пределах вашей компетенции. Общее заключение «обо всём сразу» не требуется.",
                "links": [
                    ("/example/experts/", "Пример работы эксперта"),
                    ("/mvp/kabinet/#obrazec", "Паспорт примера"),
                    ("/mvp/lsm/", "LSM"),
                    ("/invitation/", "Пилот по приглашению"),
                ],
            },
        },
    },
    "en": {
        "fict": "FICTIONAL EXAMPLE",
        "example": "FlashDx-GBS",
        "views": {
            "founder": {
                "title": "Founder",
                "text": "You gather the grounds for the next step: what is claimed, what confirms it, which milestone, and what to discuss with an investor or a buyer.",
                "links": [
                    ("/en/for/startups/", "Role page"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "investor": {
                "title": "Investor",
                "text": "You read the same passport as the grounds for an investment: what a document confirms, which risk is removed, and what the next check is.",
                "links": [
                    ("/en/for/investors/", "Role page"),
                    ("/en/mvp/", "Investor milestone"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "researcher": {
                "title": "Researcher / PhD student",
                "text": "In this fictional example you record the result: what was observed, within which limits, and which experiment is needed next. You do not have to start a company. You can also see the path to a licence and the LSM development map.",
                "links": [
                    ("/en/for/researchers/", "Role page"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "org": {
                "title": "Research organisation",
                "text": "You look at the same result as part of a portfolio: whose rights they are, whether the object is ready to transfer, and whether a separate company is needed. Not every result has to become a startup.",
                "links": [
                    ("/en/for/scientific-organizations/", "Role page"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "publisher": {
                "title": "Publisher",
                "text": "A publication can become part of the project's evidence: what exactly an article confirms in the FlashDx-GBS example, what it does not yet cover, and how this relates to the authors' rights.",
                "links": [
                    ("/en/for/publishers/", "Role page"),
                    ("/en/mvp/kabinet/#obrazec", "Sample passport"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "fund": {
                "title": "Fund",
                "text": "Against the fund's mandate you check whether the project fits the screen: what is already confirmed, which risk the next piece of work removes, and whether a decision is still too early.",
                "links": [
                    ("/en/for/funds/", "Role page"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "buyer": {
                "title": "Technology buyer",
                "text": "You look at rights and the form of the deal in the example: a licence or an option, what can already be accepted, and what is still missing before a pilot.",
                "links": [
                    ("/en/for/technology-buyers/", "Role page"),
                    ("/en/catalog/brands/licvera/calculator/", "Licence and option"),
                    ("/en/life-science/market-potential/", "Market"),
                    ("/en/mvp/lsm/", "LSM"),
                ],
            },
            "expert": {
                "title": "Expert",
                "text": "You need one agreed question on the example — and an answer within your competence. A general opinion on everything at once is not required.",
                "links": [
                    ("/en/example/experts/", "Expert work example"),
                    ("/en/mvp/kabinet/#obrazec", "Sample passport"),
                    ("/en/mvp/lsm/", "LSM"),
                    ("/en/invitation/", "Pilot by invitation"),
                ],
            },
        },
    },
}

CSS = """
/* b12-roles */
.role-view{margin-top:0}
.role-view h3{margin:8px 0 6px;font-size:1.05rem}
.role-view p{margin:0 0 8px}
.role-tools{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0!important}
.role-tools a{display:inline-block;max-width:100%;box-sizing:border-box;padding:8px 12px;border:1px solid var(--line2);border-radius:999px;color:var(--text);text-decoration:none;font-size:.9rem;line-height:1.3}
.role-tools a:hover{border-color:var(--acc);color:var(--acc)}
#role{max-width:100%}
"""

KNOWN = "founder,investor,researcher,org,publisher,fund,buyer,expert"


def js_for(lang: str) -> str:
    pack = VIEWS[lang]
    # Embed views as a JS object. Keep it simple and escaped.
    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")

    parts = ["var VIEWS={"]
    for key, v in pack["views"].items():
        links = ",".join(
            "['%s','%s']" % (esc(href), esc(lab)) for href, lab in v["links"]
        )
        parts.append(
            "%s:{title:'%s',text:'%s',links:[%s]},"
            % (key, esc(v["title"]), esc(v["text"]), links)
        )
    parts.append("};")
    views_js = "".join(parts)
    fict = esc(pack["fict"])
    example = esc(pack["example"])
    return f"""(function(){{
"use strict";
{views_js}
var FICT='{fict}', EXAMPLE='{example}';
function $(id){{return document.getElementById(id)}}
function render(){{
  var box=$("role-view"); var sel=$("role"); if(!box||!sel)return;
  var d=VIEWS[sel.value]||VIEWS.founder;
  var links=d.links.map(function(x){{return '<a href="'+x[0]+'">'+x[1]+'</a>'}}).join("");
  box.innerHTML='<p><span class="fict">'+FICT+'</span></p><h3>'+d.title+' · '+EXAMPLE+'</h3><p>'+d.text+'</p><p class="role-tools">'+links+'</p>';
}}
document.addEventListener("DOMContentLoaded",function(){{
  var sel=$("role"); if(!sel)return;
  sel.addEventListener("change",render);
  render();
}});
}})();
"""


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def write(rel: str, text: str) -> None:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def sub1(s: str, old: str, new: str, what: str) -> str:
    if new in s and old not in s:
        return s  # already applied
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"roles_kabinet_b12: expected 1 occurrence of {what!r}, got {n}")
    return s.replace(old, new, 1)


def select_html(pairs) -> str:
    opts = "".join(f'<option value="{k}">{lab}</option>' for k, lab in pairs)
    return f'<select id="role">{opts}</select>'


def patch_kabinet_html() -> None:
    # RU
    p = "mvp/kabinet/index.html"
    s = read(p)
    s = sub1(
        s,
        '<select id="role"><option value="founder">Основатель</option><option value="investor">Инвестор</option></select>',
        select_html(ROLES_RU),
        "RU role select",
    )
    if 'id="role-view"' not in s:
        s = sub1(
            s,
            '</div></div><div class="mvp-card noprint"><h3>Шаг 1.',
            '</div></div><div class="mvp-card noprint role-view" id="role-view" aria-live="polite"></div><div class="mvp-card noprint"><h3>Шаг 1.',
            "RU role-view insert",
        )
    s = sub1(
        s,
        "<p>Сторона: «Разработчик» или «Инвестор».</p>",
        "<p>Сторона: выберите роль в поле «Кто вы».</p>",
        "RU help route",
    )
    if 'src="/assets/mvp-roles.js"' not in s:
        s = sub1(
            s,
            '<script src="/assets/mvp-kab.js"></script></body>',
            '<script src="/assets/mvp-kab.js"></script><script src="/assets/mvp-roles.js"></script></body>',
            "RU roles script",
        )
    write(p, s)

    # EN
    p = "en/mvp/kabinet/index.html"
    s = read(p)
    s = sub1(
        s,
        '<select id="role"><option value="founder">Founder</option><option value="investor">Investor</option></select>',
        select_html(ROLES_EN),
        "EN role select",
    )
    if 'id="role-view"' not in s:
        s = sub1(
            s,
            '</div></div><div class="mvp-card noprint"><h3>Step 1.',
            '</div></div><div class="mvp-card noprint role-view" id="role-view" aria-live="polite"></div><div class="mvp-card noprint"><h3>Step 1.',
            "EN role-view insert",
        )
    s = sub1(
        s,
        "<p>Side: “Developer” or “Investor”.</p>",
        "<p>Side: choose a role in the “Who you are” field.</p>",
        "EN help route",
    )
    if 'src="/assets/en/mvp-roles.js"' not in s:
        s = sub1(
            s,
            '<script src="/assets/en/mvp-kab.js"></script></body>',
            '<script src="/assets/en/mvp-kab.js"></script><script src="/assets/en/mvp-roles.js"></script></body>',
            "EN roles script",
        )
    write(p, s)


def patch_js() -> None:
    write("assets/mvp-roles.js", js_for("ru"))
    write("assets/en/mvp-roles.js", js_for("en"))

    new_hash = (
        'function readHashRS(){var h=(location.hash||"").replace("#","").split("-");'
        "var known={" + ",".join(f"{k}:1" for k, _ in ROLES_RU) + "};"
        'var r=known[h[0]]?h[0]:"founder",s=h[1]==="biotech"?"biotech":(h[1]==="medtech"?"medtech":null);'
        "return {role:r,sector:s}}"
    )
    role_n_ru = 'ROLE_N={founder:"основатель",investor:"инвестор",researcher:"исследователь / аспирант",org:"научная организация",publisher:"издатель",fund:"фонд",buyer:"покупатель технологий",expert:"эксперт"}'
    role_n_en = 'ROLE_N={founder:"founder",investor:"investor",researcher:"researcher / PhD student",org:"research organisation",publisher:"publisher",fund:"fund",buyer:"technology buyer",expert:"expert"}'

    for rel, role_n in (("assets/mvp-qb.js", role_n_ru), ("assets/en/mvp-qb.js", role_n_en)):
        s = read(rel)
        s = re.sub(
            r'function readHashRS\(\)\{var h=\(location\.hash\|\|""\)\.replace\("#",""\)\.split\("-"\);var r=h\[0\]==="investor"\?"investor":"founder",s=h\[1\]==="biotech"\?"biotech":\(h\[1\]==="medtech"\?"medtech":null\);return \{role:r,sector:s\}\}',
            new_hash,
            s,
            count=1,
        )
        if "researcher:1" not in s:
            raise SystemExit(f"roles_kabinet_b12: failed to patch readHashRS in {rel}")
        s = re.sub(r"ROLE_N=\{founder:\"[^\"]+\",investor:\"[^\"]+\"\}", role_n, s, count=1)
        if "researcher:" not in s.split("ROLE_N", 1)[-1][:400]:
            raise SystemExit(f"roles_kabinet_b12: failed to patch ROLE_N in {rel}")
        write(rel, s)

    qb_old = 'QB[$("role").value][$("sector").value]'
    qb_new = '((QB[$("role").value]||QB.founder)[$("sector").value])'
    for rel in ("assets/mvp-kab.js", "assets/en/mvp-kab.js"):
        s = read(rel)
        if qb_new in s:
            continue
        s = sub1(s, qb_old, qb_new, f"QB fallback in {rel}")
        write(rel, s)


def patch_css() -> None:
    p = "assets/mvp.css"
    s = read(p)
    if "/* b12-roles */" not in s:
        write(p, s.rstrip() + "\n" + CSS)


def patch_for_pages() -> None:
    p = "for/researchers/index.html"
    s = read(p)
    s = sub1(
        s,
        "<h1>Исследователям: найти применение и развить результат</h1>",
        "<h1>Исследователям и аспирантам: найти применение и развить результат</h1>",
        "RU researchers h1",
    )
    s = sub1(
        s,
        '<p class="lead">Научный результат может быть полезен за пределами исходной задачи.</p>',
        '<p class="lead">Научный результат исследователя или аспиранта может быть полезен за пределами исходной задачи.</p>',
        "RU researchers lead",
    )
    write(p, s)

    p = "en/for/researchers/index.html"
    s = read(p)
    s = sub1(
        s,
        "<h1>For researchers: find an application and develop a result</h1>",
        "<h1>For researchers and PhD students: find an application and develop a result</h1>",
        "EN researchers h1",
    )
    s = sub1(
        s,
        '<p class="lead">A scientific result can be useful beyond the original task.</p>',
        '<p class="lead">A scientific result by a researcher or a PhD student can be useful beyond the original task.</p>',
        "EN researchers lead",
    )
    write(p, s)

    p = "for/index.html"
    s = read(p)
    s = sub1(
        s,
        "<h3>Исследователь</h3><p>Метод или научный результат ищете, где он применим. Компанию создавать не обязательно.</p>",
        "<h3>Исследователь и аспирант</h3><p>Метод или научный результат ищете, где он применим — в том числе в аспирантуре. Компанию создавать не обязательно.</p>",
        "RU /for/ card",
    )
    write(p, s)

    p = "en/for/index.html"
    s = read(p)
    s = sub1(
        s,
        "<h3>Researcher</h3><p>You have a method or a scientific result and are looking for where it applies. You don't have to start a company.</p>",
        "<h3>Researcher and PhD student</h3><p>You have a method or a scientific result and are looking for where it applies, including during a PhD. You don't have to start a company.</p>",
        "EN /for/ card",
    )
    write(p, s)


def main() -> None:
    if not (ROOT / "mvp/kabinet/index.html").exists():
        raise SystemExit(f"roles_kabinet_b12: no kabinet in {ROOT}")
    patch_css()
    patch_js()
    patch_kabinet_html()
    patch_for_pages()
    print("roles_kabinet_b12: 8 roles in kabinet (RU, EN), аспирант / PhD students on /for/")


if __name__ == "__main__":
    main()
