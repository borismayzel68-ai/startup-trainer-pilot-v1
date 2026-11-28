# -*- coding: utf-8 -*-
# b13 · раунд 4 (18.11.2026): C1 уже в meaning; здесь C3, C6, C7 и формулировка риска у инвестора.
import os, re, sys
R = sys.argv[1]

def rd(p):
    return open(os.path.join(R, p), encoding='utf-8').read()

def wr(p, s):
    open(os.path.join(R, p), 'w', encoding='utf-8').write(s)

def ensure_css(s):
    if 'nvmeaning.css' in s:
        return s
    if '</head>' not in s:
        return s
    return s.replace('</head>', '<link href="/assets/nvmeaning.css" rel="stylesheet"/></head>', 1)

# ---------- R4-8: формулировка риска ----------
RISK = {
    'for/investors/index.html': (
        'Ваша сделка — с понятным риском',
        'Ваша сделка — риск виден до решения'),
    'en/for/investors/index.html': (
        'Your deal — with a clear view of the risk',
        'Your deal — the risk is visible before you decide'),
    'de/for/investors/index.html': (
        'Ihr Abschluss — mit klarem Blick auf das Risiko',
        'Ihr Abschluss — das Risiko ist vor der Entscheidung sichtbar'),
}
for p, (old, new) in RISK.items():
    s = rd(p)
    assert old in s, (p, 'risk phrase missing')
    assert s.count(old) == 1, (p, s.count(old))
    wr(p, s.replace(old, new, 1))

# ---------- C6 ----------
def here_line(txt, label, href, en=False):
    enmark = ' <span class="nvm-en">(EN)</span>' if en else ''
    hrefl = ' hreflang="en"' if en else ''
    return ('<p class="nvm-here-line" id="you-are-here">%s '
            '<a href="%s"%s>%s%s →</a></p>') % (txt, href, hrefl, label, enmark)

C6 = {
    'for/investors/index.html': here_line(
        'Вы здесь, если вам показали актив и нужно понять, какой риск снимает следующий этап и стоит ли разговор.',
        'Открыть состояние актива на дату (пример)', '/mvp/kabinet/#obrazec'),
    'en/for/investors/index.html': here_line(
        'You are here if you have been shown an asset and need to see which risk the next stage removes, and whether a conversation is worth having.',
        'Open the asset’s status as of a given date (example)', '/en/mvp/kabinet/#obrazec'),
    'de/for/investors/index.html': here_line(
        'Sie sind hier, wenn Ihnen ein Asset gezeigt wurde und Sie klären müssen, welches Risiko die nächste Phase beseitigt und ob sich ein Gespräch lohnt.',
        'Den Stand des Assets zum Stichtag öffnen (Beispiel)', '/en/mvp/kabinet/#obrazec', True),
}
KEEP6 = [
    '/mvp/lsm/', '/en/mvp/lsm/', '/de/mvp/lsm/',
    '/example/investors/', '/en/example/investors/',
]
for p, blk in C6.items():
    s = rd(p)
    assert 'id="you-are-here"' not in s, p
    m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
    assert m, p
    s = s[:m.end()] + blk + s[m.end():]
    s = ensure_css(s)
    # прежние ссылки не должны пропасть (где они были)
    wr(p, s)

# ---------- C7 ----------
C7 = {
    'for/technology-buyers/index.html': (
        'Сначала ваша задача — потом технология',
        here_line(
            'Вы здесь, если есть производственная задача и нужно найти технологию под неё, а не листать каталог.',
            'Найти технологию под задачу', '/catalog/problems/find-technology/')),
    'en/for/technology-buyers/index.html': (
        'Your problem first — then the technology',
        here_line(
            'You are here if you have a production problem and need to find a technology for it, rather than browse a catalogue.',
            'Find a technology for your task', '/en/catalog/problems/find-technology/')),
    'de/for/technology-buyers/index.html': (
        'Zuerst Ihre Aufgabe — dann die Technologie',
        here_line(
            'Sie sind hier, wenn Sie eine Produktionsaufgabe haben und eine Technologie dafür finden müssen — und nicht den Katalog durchblättern.',
            'Technologie zur Aufgabe finden', '/en/catalog/problems/find-technology/', True)),
}
for p, (h2, blk) in C7.items():
    s = rd(p)
    assert 'id="you-are-here"' not in s, p
    # вставить сразу после H2 блока задачи
    pat = r'(<h2[^>]*>\s*%s\s*</h2>)' % re.escape(h2)
    m = re.search(pat, s)
    assert m, (p, h2)
    s = s[:m.end()] + blk + s[m.end():]
    s = ensure_css(s)
    wr(p, s)

# ---------- C3 ----------
# метки: create / develop / realise
TAGS = {
    'ru': {
        'create': 'Создать', 'develop': 'Развить', 'realise': 'Реализовать',
        'all': 'Все', 'stage': 'Стадия', 'domain': 'Область',
        'med': 'медтех', 'bio': 'биотех',
        'note': 'К области инструмент заранее не привязан — список не сужается.',
        'h2': 'Инструменты для вашей работы',
        'aria': 'Фильтр инструментов по стадии и области',
    },
    'en': {
        'create': 'Create', 'develop': 'Develop', 'realise': 'Realise',
        'all': 'All', 'stage': 'Stage', 'domain': 'Field',
        'med': 'medtech', 'bio': 'biotech',
        'note': 'Tools are not pre-assigned to a field — the list does not narrow.',
        'h2': 'Tools for your work',
        'aria': 'Filter tools by stage and field',
    },
    'de': {
        'create': 'Schaffen', 'develop': 'Entwickeln', 'realise': 'Realisieren',
        'all': 'Alle', 'stage': 'Phase', 'domain': 'Bereich',
        'med': 'Medtech', 'bio': 'Biotech',
        'note': 'Werkzeuge sind keinem Bereich fest zugeordnet — die Liste wird nicht eingegrenzt.',
        'h2': 'Werkzeuge für Ihre Arbeit',
        'aria': 'Werkzeuge nach Phase und Bereich filtern',
        'intro': 'Ein Methodenavigator für alle Rollen. Hier: um die Technologie zu entwickeln und die nächste Prüfung festzulegen.',
        'muted1': 'Andere Datenbanken werden über API angebunden; fertige Anbindungen und Integrationen gibt es in dieser Ausgabe nicht.',
        'muted2': 'Prüfungen von Nachweisen, Rechten und Sicherheit bleiben eingeschaltet. Es sind dieselben Methoden wie für Investor und Fonds.',
    },
}

# label (visible text of the existing button) -> stages + tag text per lang
# stages keys: create, develop, realise
def tag_text(lang, stages):
    L = TAGS[lang]
    order = ['create', 'develop', 'realise']
    return ', '.join(L[k] for k in order if k in stages)

# map by exact visible label
TOOL_STAGES = {
    'Паспорт': ['create', 'develop', 'realise'],
    'Passport': ['create', 'develop', 'realise'],
    'Asset-Pass': ['create', 'develop', 'realise'],
    'Навыки': ['develop'],
    'Skills': ['develop'],
    'Fähigkeiten': ['develop'],
    'Модели': ['realise'],
    'Models': ['realise'],
    'Modelle': ['realise'],
    'Фонд знаний': ['create', 'develop'],
    'Knowledge base': ['create', 'develop'],
    'Wissensfund': ['create', 'develop'],
    'Клиника': ['develop'],
    'Clinical': ['develop'],
    'Klinik': ['develop'],
    'ЕАЭС': ['develop'],
    'EAEU': ['develop'],
    'EAWU': ['develop'],
    'Патенты и права': ['develop', 'realise'],
    'Patents and rights': ['develop', 'realise'],
    'Patente und Rechte': ['develop', 'realise'],
    'Доступ на рынок': ['develop', 'realise'],
    'Market access': ['develop', 'realise'],
    'Marktzugang': ['develop', 'realise'],
    'Экономика': ['realise'],
    'Economics': ['realise'],
    'Wirtschaftlichkeit': ['realise'],
    'Управление проектом': ['develop'],
    'Project management': ['develop'],
    'Projektsteuerung': ['develop'],
}

FILTER_JS = '''<script>
(function(){
  var root=document.querySelector('[data-nv-tools]');
  if(!root) return;
  var stage='all', domain='all';
  var note=root.querySelector('.nvm-domain-note');
  function apply(){
    var nodes=root.querySelectorAll('a.nvm-tool');
    for(var i=0;i<nodes.length;i++){
      var a=nodes[i];
      var st=(a.getAttribute('data-stage')||'').split(/\\s+/);
      var show=(stage==='all'||st.indexOf(stage)>=0);
      if(show){a.removeAttribute('hidden'); a.style.removeProperty('display');}
      else {a.setAttribute('hidden','hidden'); a.style.display='none';}
    }
    if(note) note.hidden = (domain==='all');
  }
  root.addEventListener('click', function(e){
    var b=e.target.closest('button[data-stage],button[data-domain]');
    if(!b||!root.contains(b)) return;
    var key=b.hasAttribute('data-stage')?'data-stage':'data-domain';
    if(key==='data-stage') stage=b.getAttribute('data-stage');
    else domain=b.getAttribute('data-domain');
    var group=root.querySelectorAll('button['+key+']');
    for(var i=0;i<group.length;i++) group[i].setAttribute('aria-pressed', group[i]===b?'true':'false');
    apply();
  });
})();
</script>'''

def toolbar(lang):
    L = TAGS[lang]
    def btns(attr, keys):
        out = ['<button type="button" %s="all" aria-pressed="true">%s</button>' % (attr, L['all'])]
        for k, lab in keys:
            out.append('<button type="button" %s="%s" aria-pressed="false">%s</button>' % (attr, k, lab))
        return ''.join(out)
    return (
        '<div class="nvm-filters" role="group" aria-label="%s">'
        '<div class="nvm-fg"><span class="nvm-flab">%s</span>%s</div>'
        '<div class="nvm-fg"><span class="nvm-flab">%s</span>%s</div>'
        '<p class="nvm-domain-note" hidden>%s</p>'
        '</div>'
    ) % (
        L['aria'],
        L['stage'],
        btns('data-stage', [('create', L['create']), ('develop', L['develop']), ('realise', L['realise'])]),
        L['domain'],
        btns('data-domain', [('medtech', L['med']), ('biotech', L['bio'])]),
        L['note'],
    )

def tag_link(m, lang):
    href, inner = m.group(1), m.group(2)
    text = re.sub(r'<[^>]+>', '', inner)
    text = re.sub(r'\s+', ' ', text).strip()
    # drop a possible trailing (EN)
    text_key = re.sub(r'\s*\(EN\)\s*$', '', text).strip()
    if text_key not in TOOL_STAGES:
        return m.group(0)
    stages = TOOL_STAGES[text_key]
    tag = tag_text(lang, stages)
    ds = ' '.join(stages)
    # keep original inner (icon + label), append visible stage tag
    return '<a class="nvm-tool" href="%s" data-stage="%s">%s<span class="nvm-stagetag">%s</span></a>' % (
        href, ds, inner, tag)

def process_skbtns_in(chunk, lang):
    def fix_block(bm):
        inner = bm.group(1)
        inner2 = re.sub(r'<a href="([^"]+)"[^>]*>(.*?)</a>', lambda m: tag_link(m, lang), inner, flags=re.S)
        return '<div class="skbtns">%s</div>' % inner2
    return re.sub(r'<div class="skbtns">(.*?)</div>', fix_block, chunk, flags=re.S)

def wrap_existing(path, lang, h2):
    s = rd(path)
    start = s.find('<article class="thought"><h2>%s</h2>' % h2)
    assert start >= 0, (path, h2)
    # от article до абзаца после второго skbtns (muted), не включая paynote
    # ищем конец второго skbtns после start, затем следующий muted p
    rest = s[start:]
    blocks = list(re.finditer(r'<div class="skbtns">.*?</div>', rest, re.S))
    assert len(blocks) >= 2, (path, len(blocks))
    second_end = blocks[1].end()
    muted = re.search(r'<p class="muted">.*?</p>', rest[second_end:], re.S)
    assert muted, path
    end = start + second_end + muted.end()
    chunk = s[start:end]
    # вставить переключатель после первого <p> (вводного) внутри article
    intro = re.search(r'(<article class="thought"><h2>%s</h2>)(<p>.*?</p>)' % re.escape(h2), chunk, re.S)
    assert intro, path
    chunk = chunk[:intro.end()] + toolbar(lang) + chunk[intro.end():]
    chunk = process_skbtns_in(chunk, lang)
    # проверить, что все 10 помечены
    tagged = chunk.count('class="nvm-tool"')
    assert tagged == 10, (path, tagged)
    wrapped = '<div class="nvm-tools" data-nv-tools>%s%s</div>' % (chunk, FILTER_JS)
    s = s[:start] + wrapped + s[end:]
    s = ensure_css(s)
    wr(path, s)

wrap_existing('for/startups/index.html', 'ru', 'Инструменты для вашей работы')
wrap_existing('en/for/startups/index.html', 'en', 'Tools for your work')

# DE: блока не было — добавляем
DE_TOOLS = [
    ('Asset-Pass', '/en/mvp/kabinet/', True, ['create', 'develop', 'realise']),
    ('Fähigkeiten', '/de/mvp/lsm/#skills', False, ['develop']),
    ('Modelle', '/en/catalog/brands/licvera/calculator/', True, ['realise']),
    ('Wissensfund', '/de/catalog/', False, ['create', 'develop']),
    ('Klinik', '/de/mvp/lsm/#skills', False, ['develop']),
    ('EAWU', '/de/mvp/lsm/#skills', False, ['develop']),
    ('Patente und Rechte', '/de/mvp/lsm/#skills', False, ['develop', 'realise']),
    ('Marktzugang', '/de/mvp/lsm/#skills', False, ['develop', 'realise']),
    ('Wirtschaftlichkeit', '/de/mvp/lsm/#skills', False, ['realise']),
    ('Projektsteuerung', '/de/mvp/lsm/#skills', False, ['develop']),
]

def de_tool_link(name, href, en, stages):
    enmark = '<span class="nvm-en"> (EN)</span>' if en else ''
    hrefl = ' hreflang="en"' if en else ''
    tag = tag_text('de', stages)
    return ('<a class="nvm-tool" href="%s"%s data-stage="%s">%s%s'
            '<span class="nvm-stagetag">%s</span></a>') % (
        href, hrefl, ' '.join(stages), name, enmark, tag)

def de_block():
    L = TAGS['de']
    first = DE_TOOLS[:4]
    second = DE_TOOLS[4:]
    a = ''.join(de_tool_link(*x) for x in first)
    b = ''.join(de_tool_link(*x) for x in second)
    return (
        '<div class="nvm-tools nvm-tools-de" data-nv-tools>'
        '<article class="thought">'
        '<h2>%s</h2>'
        '<p>%s</p>'
        '%s'
        '<div class="skbtns">%s</div>'
        '<p class="muted">%s</p>'
        '</article>'
        '<div class="skbtns">%s</div>'
        '<p class="muted">%s</p>'
        '%s</div>'
    ) % (L['h2'], L['intro'], toolbar('de'), a, L['muted1'], b, L['muted2'], FILTER_JS)

p = 'de/for/startups/index.html'
s = rd(p)
assert 'Werkzeuge für Ihre Arbeit' not in s, p
assert 'data-nv-tools' not in s, p
assert '</main>' in s, p
s = s.replace('</main>', de_block() + '</main>', 1)
s = ensure_css(s)
wr(p, s)

print('OK b13_round4')
