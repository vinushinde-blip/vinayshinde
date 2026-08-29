"""Opening Range Breakout (ORB).

Mark the high/low of the first `range_minutes` after market open. The first
close beyond that range in either direction is the entry; the stop is the
opposite side of the range; the target is a fixed multiple of that risk.

Why this is a reasonable starting strategy: NSE cash volume and volatility
are highest in the first 30-45 minutes, so the opening range tends to mean
something (it's not an arbitrary lookback window), and the rule has exactly
two parameters (range_minutes, reward_risk_ratio) - little room to overfit
by curve-fitting knobs.

Starter-version simplifications, worth revisiting once we see backtest
results together:
  - Only the FIRST breakout of the day is taken per symbol (no re-entry if
    stopped out) - keeps the logic and the backtest easy to reason about.
  - No volume confirmation on the breakout bar - a common refinement once
    the base version's edge (or lack of one) is established.
"""
from __future__ import annotations

from datetime import time

import pandas as pd

from trading.strategies.base import Signal, Strategy


class OpeningRangeBreakout(Strategy):
    name = "opening_range_breakout"

    def __init__(self, range_minutes: int = 15, reward_risk_ratio: float = 1.5):
        self.range_minutes = range_minutes
        self.reward_risk_ratio = reward_risk_ratio

    def generate_signals(self, day_bars: pd.DataFrame, symbol: str) -> list[Signal]:
        if day_bars.empty:
            return []

        session_open = day_bars.index[0]
        range_end = session_open + pd.Timedelta(minutes=self.range_minutes)

        opening_range = day_bars[day_bars.index < range_end]
        if opening_range.empty:
            return []

        range_high = opening_range["high"].max()
        range_low = opening_range["low"].min()

        post_range = day_bars[day_bars.index >= range_end]

        for ts, bar in post_range.iterrows():
            if bar["close"] > range_high:
                risk = bar["close"] - range_low
                if risk <= 0:
                    continue
                return [
                    Signal(
                        timestamp=ts,
                        symbol=symbol,
                        side="long",
                        entry_price=bar["close"],
                        stop_price=range_low,
                        target_price=bar["close"] + self.reward_risk_ratio * risk,
                    )
                ]
            if bar["close"] < range_low:
                risk = range_high - bar["close"]
                if risk <= 0:
                    continue
                return [
                    Signal(
                        timestamp=ts,
                        symbol=symbol,
                        side="short",
                        entry_price=bar["close"],
                        stop_price=range_high,
                        target_price=bar["close"] - self.reward_risk_ratio * risk,
                    )
                ]
        return []
