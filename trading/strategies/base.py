"""Common interface every intraday strategy implements.

A strategy only decides WHEN to enter, in which direction, and where the
structural stop-loss / target sit. It never decides position size or
whether the trade is allowed to happen at all (max positions, daily loss
breaker, reward:risk floor) - that's RiskManager's job (trading/risk.py).
Keeping that split means every strategy is risk-managed identically and
you can compare them on a level field.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

import pandas as pd

Side = Literal["long", "short"]


@dataclass
class Signal:
    timestamp: pd.Timestamp
    symbol: str
    side: Side
    entry_price: float
    stop_price: float
    target_price: float


class Strategy:
    """Base class - subclass and implement generate_signals."""

    name: str = "base"

    def generate_signals(self, day_bars: pd.DataFrame, symbol: str) -> list[Signal]:
        """`day_bars` is one symbol's intraday OHLCV candles for a single trading
        day, indexed by timestamp and sorted ascending. Return zero or more
        Signals for that day (a starter strategy typically returns at most one -
        see each implementation's docstring for why).
        """
        raise NotImplementedError
