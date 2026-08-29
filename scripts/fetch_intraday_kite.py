"""Fetch historical intraday candles for the watchlist via Kite Connect.

Usage:
    export KITE_API_KEY=...
    export KITE_ACCESS_TOKEN=...      # from scripts/kite_login.py, expires daily
    python scripts/fetch_intraday_kite.py --days 180 --interval 5minute

Saves one CSV per symbol to data/intraday/<SYMBOL>.csv (gitignored - this is
raw market data, not something to commit; re-fetch instead of relying on a
stale copy in git history).
"""
from __future__ import annotations

import argparse
import os
from datetime import date, timedelta

import yaml

from trading.kite_client import KiteDataClient


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=180, help="How many calendar days of history to fetch")
    parser.add_argument("--interval", default="5minute", choices=[
        "minute", "3minute", "5minute", "10minute", "15minute", "30minute", "60minute", "day",
    ])
    parser.add_argument("--watchlist", default="config/watchlist.yaml")
    parser.add_argument("--out-dir", default="data/intraday")
    args = parser.parse_args()

    with open(args.watchlist) as f:
        watchlist = yaml.safe_load(f)

    exchange = watchlist["exchange"]
    symbols = watchlist["symbols"]

    to_date = date.today()
    from_date = to_date - timedelta(days=args.days)

    os.makedirs(args.out_dir, exist_ok=True)
    client = KiteDataClient()

    for symbol in symbols:
        print(f"Fetching {symbol} ({args.interval}, {from_date} to {to_date})...")
        df = client.fetch_historical(symbol, from_date, to_date, interval=args.interval, exchange=exchange)
        if df.empty:
            print(f"  Warning: no data returned for {symbol}")
            continue
        out_path = os.path.join(args.out_dir, f"{symbol}.csv")
        df.to_csv(out_path)
        print(f"  {len(df)} candles -> {out_path}")


if __name__ == "__main__":
    main()
