"""Thin wrapper around Kite Connect for historical intraday data.

Credentials come from environment variables only - never hardcode them,
never commit them:

    KITE_API_KEY       - from your Kite Connect app
    KITE_API_SECRET     - from your Kite Connect app
    KITE_ACCESS_TOKEN   - generated daily (Kite access tokens expire every day
                           at login). Run `python scripts/kite_login.py` each
                           morning to obtain one; it is NOT the same as the
                           api_secret and must never be committed.

Kite's historical-data endpoint caps how much history you can pull in a
single request, and the cap depends on the candle interval (e.g. ~60 days
per request for minute candles, longer for larger intervals). fetch_historical
chunks requests transparently so callers can ask for any date range.
"""
from __future__ import annotations

import os
import time
from datetime import date, timedelta

import pandas as pd

# Kite's documented per-request lookback limits, in days, by interval.
# Pulling more than this in one call raises an InputException - chunk instead.
_MAX_DAYS_PER_REQUEST = {
    "minute": 60,
    "3minute": 100,
    "5minute": 100,
    "10minute": 100,
    "15minute": 200,
    "30minute": 200,
    "60minute": 400,
    "day": 2000,
}


class KiteDataClient:
    def __init__(self, api_key: str | None = None, access_token: str | None = None):
        api_key = api_key or os.environ.get("KITE_API_KEY")
        access_token = access_token or os.environ.get("KITE_ACCESS_TOKEN")
        if not api_key or not access_token:
            raise RuntimeError(
                "KITE_API_KEY and KITE_ACCESS_TOKEN must be set as environment "
                "variables. Run scripts/kite_login.py to generate a fresh "
                "access token (it expires daily)."
            )
        from kiteconnect import KiteConnect  # imported lazily so the rest of

        # the package works without kiteconnect installed (e.g. in CI steps
        # that only run the backtester on already-fetched data).
        self._kite = KiteConnect(api_key=api_key)
        self._kite.set_access_token(access_token)
        self._instrument_cache: dict[tuple[str, str], int] = {}

    def instrument_token(self, symbol: str, exchange: str = "NSE") -> int:
        """Resolve a trading symbol (e.g. 'RELIANCE') to Kite's instrument token."""
        key = (exchange, symbol)
        if key in self._instrument_cache:
            return self._instrument_cache[key]

        if not self._instrument_cache:
            # First lookup: pull and cache the whole instrument dump for the
            # exchange rather than round-tripping per symbol.
            for row in self._kite.instruments(exchange):
                self._instrument_cache[(exchange, row["tradingsymbol"])] = row["instrument_token"]

        if key not in self._instrument_cache:
            raise KeyError(f"Symbol {symbol!r} not found on {exchange}")
        return self._instrument_cache[key]

    def fetch_historical(
        self,
        symbol: str,
        from_date: date,
        to_date: date,
        interval: str = "5minute",
        exchange: str = "NSE",
    ) -> pd.DataFrame:
        """Fetch OHLCV candles for `symbol` between from_date and to_date (inclusive),
        chunked to respect Kite's per-request lookback limits.

        Returns a DataFrame indexed by timestamp with columns: open, high, low,
        close, volume.
        """
        if interval not in _MAX_DAYS_PER_REQUEST:
            raise ValueError(f"Unsupported interval: {interval!r}")

        token = self.instrument_token(symbol, exchange)
        max_days = _MAX_DAYS_PER_REQUEST[interval]

        chunks = []
        chunk_start = from_date
        while chunk_start <= to_date:
            chunk_end = min(chunk_start + timedelta(days=max_days - 1), to_date)
            candles = self._kite.historical_data(
                instrument_token=token,
                from_date=chunk_start.isoformat(),
                to_date=chunk_end.isoformat(),
                interval=interval,
            )
            chunks.extend(candles)
            chunk_start = chunk_end + timedelta(days=1)
            # Kite rate-limits historical calls (~3 req/sec) - be polite.
            time.sleep(0.4)

        if not chunks:
            return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

        df = pd.DataFrame(chunks)
        df = df.rename(columns={"date": "timestamp"})
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.set_index("timestamp").sort_index()
        return df[["open", "high", "low", "close", "volume"]]

    def get_quotes(self, symbols: list[str], exchange: str = "NSE") -> dict[str, dict]:
        """Live LTP + today's cumulative volume + previous close for up to
        500 symbols per call (Kite's quote endpoint limit) - used for
        polling-based live scanning rather than a persistent tick stream.

        Returns {symbol: {"last_price": ..., "volume": ..., "prev_close": ...}}.
        """
        if len(symbols) > 500:
            raise ValueError("Kite's quote endpoint accepts at most 500 instruments per call")

        keys = [f"{exchange}:{s}" for s in symbols]
        raw = self._kite.quote(keys)

        out = {}
        for symbol, key in zip(symbols, keys):
            data = raw.get(key)
            if data is None:
                continue
            out[symbol] = {
                "last_price": data["last_price"],
                "volume": data["volume"],
                "prev_close": data["ohlc"]["close"],
                "open": data["ohlc"]["open"],
            }
        return out
