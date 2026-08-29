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

## How to use this (simple steps)

**Step 1: Get the code onto the machine you'll run it from.**

```
git clone https://github.com/vinushinde-blip/vinayshinde.git
cd vinayshinde
git checkout claude/trading-system-design-93fvdd
```

If you already have the repo there from before, just update it instead:

```
cd vinayshinde
git checkout claude/trading-system-design-93fvdd
git pull
```

**Step 2: Install what the program needs.** One-time step - skip it next
time you use this.

```
pip install -r requirements.txt
```

**Step 3: Log in to Kite.** You'll do this every trading day - Kite's
connection key expires daily.

```
export KITE_API_KEY=your_api_key_here
export KITE_API_SECRET=your_api_secret_here
python scripts/kite_login.py
```

It prints a web link. Open it, log into Kite, and approve access. Kite
will show a code in the address bar called `request_token` - copy that
and paste it back into the terminal when asked. The script then prints
one more line like:

```
export KITE_ACCESS_TOKEN=abc123xyz...
```

Copy that whole line and run it too - it's what lets the program talk to
Kite for the rest of the day.

**Step 4: Start the program.**

```
python scripts/run_crash_bounce.py
```

The very first time you run this, it takes **30-60 minutes** before it's
ready - it's downloading two years of history for 500 stocks to build the
"past alerts" table. This only happens once. After that, starting it
again takes just a few seconds. While it's working you'll see text
scrolling in the terminal - that's normal, just let it run and don't
close the window.

**Step 5: Open the page.** Once it says "Dashboard running at
http://127.0.0.1:8901", open that address in a web browser.

(If you're running this on a remote machine you only access through a
browser-based terminal - like an AWS EC2 instance's console - that
address won't be reachable directly from your laptop's browser without
one extra step. Ask if that's your setup and you need help with it.)

**Step 6: What you'll see on the page.**

- A colored banner at the top telling you if today is a normal day, a
  somewhat active day, or a genuinely wild/panicky day in the market -
  this matters a lot, since the strategy mostly only makes money on wild
  days.
- "Live Signals (Today)" - any stock breaking down through its support
  level with high volume today, as it happens.
- "Historical Alerts & Outcomes" - every past time this pattern fired
  over roughly the last two years, and whether it made or lost money by
  end of that day.

The page refreshes itself automatically every 20 seconds.

**Step 7: Stopping it.** Go back to the terminal and press `Ctrl + C`.

**Next time**: just repeat Steps 3-5 (skip 1 and 2). Since the history is
already downloaded, Step 4 will be quick, not the 30-60 minute wait.

## Setup (technical reference)

```
pip install -r requirements.txt
export KITE_API_KEY=...
export KITE_API_SECRET=...
python scripts/kite_login.py     # daily - access tokens expire every day
export KITE_ACCESS_TOKEN=...     # printed by the login script
```

## Usage (technical reference)

```
python scripts/run_crash_bounce.py
```

Then open **http://127.0.0.1:8901** in a browser. The page auto-refreshes
every 20 seconds.

To skip backfill and start live scanning immediately (if you've already
backfilled at least once):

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
