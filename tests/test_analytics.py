"""Deterministic arithmetic over fictional observations, independent of the database."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.analytics import PriceSummary, freshness

FIRST = datetime(2025, 1, 1, tzinfo=timezone.utc)


def summarize(*amounts):
    summary = PriceSummary()
    for index, amount in enumerate(amounts):
        summary.add(amount, FIRST + timedelta(days=7 * index))
    return summary


def test_preview_mug_statistics_and_evidence():
    summary = summarize(35000, 34000, 36000, 32900, 31900, 30000)
    assert summary.count == 6
    assert summary.largest_gap == timedelta(days=7)
    assert summary.statistics() == {
        "minimum_price": 300, "maximum_price": 360, "average_price": 333,
        "current_price": 300, "previous_price": 319, "price_change": -19,
        "percentage_change": Decimal("-5.96"), "volatility_percent": Decimal("5.97"),
    }
    analysis = summary.discount(45000)
    assert analysis["claimed_discount_percent"] == Decimal("33.33")
    assert analysis["difference_from_average_percent"] == Decimal("-9.91")
    assert analysis["status"] == "near_recorded_low"
    assert analysis["method"] == "heuristic"


def test_observed_extremes_keep_the_latest_date_of_each_price():
    assert summarize().low_at is None and summarize().high_at is None
    flat = summarize(900, 900)
    assert flat.low_at == flat.high_at == FIRST + timedelta(days=7)
    series = summarize(900, 1100, 900, 1100, 1000)
    assert series.low_at == FIRST + timedelta(days=14)
    assert series.high_at == FIRST + timedelta(days=21)


def test_empty_single_flat_and_zero_baseline():
    empty = summarize()
    assert all(value is None for value in empty.statistics().values())
    assert empty.discount(None)["status"] == "insufficient_history"
    single = summarize(777)
    assert single.statistics()["average_price"] == Decimal("7.77")
    for key in ("price_change", "percentage_change", "volatility_percent"):
        assert single.statistics()[key] is None
    assert single.largest_gap is None
    flat = summarize(777, 777, 777, 777, 777)
    assert flat.statistics()["volatility_percent"] == 0
    assert flat.statistics()["percentage_change"] == 0
    assert flat.discount(None)["status"] == "near_recorded_low"
    # The storage layer rejects zero prices. The arithmetic also guards undefined ratios.
    assert summarize(0, 100).statistics()["percentage_change"] is None
    assert summarize(0, 0).statistics()["volatility_percent"] is None


def test_missing_or_invalid_mrp_never_changes_the_historical_classification():
    summary = summarize(800, 900, 1100, 1200, 1000)
    for mrp in (0, None):
        analysis = summary.discount(mrp)
        assert analysis["claimed_discount_percent"] is None
        assert analysis["status"] == "near_historical_average"
    assert summary.discount(800)["claimed_discount_percent"] == -25
    assert summary.discount(2000)["claimed_discount_percent"] == 50


def test_history_minimum_and_claimed_discount_are_independent():
    few = summarize(35000, 34000, 31900, 30000).discount(45000)
    assert few["status"] == "insufficient_history"
    assert few["claimed_discount_percent"] == Decimal("33.33")
    assert summarize(100, 102, 102, 102, 102).discount(None)["status"] == "near_recorded_low"


@pytest.mark.parametrize("prices, status", [
    ([100000, 120000, 110000, 120000, 102000], "near_recorded_low"),
    ([100000, 120000, 110000, 120000, 102001], "below_historical_average"),
    ([80000, 100000, 100000, 115000, 105000], "near_historical_average"),
    ([80000, 100000, 100000, 115000, 105001], "above_historical_average"),
    ([80000, 100000, 100000, 125000, 95000], "near_historical_average"),
    ([80000, 100000, 100000, 125000, 94999], "below_historical_average"),
])
def test_inclusive_thresholds_before_rounding(prices, status):
    assert summarize(*prices).discount(None)["status"] == status


def test_half_paise_large_totals_and_increasing_prices():
    maximum = 2**63 - 1
    stats = summarize(maximum - 1, maximum).statistics()
    assert stats["average_price"] == Decimal("92233720368547758.07")
    assert stats["price_change"] == Decimal("0.01")
    assert stats["volatility_percent"] == 0
    assert summarize(100, 120).statistics()["percentage_change"] == 20
    assert summarize(100, 120).statistics()["volatility_percent"] == Decimal("9.09")


def test_time_order_and_exact_freshness_boundary():
    summary = summarize(300)
    with pytest.raises(ValueError):
        summary.add(200, FIRST)
    boundary = FIRST + timedelta(hours=24)
    assert freshness(None, boundary) == "missing"
    assert freshness(FIRST, boundary) == "recent"
    assert freshness(FIRST, boundary + timedelta(microseconds=1)) == "stale"
