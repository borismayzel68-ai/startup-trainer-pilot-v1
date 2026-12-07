-- Откат 009_cabinet_questions. Только после снимка БД: вопросы и ответы кабинета будут удалены. Идемпотентно.
DROP INDEX IF EXISTS cabinet_questions_scope_idx;
DROP TABLE IF EXISTS cabinet_questions;
