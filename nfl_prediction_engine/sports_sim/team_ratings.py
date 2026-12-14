"""Opponent-adjusted NFL team ratings that start from a team-strength prior (KBA 02 §1, §3).

Each team has an offensive rating (EPA/play it adds) and a defensive rating (EPA/play it
allows, offense-signed: lower is better), both relative to the league. Play-level EPA is
modelled as

    epa = intercept + off[offense] + def[defense] + home_edge * (+1 offense home, -1 away) + noise

and fitted by ridge regression centred on each team's PRIOR instead of on league average:

    minimise  sum w (epa - fitted)^2 + lam_off * sum (off_t - prior_off_t)^2
                                     + lam_def * sum (def_t - prior_def_t)^2

That is the posterior mean under a normal prior, and lam is KBA 02's stabilisation constant
in plays: with lam_off = 600 a team's offense needs 600 plays of its own before its data and
its prior carry equal weight. Opponents enter through the design matrix, so a team's rating
is adjusted for whom it played, and a strong team with a slow start stays near its prior
instead of being pulled to average. With no data the ratings equal the prior.

``nfl_projection`` (game_models) shrinks every team toward league average; a spread built
from it is compressed toward pick'em. Use ``nfl_rating_projection`` for game markets, with
the fitted mapping in team_profiles/2026/ratings/rating-params.json.

No I/O here: callers pass arrays of plays and get ratings back.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = [
    "TeamRatings",
    "normal_equations",
    "solve_ratings",
    "fit_ratings",
    "regress_ratings",
    "nfl_rating_projection",
]

# Weak pull (in plays) on the intercept and home edge toward their priors, so a team list
# with no plays yet (week 1) is solvable; negligible once there is data.
_BASE_LAM = 1.0


@dataclass(frozen=True)
class TeamRatings:
    teams: tuple
    off: dict             # EPA/play added on offense, relative to league
    def_: dict            # EPA/play allowed on defense, offense-signed (lower is better)
    intercept: float      # league EPA/play at a neutral site
    home_edge: float      # EPA/play gained by the home offense (and lost by the away offense)
    plays_off: dict       # weighted offensive plays behind each rating
    plays_def: dict
    lam_off: float
    lam_def: float

    def net(self, team: str) -> float:
        """Net EPA/play edge over an average opponent (positive is better)."""
        return self.off[team] - self.def_[team]

    def to_dict(self) -> dict:
        return {"intercept": self.intercept, "home_edge": self.home_edge,
                "lam_off": self.lam_off, "lam_def": self.lam_def,
                "teams": {t: {"off": self.off[t], "def": self.def_[t], "net": self.net(t),
                              "plays_off": self.plays_off[t], "plays_def": self.plays_def[t]}
                          for t in self.teams}}


def _index(teams, codes, what):
    lookup = {t: i for i, t in enumerate(teams)}
    try:
        return np.fromiter((lookup[c] for c in codes), dtype=int, count=len(codes))
    except KeyError as error:
        raise ValueError(f"{what} team {error.args[0]!r} is not in the team list") from None


def normal_equations(teams, offense, defense, home_sign, epa, weight=None):
    """X'WX and X'Wy for the play model (columns: intercept, home edge, offense, defense).

    These are additive over plays, so a walk-forward fit can accumulate them week by week.
    """
    teams = tuple(teams)
    if len(set(teams)) != len(teams):
        raise ValueError("team list has duplicates")
    epa = np.asarray(epa, dtype=float)
    home_sign = np.asarray(home_sign, dtype=float)
    n = epa.shape[0]
    if not (len(offense) == len(defense) == home_sign.shape[0] == n):
        raise ValueError("offense, defense, home_sign and epa must have the same length")
    w = np.ones(n) if weight is None else np.asarray(weight, dtype=float)
    if w.shape[0] != n or not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError("weights must be finite, nonnegative and one per play")
    if not (np.all(np.isfinite(epa)) and np.all(np.isin(home_sign, (-1.0, 1.0)))):
        raise ValueError("epa must be finite and home_sign +1 or -1")
    t = len(teams)
    x = np.zeros((n, 2 + 2 * t))
    rows = np.arange(n)
    x[:, 0] = 1.0
    x[:, 1] = home_sign
    x[rows, 2 + _index(teams, offense, "offense")] = 1.0
    x[rows, 2 + t + _index(teams, defense, "defense")] = 1.0
    xw = x * w[:, None]
    return xw.T @ x, xw.T @ epa


def solve_ratings(teams, xtx, xty, *, prior_off=None, prior_def=None, lam_off, lam_def,
                  prior_intercept=0.0, prior_home_edge=0.0) -> TeamRatings:
    """Posterior ratings from accumulated normal equations and each team's prior.

    A missing prior (None, or a team absent from the dict) is league average, 0.
    """
    teams = tuple(teams)
    t = len(teams)
    if not all(np.isfinite(v) and v > 0 for v in (lam_off, lam_def)):
        raise ValueError("lam_off and lam_def must be finite and positive (plays)")
    prior_off = prior_off or {}
    prior_def = prior_def or {}
    centre = np.concatenate([[prior_intercept, prior_home_edge],
                             [prior_off.get(team, 0.0) for team in teams],
                             [prior_def.get(team, 0.0) for team in teams]])
    if not np.all(np.isfinite(centre)):
        raise ValueError("priors must be finite")
    lam = np.concatenate([[_BASE_LAM, _BASE_LAM], np.full(t, float(lam_off)), np.full(t, float(lam_def))])
    beta = np.linalg.solve(np.asarray(xtx) + np.diag(lam), np.asarray(xty) + lam * centre)
    diag = np.diag(xtx)
    return TeamRatings(
        teams=teams,
        off={team: float(beta[2 + i]) for i, team in enumerate(teams)},
        def_={team: float(beta[2 + t + i]) for i, team in enumerate(teams)},
        intercept=float(beta[0]), home_edge=float(beta[1]),
        plays_off={team: float(diag[2 + i]) for i, team in enumerate(teams)},
        plays_def={team: float(diag[2 + t + i]) for i, team in enumerate(teams)},
        lam_off=float(lam_off), lam_def=float(lam_def))


def fit_ratings(teams, offense, defense, home_sign, epa, *, prior_off=None, prior_def=None,
                lam_off, lam_def, weight=None, prior_intercept=0.0, prior_home_edge=0.0) -> TeamRatings:
    """Fit opponent-adjusted ratings from plays, shrinking each team toward its own prior."""
    xtx, xty = normal_equations(teams, offense, defense, home_sign, epa, weight)
    return solve_ratings(teams, xtx, xty, prior_off=prior_off, prior_def=prior_def,
                         lam_off=lam_off, lam_def=lam_def,
                         prior_intercept=prior_intercept, prior_home_edge=prior_home_edge)


def regress_ratings(ratings: dict, rho: float) -> dict:
    """Carry ratings into a new season: centre on the league mean, keep fraction rho."""
    if not (np.isfinite(rho) and 0 <= rho <= 1):
        raise ValueError("rho must be in [0, 1]")
    if not ratings:
        return {}
    mean = float(np.mean(list(ratings.values())))
    return {team: rho * (value - mean) for team, value in ratings.items()}


def nfl_rating_projection(off_home: float, def_home: float, off_away: float, def_away: float, *,
                          points_per_epa: float, hfa: float,
                          total_intercept: float, total_per_epa: float) -> dict:
    """Project margin and total from posterior team ratings (EPA/play, league-relative).

    margin = points_per_epa * [(off_home + def_away) - (off_away + def_home)] + hfa
    total  = total_intercept + total_per_epa * [(off_home + def_away) + (off_away + def_home)]

    The coefficients are fitted (rating-params.json), not assumed. The ratings are already
    shrunk toward each team's prior, so no further regression weight is applied here.
    Neutral venues pass hfa=0.
    """
    values = (off_home, def_home, off_away, def_away, points_per_epa, hfa, total_intercept, total_per_epa)
    if not all(np.isfinite(v) for v in values):
        raise ValueError("projection inputs must be finite")
    if points_per_epa <= 0 or total_intercept <= 0:
        raise ValueError("points_per_epa and total_intercept must be positive")
    home_edge = off_home + def_away
    away_edge = off_away + def_home
    margin = points_per_epa * (home_edge - away_edge) + hfa
    total = total_intercept + total_per_epa * (home_edge + away_edge)
    if total <= abs(margin):
        raise ValueError("ratings imply a negative score; check the inputs")
    return {"points_home": (total + margin) / 2, "points_away": (total - margin) / 2,
            "margin": margin, "total": total}
