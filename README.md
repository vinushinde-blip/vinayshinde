# vinayshinde

## Intraday trading system

A rules-based intraday signal + backtest system for NSE stocks, built with
Kite Connect as the data source. Read
[`docs/TRADING_SYSTEM.md`](docs/TRADING_SYSTEM.md) first — it explains the
strategy choices, what the backtest does and doesn't model, and the
roadmap from backtest to paper trading (this system does **not** place
live orders).

### Setup

```
pip install -r requirements.txt
```

### Daily workflow

```
# 1. Log in to Kite (access tokens expire daily)
export KITE_API_KEY=...
export KITE_API_SECRET=...
python scripts/kite_login.py
export KITE_ACCESS_TOKEN=...   # printed by the login script

# 2. Fetch historical intraday candles for the watchlist
python scripts/fetch_intraday_kite.py --days 180 --interval 5minute

# 3. Backtest a strategy
python scripts/run_backtest.py --strategy orb
python scripts/run_backtest.py --strategy vwap --trade-log out.csv
```

Watchlist and risk parameters live in `config/watchlist.yaml` and
`config/risk.yaml`.

## GOLDBEES / NIFTYBEES OHLC data

`scripts/fetch_ohlc.py` (run via the `Fetch GOLDBEES/NIFTYBEES OHLC` GitHub
Actions workflow) keeps `data/goldbees_niftybees_ohlc_10y.xlsx` updated with
10 years of daily OHLC data for the GOLDBEES and NIFTYBEES ETFs, fetched
from Yahoo Finance. `goldbees_niftybees_ohlc_colab.py` is the same fetch
logic packaged to run interactively in Google Colab.
