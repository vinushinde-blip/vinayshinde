"""Run a backtest over the watchlist and print performance metrics.

Usage:
    python scripts/run_backtest.py --strategy orb
    python scripts/run_backtest.py --strategy vwap --trade-log out.csv

Reads intraday CSVs from data/intraday/ (produced by fetch_intraday_kite.py).
"""
from __future__ import annotations

import argparse
import os

import pandas as pd
import yaml

from trading.backtest import Backtester
from trading.risk import RiskConfig
from trading.strategies import OpeningRangeBreakout, VwapTrend

STRATEGIES = {
    "orb": lambda: OpeningRangeBreakout(),
    "vwap": lambda: VwapTrend(),
}


def load_intraday_data(data_dir: str, symbols: list[str]) -> dict[str, pd.DataFrame]:
    data = {}
    for symbol in symbols:
        path = os.path.join(data_dir, f"{symbol}.csv")
        if not os.path.exists(path):
            print(f"Skipping {symbol}: {path} not found (run fetch_intraday_kite.py first)")
            continue
        df = pd.read_csv(path, index_col="timestamp", parse_dates=["timestamp"])
        data[symbol] = df.sort_index()
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", choices=STRATEGIES.keys(), required=True)
    parser.add_argument("--watchlist", default="config/watchlist.yaml")
    parser.add_argument("--risk-config", default="config/risk.yaml")
    parser.add_argument("--data-dir", default="data/intraday")
    parser.add_argument("--trade-log", default=None, help="Optional path to write the full trade log as CSV")
    args = parser.parse_args()

    with open(args.watchlist) as f:
        symbols = yaml.safe_load(f)["symbols"]

    data = load_intraday_data(args.data_dir, symbols)
    if not data:
        raise SystemExit("No intraday data found - run scripts/fetch_intraday_kite.py first.")

    strategy = STRATEGIES[args.strategy]()
    risk_config = RiskConfig.from_yaml(args.risk_config)

    backtester = Backtester(strategy, risk_config)
    result = backtester.run(data)

    print(f"\nStrategy: {strategy.name}")
    print(f"Symbols: {len(data)}  |  Date range: {min(df.index.min() for df in data.values())} to {max(df.index.max() for df in data.values())}\n")
    for key, value in result.summary().items():
        print(f"  {key}: {value}")

    if args.trade_log:
        rows = [vars(t) for t in result.trades]
        pd.DataFrame(rows).to_csv(args.trade_log, index=False)
        print(f"\nTrade log written to {args.trade_log}")


if __name__ == "__main__":
    main()
