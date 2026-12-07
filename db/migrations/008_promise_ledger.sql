-- HQ-030 / PM-01-DEV-006 · S4 v0.2 · единый реестр обещаний S4/S5 и события «отчёт → вопрос → ответ».
-- Только дописывание: изменение обещания = новая строка (promise_id, rev + 1). Правка и удаление строк
-- запрещены триггерами. Идемпотентно. Откат: db/migrations/down/008_promise_ledger.down.sql
CREATE TABLE IF NOT EXISTS promise_ledger (
    id                  BIGSERIAL PRIMARY KEY,
    promise_id          TEXT NOT NULL,
    rev                 INTEGER NOT NULL,
    action              TEXT NOT NULL,
    company_id          TEXT NOT NULL,
    update_ref          TEXT,
    date_made           TEXT NOT NULL,
    text                TEXT NOT NULL,
    kpi                 TEXT,
    base                TEXT,
    target              TEXT,
    due                 TEXT NOT NULL,
    type                TEXT,
    status              TEXT NOT NULL CHECK (status IN ('OPEN','HIT','SLIP','MISS','DROPPED')),
    status_candidate    TEXT CHECK (status_candidate IS NULL OR status_candidate IN ('HIT','SLIP','MISS','DROPPED')),
    evidence            TEXT,
    evidence_status     TEXT NOT NULL CHECK (evidence_status IN ('NONE','CLAIM','FACT')),
    entered_by          TEXT NOT NULL,
    confirmed_by        TEXT,
    confirmed_at        TEXT,
    forecast_at_promise TEXT,
    outcome             TEXT,
    outcome_date        TEXT,
    slip_new_due        TEXT,
    slip_reason         TEXT,
    checkpoint_id       TEXT,
    consent_ref         TEXT,
    last_reviewed       TEXT,
    synthetic           INTEGER NOT NULL,
    recorded_at         TEXT NOT NULL,
    UNIQUE (promise_id, rev),
    CHECK (evidence_status <> 'FACT' OR (confirmed_by IS NOT NULL AND confirmed_by <> entered_by
                                         AND evidence IS NOT NULL AND evidence <> '')),
    CHECK (synthetic = 1 OR (consent_ref IS NOT NULL AND consent_ref <> ''))
);
CREATE INDEX IF NOT EXISTS promise_ledger_company_idx ON promise_ledger (company_id);

CREATE TABLE IF NOT EXISTS s4_events (
    id          BIGSERIAL PRIMARY KEY,
    event_id    TEXT NOT NULL UNIQUE,
    kind        TEXT NOT NULL CHECK (kind IN ('REPORT','RECEIPT','QUESTION','RELEASE','ANSWER')),
    company_id  TEXT NOT NULL,
    ref_id      TEXT,
    body        TEXT,
    period      TEXT,
    actor       TEXT NOT NULL,
    actor_role  TEXT NOT NULL,
    at          TEXT NOT NULL,
    synthetic   INTEGER NOT NULL,
    consent_ref TEXT,
    CHECK (synthetic = 1 OR (consent_ref IS NOT NULL AND consent_ref <> ''))
);
CREATE INDEX IF NOT EXISTS s4_events_company_idx ON s4_events (company_id);
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_receipt ON s4_events (ref_id) WHERE kind = 'RECEIPT';
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_release ON s4_events (ref_id) WHERE kind = 'RELEASE';
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_answer ON s4_events (ref_id) WHERE kind = 'ANSWER';

CREATE OR REPLACE FUNCTION s4_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'append-only table: %', TG_TABLE_NAME;
END;
$$;
DROP TRIGGER IF EXISTS promise_ledger_append_only ON promise_ledger;
CREATE TRIGGER promise_ledger_append_only BEFORE UPDATE OR DELETE ON promise_ledger
    FOR EACH ROW EXECUTE FUNCTION s4_append_only();
DROP TRIGGER IF EXISTS s4_events_append_only ON s4_events;
CREATE TRIGGER s4_events_append_only BEFORE UPDATE OR DELETE ON s4_events
    FOR EACH ROW EXECUTE FUNCTION s4_append_only();
DROP TRIGGER IF EXISTS promise_ledger_no_truncate ON promise_ledger;
CREATE TRIGGER promise_ledger_no_truncate BEFORE TRUNCATE ON promise_ledger
    FOR EACH STATEMENT EXECUTE FUNCTION s4_append_only();
DROP TRIGGER IF EXISTS s4_events_no_truncate ON s4_events;
CREATE TRIGGER s4_events_no_truncate BEFORE TRUNCATE ON s4_events
    FOR EACH STATEMENT EXECUTE FUNCTION s4_append_only();
