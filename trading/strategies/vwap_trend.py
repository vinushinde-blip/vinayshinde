"""VWAP trend-following with pullback entries.

Trend filter: fast EMA vs slow EMA of closing price. In an uptrend (fast >
slow), wait for price to dip to/below the running session VWAP and then
close back above it - that pullback-and-resume is the long entry. Mirrored
for downtrends. Stop sits at the recent swing extreme; target is a fixed
multiple of that risk, same convention as ORB so the two strategies are
comparable in the backtester.

This is a trend-day strategy: it should do well when the index/stock is
actually trending intraday and give back money in chop, since the pullback
condition will fire repeatedly with no follow-through. Comparing its
backtest against ORB's (which only takes one shot per day) is exactly the
point - see docs/TRADING_SYSTEM.md.

Starter-version simplifications:
  - Only the FIRST valid pullback signal of the day is taken per symbol.
  - Swing extreme = min/max low/high over the last `swing_lookback` bars.
"""
from __future__ import annotations

import pandas as pd

from trading.strategies.base import Signal, Strategy


class VwapTrend(Strategy):
    name = "vwap_trend"

    def __init__(
        self,
        fast_ema: int = 9,
        slow_ema: int = 21,
        swing_lookback: int = 5,
        reward_risk_ratio: float = 1.5,
    ):
        self.fast_ema = fast_ema
        self.slow_ema = slow_ema
        self.swing_lookback = swing_lookback
        self.reward_risk_ratio = reward_risk_ratio

    def generate_signals(self, day_bars: pd.DataFrame, symbol: str) -> list[Signal]:
        min_bars = max(self.slow_ema, self.swing_lookback) + 1
        if len(day_bars) < min_bars:
            return []

        df = day_bars.copy()
        typical_price = (df["high"] + df["low"] + df["close"]) / 3
        df["vwap"] = (typical_price * df["volume"]).cumsum() / df["volume"].cumsum()
        df["ema_fast"] = df["close"].ewm(span=self.fast_ema, adjust=False).mean()
        df["ema_slow"] = df["close"].ewm(span=self.slow_ema, adjust=False).mean()

        was_below_vwap = False
        was_above_vwap = False

        for i in range(min_bars, len(df)):
            row = df.iloc[i]
            prev = df.iloc[i - 1]
            window = df.iloc[i - self.swing_lookback : i]

            uptrend = row["ema_fast"] > row["ema_slow"]
            downtrend = row["ema_fast"] < row["ema_slow"]

            if prev["close"] < prev["vwap"]:
                was_below_vwap = True
            if prev["close"] > prev["vwap"]:
                was_above_vwap = True

            if uptrend and was_below_vwap and row["close"] > row["vwap"]:
                stop = window["low"].min()
                risk = row["close"] - stop
                if risk > 0:
                    return [
                        Signal(
                            timestamp=df.index[i],
                            symbol=symbol,
                            side="long",
                            entry_price=row["close"],
                            stop_price=stop,
                            target_price=row["close"] + self.reward_risk_ratio * risk,
                        )
                    ]

            if downtrend and was_above_vwap and row["close"] < row["vwap"]:
                stop = window["high"].max()
                risk = stop - row["close"]
                if risk > 0:
                    return [
                        Signal(
                            timestamp=df.index[i],
                            symbol=symbol,
                            side="short",
                            entry_price=row["close"],
                            stop_price=stop,
                            target_price=row["close"] - self.reward_risk_ratio * risk,
                        )
                    ]
        return []
