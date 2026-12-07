"""HQ-030 / PM-01-DEV-006 · S4 v0.2 · постоянное хранилище реестра обещаний и переписки «отчёт → вопрос → ответ».

Одна таблица обещаний на S4 и S5 (`promise_ledger`) и одна таблица событий переписки (`s4_events`).
Обе только дописываются: каждое изменение обещания — новая строка с тем же promise_id и rev + 1.
UPDATE и DELETE запрещены триггерами (SQLite — здесь, Postgres — db/migrations/008_promise_ledger.sql).

Postgres: схема только из миграции 008 (шаг миграции, не старт web), как pdn_consent/store.py.
SQLite (тесты, локальный файл): тот же набор колонок, свой DDL.
"""
from __future__ import annotations

import sqlite3
import threading

PROMISE_COLUMNS = (
    "promise_id", "rev", "action", "company_id", "update_ref", "date_made", "text", "kpi", "base", "target",
    "due", "type", "status", "status_candidate", "evidence", "evidence_status", "entered_by", "confirmed_by",
    "confirmed_at", "forecast_at_promise", "outcome", "outcome_date", "slip_new_due", "slip_reason",
    "checkpoint_id", "consent_ref", "last_reviewed", "synthetic", "recorded_at",
)
EVENT_COLUMNS = (
    "event_id", "kind", "company_id", "ref_id", "body", "period", "actor", "actor_role", "at", "synthetic",
    "consent_ref",
)

SQLITE_DDL = """
CREATE TABLE IF NOT EXISTS promise_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    promise_id TEXT NOT NULL, rev INTEGER NOT NULL, action TEXT NOT NULL,
    company_id TEXT NOT NULL, update_ref TEXT, date_made TEXT NOT NULL, text TEXT NOT NULL,
    kpi TEXT, base TEXT, target TEXT, due TEXT NOT NULL, type TEXT,
    status TEXT NOT NULL CHECK (status IN ('OPEN','HIT','SLIP','MISS','DROPPED')),
    status_candidate TEXT CHECK (status_candidate IS NULL OR status_candidate IN ('HIT','SLIP','MISS','DROPPED')),
    evidence TEXT, evidence_status TEXT NOT NULL CHECK (evidence_status IN ('NONE','CLAIM','FACT')),
    entered_by TEXT NOT NULL, confirmed_by TEXT, confirmed_at TEXT,
    forecast_at_promise TEXT, outcome TEXT, outcome_date TEXT, slip_new_due TEXT, slip_reason TEXT,
    checkpoint_id TEXT, consent_ref TEXT, last_reviewed TEXT,
    synthetic INTEGER NOT NULL, recorded_at TEXT NOT NULL,
    UNIQUE (promise_id, rev),
    CHECK (evidence_status <> 'FACT' OR (confirmed_by IS NOT NULL AND confirmed_by <> entered_by
                                         AND evidence IS NOT NULL AND evidence <> '')),
    CHECK (synthetic = 1 OR (consent_ref IS NOT NULL AND consent_ref <> ''))
);
CREATE INDEX IF NOT EXISTS promise_ledger_company_idx ON promise_ledger (company_id);
CREATE TRIGGER IF NOT EXISTS promise_ledger_no_update BEFORE UPDATE ON promise_ledger
BEGIN SELECT RAISE(ABORT, 'promise_ledger is append-only'); END;
CREATE TRIGGER IF NOT EXISTS promise_ledger_no_delete BEFORE DELETE ON promise_ledger
BEGIN SELECT RAISE(ABORT, 'promise_ledger is append-only'); END;

CREATE TABLE IF NOT EXISTS s4_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL CHECK (kind IN ('REPORT','RECEIPT','QUESTION','RELEASE','ANSWER')),
    company_id TEXT NOT NULL, ref_id TEXT, body TEXT, period TEXT,
    actor TEXT NOT NULL, actor_role TEXT NOT NULL, at TEXT NOT NULL,
    synthetic INTEGER NOT NULL, consent_ref TEXT,
    CHECK (synthetic = 1 OR (consent_ref IS NOT NULL AND consent_ref <> ''))
);
CREATE INDEX IF NOT EXISTS s4_events_company_idx ON s4_events (company_id);
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_receipt ON s4_events (ref_id) WHERE kind = 'RECEIPT';
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_release ON s4_events (ref_id) WHERE kind = 'RELEASE';
CREATE UNIQUE INDEX IF NOT EXISTS s4_events_one_answer ON s4_events (ref_id) WHERE kind = 'ANSWER';
CREATE TRIGGER IF NOT EXISTS s4_events_no_update BEFORE UPDATE ON s4_events
BEGIN SELECT RAISE(ABORT, 's4_events is append-only'); END;
CREATE TRIGGER IF NOT EXISTS s4_events_no_delete BEFORE DELETE ON s4_events
BEGIN SELECT RAISE(ABORT, 's4_events is append-only'); END;
"""


class Conflict(Exception):
    """Нарушена уникальность (одновременная запись той же ревизии, повтор получения/ответа)."""


class LedgerStore:
    def __init__(self, database_url: str):
        self.url = database_url
        self.pg = database_url.startswith(("postgres://", "postgresql://"))
        self._lock = threading.RLock()
        self._mem = None
        if not self.pg:
            prefix = "sqlite:///"
            if not database_url.startswith(prefix):
                raise ValueError("promise ledger: нужен sqlite:/// или postgresql://")
            self.path = database_url[len(prefix):]
            if self.path == ":memory:":
                self._mem = sqlite3.connect(":memory:", check_same_thread=False)
            with self._lock:
                conn = self._connect()
                try:
                    conn.executescript(SQLITE_DDL)
                    conn.commit()
                finally:
                    self._close(conn)

    # -------------------------------------------------------------- соединение
    def _connect(self):
        if self.pg:
            import psycopg
            return psycopg.connect(self.url)
        if self._mem is not None:
            return self._mem
        return sqlite3.connect(self.path)

    def _close(self, conn):
        if conn is not self._mem:
            conn.close()

    def _sql(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.pg else sql

    def _is_unique_violation(self, exc) -> bool:
        if isinstance(exc, sqlite3.IntegrityError):
            return "UNIQUE" in str(exc)
        return type(exc).__name__ == "UniqueViolation"

    def _exec(self, sql: str, params: tuple, fetch: str | None = None):
        with self._lock:
            conn = self._connect()
            try:
                try:
                    cur = conn.execute(self._sql(sql), params)
                    rows = cur.fetchall() if fetch == "all" else (cur.fetchone() if fetch == "one" else None)
                    conn.commit()
                except Exception as exc:
                    conn.rollback()
                    if self._is_unique_violation(exc):
                        raise Conflict(str(exc)) from exc
                    raise
                return rows
            finally:
                self._close(conn)

    # ------------------------------------------------------------------ обещания
    def append_promise(self, row: dict) -> dict:
        values = tuple(_to_db(row.get(c), c) for c in PROMISE_COLUMNS)
        sql = ("INSERT INTO promise_ledger (" + ", ".join(PROMISE_COLUMNS) + ") VALUES ("
               + ", ".join("?" for _ in PROMISE_COLUMNS) + ")")
        self._exec(sql, values)
        return self.promise_latest(row["promise_id"])

    def promise_history(self, promise_id: str) -> list[dict]:
        rows = self._exec("SELECT " + ", ".join(PROMISE_COLUMNS) + " FROM promise_ledger WHERE promise_id = ? "
                          "ORDER BY rev", (promise_id,), "all")
        return [_row(PROMISE_COLUMNS, r) for r in rows]

    def promise_latest(self, promise_id: str) -> dict | None:
        hist = self.promise_history(promise_id)
        return hist[-1] if hist else None

    def promises_for(self, company_id: str) -> list[dict]:
        rows = self._exec(
            "SELECT " + ", ".join("p." + c for c in PROMISE_COLUMNS) + " FROM promise_ledger p "
            "JOIN (SELECT promise_id, MAX(rev) AS rev FROM promise_ledger WHERE company_id = ? GROUP BY promise_id) m "
            "ON p.promise_id = m.promise_id AND p.rev = m.rev ORDER BY p.due, p.promise_id",
            (company_id,), "all")
        return [_row(PROMISE_COLUMNS, r) for r in rows]

    def synthetic_company_ids(self, scopes=None) -> list[str]:
        """Компании реестра, у которых ВСЕ строки (обещания и события) синтетические.
        scopes=None — без ограничения; иначе читаются только перечисленные id (scope до чтения)."""
        params: tuple = ()
        where = ""
        if scopes is not None:
            scopes = sorted(scopes)
            if not scopes:
                return []
            where = " WHERE company_id IN (" + ", ".join("?" for _ in scopes) + ")"
            params = tuple(scopes) * 2
        sql = ("SELECT company_id FROM (SELECT company_id, synthetic FROM promise_ledger" + where +
               " UNION ALL SELECT company_id, synthetic FROM s4_events" + where + ") u "
               "GROUP BY company_id HAVING SUM(CASE WHEN synthetic = 1 THEN 0 ELSE 1 END) = 0 ORDER BY company_id")
        return [r[0] for r in self._exec(sql, params, "all")]

    # ------------------------------------------------------------------- отчёт
    def append_report(self, event: dict, promises: list[dict]) -> tuple[dict, list[dict]]:
        """Отчёт и его обещания — одна транзакция: любой сбой откатывает всё (ни события, ни обещаний)."""
        ev_values = tuple(_to_db(event.get(c), c) for c in EVENT_COLUMNS)
        ev_sql = self._sql("INSERT INTO s4_events (" + ", ".join(EVENT_COLUMNS) + ") VALUES ("
                           + ", ".join("?" for _ in EVENT_COLUMNS) + ")")
        pr_sql = self._sql("INSERT INTO promise_ledger (" + ", ".join(PROMISE_COLUMNS) + ") VALUES ("
                           + ", ".join("?" for _ in PROMISE_COLUMNS) + ")")
        with self._lock:
            conn = self._connect()
            try:
                try:
                    conn.execute(ev_sql, ev_values)
                    for row in promises:
                        conn.execute(pr_sql, tuple(_to_db(row.get(c), c) for c in PROMISE_COLUMNS))
                    conn.commit()
                except Exception as exc:
                    conn.rollback()
                    if self._is_unique_violation(exc):
                        raise Conflict(str(exc)) from exc
                    raise
            finally:
                self._close(conn)
        return self.event(event["event_id"]), [self.promise_latest(r["promise_id"]) for r in promises]

    # ------------------------------------------------------------------- события
    def append_event(self, row: dict) -> dict:
        values = tuple(_to_db(row.get(c), c) for c in EVENT_COLUMNS)
        self._exec("INSERT INTO s4_events (" + ", ".join(EVENT_COLUMNS) + ") VALUES ("
                   + ", ".join("?" for _ in EVENT_COLUMNS) + ")", values)
        return self.event(row["event_id"])

    def event(self, event_id: str) -> dict | None:
        r = self._exec("SELECT " + ", ".join(EVENT_COLUMNS) + " FROM s4_events WHERE event_id = ?",
                       (event_id,), "one")
        return _row(EVENT_COLUMNS, r) if r else None

    def events_for(self, company_id: str) -> list[dict]:
        rows = self._exec("SELECT " + ", ".join(EVENT_COLUMNS) + " FROM s4_events WHERE company_id = ? ORDER BY id",
                          (company_id,), "all")
        return [_row(EVENT_COLUMNS, r) for r in rows]

    def events_by_ref(self, ref_id: str, kind: str) -> list[dict]:
        rows = self._exec("SELECT " + ", ".join(EVENT_COLUMNS) + " FROM s4_events WHERE ref_id = ? AND kind = ? "
                          "ORDER BY id", (ref_id, kind), "all")
        return [_row(EVENT_COLUMNS, r) for r in rows]


def _to_db(value, column):
    if column == "synthetic":
        return 1 if value else 0
    return value


def _row(columns, raw) -> dict:
    out = dict(zip(columns, raw))
    if "synthetic" in out:
        out["synthetic"] = bool(out["synthetic"])
    for k, v in list(out.items()):
        if hasattr(v, "isoformat") and not isinstance(v, str):
            out[k] = v.isoformat()
    return out
