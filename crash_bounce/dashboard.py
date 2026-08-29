"""Single-page live dashboard: market context banner, live signals (today),
and historical alerts with their EOD outcome - all on one page, per the
original request. Auto-refreshes via a plain meta-refresh tag rather than
client-side JS, so there's nothing to break in a browser with JS disabled
and no separate frontend build step.
"""
from __future__ import annotations

import html
from datetime import datetime

import pandas as pd
from flask import Flask

from crash_bounce.live_scanner import LiveScanner

REFRESH_SECONDS = 20  # within the requested 15-30s range

app = Flask(__name__)
_scanner: LiveScanner | None = None
_historical_df: pd.DataFrame = pd.DataFrame()


def configure(scanner: LiveScanner, historical_df: pd.DataFrame) -> None:
    global _scanner, _historical_df
    _scanner = scanner
    _historical_df = historical_df


def _context_banner_html() -> str:
    if _scanner is None or not _scanner.signals:
        latest_ctx = None
    else:
        latest_ctx = _scanner.signals[-1].market_context

    if latest_ctx is None:
        return '<div class="banner banner-unknown">Market context: waiting for the first poll today.</div>'

    color = {"ORDINARY": "#6c757d", "ELEVATED": "#e0a800", "EXTREME": "#c0392b"}[latest_ctx.regime.value]
    return (
        f'<div class="banner" style="background:{color}">'
        f"<strong>{latest_ctx.regime.value}</strong> "
        f"(NIFTY {latest_ctx.nifty_pct_change:+.2f}%, "
        f"{latest_ctx.pct_watchlist_down_1pct*100:.1f}% of watchlist down &gt;1%) "
        f"&mdash; {html.escape(latest_ctx.warning)}"
        f"</div>"
    )


def _live_signals_html() -> str:
    if _scanner is None or not _scanner.signals:
        return "<p>No signals yet today.</p>"

    rows = []
    for sig in reversed(_scanner.signals):
        rows.append(
            "<tr>"
            f"<td>{sig.timestamp.strftime('%H:%M:%S')}</td>"
            f"<td>{html.escape(sig.symbol)}</td>"
            f"<td>{sig.entry_price:.2f}</td>"
            f"<td>{sig.s3_level:.2f}</td>"
            f"<td>{sig.market_context.regime.value}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Time</th><th>Symbol</th><th>Entry Price</th>"
        "<th>S3 Level</th><th>Market Context</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


def _historical_html(limit: int = 200) -> str:
    if _historical_df.empty:
        return "<p>No historical data yet - run the backfill first.</p>"

    df = _historical_df.sort_values("date", ascending=False).head(limit)
    rows = []
    for _, r in df.iterrows():
        ret = r["eod_return_bps"]
        css = "win" if ret > 0 else "loss"
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(r['date']))}</td>"
            f"<td>{html.escape(str(r['symbol']))}</td>"
            f"<td>{html.escape(str(r['entry_time']))}</td>"
            f"<td>{r['entry_price']:.2f}</td>"
            f'<td class="{css}">{ret:+.2f}</td>'
            "</tr>"
        )
    return (
        f"<p>{len(_historical_df)} total historical signals (showing most recent {min(limit, len(df))})</p>"
        "<table><thead><tr><th>Date</th><th>Symbol</th><th>Entry Time</th>"
        "<th>Entry Price</th><th>EOD Return (bps)</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


PAGE_TEMPLATE = """<!doctype html>
<html>
<head>
<meta http-equiv="refresh" content="{refresh}">
<title>Crash Bounce</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 24px; background: #f7f7f8; color: #222; }}
  h1 {{ margin-bottom: 4px; }}
  .subtitle {{ color: #666; margin-top: 0; }}
  .banner {{ color: white; padding: 12px 16px; border-radius: 6px; margin: 16px 0; }}
  table {{ border-collapse: collapse; width: 100%; background: white; margin-bottom: 32px; }}
  th, td {{ border: 1px solid #ddd; padding: 6px 10px; text-align: left; font-size: 14px; }}
  th {{ background: #1f4e78; color: white; }}
  .win {{ color: #006100; font-weight: bold; }}
  .loss {{ color: #9c0006; font-weight: bold; }}
  .caveat {{ background: #fff3cd; border: 1px solid #ffeeba; padding: 12px; border-radius: 6px; margin-bottom: 16px; font-size: 13px; }}
</style>
</head>
<body>
<h1>Crash Bounce</h1>
<p class="subtitle">Live scanner - last updated {now}</p>

<div class="caveat">
  <strong>Research finding, not a guaranteed trading signal.</strong> This pattern's edge is
  concentrated on extreme-volatility market days - on ordinary days it has historically netted
  roughly break-even to slightly negative after realistic trading costs. Every stop-loss design
  tested made ordinary-day performance worse, not better. Treat signals on ORDINARY-context days
  with real skepticism.
</div>

{banner}

<h2>Live Signals (Today)</h2>
{live_signals}

<h2>Historical Alerts &amp; Outcomes</h2>
{historical}

</body>
</html>
"""


@app.route("/")
def index():
    return PAGE_TEMPLATE.format(
        refresh=REFRESH_SECONDS,
        now=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        banner=_context_banner_html(),
        live_signals=_live_signals_html(),
        historical=_historical_html(),
    )


def run(host: str = "127.0.0.1", port: int = 8901) -> None:
    app.run(host=host, port=port, debug=False, use_reloader=False)
