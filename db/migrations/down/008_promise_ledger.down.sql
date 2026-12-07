-- Откат 008_promise_ledger (HQ-030 S4 v0.2). Применять вручную, только после снимка БД:
-- реестр обещаний и переписка S4 будут удалены. Папка down/ не читается hq018_migrate.py.
DROP TRIGGER IF EXISTS s4_events_no_truncate ON s4_events;
DROP TRIGGER IF EXISTS promise_ledger_no_truncate ON promise_ledger;
DROP TRIGGER IF EXISTS s4_events_append_only ON s4_events;
DROP TRIGGER IF EXISTS promise_ledger_append_only ON promise_ledger;
DROP FUNCTION IF EXISTS s4_append_only();
DROP TABLE IF EXISTS s4_events;
DROP TABLE IF EXISTS promise_ledger;
