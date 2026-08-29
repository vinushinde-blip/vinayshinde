"""Floor pivot levels - same formulas used throughout the breakout-pivot
research (research/breakout_pivot_study/level_dictionary.md on the research
box). Reproduced here so this module is self-contained and doesn't depend
on that research repo being present.

Only S3 is used by the live scanner (Crash Bounce fades a breakdown through
S3 specifically), but all seven are computed since they're the same three
numbers (P, prev high, prev low) and cost nothing extra.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FloorPivots:
    p: float
    r1: float
    r2: float
    r3: float
    s1: float
    s2: float
    s3: float


def compute_floor_pivots(prev_high: float, prev_low: float, prev_close: float) -> FloorPivots:
    p = (prev_high + prev_low + prev_close) / 3
    r1 = 2 * p - prev_low
    s1 = 2 * p - prev_high
    r2 = p + (prev_high - prev_low)
    s2 = p - (prev_high - prev_low)
    r3 = prev_high + 2 * (p - prev_low)
    s3 = prev_low - 2 * (prev_high - p)
    return FloorPivots(p=p, r1=r1, r2=r2, r3=r3, s1=s1, s2=s2, s3=s3)


# Same threshold as the research's level-reset mitigation (Phase 0/1): an
# overnight gap this large means yesterday's pivot isn't a meaningful
# reference today, whether it's a real corporate action or just an
# extreme news-driven move - both invalidate the level equally.
LEVEL_RESET_GAP_THRESHOLD = 0.08


def is_level_reset(prev_close: float, today_open: float) -> bool:
    """True if the overnight gap is large enough that yesterday's pivot
    levels shouldn't be trusted today - matches the research's known
    limitation: gaps smaller than this threshold (e.g. a small bonus/
    rights issue) are NOT caught and will silently produce a wrong level.
    """
    if prev_close <= 0:
        return True
    gap = abs(today_open - prev_close) / prev_close
    return gap >= LEVEL_RESET_GAP_THRESHOLD


# Same breakout buffer convention as the research (Phase 2): require the
# close to move at least this far past the level to filter noise-level
# crossings, not just any close a paisa beyond it.
BREAKOUT_BUFFER_PCT = 0.001  # 0.1%


def is_s3_breakdown(close_price: float, s3: float) -> bool:
    return close_price < s3 * (1 - BREAKOUT_BUFFER_PCT)
