"""Live Base Breakout scanner.

Builds synthetic 1-minute bars in memory from repeated quote polls (every
15-30s), then runs the same pattern.find_signals() used for historical
data against the accumulating bars each poll - on the 1-minute bars
directly, and again on a 5-minute resample of the same bars, since the
same setup can look different (cleaner or noisier) at each resolution.

Honest limitation: a poll every 15-30s gives roughly 2-4 samples per
minute, not a true tick-by-tick 1-min candle. High/low within a minute
can be missed if price spikes and reverts between polls. This is a
deliberate simplicity tradeoff (same polling approach as Crash Bounce,
no WebSocket tick stream) - good enough for a pattern operating on a
multi-minute timescale, but not identical to the historical scanner's
real-bar precision. Documented, not hidden.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time as dtime

import pandas as pd

from base_breakout.pattern import BaseBreakoutSignal, find_signals
from trading.kite_client import KiteDataClient

MARKET_OPEN = dtime(9, 15)
MARKET_CLOSE = dtime(15, 30)
QUOTE_BATCH_SIZE = 500
ROLLING_WINDOW_MIN = 180  # keep the last 3 hours of synthetic bars in memory per symbol - enough for the pattern's lookback needs


@dataclass
class SymbolBuffer:
    bars: list[dict] = field(default_factory=list)  # finalized synthetic 1-min bars
    current_minute: pd.Timestamp | None = None
    current_bar: dict | None = None
    last_cumulative_volume: int = 0
    seen_breakout_times: set = field(default_factory=set)


@dataclass
class LiveBaseBreakoutSignal:
    timestamp: datetime
    symbol: str
    signal: BaseBreakoutSignal


class LiveScanner:
    def __init__(self, client: KiteDataClient, symbols: list[str], poll_interval_sec: int = 20):
        self.client = client
        self.symbols = symbols
        self.poll_interval_sec = poll_interval_sec
        self.buffers: dict[str, SymbolBuffer] = {s: SymbolBuffer() for s in symbols}
        self.signals: list[LiveBaseBreakoutSignal] = []
        self._current_day: date | None = None

    def _reset_for_new_day(self, day: date | None = None) -> None:
        self._current_day = day or date.today()
        self.buffers = {s: SymbolBuffer() for s in self.symbols}

    def _update_bar(self, buf: SymbolBuffer, minute: pd.Timestamp, price: float, volume_delta: int) -> None:
        if buf.current_minute != minute:
            if buf.current_bar is not None:
                buf.bars.append(buf.current_bar)
                cutoff = minute - pd.Timedelta(minutes=ROLLING_WINDOW_MIN)
                buf.bars = [b for b in buf.bars if b["timestamp"] >= cutoff]
            buf.current_minute = minute
            buf.current_bar = {
                "timestamp": minute,
                "open": price,
                "high": price,
                "low": price,
                "close": price,
                "volume": max(volume_delta, 0),
            }
        else:
            bar = buf.current_bar
            bar["high"] = max(bar["high"], price)
            bar["low"] = min(bar["low"], price)
            bar["close"] = price
            bar["volume"] += max(volume_delta, 0)

    def poll_once(self, now: datetime | None = None) -> list[LiveBaseBreakoutSignal]:
        now = now or datetime.now()
        if self._current_day != now.date():
            self._reset_for_new_day(now.date())

        new_signals: list[LiveBaseBreakoutSignal] = []
        minute = pd.Timestamp(now).floor("min")

        for i in range(0, len(self.symbols), QUOTE_BATCH_SIZE):
            batch = self.symbols[i : i + QUOTE_BATCH_SIZE]
            try:
                quotes = self.client.get_quotes(batch)
            except Exception as exc:
                print(f"Warning: quote fetch failed for batch starting {batch[0]}: {exc}")
                continue

            for symbol, q in quotes.items():
                buf = self.buffers.get(symbol)
                if buf is None:
                    continue
                delta = q["volume"] - buf.last_cumulative_volume
                buf.last_cumulative_volume = q["volume"]
                if delta < 0:
                    delta = 0  # counter reset, e.g. across a reconnect

                self._update_bar(buf, minute, q["last_price"], delta)

                if len(buf.bars) < 30:  # not enough finalized bars yet to look for a pattern
                    continue

                bars_1min = pd.DataFrame(buf.bars).set_index("timestamp")
                bars_5min = bars_1min.resample("5min").agg(
                    {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
                ).dropna()

                candidates = list(find_signals(bars_1min, timeframe="1min"))
                if len(bars_5min) >= 30:
                    candidates += list(find_signals(bars_5min, timeframe="5min"))

                for sig in candidates:
                    key = (sig.timeframe, sig.breakout_time)
                    if key in buf.seen_breakout_times:
                        continue
                    buf.seen_breakout_times.add(key)
                    live_sig = LiveBaseBreakoutSignal(timestamp=now, symbol=symbol, signal=sig)
                    self.signals.append(live_sig)
                    new_signals.append(live_sig)

        return new_signals

    def is_market_open(self) -> bool:
        now = datetime.now().time()
        return MARKET_OPEN <= now <= MARKET_CLOSE

    def run_forever(self, on_signal=None) -> None:
        import time

        while True:
            if self.is_market_open():
                new_signals = self.poll_once()
                if on_signal:
                    for sig in new_signals:
                        on_signal(sig)
                time.sleep(self.poll_interval_sec)
            else:
                time.sleep(60)
