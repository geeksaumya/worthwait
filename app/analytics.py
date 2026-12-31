"""Observation-weighted summaries for one chronological INR series."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP, localcontext

MIN_OBSERVATIONS = 5
NEAR_LOW_PERCENT = 2
NEAR_MEAN_PERCENT = 5
STALE_AFTER_HOURS = 24
HUNDREDTH = Decimal("0.01")


def rupees(paise: int | None) -> Decimal | None:
    return Decimal(paise).scaleb(-2) if paise is not None else None


def percent(numerator, denominator: int | None) -> Decimal | None:
    if not denominator:
        return None
    with localcontext() as context:
        context.prec = 60
        value = Decimal(numerator) * 100 / denominator
        return value.quantize(HUNDREDTH, rounding=ROUND_HALF_UP)


def freshness(observed_at: datetime | None, cutoff: datetime) -> str:
    if observed_at is None:
        return "missing"
    if cutoff - observed_at > timedelta(hours=STALE_AFTER_HOURS):
        return "stale"
    return "recent"


@dataclass
class PriceSummary:
    """Keep an exact running total, retaining only the two most recent prices."""

    count: int = 0
    total: int = 0
    sum_squares: int = 0
    low: int | None = None
    high: int | None = None
    low_at: datetime | None = None
    high_at: datetime | None = None
    previous: int | None = None
    current: int | None = None
    first_at: datetime | None = None
    last_at: datetime | None = None
    largest_gap: timedelta | None = None

    def add(self, paise: int, observed_at: datetime) -> None:
        if self.last_at is not None:
            gap = observed_at - self.last_at
            if gap <= timedelta(0):
                raise ValueError("Expected a strictly increasing observation series.")
            if self.largest_gap is None or gap > self.largest_gap:
                self.largest_gap = gap
        else:
            self.first_at = observed_at
        self.last_at = observed_at
        self.previous, self.current = self.current, paise
        # Chronological input lets the latest occurrence win on equal amounts.
        if self.low is None or paise <= self.low:
            self.low, self.low_at = paise, observed_at
        if self.high is None or paise >= self.high:
            self.high, self.high_at = paise, observed_at
        self.count += 1
        self.total += paise
        self.sum_squares += paise * paise

    def mean_price(self) -> Decimal | None:
        if not self.count:
            return None
        # Round only the displayed mean. Integer division preserves half-paise ties.
        quotient, remainder = divmod(self.total, self.count)
        return rupees(quotient + int(2 * remainder >= self.count))

    def statistics(self) -> dict:
        change = self.current - self.previous if self.previous is not None else None
        volatility = None
        if self.count >= 2 and self.total:
            # Population standard deviation divided by mean. Subtract as integers
            # before taking the square root, even for adjacent 64-bit prices.
            spread = self.count * self.sum_squares - self.total ** 2
            with localcontext() as context:
                context.prec = 60
                volatility = percent(Decimal(spread).sqrt(), self.total)
        return {
            "current_price": rupees(self.current), "previous_price": rupees(self.previous),
            "minimum_price": rupees(self.low), "maximum_price": rupees(self.high),
            "average_price": self.mean_price(), "price_change": rupees(change),
            "percentage_change": percent(change, self.previous),
            "volatility_percent": volatility,
        }

    def _verdict(self) -> tuple[str, str]:
        if self.count < MIN_OBSERVATIONS or not self.total:
            return ("insufficient_history",
                    "At least five observations are needed for a historical comparison.")
        # Compare integer ratios. Rounded display percentages can mask a boundary.
        if 100 * self.current <= self.low * (100 + NEAR_LOW_PERCENT):
            return ("near_recorded_low", "The latest price is within 2% of the recorded low.")
        delta = self.current * self.count - self.total
        if 100 * abs(delta) <= self.total * NEAR_MEAN_PERCENT:
            return ("near_historical_average", "The latest price is within 5% of the sample average.")
        if delta > 0:
            return ("above_historical_average", "The latest price is over 5% above the sample average.")
        return ("below_historical_average", "The latest price is over 5% below the sample average.")

    def discount(self, mrp_paise: int | None) -> dict:
        status, message = self._verdict()
        claimed = difference = None
        if self.current is not None:
            if mrp_paise and mrp_paise > 0:
                claimed = percent(mrp_paise - self.current, mrp_paise)
            if self.total:
                difference = percent(self.current * self.count - self.total, self.total)
        return {
            "status": status, "message": message, "method": "heuristic",
            "current_price": rupees(self.current), "mrp": rupees(mrp_paise),
            "claimed_discount_percent": claimed,
            "historical_average": self.mean_price(), "historical_low": rupees(self.low),
            "difference_from_average_percent": difference,
            "thresholds": {
                "minimum_observations": MIN_OBSERVATIONS, "near_low_percent": NEAR_LOW_PERCENT,
                "near_average_percent": NEAR_MEAN_PERCENT,
            },
            "limitation": "Fictional observations may be unevenly spaced and cannot verify an MRP.",
        }
