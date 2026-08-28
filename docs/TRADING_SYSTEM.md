# Intraday Trading System — Mentor Notes

This document is the "why," not just the "how." Read it before trusting any
backtest number this system prints.

## What this is, and isn't

This is a **signal + backtest** system: it tells you what a rules-based
strategy would have entered/exited and how it would have performed
historically. It does **not** place real orders. Turning this into a live
bot is a separate, much higher-stakes step — see Roadmap below for the
gate you should pass before even considering it.

## Architecture

```
config/
  watchlist.yaml   - which symbols to trade (fixed list, see below)
  risk.yaml        - position sizing, loss limits, costs (the ONLY place
                      risk policy lives - strategies never touch this)
trading/
  kite_client.py   - Kite Connect wrapper: auth + historical candle fetch
  strategies/      - pluggable strategy interface + implementations
    base.py            - Signal / Strategy interface
    opening_range_breakout.py
    vwap_trend.py
  risk.py          - RiskManager: position sizing, daily-loss breaker,
                      max concurrent positions, reward:risk floor, costs
  backtest.py      - event-driven backtester: strategy signal -> simulated
                      exit -> risk-managed trade -> P&L
scripts/
  kite_login.py           - daily Kite access-token login flow
  fetch_intraday_kite.py  - pull historical intraday candles for the watchlist
  run_backtest.py         - run a strategy over the watchlist, print metrics
```

Strategies decide **when** and **which direction**. RiskManager decides
**whether it's allowed** and **how big**. That split is deliberate: it
means every strategy is judged under identical risk rules, so a backtest
comparison between ORB and VWAP-trend is actually comparing the entry
logic, not comparing different risk postures by accident.

## The two starting strategies

**Opening Range Breakout (ORB)** — trades the break of the first 15
minutes' high/low. Two parameters, one trade per symbol per day. This is
the closest thing to a "textbook" intraday strategy on NSE: the opening
range means something (that's when volume and volatility are highest),
and there's very little room to curve-fit two parameters to noise.

**VWAP trend-following** — trades pullbacks to session VWAP in the
direction of an EMA trend filter. More trades, more sensitive to whether
the day actually trends. Expected to be ORB's mirror image: better on
strongly trending days, worse in chop.

Run both over the same period and compare — that comparison is more
informative than either result alone, because it tells you whether your
edge (if any) is coming from trend days or range days, which tells you
when to expect the strategy to stop working.

**Deliberately not built yet: mean reversion.** Fading extremes needs a
regime filter (don't fade in a trend) to not bleed money, and that filter
needs its own validation. Build it after ORB/VWAP give you a real read on
what regimes this watchlist actually sees.

## Why a fixed watchlist, not a scanner

A daily scanner (rank the whole F&O universe every morning, trade the top
N) sounds more sophisticated but adds a second, harder-to-see source of
overfitting: a backtest can look profitable because the *scanner* got
lucky finding movers, independent of whether the *strategy* has any edge.
Fifteen liquid, boring largecaps first — if ORB/VWAP show a real,
persistent edge there, promoting to a scanner is a natural next step and
you'll have a clean baseline to know whether the scanner is actually
adding value.

## What the backtest does NOT model (read this before trusting a number)

- **Transaction costs are a single blended estimate**
  (`round_trip_cost_pct` in `config/risk.yaml`), not itemized
  brokerage/STT/GST/slippage. It's there because ignoring costs entirely
  is worse than an approximation — intraday edges routinely evaporate
  once real costs are included — but validate it against your actual
  broker's charges before trusting the exact numbers.
- **Slippage beyond the cost estimate isn't modeled.** Fills assume you
  get exactly the stop/target/breakout price. In practice, especially on
  volatile breakout bars, you'll get worse fills. Treat backtest returns
  as an optimistic upper bound.
- **Same-bar stop/target ambiguity resolves conservatively** (stop wins)
  but this is still a simplifying assumption, most impactful on coarser
  candles (15min+).
- **No survivorship bias check.** The watchlist is today's liquid
  largecaps; if you backtest years back, some of these names' liquidity
  profile years ago may have differed.
- **No walk-forward / out-of-sample split yet.** Running one strategy over
  one historical window and looking at the summary is step one, not the
  finish line — see Roadmap.

## Roadmap (don't skip steps)

1. **Backtest both strategies** over as much history as you can get via
   Kite (`scripts/fetch_intraday_kite.py`, `scripts/run_backtest.py
   --strategy orb|vwap`). Compare.
2. **Walk-forward validate.** Split history into train/test windows; a
   strategy whose edge only shows up on the exact window you eyeballed is
   not a strategy, it's a coincidence.
3. **Paper trade.** Before any real order gets placed, run the signals
   live against real-time prices with simulated fills for at least a few
   weeks. This is the step that catches "the backtest was optimistic"
   before it costs money.
4. **Only then consider live execution**, starting at minimum position
   size, with the same risk.yaml limits enforced in real time, not just in
   backtest.

Each step is a real gate, not a formality — most retail systematic
strategies die at step 2 or 3, and that's the system working correctly,
not failing.

## Glossary

- **ORB (Opening Range Breakout)** — trade a break of the early session's
  high/low.
- **VWAP** — Volume-Weighted Average Price; the average price paid across
  all volume traded so far in the session.
- **Reward:risk ratio** — target distance ÷ stop distance from entry. A
  strategy with a 1.5 reward:risk ratio only needs to win ~40% of trades
  to be net profitable before costs.
- **Expectancy** — average P&L per trade; the single most important
  number for "is this worth doing," more useful than win rate alone.
- **Max drawdown** — largest peak-to-trough decline in equity; the number
  that tells you whether you could actually stomach running this live.
- **Walk-forward validation** — testing on a period the strategy's rules
  weren't tuned against, to catch overfitting.
