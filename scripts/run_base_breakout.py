"""Single entrypoint to activate Base Breakout: scan the last few trading
days for "previous day" signals, start the live scanner in the
background, and serve the dashboard.

Usage:
    export KITE_API_KEY=...
    export KITE_ACCESS_TOKEN=...      # from scripts/kite_login.py, expires daily
    python scripts/run_base_breakout.py

Then open http://127.0.0.1:8902 in a browser.
"""
from __future__ import annotations

import argparse
import threading

from base_breakout import dashboard, historical
from base_breakout.live_scanner import LiveScanner
from crash_bounce import watchlist
from trading.kite_client import KiteDataClient


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-previous-day-scan", action="store_true")
    parser.add_argument("--lookback-days", type=int, default=5)
    parser.add_argument("--poll-interval", type=int, default=20)
    parser.add_argument("--port", type=int, default=8902)
    args = parser.parse_args()

    print("Fetching NSE500 watchlist...")
    symbols = watchlist.fetch_nse500()
    print(f"  {len(symbols)} symbols")

    client = KiteDataClient()

    prev_df = historical.scan_recent(client, symbols, lookback_days=0) if args.skip_previous_day_scan else None
    if prev_df is None:
        print(f"Scanning last {args.lookback_days} day(s) for previous-day signals...")
        prev_df = historical.scan_recent(client, symbols, lookback_days=args.lookback_days)
        print(f"  {len(prev_df)} signals found")

    scanner = LiveScanner(client, symbols, poll_interval_sec=args.poll_interval)
    dashboard.configure(scanner, prev_df)

    scanner_thread = threading.Thread(target=scanner.run_forever, daemon=True)
    scanner_thread.start()

    print(f"Dashboard running at http://127.0.0.1:{args.port} - Ctrl+C to stop.")
    dashboard.run(port=args.port)


if __name__ == "__main__":
    main()
