"""Mandatory market-anchor sanity gate (KBA 05, section 9)."""

from __future__ import annotations

import math

__all__ = ["market_anchor_check"]


def _finite(v):
    if isinstance(v, bool):
        return False
    try:
        return math.isfinite(float(v))
    except (TypeError, ValueError):
        return False


def market_anchor_check(model_margin, model_total, market_spread_home, market_total,
                        margin_tol=2.0, total_tol=3.0):
    """Compare the model against the market BEFORE reporting any edge.

    market_spread_home = -3.5 means home is favored by 3.5, implying a market margin of +3.5.
    A large divergence is a bug report against your inputs, not a discovered edge.

    Pass the INDEPENDENT projection. Re-running this check after blending the projection
    toward the market only measures the blend, not whether the disagreement was resolved.
    Non-finite inputs or non-positive tolerances raise ValueError: an invalid number is an
    operational error, never a passed gate.
    """
    values = (model_margin, model_total, market_spread_home, market_total, margin_tol, total_tol)
    if not all(_finite(v) for v in values):
        raise ValueError(f"anchor inputs must be finite numbers, got {values}")
    if margin_tol <= 0 or total_tol <= 0:
        raise ValueError("anchor tolerances must be positive")
    implied = -market_spread_home
    dm = model_margin - implied
    dt = model_total - market_total
    flags = []
    if abs(dm) > margin_tol:
        flags.append(f"margin differs from market by {dm:+.1f} (tolerance {margin_tol})")
    if abs(dt) > total_tol:
        flags.append(f"total differs from market by {dt:+.1f} (tolerance {total_tol})")
    return {"margin_diff": dm, "total_diff": dt, "flags": flags, "passed": not flags}
