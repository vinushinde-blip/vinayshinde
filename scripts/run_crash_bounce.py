"""Single entrypoint to activate Crash Bounce: backfill history (first run
only takes a while - see below), start the live scanner in the
background, and serve the dashboard.

Usage:
    export KITE_API_KEY=...
    export KITE_ACCESS_TOKEN=...      # from scripts/kite_login.py, expires daily
    python scripts/run_crash_bounce.py

Then open http://127.0.0.1:8901 in a browser.

First run performs a full 2-year historical backfill across the NSE500
watchlist to populate the "Historical Alerts" table - this takes roughly
30-60 minutes due to Kite's per-request rate limits (500 symbols x several
historical API calls each). Every run after that is incremental (only
fetches days since the last run) and takes seconds. Use --skip-backfill
to start the live scanner immediately without waiting, if you've already
backfilled at least once.
"""
from __future__ import annotations

import argparse
import threading

from crash_bounce import dashboard, historical, watchlist
from crash_bounce.live_scanner import LiveScanner
from trading.kite_client import KiteDataClient


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-backfill", action="store_true", help="Skip historical backfill, start live scanning immediately")
    parser.add_argument("--backfill-only", action="store_true", help="Run the historical backfill and exit, without starting the live scanner/dashboard")
    parser.add_argument("--poll-interval", type=int, default=20, help="Seconds between live polls (15-30 recommended)")
    parser.add_argument("--port", type=int, default=8901)
    args = parser.parse_args()

    print("Fetching NSE500 watchlist...")
    symbols = watchlist.fetch_nse500()
    print(f"  {len(symbols)} symbols")

    client = KiteDataClient()

    hist_df = historical.load_cache()
    if not args.skip_backfill:
        print("Running historical backfill (first run: ~30-60 min; incremental after that)...")
        hist_df = historical.backfill(client, symbols)
        print(f"  {len(hist_df)} historical signals cached")
    else:
        print(f"Skipping backfill - using existing cache ({len(hist_df)} signals)")

    if args.backfill_only:
        print("Backfill complete. Exiting (--backfill-only).")
        return

    scanner = LiveScanner(client, symbols, poll_interval_sec=args.poll_interval)
    dashboard.configure(scanner, hist_df)

    scanner_thread = threading.Thread(target=scanner.run_forever, daemon=True)
    scanner_thread.start()

    print(f"Dashboard running at http://127.0.0.1:{args.port} - Ctrl+C to stop.")
    dashboard.run(port=args.port)


if __name__ == "__main__":
    main()
