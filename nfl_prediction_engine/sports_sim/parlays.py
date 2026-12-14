"""Correlation and parlays (KBA 05, section 6)."""

from __future__ import annotations

import numpy as np
from scipy import stats

from .odds import prob_to_american

__all__ = ["correlated_parlay", "parlay_fair_odds", "validate_corr_matrix"]

_MIN_SIMS = 10_000


def validate_corr_matrix(corr_matrix, k):
    """Return a validated k x k latent correlation matrix or raise ValueError.

    Requires finite entries in [-1, 1], symmetry, a unit diagonal and positive
    semidefiniteness. Cholesky alone accepts non-unit diagonals (which rescale the
    latent normals and move every leg's marginal) and silently ignores the upper triangle.
    """
    c = np.asarray(corr_matrix, dtype=float)
    if c.shape != (k, k):
        raise ValueError(f"correlation matrix must be {k}x{k}, got {c.shape}")
    if not np.all(np.isfinite(c)) or np.abs(c).max() > 1 + 1e-12:
        raise ValueError("correlation entries must be finite and within [-1, 1]")
    if not np.allclose(c, c.T, atol=1e-12):
        raise ValueError("correlation matrix must be symmetric")
    if not np.allclose(np.diag(c), 1.0, atol=1e-12):
        raise ValueError("correlation matrix must have a unit diagonal")
    if np.linalg.eigvalsh(c).min() < -1e-10:
        raise ValueError("correlation matrix must be positive semidefinite")
    return c


def correlated_parlay(probs, corr_matrix=None, corr=0.0, n_sims=200_000, seed=11,
                      return_details=False):
    """Joint probability of all legs hitting, under a Gaussian copula.

    Pass either a full correlation matrix or a single scalar applied to every pair.
    Naive multiplication of leg probabilities assumes independence and is wrong for
    any same-game combination.

    The matrix is a LATENT Gaussian correlation, not the Pearson correlation of leg
    hits or of raw yards; an assumed value is a modeling choice that needs its own
    evidence. With return_details=True the result also carries the Monte Carlo
    standard error and each leg's recovered marginal, so a distortion of the inputs
    is visible. Leg probabilities here ignore pushes and voids; settle those separately.
    """
    p = np.asarray(probs, dtype=float)
    if p.ndim != 1 or p.size < 2 or not np.all(np.isfinite(p)) or p.min() <= 0 or p.max() >= 1:
        raise ValueError("probs must be at least two finite leg probabilities strictly in (0, 1)")
    if int(n_sims) != n_sims or n_sims < _MIN_SIMS:
        raise ValueError(f"n_sims must be an integer of at least {_MIN_SIMS}")
    k = p.size
    if corr_matrix is None:
        if not np.isfinite(corr) or not -1 <= corr <= 1:
            raise ValueError("corr must be finite and within [-1, 1]")
        corr_matrix = np.full((k, k), corr, dtype=float)
        np.fill_diagonal(corr_matrix, 1.0)
    c = validate_corr_matrix(corr_matrix, k)
    try:
        L = np.linalg.cholesky(c)
    except np.linalg.LinAlgError:  # singular but PSD (e.g. a +1 pair)
        w, v = np.linalg.eigh(c)
        L = v * np.sqrt(np.clip(w, 0, None))
    r = np.random.default_rng(seed)
    u = stats.norm.cdf(r.standard_normal((int(n_sims), k)) @ L.T)
    hits = u < p
    joint = float(hits.all(axis=1).mean())
    if not return_details:
        return joint
    return {"joint": joint, "mc_se": float(np.sqrt(joint * (1 - joint) / n_sims)),
            "marginals_recovered": hits.mean(axis=0).tolist(), "n_sims": int(n_sims),
            "latent_corr": c.tolist()}


def parlay_fair_odds(joint_prob):
    return prob_to_american(joint_prob)
