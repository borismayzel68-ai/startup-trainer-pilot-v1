-- KABINET v0.4 (#114) · вопросы и ответы кабинета проекта. Additive-only, идемпотентно.
-- tenant_id и project_id NOT NULL без DEFAULT: арендатор берётся только из подтверждённого приглашения.
-- history_json — минимальное поле для истории уточнений/принятия (JSON-массив), чтобы не заводить вторую таблицу.
-- Откат: db/migrations/down/009_cabinet_questions.down.sql
CREATE TABLE IF NOT EXISTS cabinet_questions (
    id             BIGSERIAL PRIMARY KEY,
    tenant_id      TEXT NOT NULL,
    project_id     TEXT NOT NULL,
    category       TEXT NOT NULL,
    due_date       TEXT,
    question_text  TEXT NOT NULL,
    created_by     BIGINT,
    status         TEXT NOT NULL DEFAULT 'waiting' CHECK (status IN ('waiting', 'review', 'closed')),
    answer_text    TEXT NOT NULL DEFAULT '',
    evidence_url   TEXT NOT NULL DEFAULT '',
    evidence_label TEXT NOT NULL DEFAULT '',
    return_note    TEXT NOT NULL DEFAULT '',
    history_json   TEXT NOT NULL DEFAULT '[]',
    version        INTEGER NOT NULL DEFAULT 1,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS cabinet_questions_scope_idx ON cabinet_questions (tenant_id, project_id, id);
