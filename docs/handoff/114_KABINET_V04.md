# KABINET v0.4 (#114) — двусторонний обмен, этап 6/8
Ветка `claude/issue-114-20261206-1904` от master 72b306a. Только синтетика. Не мержилось, не развёртывалось.

## Что сделано
- Эталон v0.3.6 восстановлен в `docs/design/kabinet_v0.3.6_reference.html`, SHA-256 = 2328661a…9c46 (проверено до правок и тестом).
- `templates/cabinet_project.html` собирается `scripts/build_cabinet_template.py` из эталона: CSS и разметка дословно, убраны учебный переключатель и localStorage-модель, JS = `scripts/cabinet_v04.js` (серверное состояние).
- `cabinet_project/blueprint.py`: 6 маршрутов (страница, список, создание, answer, clarify, accept).
- Миграция `008_cabinet_questions.sql` (+down, SQLite DDL в `auth_store.py`, применяется и на Postgres). Номер 008: в master свободен; НО в незамёрженной ветке `claude/issue-114-20261127-2223` есть своя `008_login_tokens` — при мерже обеих нужно перенумеровать.
- `auth_store.invites_with_tenant(email)` — только чтение. `auth.py`, AUTH_ALLOWLIST, role_grants не менялись.
- `docs/ACCESS_MATRIX.md`: 5 строк.
- `history_json` (минимальное поле той же таблицы) хранит историю уточнений/принятия. Принятие не создаёт признака «проверено».

## Tenant (HOLD-часть)
role_grants не хранит tenant. Реализован кандидат: tenant = из ровно одного действующего приглашения (email+role+scope, с учётом области гранта). env-only грант, 0 или >1 организаций, отозванное приглашение, блокировка, конфликт founder+менеджер → отказ. Ограничение: приглашение и грант связаны только по (email, role, scope), а не ключом; организация менеджера со scope `*` определяется только его приглашением. Для настоящей изоляции нужно решение: tenant_id в role_grants (или FK grant→invite). Это НЕ ПОДТВЕРЖДЕНО как полное решение.

## Проверено
- pytest baseline: 1116 passed, 8 skipped (`114_KABINET_V04_baseline_pytest.log`); final: 1139 passed, 8 skipped (`..._final_pytest.log`).
- 17 новых тестов `tests/test_kabinet_v04.py` (+6 кейсов матрицы T-202 из-за новых маршрутов).
- Браузерный E2E (Chrome headless, два контекста, локальный сервер, cookie подписаны ключом приложения, публичного обхода OAuth нет): `scripts/cabinet_v04_e2e*.{py,js}`, лог `114_KABINET_V04_browser_e2e.log` — 9/9.

## Не проверено
PostgreSQL (в среде нет; миграция проверена статически и в SQLite), стенд, реальные пользователи, реальный вход Google, мобильные ширины, `/code-review`, `/security-review`. EFFECT не заявляется.
