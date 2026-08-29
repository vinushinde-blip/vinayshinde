"""Crash-day context indicator.

This exists because of the single most important thing Phase 8 of the
research found: Crash Bounce has ~zero edge on ordinary days and gets
essentially all of its profit from a handful of extreme-volatility market
days. A live scanner that fires signals without surfacing that context
would mislead you into treating every signal as equally worth acting on,
when the research says the opposite.

This is a live approximation, not a re-derivation of the research's exact
"top-20 volatile day" definition (that was computed after the fact, across
the whole 2-year dataset, and isn't something a live scanner can know in
real time). The thresholds below are a reasonable, documented proxy based
on typical NIFTY daily volatility - recalibrate them if you have a better
real-time volatility measure.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MarketRegime(str, Enum):
    ORDINARY = "ORDINARY"
    ELEVATED = "ELEVATED"
    EXTREME = "EXTREME"


@dataclass
class MarketContext:
    nifty_pct_change: float
    pct_watchlist_down_1pct: float
    regime: MarketRegime

    @property
    def warning(self) -> str:
        if self.regime == MarketRegime.EXTREME:
            return (
                "EXTREME volatility day - this is exactly the condition where Crash Bounce "
                "historically made most of its money. Signals today carry real weight."
            )
        if self.regime == MarketRegime.ELEVATED:
            return (
                "Elevated volatility - somewhat more favorable than an ordinary day, "
                "but not confirmed as strongly as the extreme-day cases in the research."
            )
        return (
            "ORDINARY day. The research found ~zero edge on days like this - "
            "signals below are real breakouts, but historically netted roughly "
            "break-even to slightly negative after costs on days without broad market stress."
        )


# NIFTY intraday move thresholds, in absolute %. Calibrated loosely against
# typical NIFTY daily volatility (roughly 1% = one ordinary day's move).
ELEVATED_THRESHOLD_PCT = 1.5
EXTREME_THRESHOLD_PCT = 3.0

# Breadth threshold: what fraction of the watchlist down >1% intraday also
# signals a broad, non-idiosyncratic move rather than a few isolated stocks.
BREADTH_ELEVATED_PCT = 0.15
BREADTH_EXTREME_PCT = 0.30


def classify_market_context(nifty_pct_change: float, pct_watchlist_down_1pct: float) -> MarketContext:
    abs_nifty = abs(nifty_pct_change)
    extreme = abs_nifty >= EXTREME_THRESHOLD_PCT or pct_watchlist_down_1pct >= BREADTH_EXTREME_PCT
    elevated = abs_nifty >= ELEVATED_THRESHOLD_PCT or pct_watchlist_down_1pct >= BREADTH_ELEVATED_PCT

    if extreme:
        regime = MarketRegime.EXTREME
    elif elevated:
        regime = MarketRegime.ELEVATED
    else:
        regime = MarketRegime.ORDINARY

    return MarketContext(
        nifty_pct_change=nifty_pct_change,
        pct_watchlist_down_1pct=pct_watchlist_down_1pct,
        regime=regime,
    )
