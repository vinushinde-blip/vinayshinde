"""Base Breakout pattern detection.

UNVALIDATED PATTERN - unlike Crash Bounce (research/breakout_pivot_study/,
8 phases of event study, cross-sectional testing, walk-forward validation,
cost-stress testing), this pattern definition has NOT been backtested for
statistical significance or economic edge. This module only detects
whether the shape occurred - it makes no claim about whether it predicts
anything. Treat every signal as "this shape happened," not "this is
profitable."

Definition (a signal requires all three stages in sequence):

1. PRIOR RALLY: price rises at least `uptrend_min_move_pct` over the
   preceding `uptrend_lookback_min` minutes.
2. TIGHT BASE: after the rally's peak, price trades in a range no wider
   than `base_max_range_pct` of its average price, sustained for at least
   `base_min_duration_min` minutes.
3. BREAKOUT: price closes above the base's high by `breakout_buffer_pct`,
   on volume above its trailing `volume_window`-bar average.

Can fire multiple times per day per symbol - each rally-base-breakout
sequence is independent. Works on any bar-indexed OHLCV DataFrame (real
Kite 1-min bars for historical use, or the synthetic poll-derived bars
built by live_scanner.py for live use) - same function, same definition,
both places.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class BaseBreakoutSignal:
    rally_start: pd.Timestamp
    rally_pct: float
    base_start: pd.Timestamp
    base_end: pd.Timestamp
    base_high: float
    base_low: float
    breakout_time: pd.Timestamp
    breakout_price: float
    timeframe: str = "1min"

    @property
    def stop_loss(self) -> float:
        """Trade rule: stop at the lowest point of the base - a move back
        below the base invalidates the breakout thesis."""
        return self.base_low


DEFAULT_PARAMS = dict(
    uptrend_lookback_min=30,
    uptrend_min_move_pct=1.5,
    base_min_duration_min=15,
    base_max_range_pct=0.6,
    breakout_buffer_pct=0.15,
    volume_window=20,
    max_base_search_min=60,  # give up extending a base search beyond this
)


def find_signals(bars: pd.DataFrame, timeframe: str = "1min", **overrides) -> list[BaseBreakoutSignal]:
    """`bars`: OHLCV for ONE symbol on ONE day, indexed by timestamp,
    sorted ascending, columns open/high/low/close/volume. Works on any bar
    size - pass `timeframe` ("1min" or "5min") purely as a label so callers
    scanning both can tell results apart; the detection thresholds below
    are expressed as %/duration, not bar counts, so they apply unchanged
    to either bar size.
    """
    p = {**DEFAULT_PARAMS, **overrides}
    n = len(bars)
    if n < p["volume_window"] + p["base_min_duration_min"]:
        return []

    vol_avg = bars["volume"].rolling(p["volume_window"], min_periods=p["volume_window"]).mean()
    signals: list[BaseBreakoutSignal] = []

    i = p["volume_window"]
    while i < n:
        rally = _find_rally_ending_near(bars, i, p)
        if rally is None:
            i += 1
            continue
        swing_low_idx, swing_low, peak_idx, peak, rally_pct = rally

        base = _find_base_after(bars, peak_idx, p)
        if base is None:
            i += 1
            continue

        base_end_pos = bars.index.get_loc(base.index[-1])
        breakout = _find_breakout_after(bars, base, base_end_pos, vol_avg, p)

        if breakout is None:
            i = base_end_pos + 1
            continue

        breakout_time, breakout_price, next_pos = breakout
        signals.append(
            BaseBreakoutSignal(
                rally_start=swing_low_idx,
                rally_pct=round(rally_pct, 3),
                base_start=base.index[0],
                base_end=base.index[-1],
                base_high=round(float(base["high"].max()), 2),
                base_low=round(float(base["low"].min()), 2),
                breakout_time=breakout_time,
                breakout_price=round(float(breakout_price), 2),
                timeframe=timeframe,
            )
        )
        i = next_pos

    return signals


def _find_rally_ending_near(bars: pd.DataFrame, i: int, p: dict):
    window_start = bars.index[i] - pd.Timedelta(minutes=p["uptrend_lookback_min"])
    lookback = bars.loc[window_start : bars.index[i]]
    if lookback.empty:
        return None

    swing_low_idx = lookback["low"].idxmin()
    swing_low = lookback.loc[swing_low_idx, "low"]
    after_low = lookback.loc[swing_low_idx:]
    if after_low.empty or swing_low <= 0:
        return None

    peak_idx = after_low["high"].idxmax()
    peak = after_low.loc[peak_idx, "high"]
    rally_pct = (peak - swing_low) / swing_low * 100

    if rally_pct < p["uptrend_min_move_pct"]:
        return None
    return swing_low_idx, swing_low, peak_idx, peak, rally_pct


def _find_base_after(bars: pd.DataFrame, peak_idx: pd.Timestamp, p: dict):
    """Expands a candidate base window by ELAPSED TIME, not bar count, so
    this works unchanged on 1-min or 5-min bars - a 15-minute base is 15
    bars on a 1-min series but only 3 bars on a 5-min series.
    """
    start_pos = bars.index.get_loc(peak_idx)
    start_time = bars.index[start_pos]
    max_time = start_time + pd.Timedelta(minutes=p["max_base_search_min"])
    min_time = start_time + pd.Timedelta(minutes=p["base_min_duration_min"])

    candidate_end_positions = [
        pos for pos in range(start_pos, len(bars))
        if bars.index[pos] <= max_time
    ]
    if not candidate_end_positions:
        return None

    best_base = None
    for end_pos in candidate_end_positions:
        if bars.index[end_pos] < min_time:
            continue  # window not long enough yet to count as a base
        window = bars.iloc[start_pos : end_pos + 1]
        avg_price = window["close"].mean()
        if avg_price <= 0:
            break
        range_pct = (window["high"].max() - window["low"].min()) / avg_price * 100
        if range_pct <= p["base_max_range_pct"]:
            best_base = window
        else:
            if best_base is not None:
                break

    if best_base is None:
        return None
    if (best_base.index[-1] - best_base.index[0]) < pd.Timedelta(minutes=p["base_min_duration_min"]):
        return None
    return best_base


def _find_breakout_after(bars: pd.DataFrame, base: pd.DataFrame, base_end_pos: int, vol_avg: pd.Series, p: dict):
    n = len(bars)
    base_high = base["high"].max()
    base_low = base["low"].min()
    breakout_level = base_high * (1 + p["breakout_buffer_pct"] / 100)
    invalidation_level = base_low * 0.995  # breaking meaningfully below the base kills the setup

    for j in range(base_end_pos + 1, n):
        bar = bars.iloc[j]
        if bar["low"] < invalidation_level:
            return None
        if bar["close"] >= breakout_level and bar["volume"] > vol_avg.iloc[j]:
            return bars.index[j], bar["close"], j + 1
    return None
