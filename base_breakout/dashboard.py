"""Single-page dashboard: live Base Breakout signals + previous-day
signals. Same meta-refresh approach as Crash Bounce's dashboard (no
client-side JS needed).
"""
from __future__ import annotations

import html
from datetime import datetime

import pandas as pd
from flask import Flask

from base_breakout.live_scanner import LiveScanner

REFRESH_SECONDS = 20

app = Flask(__name__)
_scanner: LiveScanner | None = None
_previous_day_df: pd.DataFrame = pd.DataFrame()


def configure(scanner: LiveScanner, previous_day_df: pd.DataFrame) -> None:
    global _scanner, _previous_day_df
    _scanner = scanner
    _previous_day_df = previous_day_df


def _live_signals_html() -> str:
    if _scanner is None or not _scanner.signals:
        return "<p>No signals yet today.</p>"

    rows = []
    for live_sig in reversed(_scanner.signals):
        s = live_sig.signal
        risk_pct = (s.breakout_price - s.stop_loss) / s.breakout_price * 100
        rows.append(
            "<tr>"
            f"<td>{live_sig.timestamp.strftime('%H:%M:%S')}</td>"
            f"<td>{html.escape(live_sig.symbol)}</td>"
            f"<td>{s.timeframe}</td>"
            f"<td>{s.rally_pct:.2f}%</td>"
            f"<td>{s.base_start.strftime('%H:%M')}&ndash;{s.base_end.strftime('%H:%M')}</td>"
            f"<td>{s.base_high:.2f}</td>"
            f"<td><strong>{s.breakout_price:.2f}</strong></td>"
            f"<td class=\"stoploss\">{s.stop_loss:.2f}</td>"
            f"<td>{risk_pct:.2f}%</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Detected At</th><th>Symbol</th><th>Timeframe</th><th>Rally %</th>"
        "<th>Base Window</th><th>Base High</th><th>Entry (Breakout)</th><th>Stop-Loss (Base Low)</th>"
        "<th>Risk %</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


def _previous_day_html(limit: int = 200) -> str:
    if _previous_day_df.empty:
        return "<p>No previous-day signals found (or the scan hasn't been run yet).</p>"

    df = _previous_day_df.sort_values(["date", "symbol"], ascending=[False, True]).head(limit)
    rows = []
    for _, r in df.iterrows():
        risk_pct = (r["breakout_price"] - r["stop_loss"]) / r["breakout_price"] * 100
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(r['date']))}</td>"
            f"<td>{html.escape(str(r['symbol']))}</td>"
            f"<td>{html.escape(str(r.get('timeframe', '1min')))}</td>"
            f"<td>{r['rally_pct']:.2f}%</td>"
            f"<td>{html.escape(str(r['base_start'])[11:16])}&ndash;{html.escape(str(r['base_end'])[11:16])}</td>"
            f"<td>{r['base_high']:.2f}</td>"
            f"<td>{html.escape(str(r['breakout_time'])[11:19])}</td>"
            f"<td><strong>{r['breakout_price']:.2f}</strong></td>"
            f"<td class=\"stoploss\">{r['stop_loss']:.2f}</td>"
            f"<td>{risk_pct:.2f}%</td>"
            "</tr>"
        )
    return (
        f"<p>{len(_previous_day_df)} total signals in the lookback window (showing most recent {min(limit, len(df))})</p>"
        "<table><thead><tr><th>Date</th><th>Symbol</th><th>Timeframe</th><th>Rally %</th><th>Base Window</th>"
        "<th>Base High</th><th>Breakout Time</th><th>Entry (Breakout)</th><th>Stop-Loss (Base Low)</th>"
        "<th>Risk %</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


PAGE_TEMPLATE = """<!doctype html>
<html>
<head>
<meta http-equiv="refresh" content="{refresh}">
<title>Base Breakout</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 24px; background: #f7f7f8; color: #222; }}
  h1 {{ margin-bottom: 4px; }}
  .subtitle {{ color: #666; margin-top: 0; }}
  table {{ border-collapse: collapse; width: 100%; background: white; margin-bottom: 32px; }}
  th, td {{ border: 1px solid #ddd; padding: 6px 10px; text-align: left; font-size: 14px; }}
  th {{ background: #6a1b9a; color: white; }}
  .caveat {{ background: #f8d7da; border: 1px solid #f5c6cb; padding: 14px; border-radius: 6px; margin-bottom: 16px; font-size: 13px; }}
  .caveat strong {{ color: #721c24; }}
  .stoploss {{ color: #9c0006; font-weight: bold; }}
</style>
</head>
<body>
<h1>Base Breakout</h1>
<p class="subtitle">Live scanner - last updated {now}</p>

<div class="caveat">
  <strong>UNVALIDATED PATTERN.</strong> Unlike Crash Bounce, this pattern has NOT been
  backtested for statistical significance or economic edge - it only detects that the
  rally-base-breakout shape occurred, using a first-draft definition. Treat every row below
  as "this shape happened," not "this predicts anything." Live signals also use synthetic
  1-minute bars (and a 5-minute resample of them) built from 15-30s polling, not true
  tick-level bars - a coarser approximation than the previous-day scan, which uses real
  historical bars. Trade rule shown below: entry = breakout price, stop-loss = the base's
  lowest point - sized and placed by you, not executed automatically.
</div>

<h2>Live Signals (Today)</h2>
{live_signals}

<h2>Previous Day(s) Signals</h2>
{previous_day}

</body>
</html>
"""


@app.route("/")
def index():
    return PAGE_TEMPLATE.format(
        refresh=REFRESH_SECONDS,
        now=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        live_signals=_live_signals_html(),
        previous_day=_previous_day_html(),
    )


def run(host: str = "127.0.0.1", port: int = 8902) -> None:
    app.run(host=host, port=port, debug=False, use_reloader=False)
