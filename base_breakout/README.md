# Base Breakout

A live scanner and dashboard for a "rally, tight base, breakout" chart
pattern: price rallies, consolidates in a narrow range, then breaks out
above that range on volume - and can repeat several times in one day for
the same stock. Scans the NSE500 watchlist on both 1-minute and 5-minute
bars. Every signal comes with a trade-ready entry and stop: **entry =
breakout price, stop-loss = the base's lowest point** - the idea being a
move back below the base invalidates the setup.

## Read this before using it

**This pattern has NOT been backtested.** Unlike Crash Bounce (built from
8 phases of rigorous research - event study, cross-sectional testing,
walk-forward validation, cost-stress testing), this is a first-draft
pattern definition that only detects whether the shape occurred. It makes
no claim about win rate, expected return, or economic edge. If this looks
promising after watching it for a while, the right next step is running
it through the same kind of rigor Crash Bounce went through - not trading
it on the strength of "the shape happened."

**Nothing here places real orders.** Signals and historical shapes only.

## How to use this (simple steps)

Same setup as Crash Bounce - if you've already got that working, skip
straight to "Start the program" below.

1. **Get the code**: `git clone` this repo, `git checkout claude/trading-system-design-93fvdd`, `git pull` if you already have it.
2. **Install dependencies**: `pip install -r requirements.txt` (one-time).
3. **Log in to Kite** (every trading day - the access token expires daily):
   ```
   export KITE_API_KEY=your_api_key_here
   export KITE_API_SECRET=your_api_secret_here
   python scripts/kite_login.py
   ```
   Follow the printed link, approve access, paste back the `request_token`
   it asks for, then run the `export KITE_ACCESS_TOKEN=...` line it prints.
4. **Start the program**:
   ```
   python scripts/run_base_breakout.py
   ```
   This scans the last 5 trading days for signals (a minute or two, much
   faster than Crash Bounce's first-time backfill) before starting live
   scanning.
5. **Open the page**: http://127.0.0.1:8902 - refreshes every 20 seconds.
6. **Stop it**: `Ctrl + C` in the terminal.

## How it works

- `pattern.py` - the core shape definition (rally -> tight base ->
  volume-confirmed breakout), used identically for historical and live
  detection.
- `historical.py` - scans the last few real trading days via Kite's
  historical API, on both 1-minute bars and a 5-minute resample of them,
  for the "previous day" dashboard table.
- `live_scanner.py` - polls Kite's quote endpoint every 15-30s and builds
  synthetic 1-minute bars from those polls in memory (plus a 5-minute
  resample of them), then runs the same pattern detection on both.
- `dashboard.py` - single-page view: live signals + previous-day signals.

## Known limitations

- Live bars are built from polling (2-4 samples/minute), not true tick
  data - a coarser approximation than the historical scan's real 1-min
  bars. A brief spike-and-revert between polls can be missed.
- The rally/base/breakout thresholds (30min/1.5%/15min/0.6%/0.15%) are a
  first-draft reading of one example chart, not calibrated against data -
  expect to need adjustment after watching it run for a while.
- Shares the NSE500 watchlist and Kite client with Crash Bounce, but is
  otherwise an independent scanner - run one or both, they don't interact.
