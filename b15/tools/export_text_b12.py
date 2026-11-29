#!/usr/bin/env python3
"""Export visible text of Nocvela b12 preview for independent AI audit."""
from __future__ import annotations

import datetime as dt
import os
import re
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path("/workspace/b12/preview")
BASE = "https://nocvela-preview-2026-b12.surge.sh"
FINGERPRINT = "e5af39217b486a07"
OUT_KEY = Path("/workspace/nocvela_b12_text_key.md")
OUT_FULL = Path("/workspace/nocvela_b12_text_full.md")

SKIP_TAGS = {"script", "style", "svg", "noscript", "template"}

KEY_PATHS = [
    "/",
    "/for/",
    "/methods/",
    "/approach/",
    "/mvp/kabinet/",
    "/mvp/lsm/",
    "/catalog/brands/licvera/calculator/",
    "/life-science/market-potential/",
    "/catalog/",
    "/en/",
    "/en/for/",
    "/en/methods/",
    "/en/approach/",
    "/en/mvp/kabinet/",
    "/en/mvp/lsm/",
    "/en/catalog/brands/licvera/calculator/",
    "/en/life-science/market-potential/",
    "/en/catalog/",
    "/de/",
    "/de/for/",
]


def html_to_url(rel: Path) -> str:
    s = "/" + rel.as_posix()
    if s.endswith("/index.html"):
        s = s[: -len("index.html")]
    elif s == "/index.html":
        s = "/"
    return s


def page_files(root: Path) -> list[Path]:
    files = sorted(root.rglob("*.html"), key=lambda p: html_to_url(p.relative_to(root)))
    return files


def clean_ws(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\u200b", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def visible_text(el: Tag) -> str:
    parts: list[str] = []

    def walk(node, in_heading=False, in_li=False, heading_level=0):
        if isinstance(node, NavigableString):
            t = str(node)
            if t and t.strip():
                parts.append(t)
            elif t and parts and not parts[-1].endswith((" ", "\n")):
                # keep a single space between inline fragments
                if "\n" not in t:
                    parts.append(" ")
            return
        if not isinstance(node, Tag) or node.attrs is None and node.name is None:
            return
        if node.name is None:
            return
        name = node.name.lower()
        if name in SKIP_TAGS:
            return
        if name in {"br"}:
            parts.append("\n")
            return
        if name == "hr":
            parts.append("\n")
            return

        # Skip visually hidden utility but keep workpanel even if hidden
        classes = " ".join(node.get("class") or [])
        if "visually-hidden" in classes or "sr-only" in classes:
            return

        heading = re.fullmatch(r"h([1-6])", name)
        is_li = name == "li"
        is_block = name in {
            "p", "div", "section", "article", "header", "footer", "nav",
            "ul", "ol", "li", "tr", "pre", "blockquote", "figure",
            "figcaption", "dt", "dd", "h1", "h2", "h3", "h4", "h5", "h6",
            "address", "main", "aside", "form", "fieldset", "table",
            "thead", "tbody", "tfoot", "button",
        }
        is_inline = name in {
            "a", "span", "strong", "em", "b", "i", "code", "small",
            "label", "time", "abbr", "cite", "dfn", "mark", "q", "sub", "sup",
        }

        def needs_space():
            if not parts:
                return False
            last = str(parts[-1])
            return last and not last.endswith((" ", "\n", "- ", "· ", "→ ", "| "))

        if is_block and parts and not str(parts[-1]).endswith("\n"):
            parts.append("\n")
        elif is_inline and needs_space():
            parts.append(" ")

        if heading:
            lvl = int(heading.group(1))
            parts.append("#" * lvl + " ")
            for child in node.children:
                walk(child, in_heading=True, heading_level=lvl)
            if parts and not str(parts[-1]).endswith("\n"):
                parts.append("\n")
            return

        if is_li:
            # Container rows (a heading plus a nested list) are not themselves bullets
            child_tags = [c.name.lower() for c in node.children if isinstance(c, Tag) and c.name]
            if any(t in {"ul", "ol", "h2", "h3", "h4"} for t in child_tags):
                for child in node.children:
                    walk(child, in_li=in_li)
                if parts and not str(parts[-1]).endswith("\n"):
                    parts.append("\n")
                return
            parts.append("- ")
            for child in node.children:
                walk(child, in_li=True)
            if parts and not str(parts[-1]).endswith("\n"):
                parts.append("\n")
            return

        for child in node.children:
            walk(child, in_heading=in_heading, in_li=in_li, heading_level=heading_level)

        if is_block and parts and not str(parts[-1]).endswith("\n"):
            parts.append("\n")
        elif is_inline and parts and not str(parts[-1]).endswith((" ", "\n")):
            # space after inline so the next sibling does not glue
            # (the next sibling will also check needs_space)
            pass

    walk(el)
    text = "".join(parts)
    # tidy spaces before newlines and collapse blank lines
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r" +\n", "\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # " - " list items that got glued
    return text.strip()


def extract_page(path: Path) -> dict:
    html = path.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    title = clean_ws(soup.title.get_text(" ", strip=True) if soup.title else path.name)

    # Unhide work panel so its items are part of the export
    work = soup.find(id="workpanel")
    if work is not None:
        if work.has_attr("hidden"):
            del work["hidden"]
        work["data-export"] = "workpanel"

    header = soup.find("header")
    footer = soup.find("footer")
    main = soup.find("main") or soup.find("div", class_="page") or soup.body

    # Extract labeled blocks first, then strip them and take remaining body.
    work_text = visible_text(work) if work is not None else ""
    if work is not None:
        work.extract()
    header_text = visible_text(header) if header else ""
    footer_text = visible_text(footer) if footer else ""
    for tag in list(soup.find_all(["header", "footer", "script", "style", "svg"])):
        tag.decompose()
    leftover_work = soup.find(id="workpanel")
    if leftover_work:
        leftover_work.decompose()
    body = soup.body or soup
    main_text = visible_text(body)

    url = BASE + html_to_url(path.relative_to(ROOT))
    rel = html_to_url(path.relative_to(ROOT))
    return {
        "title": title,
        "url": url,
        "rel": rel,
        "header": header_text,
        "work": work_text,
        "main": main_text,
        "footer": footer_text,
    }


def format_page(p: dict) -> str:
    blocks = [
        "=====",
        f"СТРАНИЦА: {p['title']}",
        f"АДРЕС: {p['url']}",
        "=====",
        "",
        "[ШАПКА]",
        p["header"],
        "",
        "[МЕНЮ «РАБОТА»]",
        p["work"] or "(меню «Работа» на этой странице не найдено)",
        "",
        "[ТЕКСТ СТРАНИЦЫ]",
        p["main"],
        "",
        "[ПОДВАЛ]",
        p["footer"] or "(подвал на этой странице не найден)",
        "",
    ]
    return "\n".join(blocks)


def banner(now: str, kind: str, n: int) -> str:
    line = (
        f"Выгрузка текста сборки b12, отпечаток {FINGERPRINT}, {now} Берлин. "
        f"Включает меню «Работа», подвал, все страницы RU/EN/DE."
    )
    extra = {
        "full": f"Полная выгрузка: {n} страниц (все HTML-страницы локальной сборки /workspace/b12/preview).",
        "key": (
            f"Ключевая выгрузка: {n} страниц для приёмки "
            "(9 RU + 9 EN тех же адресов + DE главная и «Для кого»)."
        ),
    }[kind]
    return line + "\n\n" + extra + "\n\n"


def main():
    now = dt.datetime.now().strftime("%d.%m.%Y %H:%M")
    files = page_files(ROOT)
    pages = [extract_page(p) for p in files]
    by_rel = {p["rel"]: p for p in pages}

    missing_key = [r for r in KEY_PATHS if r not in by_rel]
    if missing_key:
        raise SystemExit(f"Missing key pages: {missing_key}")

    key_pages = [by_rel[r] for r in KEY_PATHS]
    full_body = banner(now, "full", len(pages)) + "\n".join(format_page(p) for p in pages)
    key_body = banner(now, "key", len(key_pages)) + "\n".join(format_page(p) for p in key_pages)

    OUT_FULL.write_text(full_body, encoding="utf-8")
    OUT_KEY.write_text(key_body, encoding="utf-8")

    def check(label, text):
        pos = {
            "© 2026 Nocvela": text.count("© 2026 Nocvela"),
            "Не берём комиссию за знакомство": text.count("Не берём комиссию за знакомство"),
        }
        neg = {
            "вымышлен": len(re.findall(r"вымышлен", text, re.I)),
            "не сводим стороны": text.count("не сводим стороны"),
            "Версия v4.9": text.count("Версия v4.9"),
        }
        print(f"=== {label} ===")
        print("pages", text.count("СТРАНИЦА:"), "chars", len(text), "bytes", len(text.encode()))
        print("POS", pos)
        print("NEG", neg)
        # work menu items present
        for needle in [
            "01",
            "Дорожная карта LSM",
            "Паспорт актива",
            "Калькуляторы",
            "Каталог",
            "Методы и инструменты",
            "Задачи",
            "© 2026 Nocvela",
        ]:
            print(f"  contains {needle!r}: {needle in text}")

    check("FULL", full_body)
    check("KEY", key_body)
    print("missing work panels", sum(1 for p in pages if not p["work"]))
    print("missing footers", sum(1 for p in pages if not p["footer"]))
    print("langs", {
        "ru": sum(1 for p in pages if not p["rel"].startswith(("/en/", "/de/"))),
        "en": sum(1 for p in pages if p["rel"].startswith("/en/")),
        "de": sum(1 for p in pages if p["rel"].startswith("/de/")),
    })
    print("NOW", now)
    print("WROTE", OUT_KEY, OUT_FULL)


if __name__ == "__main__":
    main()
