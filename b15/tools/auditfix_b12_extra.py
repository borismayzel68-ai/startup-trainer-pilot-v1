#!/usr/bin/env python3
"""Доп. правки по независимому аудиту 10.11 (A–D). Запускается после auditfix_b12.py, до build_de_b12.py.
A — главная: «Открываем новые возможности для научных технологий» (4 шага + оговорка);
B — главная: процесс работы с заказчиком (5 шагов), «машина/человек» → «система/люди»;
D — меньше эмодзи: цветные кружки-эмодзи в карточках → нейтральные точки в цветах бренда.
(C — разделение Продукт/Навык/Инструмент — в auditfix_snip.methods_main.)"""
import os, re, sys, glob, html as H
root = sys.argv[1] if len(sys.argv) > 1 else 'preview'
log = {}
def cnt(k, n): log[k] = log.get(k, 0) + n

A = {'ru': dict(h='Открываем новые возможности для научных технологий',
   steps=[('Находим плохо удовлетворённую потребность', 'у кого задача сейчас решается плохо, долго или дорого'),
          ('Ищем альтернативные применения', 'где ещё технология может работать, кроме исходной задачи'),
          ('Проверяем', 'полезность, конкурентов, права и готовность платить'),
          ('Планируем следующий опыт', 'один недорогой шаг с реальным покупателем')],
   note='Это метод работы, а не обещание создать рынок.'),
 'en': dict(h='Opening new opportunities for scientific technologies',
   steps=[('Find a poorly met need', 'who solves the task badly, slowly or at high cost today'),
          ('Look for alternative applications', 'where else the technology can work beyond the original task'),
          ('Check', 'usefulness, competitors, rights and willingness to pay'),
          ('Plan the next experiment', 'one low-cost step with a real buyer')],
   note='This is a working method, not a promise to create a market.')}
B = {'ru': dict(h='Как идёт работа: система предлагает, вы решаете', hs='Итог: как идёт работа — система предлагает, вы решаете',
   steps=[('Вы формулируете задачу', 'что нужно решить и к какому сроку'),
          ('Определяем нужные проверки', 'научные, рыночные, правовые, финансовые'),
          ('Составляем программу развития', 'работы, ответственные, сроки, бюджет'),
          ('Обновляется паспорт проекта', 'а из него — паспорт актива'),
          ('Вы принимаете решение', 'продолжать, изменить, лицензия или стоп')]),
 'en': dict(h='How the work goes: the system proposes, you decide', hs='Summary: how the work goes — the system proposes, you decide',
   steps=[('You state the task', 'what needs solving and by when'),
          ('We define the checks needed', 'scientific, market, legal, financial'),
          ('We draw up a development programme', 'work, owners, deadlines, budget'),
          ('The project passport is updated', 'and the asset passport with it'),
          ('You make the decision', 'continue, change, licence or stop')])}
def ol(steps):
    e = H.escape
    return '<ol class="nvo">' + ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in steps) + '</ol>'

def home(t, L):
    a = A[L]
    t2, n = re.subn(r'(<h2 id="no-h">(?:<span class="s2n">[^<]*</span> ?)?)[^<]*(</h2>)', lambda m: m.group(1) + a['h'] + m.group(2), t, count=1); cnt('A h2', n); t = t2
    # список шагов после s2list/situ → 4 шага + оговорка
    i = t.find('id="new-opportunities"'); j = t.find('</section>', i)
    sec = t[i:j]
    sec2, n = re.subn(r'<ol class="(?:flow nflow|tls)">.*?</ol>', lambda m: ol(a['steps']) + f'<p class="nvo-note"><b>{H.escape(a["note"])}</b></p>', sec, count=1, flags=re.S); cnt('A steps', n)
    t = t[:i] + sec2 + t[j:]
    b = B[L]
    # b12: простой раздел ty2
    t2, n = re.subn(r'(<section aria-labelledby="ty2" class="band"><h2 id="ty2">)[^<]*(</h2>)', lambda m: m.group(1) + b['h'] + m.group(2) + ol(b['steps']), t, count=1); cnt('B b12', n); t = t2
    # b12s: «12. Итог: …» с рамкой
    t2, n = re.subn(r'(<h2 id="ty2"><span class="s2n">[^<]*</span> ?)[^<]*(</h2>)(<div class="frame big">)', lambda m: m.group(1) + b['hs'] + m.group(2) + ol(b['steps']) + m.group(3), t, count=1); cnt('B b12s', n); t = t2
    return t

MACH_RU = [(r'Машина и человек', 'Система и люди'), (r'Что делает машина, а что человек\?', 'Что делает система, а что люди?'),
           (r'машинных вероятностей', 'автоматических вероятностей'), (r'\bМашина\b', 'Система'), (r'\bмашина\b', 'система')]
MACH_EN = [(r'Machine and human', 'System and people'), (r'What does the machine do, and what does the person do\?', 'What does the system do, and what do people do?'),
           (r'no machine probabilities', 'no automatic probabilities'), (r'Many rounds of clarification', 'Repeated back-and-forth clarification'), (r'\bThe machine\b', 'The system'), (r'\bthe machine\b', 'the system')]
EMO = [('🟢 ', 'ok'), ('🟡 ', 'warn'), ('🔴 ', 'bad')]
CSS = '''
/* аудит 10.11 доп. A–D */
.nvo{list-style:none;counter-reset:nvo;margin:14px 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
.nvo li{counter-increment:nvo;border:1px solid rgba(242,182,90,.45);border-radius:14px;background:#070E24;padding:12px 14px}
.nvo li::before{content:counter(nvo);display:inline-block;min-width:1.7em;height:1.7em;line-height:1.7em;text-align:center;border-radius:50%;background:#F2B65A;color:#041029;font-weight:800;margin-bottom:6px}
.nvo b{display:block}.nvo span{display:block;color:var(--muted,#BACECB);font-size:.94rem;margin-top:2px}
.nvo-note{border-left:3px solid #F2B65A;padding-left:10px}
.nvd{display:inline-block;width:.62em;height:.62em;border-radius:50%;margin-right:.45em;vertical-align:.05em}.nvd.ok{background:#4FD69C}.nvd.warn{background:#F5C451}.nvd.bad{background:#FF7D6E}
'''
for p in sorted(glob.glob(root + '/**/*', recursive=True)):
    if not os.path.isfile(p) or not re.search(r'\.(html|txt|css)$', p): continue
    rel = p[len(root) + 1:]
    if rel.startswith('de/') or rel.startswith('assets/de/'): continue
    L = 'en' if rel.startswith('en/') else 'ru'
    t = open(p, encoding='utf-8').read(); o = t
    if rel == 'assets/style.css':
        if 'аудит 10.11 доп.' not in t: t += CSS
    elif rel.endswith('.css'): continue
    else:
        if rel in ('index.html', 'en/index.html'): t = home(t, L)
        for a, b in (MACH_EN if L == 'en' else MACH_RU):
            t, n = re.subn(a, b, t); cnt('mach ' + a, n)
        if rel.endswith('.html'):
            for e, k in EMO:
                n = t.count('<p class="s">' + e); t = t.replace('<p class="s">' + e, f'<p class="s"><span aria-hidden="true" class="nvd {k}"></span>'); cnt('D ' + k, n)
    if t != o: open(p, 'w', encoding='utf-8').write(t)
print('auditfix_b12_extra:', ', '.join(f'{k}={v}' for k, v in log.items()))
