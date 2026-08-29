"""Live Crash Bounce scanner: polls Kite every `poll_interval_sec` (default
20s, within the 15-30s range requested) during market hours and fires a
signal the first time a symbol breaks its S3 floor pivot with confirming
volume, once per symbol per day.

Design choice: polling the quote endpoint rather than a persistent
WebSocket tick stream. Simpler, more robust for a tool you start and stop
on demand (no reconnect/backfill logic needed), and Kite's quote endpoint
supports up to 500 instruments per call - exactly this watchlist's size.
The tradeoff: volume confirmation is approximated from volume-since-last-
poll rather than fixed 5-minute bars like the research used - documented
below, not hidden.
"""
from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from datetime import date, datetime, time as dtime, timedelta

from crash_bounce.levels import BREAKOUT_BUFFER_PCT, compute_floor_pivots, is_level_reset
from crash_bounce.market_context import MarketContext, classify_market_context
from trading.kite_client import KiteDataClient

MARKET_OPEN = dtime(9, 15)
MARKET_CLOSE = dtime(15, 30)
QUOTE_BATCH_SIZE = 500  # Kite's per-call limit
VOLUME_HISTORY_LEN = 10  # rolling window of poll-to-poll volume deltas, for relative-volume comparison


@dataclass
class SymbolState:
    s3: float | None = None
    level_valid: bool = False
    last_cumulative_volume: int = 0
    volume_deltas: deque = field(default_factory=lambda: deque(maxlen=VOLUME_HISTORY_LEN))
    signaled_today: bool = False


@dataclass
class LiveSignal:
    timestamp: datetime
    symbol: str
    entry_price: float
    s3_level: float
    market_context: MarketContext


class LiveScanner:
    def __init__(self, client: KiteDataClient, symbols: list[str], poll_interval_sec: int = 20):
        self.client = client
        self.symbols = symbols
        self.poll_interval_sec = poll_interval_sec
        self.state: dict[str, SymbolState] = {s: SymbolState() for s in symbols}
        self.signals: list[LiveSignal] = []
        self._current_day: date | None = None

    def prepare_day(self) -> None:
        """Compute today's S3 level for every symbol from yesterday's daily
        OHLC. This is the slow part (~1 API call per symbol) - run it once
        at the start of the day, not on every poll.
        """
        self._current_day = date.today()
        yesterday = self._current_day - timedelta(days=5)  # window wide enough to land on the last trading day

        for symbol in self.symbols:
            st = self.state[symbol]
            st.signaled_today = False
            st.volume_deltas.clear()
            try:
                daily = self.client.fetch_historical(symbol, yesterday, self._current_day, interval="day")
            except Exception as exc:
                print(f"Warning: could not fetch daily data for {symbol}: {exc}")
                st.level_valid = False
                continue

            if len(daily) < 2:
                st.level_valid = False
                continue

            prior = daily.iloc[-2]
            today_open_row = daily.iloc[-1]
            if is_level_reset(prior["close"], today_open_row["open"]):
                st.level_valid = False
                continue

            pivots = compute_floor_pivots(prior["high"], prior["low"], prior["close"])
            st.s3 = pivots.s3
            st.level_valid = True

    def poll_once(self) -> list[LiveSignal]:
        if self._current_day != date.today():
            self.prepare_day()

        new_signals: list[LiveSignal] = []
        now = datetime.now()

        for i in range(0, len(self.symbols), QUOTE_BATCH_SIZE):
            batch = self.symbols[i : i + QUOTE_BATCH_SIZE]
            try:
                quotes = self.client.get_quotes(batch)
            except Exception as exc:
                print(f"Warning: quote fetch failed for batch starting {batch[0]}: {exc}")
                continue

            down_1pct_count = 0
            for symbol, q in quotes.items():
                if q["prev_close"] > 0 and (q["last_price"] / q["prev_close"] - 1) <= -0.01:
                    down_1pct_count += 1

            nifty_pct_change = self._nifty_pct_change()
            pct_watchlist_down = down_1pct_count / max(len(quotes), 1)
            market_context = classify_market_context(nifty_pct_change, pct_watchlist_down)

            for symbol, q in quotes.items():
                st = self.state.get(symbol)
                if st is None or not st.level_valid or st.signaled_today:
                    continue

                delta = q["volume"] - st.last_cumulative_volume
                st.last_cumulative_volume = q["volume"]
                if delta < 0:
                    continue  # cumulative counter reset (e.g. across a reconnect) - skip this poll for this symbol

                baseline = sum(st.volume_deltas) / len(st.volume_deltas) if st.volume_deltas else None
                st.volume_deltas.append(delta)

                if baseline is None:
                    continue  # need a warmed-up baseline before trusting a "confirmation"

                volume_confirmed = delta > baseline
                breakdown = q["last_price"] < st.s3 * (1 - BREAKOUT_BUFFER_PCT)

                if breakdown and volume_confirmed:
                    st.signaled_today = True
                    signal = LiveSignal(
                        timestamp=now,
                        symbol=symbol,
                        entry_price=q["last_price"],
                        s3_level=st.s3,
                        market_context=market_context,
                    )
                    self.signals.append(signal)
                    new_signals.append(signal)

        return new_signals

    def _nifty_pct_change(self) -> float:
        try:
            quotes = self.client._kite.quote(["NSE:NIFTY 50"])
            data = quotes["NSE:NIFTY 50"]
            prev_close = data["ohlc"]["close"]
            if prev_close <= 0:
                return 0.0
            return (data["last_price"] / prev_close - 1) * 100
        except Exception as exc:
            print(f"Warning: could not fetch NIFTY quote for market context: {exc}")
            return 0.0

    def is_market_open(self) -> bool:
        now = datetime.now().time()
        return MARKET_OPEN <= now <= MARKET_CLOSE

    def run_forever(self, on_signal=None) -> None:
        """Blocking loop - poll during market hours, sleep otherwise.
        Pass `on_signal(signal)` to react to each new signal as it fires
        (e.g. append it to the dashboard's live feed).
        """
        while True:
            if self.is_market_open():
                new_signals = self.poll_once()
                if on_signal:
                    for sig in new_signals:
                        on_signal(sig)
                time.sleep(self.poll_interval_sec)
            else:
                time.sleep(60)
