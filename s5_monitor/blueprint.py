"""GET /s5/today — экран «Сегодня» по шести синтетическим компаниям.

Только чтение. Черновики действий в ответе есть, отправки нет (Human Gate).
"""
from __future__ import annotations

from flask import Blueprint, current_app, jsonify

import auth
from portfolio.access import Actor, can_list, can_view
from portfolio.blueprint import actor_from_user

from promise_ledger.service import LedgerError, Principal, s5_rows
from promise_ledger.blueprint import principal

from .engine import RED, YELLOW, evaluate
from .synthetic import COMPANIES

bp = Blueprint("s5_monitor", __name__, url_prefix="/s5")
READERS = ("owner", "fund_staff", "investor")
_ORDER = {RED: 0, YELLOW: 1, "GREEN": 2}


def _public(row: dict) -> dict:
    keep = ("company_id", "synthetic", "state", "color", "color_label", "runway_months",
            "thresholds", "threshold_note", "drivers", "draft_actions", "human_gate", "sent",
            "facts_rejected", "partial_exit_check", "promises_source", "unknown_signals",
            "risk_absence_proven")
    return {k: row[k] for k in keep if k in row}


@bp.after_request
def _noindex(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _actor():
    # Preserve the explicitly disabled authentication mode only in tests.
    if current_app.testing and not current_app.config.get("AUTH_ENFORCED", True):
        return Actor("owner")
    return actor_from_user(auth.current_user())


def _with_ledger(case: dict) -> dict:
    """Обещания — из общего реестра S4/S5 под правами текущего пользователя (подтверждённый статус и FACT).
    Реестра нет (ledger не подключён) — синтетический срез из памяти, с пометкой источника."""
    ledger = current_app.extensions.get("promise_ledger")
    if ledger is None:
        return {**case, "promises_source": "synthetic_fixture"}
    p = principal()
    if p is None and current_app.testing and not current_app.config.get("AUTH_ENFORCED", True):
        p = Principal("s5-reader@example.test", (("owner", "*"),))
    if p is None:
        return {**case, "promises": [], "promises_source": "ledger_denied"}
    try:
        rows = s5_rows(ledger.promises(p, case["company_id"]))
    except LedgerError:
        return {**case, "promises": [], "promises_source": "ledger_denied"}
    return {**case, "promises": rows, "promises_source": "ledger"}


def _evaluated(case: dict) -> dict:
    prepared = _with_ledger(case)
    return _public({**evaluate(prepared), "promises_source": prepared["promises_source"]})


@bp.get("/today")
@auth.require_role(READERS)
def today():
    actor = _actor()
    if not can_list(actor):
        return jsonify({"error": "forbidden"}), 403
    rows = [_evaluated(c) for c in COMPANIES if can_view(actor, c["company_id"])]
    rows.sort(key=lambda r: _ORDER.get(r.get("color"), 9))
    return jsonify({"synthetic": True, "sent": False, "companies": rows})


@bp.get("/today/<company_id>")
@auth.require_role(READERS)
def one(company_id):
    if not can_view(_actor(), company_id):
        return jsonify({"error": "forbidden"}), 403
    case = next((c for c in COMPANIES if c["company_id"] == company_id), None)
    if case is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(_evaluated(case))
