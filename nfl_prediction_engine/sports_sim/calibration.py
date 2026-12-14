"""Calibration, shrinkage and bankroll simulation (KBA 05, section 8)."""

from __future__ import annotations

import math

import numpy as np

from .odds import american_to_decimal, american_to_prob

__all__ = [
    "brier",
    "log_loss",
    "calibration_table",
    "shrink_to_market",
    "bets_needed",
    "drawdown_sim",
]


def _scored(probs, outcomes):
    """Aligned 1-D finite arrays: probabilities in [0, 1], outcomes exactly 0 or 1.

    Pushes and voids are not outcomes of a binary forecast: drop them (and their
    forecasts) before scoring, and score conditional-on-settlement probabilities.
    """
    p = np.asarray(probs, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    if p.ndim != 1 or y.ndim != 1 or p.shape != y.shape or p.size == 0:
        raise ValueError(f"probs and outcomes must be non-empty 1-D arrays of equal length, "
                         f"got shapes {p.shape} and {y.shape}")
    if not np.all(np.isfinite(p)) or p.min() < 0 or p.max() > 1:
        raise ValueError("probs must be finite probabilities in [0, 1]")
    if not np.all((y == 0) | (y == 1)):
        raise ValueError("outcomes must be 0 or 1; exclude pushes and voids before scoring")
    return p, y


def brier(probs, outcomes):
    p, y = _scored(probs, outcomes)
    return float(np.mean((p - y) ** 2))


def log_loss(probs, outcomes, eps=1e-12):
    p, y = _scored(probs, outcomes)
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def calibration_table(probs, outcomes, bins=5):
    probs, outcomes = _scored(probs, outcomes)
    edges = np.linspace(0, 1, bins + 1)
    rows = []
    for i in range(bins):
        hi = probs <= 1 if i == bins - 1 else probs < edges[i + 1]
        m = (probs >= edges[i]) & hi
        if m.sum():
            rows.append({"bucket": f"{edges[i]:.1f}-{edges[i+1]:.1f}", "n": int(m.sum()),
                         "predicted": float(probs[m].mean()), "actual": float(outcomes[m].mean()),
                         "gap": float(probs[m].mean() - outcomes[m].mean())})
    return rows


def shrink_to_market(p_model, p_market, w=0.30):
    """Blend your estimate toward the devigged market price.

    w is how much you trust your own model. For anything built ad hoc without a validated
    track record, w between 0.15 and 0.35 is the defensible range. w = 1.0 means you believe
    you are sharper than the closing line, which requires evidence you almost certainly
    do not have. Both probabilities must be on the same basis (e.g. both conditional on
    a settled bet). The Track A evaluator enforces the 0.15-0.35 policy; this helper only
    rejects values outside [0, 1].
    """
    for name, v in (("p_model", p_model), ("p_market", p_market), ("w", w)):
        if isinstance(v, bool) or not (math.isfinite(v) and 0 <= v <= 1):
            raise ValueError(f"{name} must be a finite number in [0, 1], got {v!r}")
    return w * p_model + (1 - w) * p_market


def bets_needed(edge, odds=-110, z=1.96):
    """Bets required for an observed win rate to be z SEs above break-even."""
    p = american_to_prob(odds) + edge
    if not (math.isfinite(edge) and edge > 0 and p < 1):
        raise ValueError("edge must be positive and leave a win probability below 1")
    return int(np.ceil((z / edge) ** 2 * p * (1 - p)))


def drawdown_sim(p_win, n_bets=1000, odds=-110, unit=1.0, n_sims=5000, seed=3):
    """Distribution of final P&L and worst peak-to-trough drawdown, in units.

    The running peak starts at the opening bankroll (0 units), so an opening losing
    streak counts in full.
    """
    if not (math.isfinite(p_win) and 0 <= p_win <= 1) or n_bets < 1 or n_sims < 1 or unit <= 0:
        raise ValueError("p_win must be in [0, 1]; n_bets, n_sims and unit must be positive")
    r = np.random.default_rng(seed)
    b = american_to_decimal(odds) - 1
    won = r.uniform(size=(n_sims, n_bets)) < p_win
    equity = np.cumsum(np.where(won, unit * b, -unit), axis=1)
    peak = np.maximum(np.maximum.accumulate(equity, axis=1), 0.0)
    return equity[:, -1], (peak - equity).max(axis=1)
