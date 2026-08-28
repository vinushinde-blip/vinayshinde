"""Event-driven intraday backtester.

Feed it a strategy, a risk config, and a dict of {symbol: intraday OHLCV
DataFrame covering many days}. It walks day by day, symbol by symbol:

  1. Ask the strategy for a signal on that symbol's bars for that day.
  2. Simulate the trade's price path forward (bar-by-bar stop/target/
     square-off check) to find how and when it would have exited -
     independent of position sizing.
  3. Process that day's signals as a chronological event stream (entries
     interleaved with the exits of positions opened earlier the same day),
     so RiskManager's max_concurrent_positions and daily-loss breaker see
     positions open and close in real time order, not all-at-once.

Known simplification: exit-price simulation assumes if a single bar's
high AND low both breach stop and target, the stop is hit first. This is
the conservative convention (never overstates results) but is a real
assumption worth knowing about, especially on coarser candles (15min+).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time

import pandas as pd

from trading.risk import RiskConfig, RiskManager
from trading.strategies.base import Signal, Strategy


@dataclass
class Trade:
    symbol: str
    side: str
    entry_time: pd.Timestamp
    entry_price: float
    exit_time: pd.Timestamp
    exit_price: float
    exit_reason: str
    shares: int
    pnl: float


@dataclass
class BacktestResult:
    trades: list[Trade] = field(default_factory=list)
    equity_curve: list[tuple[pd.Timestamp, float]] = field(default_factory=list)
    starting_capital: float = 0.0
    ending_capital: float = 0.0

    def summary(self) -> dict:
        n = len(self.trades)
        if n == 0:
            return {"total_trades": 0}

        wins = [t for t in self.trades if t.pnl > 0]
        losses = [t for t in self.trades if t.pnl <= 0]
        gross_profit = sum(t.pnl for t in wins)
        gross_loss = -sum(t.pnl for t in losses)
        net_pnl = self.ending_capital - self.starting_capital

        peak = self.starting_capital
        max_dd = 0.0
        for _, capital in self.equity_curve:
            peak = max(peak, capital)
            max_dd = min(max_dd, capital - peak)

        return {
            "total_trades": n,
            "win_rate_pct": round(100 * len(wins) / n, 2),
            "profit_factor": round(gross_profit / gross_loss, 2) if gross_loss > 0 else float("inf"),
            "expectancy_per_trade": round(net_pnl / n, 2),
            "net_pnl": round(net_pnl, 2),
            "return_pct": round(100 * net_pnl / self.starting_capital, 2),
            "max_drawdown": round(max_dd, 2),
            "max_drawdown_pct": round(100 * max_dd / self.starting_capital, 2),
        }


def _simulate_exit(signal: Signal, day_bars: pd.DataFrame, square_off_time: time) -> tuple[pd.Timestamp, float, str]:
    """Walk bars after the signal's timestamp to find exit time/price/reason."""
    future_bars = day_bars[day_bars.index > signal.timestamp]
    is_long = signal.side == "long"

    for ts, bar in future_bars.iterrows():
        if ts.time() >= square_off_time:
            return ts, bar["open"], "square_off"

        stop_hit = bar["low"] <= signal.stop_price if is_long else bar["high"] >= signal.stop_price
        target_hit = bar["high"] >= signal.target_price if is_long else bar["low"] <= signal.target_price

        if stop_hit:
            return ts, signal.stop_price, "stop"
        if target_hit:
            return ts, signal.target_price, "target"

    if len(future_bars) > 0:
        last_ts = future_bars.index[-1]
        return last_ts, future_bars.iloc[-1]["close"], "eod"
    return signal.timestamp, signal.entry_price, "no_bars_after_entry"


class Backtester:
    def __init__(self, strategy: Strategy, risk_config: RiskConfig):
        self.strategy = strategy
        self.risk_manager = RiskManager(risk_config)

    def run(self, data: dict[str, pd.DataFrame]) -> BacktestResult:
        result = BacktestResult(starting_capital=self.risk_manager.config.starting_capital)

        all_dates = sorted(
            {ts.date() for df in data.values() for ts in df.index}
        )

        for trading_day in all_dates:
            self.risk_manager.start_new_day()

            provisional = []  # (Signal, exit_time, exit_price, exit_reason, day_bars)
            for symbol, df in data.items():
                day_bars = df[df.index.date == trading_day]
                if day_bars.empty:
                    continue
                signals = self.strategy.generate_signals(day_bars, symbol)
                for sig in signals:
                    exit_time, exit_price, exit_reason = _simulate_exit(
                        sig, day_bars, self.risk_manager.config.square_off_time
                    )
                    provisional.append((sig, exit_time, exit_price, exit_reason))

            provisional.sort(key=lambda p: p[0].timestamp)

            open_positions: list[dict] = []  # sorted by exit_time as we go

            def _close_position(pos: dict) -> None:
                self.risk_manager.on_position_closed(pos["pnl"])
                result.equity_curve.append((pos["exit_time"], self.risk_manager.capital))
                result.trades.append(
                    Trade(
                        symbol=pos["symbol"],
                        side=pos["side"],
                        entry_time=pos["entry_time"],
                        entry_price=pos["entry_price"],
                        exit_time=pos["exit_time"],
                        exit_price=pos["exit_price"],
                        exit_reason=pos["exit_reason"],
                        shares=pos["shares"],
                        pnl=pos["pnl"],
                    )
                )

            def close_due(up_to: pd.Timestamp) -> None:
                nonlocal open_positions
                still_open = []
                for pos in sorted(open_positions, key=lambda p: p["exit_time"]):
                    if pos["exit_time"] <= up_to:
                        _close_position(pos)
                    else:
                        still_open.append(pos)
                open_positions = still_open

            for sig, exit_time, exit_price, exit_reason in provisional:
                close_due(sig.timestamp)

                if not self.risk_manager.can_open_new_position(sig.timestamp.time()):
                    continue
                if not self.risk_manager.passes_reward_risk(sig.entry_price, sig.stop_price, sig.target_price):
                    continue

                shares = self.risk_manager.position_size(sig.entry_price, sig.stop_price)
                if shares <= 0:
                    continue

                direction = 1 if sig.side == "long" else -1
                gross_pnl = shares * direction * (exit_price - sig.entry_price)
                trade_value = shares * sig.entry_price
                cost = trade_value * (self.risk_manager.config.round_trip_cost_pct / 100)
                pnl = gross_pnl - cost

                self.risk_manager.on_position_opened()
                open_positions.append(
                    {
                        "symbol": sig.symbol,
                        "side": sig.side,
                        "entry_time": sig.timestamp,
                        "entry_price": sig.entry_price,
                        "exit_time": exit_time,
                        "exit_price": exit_price,
                        "exit_reason": exit_reason,
                        "shares": shares,
                        "pnl": pnl,
                    }
                )

            for pos in sorted(open_positions, key=lambda p: p["exit_time"]):
                _close_position(pos)
            open_positions = []

        result.ending_capital = self.risk_manager.capital
        return result
