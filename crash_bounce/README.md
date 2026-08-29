# Crash Bounce

A live signal scanner and dashboard for the "Crash Bounce" pattern, discovered
in `research/breakout_pivot_study/` (a separate research project, not part of
this repo): fading a downside break of a stock's S3 floor-pivot support level
when it happens on above-average volume.

## Read this before using it

**This is a research finding, not a validated trading strategy.** The
research that produced it found:

- The pattern's edge is real and statistically significant, but almost
  entirely concentrated on extreme-volatility market days. On ordinary
  trading days it nets roughly break-even to slightly negative after
  realistic transaction costs.
- No stop-loss design tested (fixed %, candle-low, session-low, ATR-based,
  or historical-MAE-based) improved the risk-adjusted outcome. Tight stops
  made things worse by locking in dips that otherwise recover through the
  day; only very wide, rarely-triggered stops were close to neutral.
- The corporate-action detection used in the underlying research (and
  reused here for level-reset logic) only catches gaps of 8% or larger -
  smaller adjustments can silently produce a wrong pivot level.

This dashboard surfaces a **market context indicator** for exactly this
reason - it tells you whether today looks like an ordinary day or an
elevated/extreme-volatility one, so you're not treating every signal as
equally meaningful. See `market_context.py` for how that's computed (it's
a live approximation, not identical to the research's after-the-fact
volatility classification).

**Nothing here places real orders.** This generates signals and shows
historical outcomes only.

## Setup

```
pip install -r requirements.txt
export KITE_API_KEY=...
export KITE_API_SECRET=...
python scripts/kite_login.py     # daily - access tokens expire every day
export KITE_ACCESS_TOKEN=...     # printed by the login script
```

## Usage

```
python scripts/run_crash_bounce.py
```

Then open **http://127.0.0.1:8901** in a browser. The page auto-refreshes
every 20 seconds.

First run backfills ~2 years of history across the NSE500 watchlist to
populate the historical alerts table - this takes roughly 30-60 minutes
due to Kite's API rate limits. Every subsequent run only fetches new days
since the last run (seconds). To skip backfill and start live scanning
immediately (if you've already backfilled at least once):

```
python scripts/run_crash_bounce.py --skip-backfill
```

To just run the backfill (e.g. overnight, ahead of market open) without
starting the live scanner:

```
python scripts/run_crash_bounce.py --backfill-only
```

## How it works

- `watchlist.py` - fetches the current NSE500 constituent list directly
  from NSE's own published archive (not hardcoded, since index membership
  changes periodically).
- `levels.py` - floor pivot formulas (P/R1-R3/S1-S3), reproduced from the
  research's conventions.
- `historical.py` - backfills past signals and their end-of-day outcomes
  directly from Kite's historical API, cached incrementally.
- `market_context.py` - classifies each poll as ORDINARY/ELEVATED/EXTREME
  based on NIFTY's intraday move and watchlist breadth.
- `live_scanner.py` - polls Kite's quote endpoint every 15-30 seconds
  during market hours, computing volume confirmation from volume-since-
  last-poll rather than fixed 5-minute bars (a live approximation of the
  research's bar-based definition).
- `dashboard.py` - single-page Flask app showing the market context
  banner, today's live signals, and historical alerts with outcomes.

## Known limitations

- Live volume confirmation is polling-based, not bar-based - it will not
  produce byte-identical signals to the historical backfill's 5-minute-bar
  definition, even on the same day, though it approximates the same idea.
- The market context thresholds (`market_context.py`) are a documented,
  reasonable proxy - not a re-derivation of the research's exact
  volatile-day definition, which was computed after the fact across the
  full dataset.
- No live stop-loss is applied, consistent with the research finding that
  none of the tested designs reliably helped.
