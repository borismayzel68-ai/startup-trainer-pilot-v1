"""GET /s5/today — экран «Сегодня» по шести синтетическим компаниям.

Только чтение. Черновики действий в ответе есть, отправки нет (Human Gate).
"""
from __future__ import annotations

from flask import Blueprint, current_app, jsonify

import auth
from portfolio.access import Actor, can_list, can_view
from portfolio.blueprint import actor_from_user

from .engine import RED, YELLOW, evaluate
from .synthetic import COMPANIES

bp = Blueprint("s5_monitor", __name__, url_prefix="/s5")
READERS = ("owner", "fund_staff", "investor")
_ORDER = {RED: 0, YELLOW: 1, "GREEN": 2}


def _public(row: dict) -> dict:
    keep = ("company_id", "synthetic", "state", "color", "color_label", "runway_months",
            "thresholds", "threshold_note", "drivers", "draft_actions", "human_gate", "sent",
            "facts_rejected", "partial_exit_check")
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


@bp.get("/today")
@auth.require_role(READERS)
def today():
    actor = _actor()
    if not can_list(actor):
        return jsonify({"error": "forbidden"}), 403
    rows = [_public(evaluate(c)) for c in COMPANIES if can_view(actor, c["company_id"])]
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
    return jsonify(_public(evaluate(case)))
