"""Odds, implied probability and vig (KBA 05, section 1)."""

from __future__ import annotations

import math

import numpy as np
from scipy import optimize

__all__ = [
    "american_to_prob",
    "american_to_decimal",
    "prob_to_american",
    "devig",
    "overround",
    "hold",
    "ev_per_unit",
    "ev_with_push",
]

# Raw probabilities within this distance of 1 are already a fair (zero-margin) market.
_FAIR_TOL = 1e-9


def _check_odds(odds):
    """American odds are finite with |odds| >= 100; (-100, 100) has no meaning."""
    if isinstance(odds, bool) or not isinstance(odds, (int, float, np.integer, np.floating)):
        raise ValueError(f"American odds must be a number, got {odds!r}")
    if not math.isfinite(odds) or abs(odds) < 100:
        raise ValueError(f"American odds must be finite with |odds| >= 100, got {odds!r}")
    return float(odds)


def _check_prob(p, name="p"):
    if isinstance(p, bool) or not isinstance(p, (int, float, np.integer, np.floating)):
        raise ValueError(f"{name} must be a number, got {p!r}")
    if not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError(f"{name} must be a finite probability in [0, 1], got {p!r}")
    return float(p)


def american_to_prob(odds):
    odds = _check_odds(odds)
    return -odds / (-odds + 100) if odds < 0 else 100 / (odds + 100)


def american_to_decimal(odds):
    odds = _check_odds(odds)
    return 1 + (100 / -odds if odds < 0 else odds / 100)


def prob_to_american(p):
    if not 0 < p < 1:
        raise ValueError("probability must be strictly between 0 and 1")
    return -round(100 * p / (1 - p)) if p >= 0.5 else round(100 * (1 - p) / p)


def devig(odds_list, method="power", allow_underround=False):
    """Return fair probabilities for ONE exhaustive set of mutually exclusive outcomes.

    The sum of raw probabilities cannot prove completeness: two mismatched lines can
    exceed 100%, and a fair or promotional complete market can sum to 100% or less.
    The caller (or the Track A evaluator) is responsible for passing the same event,
    line and book for every outcome.

    * sum == 1: already fair; returned unchanged.
    * sum < 1: raises unless allow_underround=True. Below 1 usually means outcomes are
      missing (e.g. 12 golfers from a 156-player field); pass the flag only after
      confirming the listed outcomes are exhaustive (promotional or mixed-book quotes).
    * Every result is checked to be a finite probability in [0, 1].
    """
    if len(odds_list) < 2:
        raise ValueError("a market needs at least two outcomes")
    raw = np.array([american_to_prob(o) for o in odds_list], dtype=float)
    total = raw.sum()
    if abs(total - 1.0) <= _FAIR_TOL:
        fair = raw / total
    elif total < 1.0 and not allow_underround:
        raise ValueError(
            f"raw probabilities sum to {total:.4f} < 1: outcomes may be missing. If the listed "
            "outcomes are exhaustive (promotional or mixed-book quotes), pass allow_underround=True"
        )
    elif method == "multiplicative":
        fair = raw / total
    elif method == "additive":
        fair = raw - (total - 1.0) / len(raw)
    elif method == "power":
        k = optimize.brentq(lambda k: np.sum(raw ** k) - 1.0, 0.05, 20.0)
        fair = raw ** k
    else:
        raise ValueError("method must be multiplicative, additive, or power")
    if not np.all(np.isfinite(fair)) or fair.min() < 0 or fair.max() > 1:
        raise ValueError(f"{method} devig produced invalid probabilities {fair.tolist()}")
    return fair


def overround(odds_list):
    """Sum of raw implied probabilities minus 1 (the book's margin as quoted)."""
    return sum(american_to_prob(o) for o in odds_list) - 1.0


def hold(odds_list):
    """Alias of overround(). Theoretical hold (1 - 1/sum) is a different, smaller number."""
    return overround(odds_list)


def ev_per_unit(p, odds):
    """Binary EV per unit staked: p wins, everything else (1 - p) loses.

    Only valid when the bet cannot push or void. For a push-capable wager pass the
    full settlement distribution to ev_with_push(); passing an unconditional win
    probability here silently treats every push as a loss.
    """
    p = _check_prob(p)
    return p * (american_to_decimal(odds) - 1) - (1 - p)


def ev_with_push(p_win, p_push, p_loss, odds):
    """EV per unit of the ORIGINAL stake when a push refunds it: p_win * profit - p_loss."""
    p_win, p_push, p_loss = (_check_prob(v, n) for v, n in
                             ((p_win, "p_win"), (p_push, "p_push"), (p_loss, "p_loss")))
    if abs(p_win + p_push + p_loss - 1) > 1e-9:
        raise ValueError("p_win + p_push + p_loss must equal 1")
    return p_win * (american_to_decimal(odds) - 1) - p_loss
