"""Poisson / Dixon-Coles low-score model — soccer and hockey (KBA 05, section 4)."""

from __future__ import annotations

import numpy as np
from scipy import stats

__all__ = ["score_matrix", "market_probs_from_matrix", "soccer_lambdas"]


def _dc_tau(x, y, lh, la, rho):
    if x == 0 and y == 0:
        return 1 - lh * la * rho
    if x == 0 and y == 1:
        return 1 + lh * rho
    if x == 1 and y == 0:
        return 1 + la * rho
    if x == 1 and y == 1:
        return 1 - rho
    return 1.0


def score_matrix(lambda_home, lambda_away, rho=-0.05, max_goals=10):
    """Joint distribution over scorelines with the Dixon-Coles low-score correction."""
    M = np.zeros((max_goals + 1, max_goals + 1))
    for x in range(max_goals + 1):
        for y in range(max_goals + 1):
            M[x, y] = (stats.poisson.pmf(x, lambda_home) * stats.poisson.pmf(y, lambda_away)
                       * _dc_tau(x, y, lambda_home, lambda_away, rho))
    return M / M.sum()


def market_probs_from_matrix(M, total_line=2.5):
    p_home = float(np.tril(M, -1).sum())
    p_draw = float(np.trace(M))
    p_away = float(np.triu(M, 1).sum())
    idx = np.indices(M.shape).sum(axis=0)
    p_over = float(M[idx > total_line].sum())
    return {"home": p_home, "draw": p_draw, "away": p_away,
            "over": p_over, "under": 1 - p_over,
            "btts": float(M[1:, 1:].sum())}


def soccer_lambdas(att_home, def_home, att_away, def_away,
                   league_avg_goals=1.35, home_adv=1.15):
    """Strength multipliers relative to league average (1.0 = average)."""
    return (league_avg_goals * att_home * def_away * home_adv,
            league_avg_goals * att_away * def_home)
