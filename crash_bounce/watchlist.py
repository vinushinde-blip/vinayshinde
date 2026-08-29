"""NSE500 constituent list - fetched from NSE's own published archive, not
hardcoded, since index membership changes periodically (reconstitution).

Falls back to the last successful fetch (cached to disk) if NSE's archive
is unreachable, so a flaky network doesn't stop the scanner from starting -
it just risks running on a slightly stale constituent list until the next
successful refresh.
"""
from __future__ import annotations

import csv
import io
import os
import time
import urllib.request

NSE500_URL = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "nse500_constituents.csv")
CACHE_MAX_AGE_DAYS = 30  # NSE reconstitutes the index periodically - warn if the cache is this stale


def fetch_nse500(force_refresh: bool = False) -> list[str]:
    """Return the current NSE500 trading symbols. Refreshes from NSE's
    archive unless a recent cache exists (or the fetch fails, in which case
    it falls back to whatever cache is available, however old).
    """
    cache_dir = os.path.dirname(CACHE_PATH)
    os.makedirs(cache_dir, exist_ok=True)

    if not force_refresh and os.path.exists(CACHE_PATH):
        age_days = (time.time() - os.path.getmtime(CACHE_PATH)) / 86400
        if age_days < CACHE_MAX_AGE_DAYS:
            return _read_cache()

    try:
        symbols = _fetch_live()
        with open(CACHE_PATH, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Symbol"])
            for s in symbols:
                writer.writerow([s])
        return symbols
    except Exception as exc:
        if os.path.exists(CACHE_PATH):
            print(f"Warning: NSE500 live fetch failed ({exc}); using cached list from {CACHE_PATH}")
            return _read_cache()
        raise RuntimeError(
            f"Could not fetch NSE500 list from {NSE500_URL} and no cache exists at {CACHE_PATH}. "
            f"Original error: {exc}"
        )


def _fetch_live() -> list[str]:
    req = urllib.request.Request(NSE500_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        text = resp.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    return [row["Symbol"].strip() for row in reader if row.get("Symbol")]


def _read_cache() -> list[str]:
    with open(CACHE_PATH) as f:
        reader = csv.DictReader(f)
        return [row["Symbol"].strip() for row in reader if row.get("Symbol")]


if __name__ == "__main__":
    syms = fetch_nse500(force_refresh=True)
    print(f"Fetched {len(syms)} NSE500 symbols, cached to {CACHE_PATH}")
