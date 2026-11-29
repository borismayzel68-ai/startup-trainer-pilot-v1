"""Сборка 12: после EN-зеркала — подсказка в JS паспорта больше не обещает загрузку файла (RU и EN)."""
import sys
root = sys.argv[1]
R = [('assets/mvp-kab.js', 'Чтобы продолжить позже, сохраните файл: при загрузке паспорт восстановится.', 'Сохранённый файл остаётся у вас; загрузка файлов отключена в открытой учебной версии.'),
     ('assets/en/mvp-kab.js', 'To continue later, save the file: the passport will be restored when you load it.', 'The saved file stays with you; file upload is disabled in the open training version.')]
for f, a, b in R:
    p = f'{root}/{f}'; t = open(p, encoding='utf-8').read(); assert t.count(a) == 1, (f, t.count(a)); open(p, 'w', encoding='utf-8').write(t.replace(a, b))
print('public_b12_post: kabinet JS hint updated (RU, EN)')
