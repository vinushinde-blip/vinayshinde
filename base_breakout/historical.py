"""Fetch recent real 1-minute bars via Kite and run the Base Breakout
detector on them, for the "previous day signals" dashboard view.

Much lighter than Crash Bounce's 2-year backfill - this only needs a
handful of recent trading days, fetched fresh each run (no incremental
cache), since the point is "what fired recently," not a long-run study.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from base_breakout.pattern import find_signals
from trading.kite_client import KiteDataClient

DEFAULT_LOOKBACK_DAYS = 5  # calendar days back to search (holidays/weekends included, gets pruned by data availability)


def _resample_5min(bars_1min: pd.DataFrame) -> pd.DataFrame:
    return bars_1min.resample("5min").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    ).dropna()


def scan_recent(client: KiteDataClient, symbols: list[str], lookback_days: int = DEFAULT_LOOKBACK_DAYS) -> pd.DataFrame:
    """Scans BOTH 1-minute and 5-minute bars, since the same setup can show
    up (or not) at either resolution - a tight base on 1-min bars can look
    noisier or cleaner once aggregated to 5-min. Every result row carries
    the stop-loss (base_low) alongside the entry (breakout_price), since
    the point of this scan is trade-ready signals, not just shape-spotting.
    """
    to_date = date.today() - timedelta(days=1)  # "previous day(s)", not today - today is the live scanner's job
    from_date = to_date - timedelta(days=lookback_days)

    rows = []
    for symbol in symbols:
        try:
            bars_1min = client.fetch_historical(symbol, from_date, to_date, interval="minute")
        except Exception as exc:
            print(f"Warning: historical fetch failed for {symbol}: {exc}")
            continue
        if bars_1min.empty:
            continue

        for day, day_bars in bars_1min.groupby(bars_1min.index.normalize()):
            for timeframe, tf_bars in (("1min", day_bars), ("5min", _resample_5min(day_bars))):
                if tf_bars.empty:
                    continue
                for sig in find_signals(tf_bars, timeframe=timeframe):
                    rows.append(
                        {
                            "date": day.date().isoformat(),
                            "symbol": symbol,
                            "timeframe": sig.timeframe,
                            "rally_start": sig.rally_start.isoformat(),
                            "rally_pct": sig.rally_pct,
                            "base_start": sig.base_start.isoformat(),
                            "base_end": sig.base_end.isoformat(),
                            "base_high": sig.base_high,
                            "base_low": sig.base_low,
                            "stop_loss": sig.stop_loss,
                            "breakout_time": sig.breakout_time.isoformat(),
                            "breakout_price": sig.breakout_price,
                        }
                    )

    return pd.DataFrame(rows)
