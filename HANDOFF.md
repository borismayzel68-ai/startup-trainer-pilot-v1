# HANDOFF (индекс)

## PM-01-DEV-006 — S5 scope (Refs #15, #55)
- Исправление: фильтр списка и карточки по существующим грантам portfolio; синтетика. Регрессионные тесты добавлены; CI и независимое ревью обязательны.
- B1 (ревью 7478380561): добавлены `test_pm006_s5_real_authstore_session` и `..._revoke_and_block` — реальный AuthStore (SQLite memory) + `session["uid"]`, фикстура `http` из test_mos4_portfolio, без monkeypatch `current_user`. Проверено: scoped investor видит только SYN-S5-02, SYN-S5-01 → 403, founder/expert → 403, анонимно 401; отзыв гранта и блокировка закрывают доступ (403), после разблокировки доступ возвращается. Лог: `tests/test_pm006_s5_scope.py` → 11 passed; полный `python -m pytest -q` → 1127 passed, 8 skipped, 1 warning, 35 subtests passed. На базовом blueprint (72b306a) тест scope падает, revoke/block проходит (это слой auth, не код S5). Дефектов не найдено; права и пороги не менялись. B2/B3 остаются HOLD. S4 не принят, пороги не изменены. Откат — не вливать PR.


Подробный handoff ведётся по задачам в `docs/handoff/<issue>.md`; здесь — только ссылки. При каждом коммите обновляется файл своей задачи (и эта таблица, если появилась новая задача).

## HQ-030 порция B: S4-UI-MVP (Claude, ветка `claude/issue-15-20261207-1120` поверх порции A, 07.12; Refs #15) — ВЫСОКИЙ РИСК (`promise_ledger/`, `templates/`)
- Новые адреса `GET /s4/ui` и `GET /s4/ui/companies/<cid>` (`promise_ledger/ui.py`, `templates/s4_ui.html`, extends `base.html`). Чтение — через `Ledger` под Principal из сессии; действия — запросы страницы к существующему JSON-API `/s4/*` с CSRF-заголовком `X-CSRF-Token` из `base.html` (как в auth.py). Второго реестра, новой роли и миграций нет; owner/fund_staff, 008 и Human Gate сохранены. Роли UI: owner, fund_staff, founder (investor/expert — 403).
- Основатель: отчёт с обещаниями, предложить статус с доказательством (CLAIM), история ревизий, только открытые ему вопросы и ответ. Аналитик: просмотр, «Подтвердить» (другим аккаунтом; своя запись — кнопки нет, API даёт 403 same_account), вопрос, «Открыть основателю» (release; ничего не отправляется), отметка получения, проверка просрочек.
- Отдельно показано: CLAIM / FACT, кандидат MISS (в т.ч. «просрочка»), «риски по thesis_bearing/missing_from_update неизвестны», пустые состояния, ошибка 403/401/503 (без текста исключений и чужих id). Текст пользователя — автоэкранирование Jinja; тест на `<script>`.
- Тесты `tests/test_hq030_s4_ui.py` (реальные разные сессии, отрицательные права, CSRF, escaping, 503). Логи: `docs/handoff/hq030_portion_b_pytest.log` (PG+SQLite: 1202 passed, 8 skipped; только SQLite: 1170 passed, 40 skipped).
- НЕ проверено: JS страницы в браузере (browser test недоступен — готовность UI не заявляется); в меню шапки (`shell_menu.py`) ссылки на `/s4/ui` не добавлены (нужна правка ACCESS_MATRIX/#114); стенд, миграция 008 на стенде. Самоприёмки нет. Откат: `git revert` коммита.

## HQ-030 порция A: компании из ledger в S5, неполнота оценки, точные rollback-тесты (Claude, ветка `claude/issue-15-20261207-1120` поверх `d0fc8fe`, 07.12; Refs #15) — ВЫСОКИЙ РИСК (`promise_ledger/`, `s5_monitor/`)
- S5 `/s5/today` показывает не только шесть COMPANIES, но и синтетические компании из общего ledger (`LedgerStore.synthetic_company_ids`): права считаются до чтения (в SQL идут только id из грантов пользователя, при `*` — все), несинтетические компании не листятся, чужие id в ответ не попадают. Для такой компании финансов и тезиса нет и они не выдумываются: `state=UNEVALUATED`, цвет не ставится, показывается сводка обещаний (`promises_summary`: FACT / CLAIM / кандидат MISS отдельно).
- Новое поле `assessment {complete, gaps, note}` отдельно от цвета. Пробелы: `ledger_denied`, `ledger_unavailable`, `thesis_bearing_unknown`, `missing_from_update_unknown`, `financial_or_thesis_data_absent`. Границы D68 не менялись. При `ledger_denied`/`ledger_unavailable` GREEN не выставляется (UNEVALUATED); RED/YELLOW сохраняются с пометкой. Сбой базы отличается от отказа по правам (`registry_status`: ok / denied / unavailable / not_connected; деталь компании из ledger при сбое — 503 без текста исключения).
- Кандидат MISS в FACT не превращается (подтверждение — только `/s4/.../confirm` другим owner/fund_staff).
- Rollback-тесты: явная параметризация sqlite/postgres, шпион над соединением доказывает порядок INSERT (событие ok, первое обещание ok, второе — ошибка), точные исключения (sqlite3.IntegrityError / psycopg UniqueViolation / NotNullViolation), обе записи отсутствуют после отката. Postgres: схема из `scripts/hq018_migrate.py` (идемпотентно).
- Новый HTTP-цикл `tests/test_hq030_s4_s5_http_cycle.py`: create/propose/confirm → S5 list/detail на SYN-S4-NEW1, самоподтверждение, чужой scope, недоступный ledger.
- Логи: `docs/handoff/hq030_portion_a_pytest.log` (PG+SQLite: 1194 passed, 8 skipped; только SQLite: 1162 passed, 40 skipped). Не проверялось: стенд, миграция 008 на стенде. Самоприёмки нет, нужна независимая приёмка. Откат: `git revert` коммита.

## HQ-030: связка S5 с общим ledger, D68 9/12, атомарный отчёт (Claude, ветка `claude/issue-15-20261207-1033` поверх `78e7538`, 07.12; Refs #15, #155) — ВЫСОКИЙ РИСК (`promise_ledger/`, `s5_monitor/`)
- S5 `/s5/today[/<id>]` берёт обещания из общего ledger под правами пользователя (`promises_source: ledger`; без ledger — синтетический срез, `synthetic_fixture`). Доступ #151 (SHA `06268b1`, cherry-pick `d6d6073`+`06268b1`) сохранён. Второй таблицы нет.
- D68: движок S5 использует `portfolio/rag.py` (красный <9, жёлтый 9–12 включительно, зелёный >12); default 6/9 удалён. Ключ `runway_yellow_below` принимается как синоним `runway_yellow_upto`. Синтетические данные не менялись: цвета SYN-S5-03 и -05 теперь RED (были YELLOW), SYN-S5-06 — YELLOW (был GREEN); тесты обновлены с комментариями.
- `thesis_bearing`/`missing_from_update` ledger не хранит: в ответе `unknown_signals` и `risk_absence_proven: false`, отсутствие риска не считается доказанным. Цвет из-за этого не меняется (решение исполнителя, обратимо).
- Отчёт и обещания пишутся одной транзакцией (`LedgerStore.append_report`); тесты отката на SQLite и PostgreSQL. Роли owner/fund_staff, 008/009, PR #154 не тронуты. Лог: `docs/handoff/hq030_s5_link_pytest.log`. Не проверено: стенд, миграция 008 на стенде, конфликт 008 с #114 (только смотрел), правовая достаточность consent_ref. Самоприёмки нет.

## HQ-030 каноническая ветка `feat/hq-030-s4-investor-update` (Claude, 07.12; Refs #15)
- Ветка создана от `claude/hq030-s4-promise-ledger-v02` (`031745d`, PR #154) без изменений кода; пороги runway не менялись (красный <9, жёлтый 9–12, Д-68), значение <6 из старого issue не вводилось — нужно решение владельца. Соответствие всей S4 v0.2 НЕ заявляется: спецификация Drive недоступна. pytest: см. `docs/handoff/hq030_canonical_pytest.log`. Приёмка — не автор.

## HQ-030 / PM-01-DEV-006 · S4 v0.2 единый реестр обещаний S4/S5 (Claude, ветка `claude/hq030-s4-promise-ledger-v02`, 07.12; Refs #15) — ВЫСОКИЙ РИСК (`app.py`, `db/migrations/008`)
- Новый пакет `promise_ledger/` (хранилище только на дописывание, правила 1–10, маршруты `/s4/*`), миграция `008_promise_ledger.sql` (+ down), регистрация в `app.py`, строки в `docs/ACCESS_MATRIX.md`. pytest SQLite: 1136 passed, 37 skipped; Postgres: 1165 passed, 8 skipped (`docs/handoff/hq030_s4_v02_pytest_*.log`). Пороги runway, #152, #15, секреты, CI не тронуты. Blind QA Gate не пройден — нужен другой ревьюер. Подробно — `docs/handoff/hq030-s4-v02.md`.

## T-403 шаги 1–2 (FEAT-004, 14.11): формат `detail` журнала просмотров — на согласование Борису (Claude, Refs #114)
- Только документ `docs/handoff/114_T403_format.md`: как пишется запись сейчас, вариант А (рекомендуется) и Б, вопрос «Принять А?». Код, тесты, схема, права не менялись. pytest: 1091 passed, 8 skipped (`docs/handoff/114_T403_pytest.log`). Шаги 3–5 — после ответа Бориса.

## T-305 убрать «Код доступа», #114 / FEAT-003 (Claude, ветка `claude/issue-114-20261113-0628`, 13.11) — ВЫСОКИЙ РИСК (`app.py`)
- Убраны проверка `invite_code` в `/api/start` и константа `INVITE_CODE` в `app.py`; защита — `require_role` (вход, роль, scope). Тесты кода заменены (`tests/test_t304_api_start.py::TestNoInviteCodeT305`), чек-лист `docs/for-sergey/02…:58` обновлён. pytest: 1059 passed, 7 skipped (`docs/handoff/114_T305_pytest.log`). Переменная `INVITE_CODE` в окружении и `tests.yml` не тронуты. Подробно — `docs/handoff/114.md`.

## T-302 форма «Начать» не «молчит», #114 / FEAT-003 (Claude, ветка `claude/issue-114-20261111-1024`, 11.11)
- Только `templates/index.html` (`startSession()`: индикатор, блокировка, любой ответ) и `tests/test_t302_start_form_js.py`. pytest: 1048 passed, 7 skipped (`docs/handoff/114_T302_pytest.log`). Сервер, коды ошибок, `AUTH_ALLOWLIST`, `INVITE_CODE` не тронуты. Подробно — `docs/handoff/114.md`.

## FEAT-002 кабинет назначенных ролей, PR #138 (Claude, ветка `feat-002-role-cabinet-20261109`, 10.11; Refs #114) — ВЫСОКИЙ РИСК (`app.py`)
- По FAIL второй модели: влита ветка #140 (`claude/issue-114-20261109-1031`), вторая таблица «роль → ссылки» и `can_train` убраны; `/cabinet` берёт ссылки только из `shell_menu.MENU`, одна карточка на роль (области грантов объединены), «пока не подключены» для ролей без пунктов, пометка Q-002 «нужно решение». Ссылка «Мой кабинет» из шапки убрана: в MENU её нет, а добавление ломает ожидания `test_t203_role_menu.py` (founder ровно `["/"]`); ссылка дана на `home_role.html`. JSON-адреса не ссылаются. pytest: 1027 passed, 7 skipped (`docs/handoff/138_pytest.log`). Откат: revert коммитов ветки или не вливать; схемы и права не менялись. После слияния #140 — перебазировать на master.

## T-203 стартовая страница и меню по роли, #114 / FEAT-002 (Claude, ветка `claude/issue-114-20261109-1031`, 09.11) — ВЫСОКИЙ РИСК (`app.py`)
- `shell_menu.py` (таблица роль → пункты, источник — строки ACCESS_MATRIX), меню в `base.html`, `GET /` по роли (`home_role.html` для ролей без сценария основателя). 22 теста (`tests/test_t203_role_menu.py`), pytest: 1003 passed, 7 skipped (`docs/handoff/114_T203_pytest.log`). Q-002 не решён: выбора кабинета нет. Подробно — `docs/handoff/114.md`.

## T-004 оболочка кабинета, #114 (Claude, ветка `claude/issue-114-20261107-0751`, 07.11; 08.11 влит master с #133 buyer) — ВЫСОКИЙ РИСК (`auth.py`: `logout`; `app.py`: `/profile`, `after_request`)
- `templates/base.html` (Nocvela · имя · роли · меню · Профиль · Сообщить о проблеме · Выйти; виджет обратной связи перенесён из `index.html`), `index.html` на нём. `GET /profile`, `POST /profile/revoke-consent` (свой email, сессия завершается, вход только после нового согласия). «Выйти» — форма `POST /auth/logout` с CSRF → 303 на `/auth/login`; для API прежний JSON. HTML-страницы 401/403/404 по-русски для перехода браузера (кроме `/api/*` и `/auth/*`), `no-store` для страниц под сессией. 8 тестов (`tests/test_t004_shell.py`), pytest: 770 passed, 7 skipped (`docs/handoff/114_T004_pytest.log`). Активная роль (T-005) и домашние страницы (T-006) не делались: в шапке перечень ролей. Формат сессии и шлюзы не менялись.

## Роль «Покупатель технологии» (buyer), #132 (Claude, ветка `feat/role-buyer`, 06.11)
- Роль `buyer` заведена в коде (`ROLE_LABELS`, строка в `roles` в 001, ACCESS_MATRIX, FEAT-002 FR-004, seed, тесты). Ни одного рабочего маршрута — запрет по умолчанию. Схема не менялась. Подробно — [docs/handoff/132.md](docs/handoff/132.md). 07.11: влит master (T-002), конфликт был только в этом файле, обе записи сохранены.

## T-002 допуск по приглашениям из БД и блокировка, #114 (Claude, ветка `claude/issue-114-20261105-2024`, 05.11) — ВЫСОКИЙ РИСК
- Миграция `db/migrations/007_access_invites.sql` (+ `down/007_access_invites.down.sql`): `access_invites` с `tenant_id` (TD-007), `users.blocked_at`. `auth_store.py`: DDL SQLite, `create_invite/revoke_invite/active_invites/block_user/unblock_user`; Postgres применяет 001 и 007 при старте (обе идемпотентны). `auth.py`: `allowlist()` = env ∪ приглашения; `blocked_at` проверяется в `current_user()` на каждом запросе; страница «Доступ приостановлен» (`templates/access_blocked.html`, JSON `user_blocked` для API); функции `invite_user/revoke_invite/block_user/unblock_user` с аудитом (почта замаскирована). Формат `AUTH_ALLOWLIST` и шлюзы не менялись. 15 новых тестов (`tests/test_t002_access_invites.py`); в `test_mig005_fund_view.py` в ожидаемый список добавлена 007. pytest: 760 passed, 7 skipped (`docs/handoff/114_T002_pytest.log`). Не сделано: админка (T-003), защита «последнего owner» (относится к экрану роли, T-003). Миграцию на стенде не применяли.

## T-001 «Начать» без кода доступа, #114 (Claude, ветка `claude/issue-114-20261104-0624`, 04.11)
- `app.py`: `/api/start` не проверяет `INVITE_CODE`, если запрос прошёл по сессии (`auth.session_ok()`); без сессии (RBAC выключен) проверка осталась. Анонимный запрос при включённом RBAC — 401. `templates/index.html`: поля «Код доступа» нет; номер проекта founder берётся из `/auth/me` (только чтение); ошибка видна над кнопкой при любом не-200. 4 новых теста (`tests/test_t001_start_without_code.py`), pytest: 745 passed, 7 skipped (`docs/handoff/114_T001_pytest.log`). Код ответа успеха остался 200, не 201. Секреты, `.env*`, миграции не тронуты.

## Оценка Flask / Django, #109 (04.11, ветка `cursor/django-vs-flask-estimate-7073`)
- Только документ `docs/django-vs-flask-estimate.md`: что переписывать при переходе на Django, дни с допущениями, влияние на T-002…T-006, три варианта с ценой. Код не менялся. Решение владельца не записано. Подробно — [docs/handoff/django-vs-flask.md](docs/handoff/django-vs-flask.md).
- Слияние master `2d6d82f` (#126, шаблон PR): конфликт только в этом файле, обе записи сохранены.

## Шаблон PR: «Внешний результат» и Closes/Refs, #76 (04.11, ветка `cursor/pr-template-external-result-7073`)
- Только `.github/pull_request_template.md`: обязательные поля «Внешний результат: что изменится снаружи, как измеряется, к какому сроку» и `Closes #N / Refs #N`. Код, CLAUDE.md, REVIEW.md, workflows не менялись. Подробно — [docs/handoff/76.md](docs/handoff/76.md).

## Страница «Доступ по приглашению», #114 (Claude, ветка `claude/issue-114-20261103-1620`, 03.11)
- `auth.py`: отказ `not_in_allowlist` для браузера — HTML-страница (403), для API прежний JSON; в журнал `auth: not_in_allowlist s***@домен`. 4 теста, pytest: 741 passed, 7 skipped. Проверка за 5 минут — `docs/for-sergey/04_*.md`. Миграции, формат `AUTH_ALLOWLIST`, секреты не тронуты. Подробно — `docs/handoff/114.md`.

## Состав 4 кабинетов по коду, 03.11 (Claude, ветка `docs/sdd-templates-2026-10-31`)
- По ревью FAIL 03.11: состав определён по коду master `d6ea439` — `owner`, `fund_staff`, `investor`, `founder` (таблица с путями в `docs/sdd/FEAT-001/spec.md` §4). Ровно 4, Q-B1a выбора не требует. FEAT-001 (§2, §4, §10, AC-015/016, tasks T-006/T-007), FEAT-002 и `README_для_Сергея.md` приведены к одному составу; `README.md` — v0.3. Отложены: эксперт и отдельный кабинет администратора — Борису на подтверждение. master влит, HANDOFF.md — обе записи сохранены. Только docs.

## Правки по ревью FAIL 01.11 (Claude, ветка `docs/sdd-templates-2026-10-31`)
- Одна версия FEAT-001: канон — `docs/sdd/FEAT-001/` v0.2; полезное из версии #117 перенесено в её раздел 3a (FR-013…FR-018, Q-B3, AC-019/020); `specs/FEAT-001-vhod-i-registraciya/*` — заглушки. `docs/sdd/README.md` указывает действующую версию.
- `AGENTS.md` п.2.3: схема меняется только в объёме `FEAT-001/plan.md` (`access_invites`, `tenant_id`, TD-007), отдельной миграцией, с ревью MOS Tech.
- Имена людей в требованиях/правилах заменены ролями; сроки 05.11/04.11 заменены на «по плану после пересмотра (#116)» / «вне объёма первого выпуска». Только docs.

## Шаблоны SDD и ревью стенда 31.10 (Claude, ветка `docs/sdd-templates-2026-10-31`)
- Только документация: `docs/sdd/` (README + 3 шаблона), `docs/reports/STAND_REVIEW_2026-10-31.md` (5 дефектов пути пользователя, сверены с кодом).
- FEAT-001 «Вход, роли и личный кабинет» (все роли R1–R11): `docs/sdd/FEAT-001/` spec.md, plan.md, tasks.md (T-001…T-008), v0.1 Draft, вопросы Q-001…Q-006.
- Код продукта не менялся. Следующее: ответы владельца продукта и техдиректора на Q-001…Q-007; мультиарендность (v0.2): имена и адреса убраны → поручения @claude по T-001, T-002, T-004.
- Слияние master (после #113): конфликт HANDOFF.md разрешён, обе записи сохранены; в `docs/sdd/README.md` добавлена ссылка на комплект FEAT-001 из #117 (`docs/sdd/specs/FEAT-001-vhod-i-registraciya/`).

## Перенос комплекта SDD из #117 в #118 31.10 (Claude, ветка `docs/sdd-templates-2026-10-31`)
- По решению владельца продукта #118 — источник истины SDD для Сергея. Перенесено из ветки #117 (`claude/issue-115-20261031-0918`): AGENTS.md, README_для_Сергея.md, specs/FEAT-001…004, `docs/handoff/115.md`. Только docs, код и секреты не менялись. Мерж — Борис после ревью не автора. #117 закрывается без слияния.

## Перенос входа на стенд, #116 (Claude, ветка `claude/issue-116-20261102-0902`, 02.11)
- Только документы: `docs/STATE.md` (блок «Перенос 31.10», цель 05.11 помечена недействительной, звонки 04–06.11 идут), `CLAUDE.md` (раздел «Диспетчер кода до новой даты пилота», порядок #114 → #115 → задачи Сергея).
- Новая дата пилота не назначена. Список «что сдвигается» в S1–S7 не писался (нужен ответ Сергея по FEAT-001) — остаётся за MOS Tech. Код и секреты не менялись.

## Слияние master в #113 31.10 (Claude, ветка `docs/state-2026-10-30`)
- Конфликт docs/STATE.md после #108: два блока «Статус 30.10» (из #108 и из #113) объединены в один раздел без дублей, ничего не удалено. Добавлена пометка: #105–#108 теперь в master (master 315e6c5), кто слил — НЕ ПОДТВЕРЖДЕНО.
- Только docs; код и секреты не менялись. pytest: 737 passed, 7 skipped.

## Проверка стенда и защиты 30.10 (Claude, ветка `docs/stand-check-2026-10-30`)
- Отчёт: `docs/reports/STAND_CHECK_2026-10-30.md`; STATE.md дополнен. Исправления — отдельными draft PR #105 (S3 CSRF, nginx), #106 (отзыв согласия), #107 (ловушки env staging); handoff каждой — `docs/handoff/sec-*.md` в своей ветке.
- Код продукта в этой ветке не менялся.

## Починка staging-compose 29.10 (MOS Tech, ветка `fix/staging-compose-database-url`)
- Найдено при сборке пакета передачи: `docker-compose.staging.yml` (#102) передавал только `SESSION_DATABASE_URL`, а `staging_guard` при `APP_ENV=staging` требует `DATABASE_URL` → `StagingConfigError` при старте. Исправлено: в app заданы оба с одним адресом.
- `tests/test_staging_compose.py`: compose даёт DATABASE_URL = SESSION_DATABASE_URL, seed в compose нет. Код продукта не менялся.
- Не проверено: сам docker compose (Docker на машине нет); `import app` с env из compose проверено вручную.

## Пакет для Сергея 29.10 (MOS Tech, ветка `docs/for-sergey-2026-10-29`)
- Только документация, код не менялся: `docs/for-sergey/` — README.md, 01 (Nocvela для технического человека), 02 (ТЗ-чек-лист приёмки стенда), 03 (стенд: что установить и как). Основа — master 54295a1.
- Секретов и значений переменных нет (только имена); персональных данных нет, кроме имён участников проекта; демо-адреса — синтетические `@example.test`.
- Не проверено: команды из 03 (docker build, compose, nginx) на живой машине не запускались.

## Починка master 27.10 (диспетчер кода, ветка `fix/delivery-worker-t0`)
- tests/test_delivery_worker.py: та же мина, что 26.10 в test_session_store.py — T0 = 2026-09-26 + хранение 30 дней → с 27.10 store.get() → None, 3 теста красные на master 03152fb. T0 теперь от текущего часа. Код не менялся.
- pytest локально: 638 passed, 27 skipped, 0 failed.

## Интеграция к заморозке 29.10 (Штаб, 26.10, ветка `integration/freeze-2910`)
- В одну ветку обычными merge-коммитами влиты PR #82 (MOS-6), #79 (MOS-7), #81 (S2 мандат), #84 (MOS-5), #85 (S5), #86 (S3 плательщик), #83 (STATE.md) — по порядку. Ни один PR не переписан.
- Конфликты (3): app.py ×2 (#79 после #82: проверка PUBLIC_BASE_URL + check_prod_config — оставлены обе; #84 после #81: регистрация s2_bp + fund_bp — оставлены обе), HANDOFF.md ×1 (#81: сохранены обе части). Код ни одной стороны не удалён.
- Ревью второй моделью (Claude Sonnet) 26.10: все 6 PR с кодом — PASS*, блокеров нет; некритичные замечания — в комментариях PR.
- Исправлено в интеграции (CI 26.10 был красный):
  1. tests/test_session_store.py — жёсткая дата 2026-09-26 + хранение 30 дней = записи истекли 26.10, get() → None (4 теста; ломало и master). Даты теперь от сегодняшнего дня.
  2. Стык #82 × #79: MOS-7 запрещает S1_LLM_PROVIDER=mock на staging, а deploy.sh/rollback.sh MOS-6 ставили mock → staging упал бы при старте. deploy.sh/rollback.sh → openai, OPENAI_API_KEY и OPENAI_BASE_URL берутся из Lockbox (без них контейнер не стартует). check_prod_config: на staging OPENAI_BASE_URL обязателен и не api.openai.com (только Yandex AI Studio) — данные не уйдут в США при пустом секрете. Тест test_staging_requires_ru_base_url.
  pytest после правок (S1_LLM_PROVIDER=mock, как в CI): 555 passed, 27 skipped, 0 failed.
- Известное, вне объёма: два файла миграций с номером 004 (004_fund_view, 004_portfolio_passport) — порядок применения детерминирован (sorted), таблицы независимы; переименование в 005 — отдельной задачей.

| Issue | Тема | Файл |
|---|---|---|
| #16 | HQ-031 · S5 светофор по форме HQ-030 (без новой ledger-таблицы) | [docs/handoff/16.md](docs/handoff/16.md) |
| #17 | HQ-032 · S6 входной пакет до term sheet; обход admin/owner в S2 закрыт | [docs/handoff/17.md](docs/handoff/17.md) |
| — | 152-ФЗ · страница согласия v0-draft (`/consent`, миграция 006); 29.10 MOS Tech: merge master, EXPECTED в test_mig005 + 006. НЕ МЕРЖИТЬ без решения Бориса | [docs/handoff/pdn-consent.md](docs/handoff/pdn-consent.md) |
| #22 | HQ-036 · линия tilda (A9 + S1) | [docs/handoff/22.md](docs/handoff/22.md) |
| #33 | Чистка __pycache__ | [docs/handoff/33.md](docs/handoff/33.md) |
| #36 | P0 #36 · S1 (шкала E, пакет основателю) | [docs/handoff/36.md](docs/handoff/36.md) |
| #41 | HQ-042 · S5 сверка с паспортом входа (доработка ролей 26.10) | [docs/handoff/41.md](docs/handoff/41.md) |
| #52, #54 | MOS-1 Auth+RBAC, MOS-3 импорт — полный лог HANDOFF.md из master 34d43f4 (перенесён без изменений) | [docs/handoff/master-log-2026-10-22.md](docs/handoff/master-log-2026-10-22.md) |
| #53 | MOS-2 · схема dealflow | [docs/handoff/53.md](docs/handoff/53.md) |
| #37 | HQ-041 · S6 «Периметр входа» (шлюз NEEDS_EVIDENCE); 26.10: `POST /s2/checks` только через пройденный S6; 27.10: merge master (после #90); 27.10: атомарный захват шлюза (CAS), forward_to_s2 и POST /s2/checks на одном захвате, повтор → 409, pytest 675 passed | [docs/handoff/37.md](docs/handoff/37.md) |
| #93 | Q-316 · кнопка «Сообщить о проблеме» (S1); новая таблица s1_feedback — ревью MOS Tech; pytest 685 passed | [docs/handoff/93.md](docs/handoff/93.md) |
| mig-005 | Миграция 004_fund_view → 005_fund_view, guard дублей номера, откат down/005 (MOS Tech, 29.10, ветка `fix/migration-005-fund-view`) | [docs/handoff/mig-005.md](docs/handoff/mig-005.md) |
| #57 | MOS-6 · staging; 29.10: docker-compose.staging.yml (без демо-пользователей) + пример nginx | [docs/handoff/57.md](docs/handoff/57.md) |
| #59 | HQ-023 · S3 Эксперт (БП-07) | [docs/handoff/59.md](docs/handoff/59.md) |

## Слияние master (15adbca, LSM v1 #75) в ветку MOS-6 (Claude, 23.10, Refs #57)
- Merge master обычным merge-коммитом, без rebase и force-push; конфликт только HANDOFF.md, код не менялся. Разделы LSM v1 из master — ниже без изменений.

## MOS-7 — одна точка замены LLM + Yandex AI Studio, issue #68, ветка `claude/issue-68-20261022-0511` → master (Claude, 22.10)

## Q-067 — правила ревью кода, issue #76, ветка `claude/q067-review-rules` (Claude, 99 Tech Director, 17.10)
**Сделано**
- `REVIEW.md` — 7 классов провала этого репо (PASS без прогона, статус выше доказательства, порог не из канона, молчаливая неоднозначность, внешнее действие, реальные данные, тихий успех), уровни риска, защищённые пути, формат находок, лимит 3 раунда, регрессия из дефектов.
- `CLAUDE.md` — блок «Проверка до PR».
- `.github/pull_request_template.md` — как проверено / уровень риска / как откатить.
- `.github/CODEOWNERS` — черновик защищённых путей.
- Код продукта не менялся.

**Не сделано / нужно решение Бориса**
- Ruleset на master (обязательный CI, ревью владельца кода, сброс одобрения при новом коммите) — настройки GitHub, делает Борис.
- Отдельный аккаунт MOS Tech для CODEOWNERS — E0.
- Регрессионные тесты EDGE-01…09 — после решений по неоднозначностям (HQ-053), в HQ-031.

## HQ-023 — S3 Эксперт (БП-07), issue #59, ветка `claude/issue-59-20261013-1241` → master (Claude, 13.10)
**Сделано**
- `app.py` больше не создаёт свой `OpenAI(...)`: `call_json` идёт через `s1_intake.llm.LLMClient.complete_dict` (тот же `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `S1_LLM_PROVIDER`). Модель тренажёра по-прежнему `OPENAI_MODEL`.
- `LLMClient`: модель из `Settings.openai_model`; `LLM_JSON_FORMAT=json_schema` переключает `text.format` на json_schema из pydantic (на случай, если Yandex не примет json_object).
- S1: модель закреплена (TG-1) — `OPENAI_MODEL`/`S1_OPENAI_MODEL` по-прежнему не действуют; для смены провайдера введена отдельная явная `S1_LLM_MODEL_ID`.
- Тест `tests/test_mos7_llm_env.py`: base_url и модель из env в обоих местах. Тесты: 268 passed.

**Не проверено / решения для MOS Tech**
- Вызова реального Yandex AI Studio не было (нет ключа/сети). Работает ли `json_object` — не подтверждено; fallback `LLM_JSON_FORMAT=json_schema` готов.
- Поведение app.py изменилось: теперь `text.format=json_object` (раньше формат не задавался). Все три промпта содержат слово JSON.
- `S1_LLM_MODEL_ID` ослабляет TG-1 (смена модели без коммита) — нужно решение ревьюера.
- Имена секретов Lockbox: `OPENAI_API_KEY` (ключ Yandex API), `OPENAI_BASE_URL`, `OPENAI_MODEL` (`gpt://<folder_ID>/<model>`), `S1_LLM_MODEL_ID`. Folder_id входит в строку модели → хранить в Lockbox. Значения не трогались.
- Eval P-07 (приёмка) — отдельно, не в этом PR.

**Правки по ревью Р-4 (Claude, 22.10)**
- Замечание 1: добавлен `LLM_JSON_FORMAT=none` — `text.format` не передаётся, JSON достаётся через `_extract_json`; работает и для app.py (`complete_dict`), и для S1. По умолчанию `json_object` (как было). `json_schema` по-прежнему действует только для S1 (у `complete_dict` нет схемы → `json_object`); это зафиксировано в README, `.env.example`, docstring.
- Замечание 2: тест `test_app_base_url_and_model_from_env` откатывает перезагруженный `app` в `finally` (исходные MODEL/client восстановлены). Новые тесты: оба режима (`json_object`/`json_schema` → json_object для complete_dict; `none` → без `text`).
- Замечание 3: docstring `llm.py` обновлён (модель — из env; S1 по умолчанию закреплена, TG-1). Две переменные модели (`OPENAI_MODEL` / `S1_LLM_MODEL_ID`) остаются — решение ревьюера по TG-1 не принято.
- Тесты: 270 passed, 1 warning. Не проверено: реальный вызов Yandex.

**Слияние master (Claude, 22.10)**
- Влит origin/master (34d43f4: MOS-1 вход и роли, MOS-3 импорт) обычным merge. Конфликты: HANDOFF.md (сохранены обе части), app.py (`static_folder=None` из master + `LLMClient` из этого PR; `OpenAI()` не возвращён).
- Заглушки проверки ролей/входа в этом PR не было — переключать нечего; роли идут через `auth.require_role` из MOS-1.
- Тесты после слияния: 404 passed, 4 skipped, 1 warning.
- Слияние master 23.10 (Claude): влит origin/master (15adbca, LSM v1 #75), конфликт только в HANDOFF.md — сохранены оба раздела, код не менялся.
- Слияние master 23.10 (Claude, #80 и #34): влит origin/master (42ce831), конфликт только в HANDOFF.md — сохранены записи обеих сторон; код не менялся.

**Исправление замечаний ревью 23.10 (Claude, 24.10, поручение Штаба-диспетчера)**
- Исправлено: (1) `LLMClient.calls` — `deque(maxlen=50)` (`CALLS_MAXLEN`), тест: 100 вызовов `complete_dict` → 50; (2) `check_prod_config` в `s1_intake/llm.py`, вызов в `app.py` после проверки SESSION_SECRET: `S1_LLM_PROVIDER=mock` при `APP_ENV=staging|production` → ошибка при старте; тест + строка в README; (3) README и `.env.example`: для Yandex до проверки реальным вызовом ставить `LLM_JSON_FORMAT=none` (умолчание `json_object` не менялось); (4) `OPENAI_API_KEY` в тестах — через `setUpModule`/`tearDownModule` (`mock.patch.dict`), не на уровне модуля.
- Осталось: решение ревьюера по двум переменным модели (TG-1); реальный вызов Yandex не проверялся; зелёный CI на коммите.

---
## S2 — шлюз мандата фонда, issue #44, ветка `claude/issue-44-20261022-0512` → master (Claude, 22.10)
**Сделано**
- `s2_mandate/investment_policy.yaml` — единственный источник правил: чек 6–10 млн ₽ (границы включительно), инструменты (convertible_loan = preferred; equity/loan/safe → exception; grant → no_fit; неизвестный → exception), сектора life_sciences/medtech/biotech + инновационность. Всё помечено `status: hypothesis`; путь можно сменить через `S2_POLICY_PATH`.
- `s2_mandate/engine.py` — чистая оценка → FIT / NO_FIT / EXCEPTION (NO_FIT > EXCEPTION > FIT), причины по каждому правилу. Порогов и списков в коде нет (тест по исходнику).
- `s2_mandate/blueprint.py` — `POST /s2/checks` (admin), `GET /s2/checks/<id>`, `POST /s2/checks/<id>/decision` (approve|reject). Human Gate — механизм S1: персональный токен из `S1_APPROVERS`, журнал `s1_approvals` (outcome `s2_exception_approved|rejected`, хеш записи). Admin-токен решение принять не может (403). `cleared_for_meeting` для EXCEPTION = true только после approve человека. В `app.py` — только регистрация blueprint.
- Отправки наружу нет. Данные только синтетические.

**Не решено / проверить**
- Какие инструменты кроме конвертируемого займа — «исключение», а какие «не подходит» (grant → NO_FIT) — моё допущение, нужно решение Бориса/фонда; правится в yaml.
- Чек вне диапазона = NO_FIT (не EXCEPTION). Валюта — только ₽, без пересчёта.
- Подключения к S1/Pack (вызов шлюза из потока заявки) нет — отдельная задача.

**Merge master (22.10, 34d43f4: MOS-1 #61 + MOS-3 #72):** конфликты в app.py и HANDOFF.md разрешены, обе части сохранены. Собственной заглушки ролей в S2 не было (использовался `_admin_ok()` S1, который уже учитывает сессию MOS-1); добавлены политики RBAC в `S1_POLICY`: `create_check`/`get_check` — owner/fund_staff (scope `*`, external=secret), `decide` — owner + персональный Bearer из `S1_APPROVERS` (сессия сама решение не подписывает, как S3 sign).

**Тесты:** после merge master 412 passed, 4 skipped (до merge 275 passed; новые: tests/test_s2_mandate.py — границы 5.9/6/10/10.1, каждый инструмент, сектор, EXCEPTION без подписи).

**Merge master (23.10, 15adbca: LSM v1 #75):** конфликт только в HANDOFF.md, обе части сохранены, код не менялся.

**Merge master (23.10, 42ce831: MOS-4 #80 + HQ-035 #34):** конфликты в app.py и HANDOFF.md, обе части сохранены (регистрация `s2_bp` и `portfolio_bp`), код S2 не менялся.

**Правки по ревью 23.10 (24.10, поручение Штаба-диспетчера, Refs #44)**
- Исправлено: (1) `validate_input` — `instrument`/`sector` только `str`, `check_rub` конечное число (`math.isfinite`); список/объект/NaN/Infinity → 422, не 500. (2) Проверка создаётся сразу в `ready_for_review` (`store.create_or_get(..., status=)`, по умолчанию `received` — поведение S1/S3 не менялось), под `recoverable()` не попадает. (3) Решение по EXCEPTION атомарно: `store.log_decision_once` + UNIQUE-индекс `s1_approvals_s2_once` (job_id, report_sha256) для исходов S2; проигравший гонку → 409. (4) Границы теста целыми `5_900_000` / `10_100_000`. (5) Тест с `auth_enforced`: `create_check` без входа/роли investor → 401/403, `decide` с сессией (fund_staff, owner) без Bearer → 403.
- Остаётся риск (не ломал общий механизм хранения): проверки S2 лежат в `s1_readiness_jobs`, поэтому видны в `/s1/jobs`; к ним применимы `/s1/jobs/<id>/approve`, `/rerun`, retention-purge (удаляет по сроку хранения). Надёжнее — отдельная таблица; отдельная задача.
- Ждёт подтверждения фонда (вопрос к #44): equity/loan/safe → EXCEPTION, grant → NO_FIT, чек вне диапазона → NO_FIT, только ₽.
- Отдельная задача после слияния: подключить шлюз к потоку заявки S1 и сделать проверку «до встречи» обязательной шагом.

## MOS-5 (#56) — вид фонда, сокращённый объём по Д-92 (Claude, 22.10), ветка `claude/issue-56-20261022-0934` → master
**Сделано (только вид фонда owner/fund_staff; вида инвестора/Артура нет)**
- `db/migrations/004_fund_view.sql`: `decision_snapshots`, `ic_decisions` (append-only). Роли и `audit_log` — в 001 (MOS-1), здесь не создаются.
- `fund_view/gates.py` + проверка в `dealflow/status.py:change_status`: переход в DD/IC без шлюзов Thesis / Buyer (кто И когда) / Engagement (FIXED) → `GateBlocked` (HTTP 409 с перечнем). Блок на сервере, в т.ч. при прямом вызове change_status.
- `fund_view/service.py`: Decision Snapshot; FACT только `sign-fact` владельца, любая правка сбрасывает в hypothesis; Engagement фиксирует только owner; решения IC GO/PAUSE/STOP → `ic_decisions` + `deal_status_history` (PAUSE→ON_HOLD, STOP→PASS, GO из ON_HOLD→ACTIVE) + `audit_log`; чек-лист из `docs/standards/ARTUR_STANDARD.md` дословно (заголовки и пункты `- [ ]`), без файла — «стандарт не загружен».
- `fund_view/blueprint.py` (`/fund/startups/<vc_id>/...`): snapshot (json/html), engagement, sign-fact, transition, ic-decision. noindex: `X-Robots-Tag`, meta; robots.txt уже был. Доступ — auth MOS-1: `auth.require_role(("owner","fund_staff"), scope="*")` на всех 7 маршрутах `/fund/*`; investor → 403, без входа → 401.
- Тест `test_hq018_postgres` обновлён: набор ролей теперь включает owner, fund_staff.

**Остаток (не делалось по решению)**
- Вид инвестора (Артур) — вне объёма по Д-92.
- Еженедельный обзор G/Y/R по активным проектам.
- Дашборд фонда #45 (воронка по enum, портфель RAG, next actions).

**Слияние с master и auth MOS-1 (Claude, 22.10, поручение Бориса в PR #84)**
- master влит в ветку обычным merge (без rebase/force-push); конфликт только в HANDOFF.md — сохранены обе части.
- `resolve_actor()` теперь берёт `auth.current_user()` и гранты MOS-1; временный Bearer-доступ по env-токенам удалён из кода и документации.
- `004_fund_view.sql`: убраны создание ролей и собственный `audit_log` — они в 001 (один `audit_log` на систему). `fund_view.service.audit` пишет в таблицу MOS-1 (actor=email, object=`startup:<id>`, detail=JSON). **Побочный эффект:** триггер append-only на `audit_log` из 004 убран (таблица общая, схему определяет MOS-1); `ic_decisions` остаётся append-only. Нужна ли неизменяемость `audit_log` — решение владельца.
- Тесты HTTP — на реальную сессию MOS-1 (маркер `auth_enforced`): без входа 401, investor 403, fund_staff со scope кейса 403.

**Ревью PR #84 (Claude, 23.10):** CHANGES, см. комментарий в PR; в HANDOFF исправлено устаревшее описание миграции 004. pytest: 437 passed, 4 skipped.

**Правка по ревью п.3 (Claude, 23.10):** `_guard` в `fund_view/blueprint.py` ловит `LookupError` (стартап пропал между `find_startup` и `change_status`/`record_decision`) → 404 `not_found` с rollback вместо 500. Тест `test_startup_vanished_after_lookup_gives_404` (transition, ic-decision; поиск подменён, соединение «без стартапа»).

**Остаток после заморозки 29.10:** п.4 ревью — писать в `audit_log` `result='deny'` для отказов шлюза (409) и «только owner» (403); сейчас в журнале только успешные действия.

**Слияние master после #80 (MOS-4) и #34 (Claude, 23.10, поручение Штаба по Р-4)**
- `origin/master` (42ce831) влит обычным merge, без rebase/force-push. Конфликты: `HANDOFF.md` (сохранены обе стороны) и `app.py` (оставлены обе регистрации: `fund_bp` и `portfolio_bp`). Код MOS-5 не менялся.
- В `db/migrations` теперь два файла `004_*` (`004_fund_view.sql`, `004_portfolio_passport.sql`): таблицы не пересекаются, порядок по имени детерминирован; при желании переименовать в 005 — решение MOS Tech.
- pytest целиком: 487 passed, 4 skipped, 1 warning, 33 subtests passed.

**Не проверено / ограничения**
- Текста стандарта Артура в репо нет; содержание не выдумывалось. Разбор markdown — по заголовкам и `- [ ]`; формат реального файла может потребовать правки парсера.
- Шлюзы проверяются в Python (change_status), не триггером БД: прямой SQL UPDATE startups их обойдёт.
- «Участие ASF» = поле asf_engagement=FIXED, ставит owner; семантику уточнить с PM. Квартал решения — строка YYYY-Qn, повторное решение за тот же квартал не запрещено.
- На Render/живых пользователях не запускалось.

**Тесты:** после правки п.3 ревью (23.10): 439 passed, 4 skipped, 1 warning, 29 subtests (+2 теста 404). До неё, после слияния с master и перехода на MOS-1: 437 passed, 4 skipped (публичные маршруты), 29 subtests, весь pytest (в т.ч. 26 в tests/test_mos5_fund_view.py; Postgres-часть исполнялась, не пропущена).

---

# Предыдущее

## HQ-042 — S5 сверка с паспортом входа + триггер частичного выхода, issue #41, ветка `claude/issue-41-20261022-0932` (Claude, 22.10)
**Сделано**
- `portfolio_update/__init__.py` — отдельный модуль (паспорт портфеля MOS-4 влит в master 23.10, модуль к нему пока не подключён): `reconcile` (список расхождений changed / missing_in_update / not_in_passport), `mark_new_round` (флаг проверки частичного выхода, идемпотентно), `ask`/`answer` (модель вопросов и приём ответа, без отправки в мессенджер и без сети), доступ только роли фонда. Точка подключения: собрать `EntryPassport` из полей MOS-4.
- `docs/hq042_reconcile_example.md` — синтетический пример отчёта (сверяется тестом с `render_report`).
- Тесты: `tests/test_hq042_s5_reconcile.py`. Весь прогон (до merge master): 273 passed; актуальный — в строке ниже.

- 22.10 (Штаб): влит master (#61, #72, #75) обычным merge; конфликт был только в HANDOFF.md, сохранены обе части. pytest: 400 passed, 17 skipped.
- 23.10 (Claude, Р-4): влит master после слияния #80 (MOS-4) и #34 обычным merge-коммитом; конфликт только в HANDOFF.md, сохранены записи обеих сторон, код не менялся. pytest: 461 passed, 4 skipped, 33 subtests (Postgres-тесты пропущены локально — нет HQ018_PG_URL).

**Вопросы / NEEDS_EVIDENCE**
- Состав полей паспорта входа в задаче не задан — поля в тестах условные (field_a…). Поля паспорта теперь есть в `portfolio/` и `db/migrations/004_portfolio_passport.sql` (master) — сопоставить отдельной задачей.
- Правила частичного выхода не заданы: флаг несёт `rules=NEEDS_EVIDENCE`, проверки по существу нет.
- Роли: приведены к `portfolio/access.py` 26.10 (см. docs/handoff/41.md).
- Хранение в БД (миграции) не делалось: состояние в памяти; нужна схема после MOS-4.
- Не подключено к app.py (нет HTTP-эндпоинтов); реальной отправки в мессенджер нет.

---

## HQ-062 — S3: плательщик (P-91), фильтр S3 в /s1/jobs, вход на /sign-screen; issue #65, ветка `claude/issue-65-20261022-0930` → master (Claude, 22.10)
- 23.10 (Claude, по поручению Штаба): исправлен блокер п.1 — сессия MOS-1 на sign-screen и в /s1/jobs; п.3 — TODO.
- 23.10 (ревью Claude, PR #86): CHANGES — см. комментарий ревью; в HANDOFF исправлена устаревшая строка про отсутствие auth.py и число тестов.
- 23.10 (Claude, по поручению Штаба, Р-4): влит master (#80 MOS-4 портфель, #34 HQ-035) обычным merge; конфликт только в HANDOFF.md, сохранены записи обеих сторон; код HQ-062 не менялся.
- 22.10 (Штаб): влит master (#61, #72, #75) обычным merge; конфликт был только в HANDOFF.md, сохранены обе части; `s1_intake/main.py` слился автоматически. pytest: 396 passed, 17 skipped.

**Сделано**
- P-91: `POST /s3/briefs` требует `payer` ∈ {`fund`, `brainbox_I`} (точное совпадение, регистр важен). nocvela, rounds и всё прочее → 422, запись не создаётся. Значение хранится в `data.s3.payer`, отдаётся в `GET /s3/briefs/<id>`; в хеш брифа/подпись не входит.
- `/s1/jobs`: админ-токен видит только S1 (S3 отфильтрован); роль S3 (персональный подписант из `S3_OWNERS`, пусто → любой подписант) видит только S3; чужой подписант → 403, без входа → 401. `GET /s1/jobs/<id>` и артефакты для записи S3 → 404 (S3 только через `/s3/*`). Фильтр — `store.list(limit, s3="exclude"|"only"|"all")`.
- `/s3/briefs/<id>/sign-screen`: сессия owner/fund_staff (MOS-1) или Bearer подписанта; без входа 401, admin-Bearer/не-владелец/investor 403.
- Тесты: `Hq062Tests` в tests/test_hq023_s3_expert.py; существующие тесты S3 подправлены под обязательный `payer` и вход на sign-screen. pytest 23.10 (ревью): 409 passed, 4 skipped. После merge master (#80, #34): 462 passed, 4 skipped, 33 subtests.

**MOS-1 (#61) подключён (23.10, блокер ревью п.1 закрыт).** `s1_intake/main.py::_staff_session()` — сессия прошла `require_role` и имеет роль owner/fund_staff. `_s3_viewer()` и `sign_screen` её принимают; Bearer-ветки не менялись. `/s1/jobs`: сессия owner/fund_staff видит S1 + S3 (`s3="all"`), investor по сессии и admin-Bearer — только S1, подписант по Bearer — только S3. `app.py` S1_POLICY: `s3_expert.sign_screen` получил `external="secret"`, иначе при включённом RBAC Bearer-подписант и admin-Bearer получали 401 до view (admin-Bearer теперь 403, как требовалось). Подпись `POST /s3/briefs/<id>/sign` — по-прежнему только персональный Bearer (G-12), сессия её не заменяет. Тесты: `tests/test_hq062_s3_session.py` (5, маркер `auth_enforced`; на коде до правки падают 3 из 5). pytest 23.10: 414 passed, 4 skipped, 29 subtests.

**Не проверено / важно**
- sign-screen по сессии проверен тестами на мок-входе; реальный Google OAuth вручную не прогонялся. Страница подписи открыта по сессии, но сама подпись (POST /sign) требует Bearer — из браузера подписать по сессии нельзя (G-12, решение за владельцем).
- Отдельная роль «S3-эксперт» не заведена (нет модели ролей до #61); сейчас роль = подписант из `S3_OWNERS`.
- TODO (ревью 23.10 п.3, не делалось): `store.list` читает все строки и режет по limit в Python; перенести фильтр S3 в SQL и вернуть `LIMIT` (пометка в `s1_intake/store.py::list`). Для пилота объём мал.
- payer — только ограничение значения (P-91), не платёжная логика и не привязка к договору/каналу S7.
- CI с Postgres 16 здесь не запускался — смотреть прогон PR.

---
## MOS-4 — Портфель (паспорт, светофор S5, Д-68), issue #55, ветка `claude/issue-55-20261022-0511` → master (Claude, 22.10)
**Сделано**
- `db/migrations/004_portfolio_passport.sql`: роли `owner`, `fund_staff`; `portfolio_companies` + `holding_vehicle` (fund | partner_nominee), настраиваемые пороги runway (CHECK 6–18, red < yellow); таблица `portfolio_passport_snapshots` (cost, valuation basis/date, round, ownership %, runway, burn, plan_burn, next milestone что/когда/кто, loan income, дата последнего апдейта инвестору), append-only, UNIQUE (company, дата). LP-колонок нет.
- `portfolio/rag.py` — единственное место правил: runway красный < 9, жёлтый 9–12 (включительно), зелёный > 12; пороги 6–18 (иначе `InvalidThresholds`); burn: |burn−plan|/plan **> 20%** → флаг (в обе стороны, цвет не меняет); апдейт **> 14 дней** → просрочка (14 — ещё в срок; ни разу не было — просрочка). Причины текстом в `explanation()`.
- `portfolio/access.py`, `service.py`, `blueprint.py`: список и карточка (с историей снапшотов и пометкой «деньги фонда, договор на партнёра» для partner_nominee). owner/fund_staff — всё; investor — только по scope (vc_id или `*`); founder/expert/без актора — 403.
- `app.py`: зарегистрирован blueprint `/portfolio`.

**Не сделано / допущения — важно**
- 22.10 (merge master 34d43f4: MOS-1 #61 + MOS-3 #72): заглушка актора убрана. Маршруты `/portfolio` и `/portfolio/<vc_id>` защищены `auth.require_role(owner, fund_staff, investor)`; актор строится из грантов `auth.current_user()` (`blueprint.actor_from_user`): owner/fund_staff со scope `*` — весь портфель, investor — по своим scope (vc_id или `*`), founder/expert и fund_staff с узким scope — 403, без входа — 401. `configure()` теперь задаёт только репозиторий (по умолчанию Postgres по SESSION_DATABASE_URL; без него 503). Страницы HTML нет, только JSON (#49).
- Интерпретации, которые надо подтвердить: отклонение burn считается по модулю (и недорасход тоже флаг); план = 0 или не задан → флаг не ставится; «обновление» = поле `last_investor_update` снапшота.
- Спецификация SPEC v0.2 с Drive исполнителю недоступна; строил по тексту issue и комментариям. Формы ввода/импорта снапшотов нет (реальные данные — импортом вне репо).
- Роли `owner`/`fund_staff` теперь добавляет и 001 (MOS-1); в 004 они остаются с ON CONFLICT DO NOTHING — безопасно.
- Postgres-тесты (миграция 004, append-only) локально пропущены (нет HQ018_PG_URL), пойдут в CI.

**Тесты:** 443 passed, 4 skipped после merge master (HTTP-тесты портфеля — через реальный вход MOS-1).
- 22.10 (merge master 15adbca, LSM v1 #75): конфликт только в HANDOFF.md, сохранены обе части; код не менялся. Прогон: 449 passed, 4 skipped, 29 subtests.

## LSM v1 · ред. 2 — документ не снимает риск (Claude, 22.10) — Q-096, PR #75
- Основание: замечание внешнего рецензента 17.10 («наличие документа не закрывает риск»), ДА Бориса 22.10 14:06 (РБ-071, вариант А).
- Код: `scoring._ls_summary` — отбор барьеров по слабости (нет данных/E0–E2 → E3+ не FACT → FACT), до barriers_max; пункты с документом E3+ остаются с полем `note` «Документ есть; достаточность доказательства проверяет человек»; показ — в каноническом порядке v0.2; К7 — от самого слабого пункта. `founder_report.html` выводит `note`.
- VC-997 после правки: К2 (E1), К1 (E3, пометка), К4 (E3, пометка), К5 (нет данных), К6 (E0); К3 (E3) не вошёл по лимиту 5.
- Тесты: `LSMv1BarrierRanking` 5 (новый `test_document_does_not_close_risk`); отрицательный контроль: на ред. 1 (6cefc2d) падает 1/5. Полный прогон: 260 passed, 9 skipped, 29 subtests.
- Ред. 2b (по приёмке Sonnet 22.10, риск 1): открытые пункты сверх лимита 5 не теряются — `ls.barriers_hidden` + строка в отчёте «Ещё открытые пункты, не вошедшие в список: …» (VC-997: К3). Формулировка К7 уточнена: «от первого по приоритету» (слабые, внутри — v0.2), не «самый слабый по уровню». Тест `test_overflow_items_not_silently_dropped`. Полный прогон: 261 passed, 9 skipped, 29 subtests.

## LSM v1 · ранжирование LS-барьеров (Claude, 17.10) — Q-096
- Ветка `claude/lsm-v1-barrier-ranking`, draft PR. Решение Бориса 16.10 21:02 (Р-1…Р-3): LSM v1 = LS-ветка внутри S1, приёмка на синтетическом VC-997 «ПО как медизделие».
- Дефект (найден прогоном VC-997): `scoring._ls_block` сортировал вехи К1–К6 только по порядку v0.2; вехи с документом E3 занимали места, E0 «кто платит» (К6) отрезался лимитом barriers_max=5.
- Код: `s1_intake/scoring.py` — сначала слабые (нет данных / E0–E2), затем E3+, затем FACT; число барьеров = число слабых (не меньше barriers_min). Веса, балл, методология не менялись.
- Тесты: `tests/test_hq016_ls_stage.py::LSMv1BarrierRanking` (4). Отрицательный контроль: на старом коде падает 1 из 4. Полный прогон: 259 passed, 9 skipped, 29 subtests passed.
- Не проверено: живой LLM (синтез «критичных барьеров» на mock-LLM содержит текст про CE/выручку из заглушки — на реальной модели проверить в QA-проходе 20.10, Q-094). Противоречие «ПО не МИ» ↔ назначение с диагностикой не детектируется кодом (только К7 «консультация по классу»).

Остальной лог master (MOS-1, S3, S1, MOS-2, MOS-3 и др., строки 30–172 прежнего HANDOFF.md master) без изменений лежит в `docs/handoff/master-log-2026-10-22.md`.

## Слияние master (#80, #34; 23.10 11:29) в ветку MOS-6 (Claude, 23.10, Refs #57)
- Merge master обычным merge-коммитом, без rebase и force-push; конфликт только HANDOFF.md. Хвост лога master (в т. ч. правки HQ-035 из #34) — в docs/handoff/master-log-2026-10-22.md, записи обеих сторон сохранены.

## Правки по ревью PR #82 (Claude, 23.10, Refs #57)
- PUBLIC_BASE_URL обязателен на staging, ограничен цикл ожидания бэкапа, тест bash -n, CLAUDE.md = master; подробности — docs/handoff/57.md.

## Q-B1 пересмотр 4 → 6 — блокер ревью Tech Director (Claude, 02.11, Refs #118)
- В `docs/sdd/README.md` и `FEAT-001/spec.md` §10 добавлена строка «Q-B1 пересмотр: 4 → 6? ждёт Бориса»; в `FEAT-001/tasks.md` T-006 и T-007 части R5/R6 помечены Blocked. Решение не менялось. Не мержить #118 до ответа Бориса.

## Q-B1 решён: 4 кабинета (Claude, 02.11, Refs #118)
- Решение Бориса 02.11 12:02: кабинетов 4 (R1–R4); R5 и R6 — «После первого входа», не в объёме (`FEAT-001/spec.md` §2, §4, §10, v0.3; `tasks.md` T-006/T-007). Строка и пометка «Не мержить» в `docs/sdd/README.md` заменены. Только docs.

## Тест-«бомба времени» в test_founder_package (Claude, 03.11, Refs #123)
- Причина: в `setUp` жёстко заданы `created_at='2026-10-04T18:40:00Z'`; при retention 30 дней сессия истекла 03.11 18:40 UTC, `DurableSessionStore.get()` вернул None.
- Правка: только `test_founder_package.py` — `created_at`/`completed_at` от `datetime.now(timezone.utc)` (формат `%Y-%m-%dT%H:%M:%SZ`). Код приложения не менялся.
- Поиск других бомб (`grep` по жёстким датам 2026): `tests/test_session_store.py` и `tests/test_delivery_worker.py` уже на относительных датах; остальные даты — входные данные без истечения по сроку хранения (`test_completion_event` с 26.09 проходит: от даты не зависит).
- Полный прогон: 737 passed, 7 skipped, 35 subtests passed. Только синтетика.
## T-004: правка по ревью (Claude, 07.11, Refs #114)
- Стили `.hidden`/`.msg`/`.error` и формы «Сообщить о проблеме» — в `base.html` (дубль из `index.html` убран); тест на скрытый `#fbBox` для `/profile` и страницы 404. Follow-up по страницам без шапки (`snapshot`, sign-screen, `/consent`, `access_*`) — T-006/T-007, см. `docs/handoff/114.md`. `auth.py` не менялся.

## T-003 (08.11): админка пользователей и «Данные» (Claude, Refs #114)
- Что: blueprint `admin_users/` (`/admin/users`, `/admin/users/invite`, `/admin/users/<id>/block|unblock`, `/admin/invites/<id>/revoke`, `/admin/data/<table>`), только owner на все проекты; страницы на `base.html`, ссылка «Пользователи» в шапке для owner. Функции T-002 вызываются как есть; в хранилище добавлено только чтение (`list_users`, `list_invites`, `count_active_owners`, `data_rows`). Схема, `auth.py`, `AUTH_ALLOWLIST`, шлюзы не менялись.
- «Данные»: белый список таблиц и столбцов (users, role_grants, access_invites, audit_log), только GET, поиск по подстроке; ip, токенов, хэшей, секретов нет.
- Проверка: `python -m pytest -q` → 803 passed, 7 skipped (`docs/handoff/114_T003_pytest.log`). JS/вид страниц в браузере не проверялись (формы без JS).
- Риск: высокий (`app.py` — защищённый путь REVIEW.md §3, регистрация blueprint и контекст шапки). Откат: `git revert` коммита, миграций нет.
- Открыто: смена роли существующему пользователю в T-003 не делалась (нет в API-004…008; роль даётся приглашением); защита «последнего owner» срабатывает только при блокировке (до смены роли — отдельно).

## T-202 (FEAT-002, 09.11): тест «роль × маршрут / пункт меню» (Claude, Refs #114)
- Что: `tests/test_t202_role_route_matrix.py` — параметризация 9 ролей (`ROLE_LABELS`, с `buyer`) × 16 маршрутов (разрешено / 403 + deny в журнале / 401 без входа), ссылки шапки не ведут на 403, «Пользователи» только у owner. У каждой строки источник — строка `ACCESS_MATRIX.md`. Только тест: код, шаблоны, `auth.py`, `app.py`, матрица не менялись.
- Расхождений матрицы с кодом в проверенных строках нет; в матрице отсутствуют `/profile`, `/profile/revoke-consent`, `/admin/users*`, `/admin/invites/*`, `/admin/data*` — ожидание из кода, матрицу обновляет T-008. Права шире матрицы не найдены, `xfail` нет.
- Проверка: `python -m pytest -q` → 981 passed, 7 skipped (`docs/handoff/114_T202_pytest.log`). Риск низкий, откат: `git revert`.

## T-205 (FEAT-002, 10.11): 4 кабинета — ВЫСОКИЙ РИСК (`app.py`: данные в шаблон на `/` и `/cabinet`) (Claude, Refs #114, #137)
- Выбор кабинета: `GET /` по роли (investor, fund_staff — блоки на `home_role.html`; founder — тренажёр как раньше), owner — блок «Ожидают решения» на `/cabinet` + пункт меню «Кабинет владельца». Остальные роли — `/cabinet` из #138 без изменений.
- Новых адресов данных, прав, `auth.py`, схемы нет. Блоки — текст и области из собственных грантов (`shell_menu.cabinet_blocks`, `templates/_cabinet_blocks.html`).
- Вопрос в PR: разделы S1/S6/S2/S5/портфель отдают JSON, поэтому названы текстом без ссылок (см. T-203, DoD T-004). Нужны HTML-страницы (новые адреса) или решение показывать JSON.
- Тесты `tests/test_t205_cabinets.py` (16); в `test_t203_role_menu.py` ожидание меню owner дополнено «/cabinet». Лог: `114_T205_pytest.log` → 1043 passed, 7 skipped.

## T-304 (FEAT-003, 12.11): тесты POST /api/start (Claude, Refs #114)
- `tests/test_t304_api_start.py` (9): под сессией founder → 200 с `id`; investor → 403; чужой VC → 403; без согласия → 400 `consent_required`; не PDF → 400 `deck_mime_invalid`; без CSRF → 403; отказы всегда JSON с `error`/`code`. Режим без RBAC: неверный код → 403 `invite_code_invalid`, верный → 200.
- Расхождение с карточкой: «неверный код → 403» под сессией не наступает — после T-001 вошедшему код не нужен (так и задумано, T-305). Тест неверного кода работает только в режиме без RBAC. Дефектов не найдено. `app.py` не менялся.
- Проверка: `python -m pytest -q` → 1057 passed, 7 skipped (`docs/handoff/114_T304_pytest.log`). Риск низкий, откат: `git revert`.

## T-402 (13.11): тесты доступа к /admin/sessions, /admin/audit (Refs #114)
- Добавлен `tests/test_t402_admin_access.py`; код и матрица не менялись. Лог: `docs/handoff/114_T402_pytest.log` → 1091 passed, 8 skipped. Подробности — `docs/handoff/114.md`.

## T-201 (FEAT-002, 16.11): общая шапка — сверка с FR-001/AC-001 (Claude, Refs #114)
- Шапка (`base.html`) уже содержала имя (нет имени → почта), роли подписью `ROLE_LABELS`, «Выйти», «Сообщить о проблеме». Доработка: убран дубль — плавающая кнопка `#fbBtn` теперь только на страницах без шапки (нет сессии), под сессией одна точка входа — ссылка `#fbLink`. `app.py`, `auth.py`, `/auth/me`, права, схема не менялись.
- Тесты `tests/test_t201_header.py` (25): 9 ролей × 3 страницы, роль подписью, одна точка входа, имя пусто → почта, несколько ролей, XSS в имени, чужих данных нет, админ-страница. Лог: `114_T201_pytest.log`. Риск средний (шаблон), откат: `git revert`.

## T-201 (16.11): правки по ревью второй модели (Claude, Refs #114)
- Только тесты `tests/test_t201_header.py`: без сессии страница ошибки (`error.html`) — статус 401/404, `text/html`, `#fbBtn` ровно 1 (`== 1`), шапки и `#fbLink` нет; роль — точное сравнение `"<имя> · <метка>"`; у другого пользователя уникальное имя, его почты, имени и роли в шапке нет. Шаблоны и `app.py` не менялись. Лог: `114_T201_pytest.log` → 1116 passed, 8 skipped. Риск низкий, откат: `git revert`.

## Вариант А (28.11): сайт Nocvela b15 → `b15/` (Claude)
- Импорт канонической живой сборки `8595860f` (SHA-256 архива `281bc0d3…5283`) в `b15/`, затем правка п. 5 «Мой план»: блок «Срок и стоимость следующего шага — гипотеза» (`b15/app/rolecards.py`, `rolecards.js`; применение к `preview/` — `b15/patches/variant_a/apply_variant_a.py`). Своих цифр нет: срок и стоимость берутся только из паспорта посетителя, без источника — «НЕТ ДАННЫХ».
- Пп. 1–4 в живой сборке уже есть (передача паспорта куратору, ссылки на 404 и тупиках, «Мой план», EN/DE с пометкой «инструмент на русском»); перепроверено своим прогоном, кода не менялось.
- Проверено: `b15/patches/variant_a/e2e_variant_a.py` → 25/25; регрессия Grok `e2e_fix2811.py` → 56 PASS, 0 FAIL до падения на отсутствующем `qa/redirects_b15.json`; `python -m pytest -q` → 1088 passed, 36 skipped (`docs/handoff/variant_a_pytest.log`).
- НЕ запускалось (нет в архиве `base_phase1/`, `form_patch/`, `qa/`): `make_b15.sh`, `qa/fp.py`, `qa/forbid_b15.py`, `qa/static_qa.py`. Подставлены свои проверки (отпечаток, ссылки, запретные слова) — это не замена официальным. Отпечаток дерева после правки: `25538df85e424181`, 190 файлов (до: `8595860fa827ae8f`).
- На Surge не выкладывалось. Риск низкий (новая папка, защищённых путей нет). Откат: `git revert` или повторная выкладка `8595860f`.

## Вариант А (28.11, вечер): экран «Заявка отправлена» — ссылки «куда дальше» (Claude, Variant A — Q-1052)
- В формах `invitation` и `submit` (RU/EN/DE) после успешной отправки показываются две ссылки: «Вернуться на витрину» (`/#vitrina`) и «Открыть «Мой план»» (`/mvp/kabinet/`). При ошибке сети ссылки скрыты. Исходники: `b15/app/build.py` (`NEXT_HTML`), `b15/app/lead.js`; к собранному `preview/` — `apply_variant_a.py`.
- Проверено: `e2e_variant_a_submit.py` → 13/13 (форма `submit` проверена только на наличие блока, полная отправка длинной формы не прогонялась); `e2e_variant_a.py` → 25/25; Grok `e2e_fix2811.py` → 56 PASS, 0 FAIL (дальше падает на отсутствующем `qa/redirects_b15.json`); pytest → 1088 passed, 36 skipped. Отпечаток `preview`: `58e2cea3d38891d1`, 190 файлов.
- Решение по телефону: оставлено Y7 (только почта и Telegram), владелец подтвердил 28.11.

## Вариант А (29.11): правка по независимой проверке Grok (головa 26454603) — маркеры правил в rolecards.js (Claude)
- `b15/app/rolecards.js`: регулярка единиц `UN` (руб/млн/…/eur/usd/rub) обёрнута в `/*NV-TCHECK-RULES … END-NV-TCHECK-RULES*/` так же, как `UNITS` в `rul.js`; применено к `preview/assets/rolecards.js` через `apply_variant_a.py` (новый `?v=0470954e` в 24 страницах). Других правок нет.
- `qa/forbid_b15.py` и `app_qa.py` в этом репозитории отсутствуют — не запускались, правка счётчика цен в `app_qa.py` не делалась (файла нет в репо). Проверка forbid=0 — за приёмкой Grok.
- `python -m pytest -q` → 1116 passed, 8 skipped (`docs/handoff/variant_a_pytest.log`). Выкладки и merge нет.

## Вариант А (29.11, вечер): ТЗ PM — R1, Y7, CONTRA К1–К5 (Claude, ветка claude/variant-a-fixes)
- R1 (`b15/app/lead.js`): три пути паспорта в заявке. А — пример: сводка (тема, стадия, что нужно, следующий шаг, срок и цена шага) + пометка «Пример, данные вымышлены»; Б — свои данные, сводка обновляется при изменении паспорта (событие storage/pageshow/возврат во вкладку); В — паспорта нет: поле пустое, «Паспорт ещё не создан», кнопки «Создать паспорт» и «Открыть пример» (`?example=1`). Правка человека в поле `message` сохраняется в localStorage (без блока паспорта, чтобы не тянуть остатки примера) и очищается после успешной отправки. В сводку не попадают значения вида E0–E4 и поля оценок. RU/EN/DE; EN-ссылки ведут на русскую страницу паспорта (английской нет).
- Y7 (`contact.js`): код не менялся — телефон (+49…, 8 (9…), 0049…) отклоняется, email/@имя/t.me проходят, номер не уходит в POST и не сохраняется; проверено тестом на RU/EN/DE.
- CONTRA (`b15/app/intake.js`, функция `semantic`): К1 стадия, К2 деньги и сроки (сумма против расхода в месяц; срок в прошлом, сказанный как будущее), К3 права, К4 команда и лаборатория, К5 заявка против стадии паспорта. Правила по понятиям и знакам, исключения: «планируем/после», «другой продукт», диапазон, разные валюты, «совместное», «ищем/совместители». Подсказка: «Здесь сказано …, а здесь … Уточните», кнопка «Всё верно», отправку не блокирует. Лексика обёрнута в `NV-TCHECK-RULES`.
- НЕ сделано: К5 по сумме (в паспорте нет поля суммы) и «паспорт обновлён ДД.ММ?» (нет даты паспорта); подсказки противоречий только на русском (инструмент русский, EN/DE — как раньше).
- Применение к `preview/`: `b15/patches/variant_a/apply_ta_fixes.py` (идемпотентен, `--check`). Свои тесты: `e2e_ta_fixes.py` 48/48, `semantic_rules_selfcheck.js` 33/33 (формулировки придуманы автором, не из слепых тестов); регрессия `e2e_variant_a.py` 25/25, `e2e_variant_a_submit.py` 13/13, Grok `e2e_fix2811.py` без FAIL (падает дальше на отсутствующем `/workspace/b15/preview/assets/cards.json`, как раньше). `python -m pytest -q` → 1088 passed, 36 skipped (`docs/handoff/variant_a_pytest.log`).
- `forbid_b15.py` в репозитории нет — не запускался; подставлена своя проверка добавленных строк (запретные слова, E0–E4, цены): найдены только регулярки единиц, они в маркерах. Приёмка forbid=0 — за Grok. Независимого ревью не было (самопроверка — не приёмка). Выкладки на Surge и merge нет. Риск средний (логика разбора и форма заявки), откат: `git revert`.

## Вариант А (29.11, дополнение к ТЗ CONTRA): классы К6–К8 (Claude, ветка claude/variant-a-fixes)
- `b15/app/intake.js`: функция `sem678`, вызывается из `semantic`. К6 — условия против свойств (комнатная температура против живой культуры без заморозки или обязательного холода; «одноразовый» против многократного использования). К7 — способ работы («данные не покидают устройство» против серверной обработки; «без интернета» против обязательного онлайн-входа). К8 — ограничение против целевой группы (возрастной запрет против возраста целевой группы; «только для врачей» против прямой продажи пациентам).
- Исключения: К6 и К7 — свойство названо целью или планом; К7 — гибридный режим описан в тексте; К8 — в тексте названы версии или модели; отрицания («не продаём», «не допускается», «не требует»). Подсказка цитирует обе фразы, отправку не блокирует. Лексика в маркерах `NV-TCHECK-RULES`. Примеры в тестах придуманы автором, фраз из слепых сценариев в коде нет.
- Применено к `preview/` через `apply_ta_fixes.py` (идемпотентен, `--check` чист). `semantic_rules_selfcheck.js` → 49/49 (добавлено 16 случаев К6–К8, из них 7 «не противоречие»). `python -m pytest -q` → 1116 passed, 8 skipped (`docs/handoff/variant_a_pytest.log`). `e2e_ta_fixes.py` не перезапускался.
- Ограничения: правила эвристические (слова-признаки), покрывают только перечисленные типы; подсказки только на русском. Независимого ревью не было. `forbid_b15.py` в репо нет — не запускался. Выкладки и merge нет. Риск средний, откат: `git revert`.

## Вариант А (29.11, замечания независимой проверки be271dd) — Claude, ветка claude/variant-a-fixes
- `lead.js`: префикс ссылок «Создать паспорт» / «Открыть пример» теперь `/de`, `/en` или пусто (RU); раньше на EN вёл на русскую страницу. Страница `/en/mvp/lsm/project/` есть.
- `intake.js`, К4: фразы убраны. Правило по смыслу: «один» при слове о человеке (или «я/нас один», «единственный …», нулевой штат) против числа ≥2 при слове о человеке («N специалистов», «команда из N»). Исключения прежние (ищем, набираем, совместители). К6–К8 проверены: там списки признаков-понятий (термины вроде «комнатная температура», «одноразов», «до N лет»), готовых фраз из сценариев нет; оставлено без изменений.
- Тексты подсказок (заголовки, «Здесь сказано … Уточните», все причины К1–К8 и прежних правил, «Сегодня»/«Паспорт: стадия») переведены на EN/DE; язык берётся из `<html lang>`. Цитаты пользователя не переводятся. В RU поведение прежнее. Перевод вне маркеров NV-TCHECK-RULES, валютной лексики в нём нет.
- `semantic_rules_selfcheck.js` → 55/55 (добавлено 6 случаев К4 другими словами). `python -m pytest -q` → 1116 passed, 8 skipped. `apply_ta_fixes.py --check` чист. Браузерные e2e и `forbid_b15.py` не запускались (нет в репо).

## Вариант А (29.11, forbid: `$1` вне маркеров) — Claude, ветка claude/variant-a-fixes
- `intake.js` `clausesOf`: замена `'$1.$2'` → функция без `$`. Таблица перевода подсказок: плейсхолдеры `$1`/`$2` → `%1`/`%2`, подстановка через функцию-замену. Вывод RU/EN/DE прежний. Других `$`+цифра вне маркеров в app/ и preview/ нет (grep).
- `preview/` синхронизирован (`apply_ta_fixes.py --check` чист). selfcheck 55/55, pytest 1116 passed, 8 skipped. `forbid_b15.py` в репо нет — не запускался. Merge и deploy нет.
- Правка К4 поверх a8db51c (Claude, 29.11): «У нас один продукт. В штате пять инженеров» давало ложную подсказку «Команда» (после «нас один» шло любое слово) — теперь «один» должен стоять в конце фразы или перед названием человека; добавлена фраза «в штате нет / нет сотрудников». Пять новых случаев в `semantic_rules_selfcheck.js` (60/60), e2e 48/48.

## KABINET-V04-FIX-02 (07.12, #114) — Claude, ветка claude/issue-114-20261206-1904
- `cabinet_project/blueprint.py`: ID созданного вопроса берётся из самой вставки (PG `RETURNING id`, SQLite `lastrowid`), а не `max(id)`; организация — только из приглашений, подтверждающих действующие гранты; полномочия в >1 организации → 403 `tenant_ambiguous`. FIX-01 сохранён. Тесты `tests/test_kabinet_v04_fix02.py` (12 × SQLite/PostgreSQL). pytest с PG: 1139 → 1163 passed, 8 skipped (`docs/handoff/114_KABINET_FIX02_pytest.log`). HOLD полной tenant-изоляции не снят.

## KABINET v0.4 (06.12, #114, этап 6/8) — Claude, ветка claude/issue-114-20261206-1904
- Двусторонний обмен вопрос↔ответ: `cabinet_project/`, миграция 008 (+down), шаблон из эталона v0.3.6 (SHA сверен), ACCESS_MATRIX, tenant из приглашения (HOLD по полной изоляции: role_grants без tenant). pytest 1116 → 1139 passed, 8 skipped; браузерный E2E 9/9 (локально). Postgres/стенд не проверялись. Подробности: docs/handoff/114_KABINET_V04.md.

## 07.12.2026 · #114 · MIG-RENUM: 008_cabinet_questions → 009 (Refs #114)
Кабинет v0.4: миграция и down перенумерованы в 009 (S4 PR #155 сохраняет 008_promise_ledger). Обновлены auth_store.py (MIGRATION_009), тесты. Логика, OAuth, права не тронуты. migration_guard: additive-only; pytest 1151 passed / 20 skipped; 008(S4)+009 на одноразовой схеме Postgres применены, повтор идемпотентен, down 009 снят (docs/handoff/114_MIG009_pg_apply.log). БЛОКЕР РЕЛИЗА: применение 008_cabinet_questions на стенде/боевой БД неизвестно (доступа нет); если оно применялось, нужна ручная сверка/переименование таблицы не требуется (имя таблицы то же), но реестр версий стенда проверить. После мержа обоих PR в tests/test_mig005_fund_view.py EXPECTED должен содержать обе 008_promise_ledger и 009_cabinet_questions. Не мержено, не деплоено.

## 07.12.2026 · HQ-030 этап 6: интеграционная проверка (Refs #15, #114) — Claude, ветка claude/issue-15-20261207-1137
- Состав: master + `2129c49` (S4/S5/UI, #155) + `3db06e0` (кабинет 009, #114), обе истории сохранены (merge-коммиты). Конфликты: (1) `s5_monitor/blueprint.py` — взята сторона 2129c49 целиком (связка с ledger; `_actor` из #151 сохранён), (2) `tests/test_mig005_fund_view.py` — EXPECTED = 001…007, 008_promise_ledger, 009_cabinet_questions. Других конфликтов нет.
- Миграции 001–009 на пустой синтетической PostgreSQL: применены, повтор идемпотентен, down 009/008 и повторный up — OK (`hq030_stage6_migrations_pg.log`).
- Полный pytest с PostgreSQL (HQ018_PG_URL и KABINET_PG_URL на тот же тестовый сервер): 1249 passed, 8 skipped. Только SQLite: 1205 passed, 52 skipped (пропуски — тесты PostgreSQL). Лог: `hq030_stage6_pytest_pg_sqlite.log`.
- Реальный браузер (Chromium 158 + Playwright, скрипт `hq030_stage6_browser_e2e.py`, лог `hq030_stage6_browser.log`): три независимые сессии + investor; отчёт→CLAIM→FACT→S5, вопрос→release→ответ, CSRF (без токена/неверный → 403), XSS (текст, не исполняется), чужой scope и investor → 403, внешних хостов нет. 28 из 32 проверок PASS; 4 FAIL — пункт меню: ссылки на `/s4/ui` в шапке нет ни у одной роли (права не расширялись, `shell_menu.py`/ACCESS_MATRIX не трогал).
- Ограничения прогона: сессии выданы подписанным cookie приложения для синтетических пользователей (реальный Google OAuth не проходился); сервер — локальный, SQLite для ledger и auth. Prod-PostgreSQL через браузер не проверялся.
- Блокеры кабинета НЕ сняты: (1) полная tenant-изоляция — HOLD, role_grants без tenant (в тестах — только регрессия FIX-02); (2) неизвестно, применялась ли на стенде старая 008_cabinet_questions — реестр версий стенда проверить вручную. Стенд недоступен.
- Не делалось: merge, deploy, правки master/#155/workflow/секретов. /code-review и /security-review не запускались; независимая приёмка обязательна.

## HQ-030 G6-06: ссылка /s4/ui в меню (Refs #15, #114) — 07.12.2026
- База строго d12507b. Изменения: `shell_menu.py` (пункт «Реестр обещаний (S4)» для owner/fund_staff/founder, любой грант), `docs/ACCESS_MATRIX.md` (строка GET /s4/ui), тесты `test_t203_role_menu.py` (ожидаемое меню + роль×/s4/ui), `test_t202_role_route_matrix.py` (строка маршрута), `docs/handoff/hq030_stage6_browser_e2e.py` (menu-проверки: owner `w`, expert `x`, buyer `b`; `o` = founder другой компании).
- Серверные права, auth, роли, миграции, секреты, workflow не менялись.
- Логи: `hq030_g6_06_browser.log` (Chromium/Playwright, SQLite: 42 проверки, 0 FAIL, 28 исходных сохранены), `hq030_g6_06_pytest_*.log`.
- DATA GAP: браузер на PostgreSQL не запускался; OAuth не проходился; tenant-изоляция (#114) и реестр миграций стенда не проверялись.
