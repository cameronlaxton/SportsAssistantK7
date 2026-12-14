"""Staking / bankroll (KBA 05, section 7)."""

from __future__ import annotations

import math

from .odds import american_to_decimal

__all__ = ["kelly", "kelly_with_push"]


def _check_controls(fraction, cap):
    if not (math.isfinite(fraction) and 0 < fraction <= 1):
        raise ValueError("fraction must be in (0, 1]")
    if not (math.isfinite(cap) and 0 <= cap <= 1):
        raise ValueError("cap must be in [0, 1]")


def kelly(p, odds, fraction=0.25, cap=0.02):
    """Fractional Kelly with a hard cap, as a share of bankroll. Quarter Kelly by default.

    p is the probability of winning a bet that cannot push. For a push-capable wager use
    kelly_with_push(). KBA 08: without a validated probability estimate, flat staking is
    the default; this number is a reference, not permission to size by Kelly.
    """
    if isinstance(p, bool) or not (math.isfinite(p) and 0 <= p <= 1):
        raise ValueError(f"p must be a finite probability in [0, 1], got {p!r}")
    _check_controls(fraction, cap)
    b = american_to_decimal(odds) - 1
    f = (b * p - (1 - p)) / b
    return float(max(0.0, min(f * fraction, cap)))


def kelly_with_push(p_win, p_push, p_loss, odds, fraction=0.25, cap=0.02):
    """Kelly when a push refunds the stake: the binary formula on P(win | settled)."""
    probs = (p_win, p_push, p_loss)
    if not all(math.isfinite(v) and 0 <= v <= 1 for v in probs) or abs(sum(probs) - 1) > 1e-9:
        raise ValueError("p_win, p_push, p_loss must be probabilities summing to 1")
    settled = p_win + p_loss
    if settled == 0:
        return 0.0
    return kelly(p_win / settled, odds, fraction, cap)
