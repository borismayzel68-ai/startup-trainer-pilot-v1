"""Собирает templates/cabinet_project.html из эталона docs/design/kabinet_v0.3.6_reference.html (SHA-256 проверяется):
CSS и разметка эталона сохранены; убраны учебный переключатель и localStorage-модель, второй <script> заменён на
scripts/cabinet_v04.js (серверное состояние). Запуск из корня: python scripts/build_cabinet_template.py"""
import hashlib, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
ref = (R / "docs/design/kabinet_v0.3.6_reference.html").read_bytes()
assert hashlib.sha256(ref).hexdigest() == "2328661a7a7f0ddc7e3b8c1f22a72b266db89d0f2275d9ad3503585ce4699c46", "эталон изменён"
s = ref.decode("utf-8")
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
start = s.index('<div class="demo">'); end = s.index('</div>\n\n<nav')
sub(s[start:end + 6], '<div class="demo"><span><b>Тестовая среда · v0.4</b> — только вымышленные данные. Вопросы и ответы хранятся на сервере; сообщения (письма, Telegram) не отправляются. Вы вошли как: <b id="who-role"></b></span><form id="logout-form" method="post" action="/auth/logout" style="margin:0"><input type="hidden" name="csrf_token" value="__CSRF__"><button class="btn" type="submit" style="min-height:36px">Выйти</button></form><span>Дата примера: <b id="upd">06.12.2026</b></span></div>')
sub("Пример истории общения. Ответы на вопросы в учебном режиме сохраняются в разделе «Вопросы».", "Пример истории общения. Ответы на вопросы сохраняются на сервере в разделе «Вопросы».")
sub("Реальная отправка отключена.", "Отправка писем и сообщений отключена.")
sub("Отправка документов отключена в примере.", "Загрузка файлов отключена: к ответу можно приложить только ссылку.")
sub("Если подходящего вопроса нет, в учебном режиме отдельное обращение недоступно.", "Если подходящего вопроса нет, отдельное обращение пока недоступно.")
sub("Ответы сохраняются только в учебном режиме.", "Ответы сохраняются на сервере.")
sub("В этом примере согласия не собираются.", "В тестовой среде согласия не собираются.")
sub("Учебный файл · нет авторизации и серверной синхронизации. Не вводите конфиденциальные данные.", "Тестовая среда. Не вводите конфиденциальные данные. Черновики ответов хранятся в этом браузере; на общем компьютере приватность не гарантируется.")
sub('<title>Кабинет основателя · учебная проверка</title>', '<title>Кабинет проекта</title>')
i = s.index('<script>\n\n{'); j = s.index('</script>', i)
head, tail = s[:i], s[j:]
js = (R / "scripts/cabinet_v04.js").read_text(encoding="utf-8")
head = head.replace("__CSRF__", "{% endraw %}{{ boot.csrf }}{% raw %}")
# boot-данные вставляются через tojson до JSON-блока case; всё остальное — в {% raw %}
k = head.index('<script id="case"')
out = "{% raw %}" + head[:k] + '{% endraw %}<script id="srv" type="application/json">{{ boot|tojson }}</script>{% raw %}' + head[k:] + "<script>" + js + tail + "{% endraw %}\n"
(R / "templates/cabinet_project.html").write_text(out, encoding="utf-8")
print("ok", len(out))
