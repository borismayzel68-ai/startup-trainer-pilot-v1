import re, glob, os, json
from html.parser import HTMLParser
CYR = re.compile('[А-Яа-яЁё]')
def norm(t): return re.sub(r'\s+', ' ', t).strip()
def pages(root):
    ps = sorted(glob.glob(root + '/**/index.html', recursive=True))
    ps = [p for p in ps if '/en/' not in p[len(root):]]
    home = os.path.join(root, 'index.html'); ps.remove(home); return [home] + ps
class Tok(HTMLParser):
    """Делит HTML на куски: теги (с атрибутами) и текст, сохраняя исходник."""
    def __init__(s):
        super().__init__(convert_charrefs=False); s.out = []; s.raw = None
    def handle_starttag(s, t, a): s.out.append(('tag', s.get_starttag_text(), t, a))
    def handle_startendtag(s, t, a): s.out.append(('tag', s.get_starttag_text(), t, a))
    def handle_endtag(s, t): s.out.append(('raw', f'</{t}>', t, None))
    def handle_data(s, d): s.out.append(('text', d, None, None))
    def handle_entityref(s, n): s.out.append(('text', f'&{n};', None, None))
    def handle_charref(s, n): s.out.append(('text', f'&#{n};', None, None))
    def handle_comment(s, d): s.out.append(('raw', f'<!--{d}-->', None, None))
    def handle_decl(s, d): s.out.append(('raw', f'<!{d}>', None, None))
    def handle_pi(s, d): s.out.append(('raw', f'<?{d}>', None, None))
def tokens(html):
    t = Tok(); t.feed(html); t.close()
    # склеить соседние текстовые куски (entity внутри текста)
    out = []
    for x in t.out:
        if x[0] == 'text' and out and out[-1][0] == 'text': out[-1] = ('text', out[-1][1] + x[1], None, None)
        else: out.append(x)
    return out
ATTRS = ('alt', 'aria-label', 'title', 'placeholder', 'content', 'value', 'data-l', 'label', 'data-tip', 'data-title')
def js_strings(src):
    return [m.group(2) for m in re.finditer(r'(["\'`])((?:\\.|(?!\1).)*?)\1', src) if CYR.search(m.group(2))]
