"""Risk management: position sizing and the rules that can veto a signal.

Every strategy's signal passes through here before it's allowed to become a
trade. This is deliberately the only place position size and the circuit
breakers live, so risk policy stays uniform across strategies - see
trading/strategies/base.py.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time

import yaml


@dataclass
class RiskConfig:
    starting_capital: float
    risk_per_trade_pct: float
    max_daily_loss_pct: float
    max_concurrent_positions: int
    square_off_time: time
    no_new_entries_after: time
    min_reward_risk_ratio: float
    round_trip_cost_pct: float = 0.0

    @classmethod
    def from_yaml(cls, path: str) -> "RiskConfig":
        with open(path) as f:
            raw = yaml.safe_load(f)
        return cls(
            starting_capital=float(raw["starting_capital"]),
            risk_per_trade_pct=float(raw["risk_per_trade_pct"]),
            max_daily_loss_pct=float(raw["max_daily_loss_pct"]),
            max_concurrent_positions=int(raw["max_concurrent_positions"]),
            square_off_time=time.fromisoformat(raw["square_off_time"]),
            no_new_entries_after=time.fromisoformat(raw["no_new_entries_after"]),
            min_reward_risk_ratio=float(raw["min_reward_risk_ratio"]),
            round_trip_cost_pct=float(raw.get("round_trip_cost_pct", 0.0)),
        )


class RiskManager:
    """Stateful across a backtest day: tracks realized P&L and open position
    count so the daily loss breaker and max-concurrent-positions rule can
    veto new entries. Call `start_new_day()` before each trading day.
    """

    def __init__(self, config: RiskConfig):
        self.config = config
        self.capital = config.starting_capital
        self._day_realized_pnl: float = 0.0
        self._open_positions: int = 0

    def start_new_day(self) -> None:
        self._day_realized_pnl = 0.0

    def position_size(self, entry_price: float, stop_price: float) -> int:
        """Shares to trade so a stop-out costs exactly risk_per_trade_pct of
        current capital. Returns 0 if the trade can't be sized (e.g. stop
        equals entry, or one share already exceeds the risk budget).
        """
        risk_per_share = abs(entry_price - stop_price)
        if risk_per_share <= 0:
            return 0
        risk_budget = self.capital * (self.config.risk_per_trade_pct / 100)
        return int(risk_budget // risk_per_share)

    def passes_reward_risk(self, entry_price: float, stop_price: float, target_price: float) -> bool:
        risk = abs(entry_price - stop_price)
        reward = abs(target_price - entry_price)
        if risk <= 0:
            return False
        return (reward / risk) >= self.config.min_reward_risk_ratio

    def daily_loss_breaker_tripped(self) -> bool:
        max_loss = self.capital * (self.config.max_daily_loss_pct / 100)
        return self._day_realized_pnl <= -max_loss

    def can_open_new_position(self, entry_time: time) -> bool:
        if self.daily_loss_breaker_tripped():
            return False
        if self._open_positions >= self.config.max_concurrent_positions:
            return False
        if entry_time > self.config.no_new_entries_after:
            return False
        return True

    def on_position_opened(self) -> None:
        self._open_positions += 1

    def on_position_closed(self, pnl: float) -> None:
        self._open_positions -= 1
        self._day_realized_pnl += pnl
        self.capital += pnl
