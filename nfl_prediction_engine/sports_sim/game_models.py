"""Score-margin game models (KBA 05, sections 2 and 3).

The normal game model is the default for any sport with a scoring margin; the
NBA possession-level Monte Carlo demonstrates why an IID simulation MUST be
variance-calibrated before its probabilities are trusted.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats

__all__ = [
    "EMPIRICAL_SD",
    "implied_team_sd_and_corr",
    "normal_game",
    "margin_from_prob",
    "nba_projection",
    "nfl_projection",
    "NFL_KEY_NUMBERS",
    "NFL_KEY_MODEL",
    "NFL_NORMAL_MODEL",
    "nfl_spread_push_prob",
    "nfl_spread_cover_prob",
    "sim_possessions",
    "calibrate_sd",
]

# ---------------------------------------------------------------------------
# EMPIRICAL VARIANCE REFERENCE  [drifts — verify per era/league]
# margin_sd = std dev of (home score - away score); total_sd = std dev of combined score.
# The implied per-team sd and the correlation between the two teams' scores follow from
#   margin_var = 2*s^2*(1-rho)     total_var = 2*s^2*(1+rho)
# ---------------------------------------------------------------------------
EMPIRICAL_SD = {
    "NFL":    {"margin_sd": 13.5, "total_sd": 10.5},
    "NCAAF":  {"margin_sd": 16.0, "total_sd": 13.0},
    "NBA":    {"margin_sd": 11.5, "total_sd": 15.5},
    "NCAAB":  {"margin_sd": 11.0, "total_sd": 14.0},
    "MLB":    {"margin_sd": 4.2,  "total_sd": 4.6},
    "NHL":    {"margin_sd": 2.2,  "total_sd": 2.4},
    "SOCCER": {"margin_sd": 1.75, "total_sd": 1.65},
}


def implied_team_sd_and_corr(league):
    """Recover per-team score sd and inter-team score correlation from the sd table."""
    mv = EMPIRICAL_SD[league]["margin_sd"] ** 2
    tv = EMPIRICAL_SD[league]["total_sd"] ** 2
    s = np.sqrt((mv + tv) / 4)
    rho = (tv - mv) / (tv + mv)
    return s, rho


def normal_game(proj_margin, proj_total, league, margin_sd=None, total_sd=None):
    """proj_margin is home minus away (positive = home favored).

    Continuous model: no push mass. An omitted SD uses the league table; an explicit
    SD must be finite and positive (zero is rejected, never replaced by the default).
    """
    msd = EMPIRICAL_SD[league]["margin_sd"] if margin_sd is None else margin_sd
    tsd = EMPIRICAL_SD[league]["total_sd"] if total_sd is None else total_sd
    if not all(np.isfinite(v) for v in (proj_margin, proj_total, msd, tsd)) or min(msd, tsd) <= 0:
        raise ValueError("projections must be finite and SDs finite and positive")

    def p_home_ml():
        return float(1 - stats.norm.cdf(0, proj_margin, msd))

    def p_cover(spread_home):
        # spread_home = -3.5 means home laying 3.5; cover iff margin + spread > 0
        return float(1 - stats.norm.cdf(0, proj_margin + spread_home, msd))

    def p_over(line):
        return float(1 - stats.norm.cdf(line, proj_total, tsd))

    return {"p_home_ml": p_home_ml, "p_cover": p_cover, "p_over": p_over,
            "margin_sd": msd, "total_sd": tsd}


def margin_from_prob(p_home, league):
    """Invert a moneyline probability into an implied margin. Use to compare with the market."""
    if not (np.isfinite(p_home) and 0 < p_home < 1):
        raise ValueError("p_home must be strictly between 0 and 1")
    return float(stats.norm.ppf(p_home) * EMPIRICAL_SD[league]["margin_sd"])


def nba_projection(ortg_home, drtg_home, ortg_away, drtg_away, pace_home, pace_away,
                   league_ortg=115.0, home_adv=2.2):
    """Return projected points for both teams from ratings and pace."""
    poss = (pace_home + pace_away) / 2
    exp_ortg_home = ortg_home + drtg_away - league_ortg
    exp_ortg_away = ortg_away + drtg_home - league_ortg
    pts_home = exp_ortg_home * poss / 100 + home_adv / 2
    pts_away = exp_ortg_away * poss / 100 - home_adv / 2
    return {"points_home": pts_home, "points_away": pts_away,
            "margin": pts_home - pts_away, "total": pts_home + pts_away,
            "possessions": poss}


def nfl_projection(
    epa_off_home: float, epa_def_home: float,
    epa_off_away: float, epa_def_away: float,
    league_epa_off: float = -0.037, league_epa_def: float = -0.042,
    league_ppg: float = 22.0, plays_home: float = 60.0,
    plays_away: float = 60.0, w_off: float = 0.25,
    w_def: float = 0.15, hfa: float = 1.7,
) -> dict:
    """Regress EPA deviations toward league priors, then project team scores.

    LEGACY for game markets: with no team-strength prior every team is shrunk toward
    league average, which compresses spreads toward pick'em. Price spreads and totals from
    team_ratings.nfl_rating_projection (opponent-adjusted, prior-centred ratings) instead.

    Defensive EPA is offense-signed allowed EPA (lower is better). Weights
    are data weights in [0, 1]. league_ppg is a 60-play scoring baseline;
    each side's baseline scales with its plays. HFA shifts the margin by
    hfa without changing the total. Defaults are illustrative priors, not
    fitted 2026 parameters. Neutral venues should explicitly pass hfa=0.
    """
    values = (epa_off_home, epa_def_home, epa_off_away, epa_def_away,
              league_epa_off, league_epa_def, league_ppg, plays_home,
              plays_away, w_off, w_def, hfa)
    if not all(np.isfinite(v) for v in values):
        raise ValueError("projection inputs must be finite")
    if not 0 <= w_off <= 1 or not 0 <= w_def <= 1:
        raise ValueError("EPA data weights must be in [0, 1]")
    if min(plays_home, plays_away) <= 0 or league_ppg < 0:
        raise ValueError("plays must be positive and league_ppg nonnegative")
    home_delta = w_off * (epa_off_home - league_epa_off) + w_def * (epa_def_away - league_epa_def)
    away_delta = w_off * (epa_off_away - league_epa_off) + w_def * (epa_def_home - league_epa_def)
    pts_home = plays_home * (league_ppg / 60.0 + home_delta) + hfa / 2
    pts_away = plays_away * (league_ppg / 60.0 + away_delta) - hfa / 2
    if min(pts_home, pts_away) < 0:
        raise ValueError("EPA inputs imply negative scores; revise inputs or regression weights")
    return {"points_home": pts_home, "points_away": pts_away,
            "margin": pts_home - pts_away, "total": pts_home + pts_away,
            "plays_home": plays_home, "plays_away": plays_away}


# Approximate absolute-margin frequencies supplied in the implementation plan.
# These are uncalibrated priors, NOT signed or matchup-specific push rates.
NFL_KEY_NUMBERS = {3: 0.150, 7: 0.095, 6: 0.060, 10: 0.055, 4: 0.048, 14: 0.046}


def nfl_spread_push_prob(spread: float) -> float:
    """Look up the pooled absolute-margin key prior; fractional lines cannot push.

    A non-key line returns zero (no table entry), not an assertion that this
    margin is impossible. For a particular home spread use p_push from
    nfl_spread_cover_prob, which allocates mass between signed margins.
    """
    if not np.isfinite(spread):
        raise ValueError("spread must be finite")
    return NFL_KEY_NUMBERS.get(int(abs(spread)), 0.0) if float(spread).is_integer() else 0.0


NFL_KEY_MODEL = "nfl_key_number_v1"
NFL_NORMAL_MODEL = "normal_continuous_v1"


def _nfl_margin_mass(margin, mean, sd):
    """Stable rounded-normal mass for integer score margin(s); accepts arrays."""
    margin = np.asarray(margin, dtype=float)
    lo, hi = (margin - 0.5 - mean) / sd, (margin + 0.5 - mean) / sd
    return np.where(lo >= 0, stats.norm.sf(lo) - stats.norm.sf(hi),
                    stats.norm.cdf(hi) - stats.norm.cdf(lo))


# Bin multipliers fixed at latent N(0, 13.5): there, combined +/- key mass equals the table.
_KEY_FACTORS = {k: (f / 2) / float(_nfl_margin_mass(k, 0.0, 13.5)) for k, f in NFL_KEY_NUMBERS.items()}
_OTHER_FACTOR = ((1 - sum(NFL_KEY_NUMBERS.values()))
                 / (1 - sum(2 * float(_nfl_margin_mass(k, 0.0, 13.5)) for k in NFL_KEY_NUMBERS)))


def _nfl_key_pmf(latent_mean, latent_sd):
    """Integer margin grid and key-adjusted pmf (tails beyond 12 SD are below 1e-30)."""
    grid = np.arange(np.floor(latent_mean - 12 * latent_sd) - 1,
                     np.ceil(latent_mean + 12 * latent_sd) + 2)
    weights = np.full(grid.shape, _OTHER_FACTOR)
    for key, factor in _KEY_FACTORS.items():
        weights[np.abs(grid) == key] = factor
    pmf = _nfl_margin_mass(grid, latent_mean, latent_sd) * weights
    return grid, pmf / pmf.sum()


def _moments(grid, pmf):
    mean = float(grid @ pmf)
    return mean, float(np.sqrt(((grid - mean) ** 2) @ pmf))


def _solve_latent(target_mean, target_sd):
    """Latent (location, scale) whose key-adjusted distribution has the target moments."""
    def residual(x):
        mean, sd = _moments(*_nfl_key_pmf(x[0], np.exp(x[1])))
        return [mean - target_mean, sd - target_sd]
    sol = optimize.root(residual, [target_mean, np.log(target_sd)], method="hybr")
    if not sol.success or max(abs(v) for v in residual(sol.x)) > 1e-8:
        raise ValueError(f"could not match moments mean={target_mean}, sd={target_sd}")
    return float(sol.x[0]), float(np.exp(sol.x[1]))


def nfl_spread_cover_prob(proj_margin: float, spread_home: float,
                          margin_sd: float = 13.5, key_adjust: bool = True,
                          match_moments: bool = False) -> dict:
    """Return unconditional p_cover, p_push, p_loss and cover given no push.

    Cover iff home-minus-away margin + spread_home > 0. The key-number model
    rounds a normal to integer margins, multiplies +/- key bins by fixed
    factors, and normalizes. At latent mean 0, SD 13.5, combined +/- key mass
    equals NFL_KEY_NUMBERS.

    Reweighting moves the moments. By default proj_margin and margin_sd are
    LATENT location/scale: the priced distribution's actual mean and SD differ
    (latent 7 / 13.5 prices a distribution with mean ~5.92, SD ~12.60). The
    result reports both, and any anchor or variance check must use the actual
    "mean"/"sd". With match_moments=True the latent parameters are solved so
    the priced distribution has exactly mean=proj_margin and sd=margin_sd.

    The key-number model is an uncalibrated heuristic ("model_status"): sum-to-one
    and symmetry are not calibration, and the Track A evaluator treats its
    prices as diagnostic until it is evaluated on held-out historical games.
    With key_adjust=False, the continuous normal (zero push) is returned.
    """
    if not all(np.isfinite(v) for v in (proj_margin, spread_home, margin_sd)) or margin_sd <= 0:
        raise ValueError("margin and spread must be finite; margin_sd must be positive")
    if not key_adjust:
        cover = float(stats.norm.sf(-spread_home, proj_margin, margin_sd))
        return {"p_cover": cover, "p_push": 0.0, "p_loss": 1 - cover,
                "p_cover_no_push": cover, "spread_home": float(spread_home),
                "model": NFL_NORMAL_MODEL, "model_status": "baseline",
                "mean": float(proj_margin), "sd": float(margin_sd),
                "latent_mean": float(proj_margin), "latent_sd": float(margin_sd)}
    if match_moments:
        latent_mean, latent_sd = _solve_latent(proj_margin, margin_sd)
    else:
        latent_mean, latent_sd = float(proj_margin), float(margin_sd)
    grid, pmf = _nfl_key_pmf(latent_mean, latent_sd)
    threshold = -spread_home
    cover = float(pmf[grid > threshold].sum())
    push = float(pmf[grid == threshold].sum())
    loss = float(pmf[grid < threshold].sum())
    settled = cover + loss
    mean, sd = _moments(grid, pmf)
    return {"p_cover": cover, "p_push": push, "p_loss": loss,
            "p_cover_no_push": cover / settled if settled else None, "spread_home": float(spread_home),
            "model": NFL_KEY_MODEL, "model_status": "uncalibrated_heuristic",
            "mean": mean, "sd": sd, "latent_mean": latent_mean, "latent_sd": latent_sd}


def sim_possessions(ppp_home, ppp_away, possessions, n_sims=20000, three_rate=0.13, seed=7):
    """Naive IID possession simulation. DO NOT use its variance without calibrating (see below)."""
    r = np.random.default_rng(seed)

    def side(ppp):
        p3 = three_rate
        p2 = (ppp - 3 * p3) / 2
        p0 = 1 - p2 - p3
        if min(p0, p2, p3) < 0:
            raise ValueError("implied possession outcome probabilities are negative; check ppp")
        return r.choice([0, 2, 3], size=(n_sims, int(round(possessions))),
                        p=[p0, p2, p3]).sum(axis=1)

    return side(ppp_home), side(ppp_away)


def calibrate_sd(samples, target_sd):
    """Rescale a simulated distribution to a known empirical sd, preserving its mean.

    This step is NOT optional. An IID possession simulation treats the two teams' scores as
    independent; real games are correlated through shared pace and game state, so the naive
    margin distribution comes out far too wide.
    """
    samples = np.asarray(samples, dtype=float)
    if not np.all(np.isfinite(samples)) or samples.std() == 0:
        raise ValueError("samples must be finite and not constant")
    if not (np.isfinite(target_sd) and target_sd > 0):
        raise ValueError("target_sd must be finite and positive")
    return (samples - samples.mean()) * (target_sd / samples.std()) + samples.mean()
