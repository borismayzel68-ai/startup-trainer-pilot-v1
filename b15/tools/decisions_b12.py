# Решения Бориса 10.11 (через Claude, журнал doc32 ~18:47): 4.11, 4.12, 2.9
# Решение Бориса 11.11 08:35: «вымышленный пример» → «пример» (все формы RU/EN/DE)
# 11.11: CTA «Маршрут эксперта» на /example/experts/ → /mvp/kabinet/#expert
import sys, re, pathlib

root = pathlib.Path(sys.argv[1])
n_files = 0
primer = {"RU": 0, "EN": 0, "DE": 0}
cta_n = 0
footer_n = 0

R = [
    ("Мы не сводим стороны и не берём комиссию за знакомство.", "Не берём комиссию за знакомство; покупатель и инвестор видят паспорт по приглашению основателя."),
    ("We do not match parties and take no introduction fee.", "We take no introduction fee; buyers and investors see the passport by the founder’s invitation."),
    ("Wir bringen keine Parteien zusammen und nehmen keine Vermittlungsprovision.", "Wir nehmen keine Vermittlungsprovision; Käufer und Investoren sehen den Pass auf Einladung des Gründers."),
    ("Связь — по приглашению. Если приглашение у вас есть, укажите тему «Пилот — [роль]»: роль, тип разработки, ближайшая цель. Файлы на первом шаге не прикладывайте.", "Связь — по приглашению."),
    ("Contact is by invitation. If you have an invitation, use the subject “Pilot — [role]”: role, type of innovation, nearest goal. Do not attach files at the first step.", "Contact is by invitation."),
    ("Kontakt nur mit Einladung. Wenn Sie eine Einladung haben, verwenden Sie den Betreff „Pilot — [Rolle]“: Rolle, Art der Entwicklung, nächstes Ziel. Hängen Sie im ersten Schritt keine Dateien an.", "Kontakt nur mit Einladung."),
]
FOOT = re.compile(r'<p class="copy">©\s*2026 Nocvela\.[^<]*(?:<br/>[^<]*)?</p>')
FOOTER = re.compile(r'(<footer class="site">)(.*?)(</footer>)', re.S)
# 4.12: in the footer keep only nav + «© 2026 Nocvela» (no slogan, version line, disclaimer)
FOOT_VER = re.compile(
    r'<p class="muted"[^>]*>\s*(?:Версия|Version)\s+v4\.[^<]*</p>\s*',
    re.I,
)
FOOT_DISC = re.compile(
    r'<p class="muted">(?:Закрытый пилот|Closed pilot|Geschlossenes Pilotprojekt)[^<]*</p>\s*',
)
FOOT_SLOGAN = re.compile(r'<p class="slogan">[^<]*</p>\s*')


def clean_footer(s):
    n = 0

    def repl(m):
        nonlocal n
        inner = FOOT_SLOGAN.sub("", m.group(2))
        inner = FOOT_VER.sub("", inner)
        inner = FOOT_DISC.sub("", inner)
        if inner != m.group(2):
            n += 1
        return m.group(1) + inner + m.group(3)

    return FOOTER.sub(repl, s), n

# --- predicative / set phrases (longest first), then general adjective drop ---
PHRASES = [
    # RU set phrases
    ("Сейчас все карточки — вымышленные.", "Сейчас все карточки — примеры."),
    ("Все примеры на сайте модельные (вымышленные).", "Все примеры на сайте модельные."),
    ("модельные, вымышленные карточки", "модельные карточки"),
    ("Все примеры вымышленные;", "Это примеры;"),
    ("Все примеры вымышленные.", "Это примеры."),
    ("Примеры на сайте вымышленные.", "Материалы на сайте — примеры."),
    ("Документы примера вымышлены и не проверялись", "Документы примера не проверялись"),
    ("Все объекты, участники и результаты на этой странице вымышлены.", "Все объекты, участники и результаты на этой странице — пример."),
    ("Изделие, источник и данные вымышлены.", "Изделие, источник и данные — пример."),
    ("Всё ниже вымышлено.", "Всё ниже — пример."),
    ("Участники, работы и результаты вымышлены;", "Участники, работы и результаты приведены здесь;"),
    ("Метод, участники и результаты вымышлены.", "Метод, участники и результаты приведены здесь."),
    ("Показанные результаты вымышлены.", "Показанные результаты — пример."),
    ("BioSensor, CellNova, MedFlow — вымышлены.", "BioSensor, CellNova, MedFlow — примеры."),
    ("Цифры вымышлены.", "Цифры — пример."),
    ("Все значения вымышлены.", "Все значения — пример."),
    # RU example-phrases (all cases / gender / number / caps)
    ("ВЫМЫШЛЕННЫЙ ПРИМЕР", "ПРИМЕР"),
    ("Вымышленные примеры", "Примеры"),
    ("вымышленные примеры", "примеры"),
    ("вымышленных примеров", "примеров"),
    ("вымышленным примерам", "примерам"),
    ("вымышленными примерами", "примерами"),
    ("вымышленных примерах", "примерах"),
    ("Вымышленного примера", "Примера"),
    ("вымышленного примера", "примера"),
    ("вымышленному примеру", "примеру"),
    ("вымышленным примером", "примером"),
    ("Вымышленном примере", "Примере"),
    ("вымышленном примере", "примере"),
    ("Вымышленный пример", "Пример"),
    ("вымышленный пример", "пример"),
    # EN set phrases
    ("The documents in the example are fictional and have not been checked", "The documents in the example have not been checked"),
    ("All objects, participants and results on this page are fictional.", "All objects, participants and results on this page are an example."),
    ("The product, source and data are fictional.", "The product, source and data are an example."),
    ("Everything below is fictional.", "Everything below is an example."),
    ("The participants, work and results are fictional;", "The participants, work and results are shown here;"),
    ("The method, participants and results are fictional.", "The method, participants and results are shown here."),
    ("The results shown are fictional.", "The results shown are an example."),
    ("The example is fictional. Choosing", "This is an example. Choosing"),
    ("The example below is fictional</span>", "Example</span>"),
    ("The example is fictional</span>", "Example</span>"),
    ("The example below is fictional.", "This is an example."),
    ("All examples are fictional. The same roles", "These are examples. The same roles"),
    ("All examples are fictional;", "These are examples;"),
    ("The examples on the site are fictional.", "The materials on the site are examples."),
    ("FICTIONAL EXAMPLE", "EXAMPLE"),
    ("Fictional examples", "Examples"),
    ("fictional examples", "examples"),
    ("Fictional example", "Example"),
    ("fictional example", "example"),
    # DE
    ("Die Dokumente des Beispiels sind fiktiv und wurden nicht wie echte geprüft.", "Die Dokumente des Beispiels wurden nicht wie echte geprüft."),
    ("FIKTIVES BEISPIEL", "BEISPIEL"),
    ("fiktives Beispiel", "Beispiel"),
    ("fiktive Beispiel", "Beispiel"),
    ("Fiktives Beispiel", "Beispiel"),
    ("Fiktive Beispiel", "Beispiel"),
]

RU_ADJ = re.compile(
    r"(?<![А-Яа-яЁёA-Za-z])"
    r"(вымышленн(?:ый|ого|ому|ым|ом|ая|ой|ую|ое|ые|ых|ыми))"
    r"(\s+|-)",
    re.I,
)
EN_ADJ = re.compile(r"(?<![A-Za-z])((?:[Ff]ictional|FICTIONAL))(\s+|-)")
DE_ADJ = re.compile(r"(?<![A-Za-zÄÖÜäöüß])((?:[Ff]iktiv(?:es|en|em|er|e)?|FIKTIVES|FIKTIVEN|FIKTIVE))(\s+|-)")

SENT_BEFORE = set("\n\r>(«\"“„")


def _sentence_start(s, i):
    if i == 0:
        return True
    ch = s[i - 1]
    if ch in SENT_BEFORE or ch.isspace() and i >= 2 and s[i - 2] in ".!?":
        return True
    if ch in ".!?":
        return True
    return False


def _drop_adj(s, rx):
    out = []
    last = 0
    for m in rx.finditer(s):
        out.append(s[last:m.start()])
        adj = m.group(1)
        after = m.end()
        if (
            adj[0].isupper()
            and _sentence_start(s, m.start())
            and after < len(s)
            and s[after].islower()
            and s[after].isalpha()
        ):
            out.append(s[after].upper())
            last = after + 1
        else:
            last = after
    out.append(s[last:])
    return "".join(out)


AN_WORDS = {
    "example", "examples", "asset", "assets", "enzyme", "innovation",
    "innovations", "applied", "observation", "offer",
}
A_WORDS = {
    "project", "projects", "document", "documents", "team", "path", "paths",
    "card", "cards", "protocol", "drug", "model", "successful", "formulation",
    "claim", "claims", "trial", "value", "values", "scenario", "product",
    "company", "data", "calculation", "sample",
}


def _fix_articles(s):
    def repl(m):
        art, word = m.group(1), m.group(2)
        w = word.lower()
        if art.lower() == "a" and w in AN_WORDS:
            return ("An " if art[0].isupper() else "an ") + word
        if art.lower() == "an" and w in A_WORDS:
            return ("A " if art[0].isupper() else "a ") + word
        return m.group(0)
    return re.sub(r"\b([Aa]n?)\s+([A-Za-z]+)", repl, s)


def apply_primer(s):
    for a, b in PHRASES:
        s = s.replace(a, b)
    # trailing tag adjectives: «Модельный пример · вымышленный»
    s = re.sub(r"\s*·\s*вымышленн(?:ый|ая|ое|ые)(?=\.|\s*<|\s*$|\s*[\"«])", "", s, flags=re.I)
    s = re.sub(r"\s*·\s*fictional(?=\.|\s*<|\s*$|\s*[\"«])", "", s, flags=re.I)
    s = _drop_adj(s, RU_ADJ)
    s = _drop_adj(s, EN_ADJ)
    s = _drop_adj(s, DE_ADJ)
    # predicative adjective after «пример» (any short tail)
    s = re.sub(
        r"(Пример(?:\s+[\wёЁ]+){0,4})\s+вымышленн(?:ый|ая|ое|ые)(?=\s*[.<]|</|\s*$)",
        r"\1",
        s,
    )
    # leftover parenthetical adjective only
    s = re.sub(r"\s*\((?:вымышленн(?:ый|ая|ое|ые)|fictional)\)", "", s, flags=re.I)
    # leftover short / predicative forms
    s = re.sub(r" — вымышлены\b", " — примеры", s)
    s = re.sub(r"\sвымышлены\b", " — пример", s)
    s = re.sub(r"\sвымышлено\b", " — пример", s)
    s = re.sub(r"\sare fictional\b", " are an example", s)
    s = re.sub(r"\sis fictional\b", " is an example", s)
    s = re.sub(r"\ssind fiktiv\b", " sind ein Beispiel", s)
    s = _fix_articles(s)
    return s


CTA = [
    (
        '<a class="btn" href="/for/scientific-organizations/">Маршрут эксперта</a>',
        '<a class="btn" href="/mvp/kabinet/#expert">Маршрут эксперта</a>',
    ),
    (
        '<a class="btn" href="/en/for/scientific-organizations/">Expert route</a>',
        '<a class="btn" href="/en/mvp/kabinet/#expert">Expert route</a>',
    ),
    # DE if a later build adds the page
    (
        '<a class="btn" href="/de/for/scientific-organizations/">Expertenroute</a>',
        '<a class="btn" href="/de/mvp/kabinet/#expert">Expertenroute</a>',
    ),
]

EXTS = {".html", ".js", ".txt", ".css", ".json", ".xml", ".md", ".svg"}

for f in root.rglob("*"):
    if not f.is_file() or f.suffix.lower() not in EXTS:
        continue
    if f.name == "CNAME":
        continue
    try:
        s = f.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    o = s
    ru0, en0, de0 = (
        len(re.findall(r"вымышлен", s, re.I)),
        len(re.findall(r"fictional", s, re.I)),
        len(re.findall(r"fiktiv", s, re.I)),
    )
    for a, b in R:
        s = s.replace(a, b)
    s = FOOT.sub('<p class="copy">© 2026 Nocvela</p>', s)
    s, nf = clean_footer(s)
    footer_n += nf
    s = apply_primer(s)
    # Expert route CTA (only the labelled button, not other links to that URL)
    for a, b in CTA:
        c = s.count(a)
        if c:
            s = s.replace(a, b)
            cta_n += c
    if s != o:
        f.write_text(s, encoding="utf-8")
        n_files += 1
        primer["RU"] += ru0 - len(re.findall(r"вымышлен", s, re.I))
        primer["EN"] += en0 - len(re.findall(r"fictional", s, re.I))
        primer["DE"] += de0 - len(re.findall(r"fiktiv", s, re.I))

# leftover check on preview text files
left = {"RU": 0, "EN": 0, "DE": 0}
left_ex = []
for f in root.rglob("*"):
    if not f.is_file() or f.suffix.lower() not in EXTS:
        continue
    try:
        s = f.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    for key, pat in (("RU", r"вымышлен\w*"), ("EN", r"fictional\w*"), ("DE", r"fiktiv\w*")):
        for m in re.finditer(pat, s, re.I):
            left[key] += 1
            if len(left_ex) < 12:
                a, b = max(0, m.start() - 40), min(len(s), m.end() + 40)
                left_ex.append((str(f.relative_to(root)), s[a:b].replace("\n", " ")))

print(
    "decisions_b12: files changed",
    n_files,
    "; primer RU",
    primer["RU"],
    "EN",
    primer["EN"],
    "DE",
    primer["DE"],
    "; expert_cta",
    cta_n,
    "; footers_cleaned",
    footer_n,
    "; leftover",
    left,
)
for x in left_ex:
    print("  LEFTOVER", x[0], "|", x[1][:160])
