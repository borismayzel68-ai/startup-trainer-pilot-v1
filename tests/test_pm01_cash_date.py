"""PM-01: an undated or future-dated balance must not produce a green S5 status."""
from datetime import date
from decimal import Decimal

import pytest

from s5_monitor.engine import evaluate, runway_months
from s5_monitor.synthetic import AS_OF


@pytest.mark.parametrize("cash_date", [None, "2026-10-15", date(2026, 10, 16)])
def test_pm01_invalid_cash_date(cash_date):
    metrics = {"cash": 20, "regular_burn": 1, "obligations": 0,
               "cash_date": cash_date, "last_update": AS_OF}
    assert runway_months(metrics, AS_OF) is None
    result = evaluate({"company_id": "SYN-PM01", "synthetic": True,
                       "vertical": "biotech", "as_of": AS_OF,
                       "thesis": "Synthetic thesis",
                       "promises": [{"promise_id": "P1", "status": "HIT"}],
                       "metrics": metrics})
    assert result["state"] == "UNEVALUATED"
    assert result["color"] is None
    assert result["runway_months"] is None
    assert result["sent"] is False
    assert result["human_gate"] is True


def test_pm01_valid_cash_date():
    metrics = {"cash": 20, "regular_burn": 1, "obligations": 0,
               "cash_date": date(2026, 9, 30)}
    assert runway_months(metrics, AS_OF) == Decimal("19.5")
