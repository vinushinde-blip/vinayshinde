"""Historical backfill: detect past Crash Bounce signals and their EOD
outcomes, so the dashboard has something to show besides live signals.

This reimplements the same signal definition used in the research
(research/breakout_pivot_study/ on the research box - not present in this
repo) directly against Kite's historical API, so this module is self-
contained rather than depending on files from that other project.

Results are cached incrementally to data/crash_bounce/historical_signals.csv
so re-running only fetches days since the last cached date, not the whole
history every time.
"""
from __future__ import annotations

import os
from datetime import date, timedelta

import pandas as pd

from crash_bounce.levels import BREAKOUT_BUFFER_PCT, compute_floor_pivots, is_level_reset
from trading.kite_client import KiteDataClient

VOLUME_ROLLING_WINDOW = 20  # same convention as the research's Phase 2 volume-confirmation flag
SQUARE_OFF_TIME = "15:15"
MIN_HISTORY_DAYS = 60  # same floor the research used before trusting a symbol's levels

CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crash_bounce", "historical_signals.csv")
CACHE_COLUMNS = ["date", "symbol", "entry_time", "entry_price", "eod_return_bps", "nifty_pct_change"]


def detect_signals_for_symbol(
    client: KiteDataClient,
    symbol: str,
    from_date: date,
    to_date: date,
    exchange: str = "NSE",
) -> list[dict]:
    """Fetch this symbol's historical daily + 5-minute data and return every
    Crash Bounce signal found, with its EOD fade outcome.
    """
    daily = client.fetch_historical(symbol, from_date, to_date, interval="day", exchange=exchange)
    if len(daily) < MIN_HISTORY_DAYS:
        return []

    intraday = client.fetch_historical(symbol, from_date, to_date, interval="5minute", exchange=exchange)
    if intraday.empty:
        return []

    signals = []
    trading_days = sorted(intraday.index.normalize().unique())

    for i, day in enumerate(trading_days):
        if i == 0:
            continue
        prior_day = trading_days[i - 1]
        if prior_day not in daily.index and prior_day.normalize() not in daily.index.normalize():
            continue

        prior_rows = daily[daily.index.normalize() == prior_day.normalize()]
        if prior_rows.empty:
            continue
        prior = prior_rows.iloc[-1]

        day_bars = intraday[intraday.index.normalize() == day]
        if day_bars.empty or len(day_bars) < VOLUME_ROLLING_WINDOW:
            continue

        today_open = day_bars.iloc[0]["open"]
        if is_level_reset(prior["close"], today_open):
            continue

        pivots = compute_floor_pivots(prior["high"], prior["low"], prior["close"])
        s3 = pivots.s3

        vol_avg = day_bars["volume"].rolling(VOLUME_ROLLING_WINDOW, min_periods=VOLUME_ROLLING_WINDOW).mean()

        for j in range(VOLUME_ROLLING_WINDOW, len(day_bars)):
            bar = day_bars.iloc[j]
            ts = day_bars.index[j]
            if bar["close"] >= s3 * (1 - BREAKOUT_BUFFER_PCT):
                continue
            if bar["volume"] <= vol_avg.iloc[j]:
                continue

            entry_price = bar["close"]
            eod_bar = day_bars.iloc[-1]
            eod_return_bps = (eod_bar["close"] - entry_price) / entry_price * 10_000

            signals.append(
                {
                    "date": day.date().isoformat(),
                    "symbol": symbol,
                    "entry_time": ts.isoformat(),
                    "entry_price": round(float(entry_price), 2),
                    "eod_return_bps": round(float(eod_return_bps), 2),
                }
            )
            break  # first breakdown of the day only, same convention as the research

    return signals


def load_cache() -> pd.DataFrame:
    if os.path.exists(CACHE_PATH):
        return pd.read_csv(CACHE_PATH)
    return pd.DataFrame(columns=CACHE_COLUMNS)


def save_cache(df: pd.DataFrame) -> None:
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    df.to_csv(CACHE_PATH, index=False)


def backfill(client: KiteDataClient, symbols: list[str], lookback_days: int = 730) -> pd.DataFrame:
    """Incrementally update the historical signal cache for `symbols`,
    fetching only the days since the last cached date (or the full
    lookback window on a first run).
    """
    cache = load_cache()
    to_date = date.today()

    if not cache.empty:
        last_date = pd.to_datetime(cache["date"]).max().date()
        from_date = last_date + timedelta(days=1)
    else:
        from_date = to_date - timedelta(days=lookback_days)

    if from_date >= to_date:
        return cache

    new_rows = []
    for symbol in symbols:
        try:
            new_rows.extend(detect_signals_for_symbol(client, symbol, from_date, to_date))
        except Exception as exc:
            print(f"Warning: backfill failed for {symbol}: {exc}")

    if new_rows:
        updated = pd.concat([cache, pd.DataFrame(new_rows)], ignore_index=True)
        updated = updated.drop_duplicates(subset=["date", "symbol"])
        save_cache(updated)
        return updated
    return cache
