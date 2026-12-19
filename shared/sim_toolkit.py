"""
sim_toolkit.py — reference implementation for KBA 05.

Self-contained. Requires numpy and scipy only. Every function here has been executed and
sanity-checked; run `python sim_toolkit.py` to re-verify (the process exits nonzero on any
failed check).

An LLM with a code sandbox can paste this file in and call these functions directly, or
reimplement any single piece from the formulas in KBA 05. Nothing here needs a database,
an API key, or network access. You supply the inputs; it returns distributions.

These are calculation helpers. For explicitly requested price math, a model-qualified
Track A verdict comes only from `track_a_evaluator.evaluate()`, which runs on this file
or the `sports_sim` package. Performance-vs-line research and independent analyst
recommendations are not gated by that verdict. Keep both copies in parity
(nfl_prediction_engine/tests/test_sim_toolkit.py checks them against each other). Lives in
shared/ because the research and price tools for both sports import it.
"""

import math

import numpy as np
from scipy import stats, optimize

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


def _finite(v):
    if isinstance(v, bool):
        return False
    try:
        return math.isfinite(float(v))
    except (TypeError, ValueError):
        return False


# ---------------------------------------------------------------------------
# 1. ODDS AND VIG
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 2. NORMAL GAME MODEL — the default for any sport with a scoring margin
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 3. NBA POSSESSION-LEVEL MONTE CARLO (+ mandatory variance calibration)
# ---------------------------------------------------------------------------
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
    sports_sim.team_ratings (opponent-adjusted, prior-centred ratings) instead; this
    standalone file does not carry the ratings fit.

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
NFL_KEY_MODEL = "nfl_key_number_v1"
NFL_NORMAL_MODEL = "normal_continuous_v1"


def nfl_spread_push_prob(spread: float) -> float:
    """Look up the pooled absolute-margin key prior; fractional lines cannot push.

    A non-key line returns zero (no table entry), not an assertion that this
    margin is impossible. For a particular home spread use p_push from
    nfl_spread_cover_prob, which allocates mass between signed margins.
    """
    if not np.isfinite(spread):
        raise ValueError("spread must be finite")
    return NFL_KEY_NUMBERS.get(int(abs(spread)), 0.0) if float(spread).is_integer() else 0.0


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


# ---------------------------------------------------------------------------
# 4. POISSON / DIXON-COLES — soccer and hockey
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 5. PLAYER PROPS
# ---------------------------------------------------------------------------
_DISCRETE = ("poisson", "negbin")
_CONTINUOUS = ("normal", "lognormal")


def anytime_touchdown_prob(expected_tds: float) -> float:
    """P(at least one TD) under an ordinary Poisson model, 1-exp(-lambda).

    This is not a zero-truncated Poisson: that conditional model excludes
    zero and would make the anytime probability one.
    """
    if not np.isfinite(expected_tds) or expected_tds < 0:
        raise ValueError("expected_tds must be finite and nonnegative")
    return float(-np.expm1(-expected_tds))


def prop_poisson_push(mean: float, line: float) -> tuple[float, float, float]:
    """Return P(X>line), P(X=line), P(X<line); fractional lines have no push."""
    if not np.isfinite(mean) or mean < 0 or not np.isfinite(line):
        raise ValueError("mean must be finite and nonnegative; line must be finite")
    over = float(stats.poisson.sf(np.floor(line), mean))
    push = float(stats.poisson.pmf(line, mean)) if float(line).is_integer() else 0.0
    under = float(stats.poisson.cdf(np.ceil(line) - 1, mean))
    return over, push, under


def nb_params(mean, var):
    """Negative binomial (n, p) from mean and variance. Requires var > mean."""
    if not (math.isfinite(mean) and math.isfinite(var)) or mean <= 0:
        raise ValueError("negative binomial needs a finite positive mean and finite variance")
    if var <= mean:
        raise ValueError("variance must exceed mean for a negative binomial; use Poisson instead")
    p = mean / var
    n = mean ** 2 / (var - mean)
    return n, p


def _check_inputs(mean, line, dist, sd):
    if dist not in _DISCRETE + _CONTINUOUS:
        raise ValueError("unknown dist")
    if not (math.isfinite(mean) and math.isfinite(line)):
        raise ValueError("mean and line must be finite")
    if dist == "poisson":
        if mean < 0:
            raise ValueError("poisson mean must be nonnegative")
        return
    if sd is None:
        raise ValueError(f"{dist} requires sd")
    if not math.isfinite(sd) or sd <= 0:
        raise ValueError("sd must be finite and positive")
    if dist == "lognormal" and mean <= 0:
        raise ValueError("lognormal mean must be positive")


def _lognormal(mean, sd):
    sigma2 = np.log(1 + (sd / mean) ** 2)
    return stats.lognorm(s=np.sqrt(sigma2), scale=np.exp(np.log(mean) - sigma2 / 2))


def _frozen(mean, dist, sd):
    if dist == "normal":
        return stats.norm(mean, sd)
    if dist == "lognormal":
        return _lognormal(mean, sd)
    if dist == "poisson":
        return stats.poisson(mean)
    return stats.nbinom(*nb_params(mean, sd ** 2))


def prop_over(mean, line, dist="normal", sd=None):
    """P(stat > line) under the model exactly as stated.

    dist: 'normal'    continuous, symmetric (high-volume yardage such as passing yards)
          'lognormal' continuous, positive right-skew (a yardage approximation that cannot
                      represent zero or negative outcomes)
          'poisson'   low counts, var = mean (goals, TDs)
          'negbin'    overdispersed counts (receptions, rebounds, strikeouts)

    Discrete families return strict P(X > line) for any line. Continuous families return
    P(Y > line) with no rounding; for a whole-number line on an integer-settled stat use
    prop_over_under_push(..., settlement="integer").
    """
    _check_inputs(mean, line, dist, sd)
    if dist in _DISCRETE:
        return float(_frozen(mean, dist, sd).sf(np.floor(line)))
    return float(_frozen(mean, dist, sd).sf(line))


def prop_over_under_push(mean, line, dist="poisson", sd=None, settlement=None):
    """Return (over, push, under) for one prop line; the three always sum to 1.

    Discrete families (poisson, negbin) settle exactly: P(X > line), P(X = line) on a
    whole line (0 otherwise), P(X < line). Any finite line is accepted.

    Continuous families must say how the stat settles; there is no default:
      settlement='integer'     the stat is reported in whole units and the continuous
                               model approximates it (Y rounds to X). Over is
                               P(Y >= floor(line) + 0.5), under is P(Y < ceil(line) - 0.5),
                               and a whole line pushes with the mass between them.
      settlement='continuous'  a genuinely continuous quantity: P(Y > line), no push.
    """
    _check_inputs(mean, line, dist, sd)
    if dist in _DISCRETE:
        if settlement not in (None, "integer"):
            raise ValueError(f"{dist} is integer-valued; settlement must be 'integer' or omitted")
        if dist == "poisson":
            return prop_poisson_push(mean, line)
        d = _frozen(mean, dist, sd)
        over = float(d.sf(np.floor(line)))
        push = float(d.pmf(line)) if float(line).is_integer() else 0.0
        under = float(d.cdf(np.ceil(line) - 1))
        return over, push, under
    d = _frozen(mean, dist, sd)
    if settlement == "integer":
        over = float(d.sf(np.floor(line) + 0.5))
        if not float(line).is_integer():
            # Half-point line: no push. Computing 1 - over - under here can leave a
            # tiny negative push from floating-point error, which Settlement rejects.
            return over, 0.0, 1.0 - over
        under = float(d.cdf(np.ceil(line) - 0.5))
        return over, max(0.0, 1 - over - under), under
    if settlement == "continuous":
        over = float(d.sf(line))
        return over, 0.0, 1 - over
    raise ValueError(f"{dist} is continuous: pass settlement='integer' (whole-unit stat, "
                     "continuity-corrected) or settlement='continuous'")


# ---------------------------------------------------------------------------
# 6. CORRELATION AND PARLAYS
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 7. STAKING
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 8. CALIBRATION
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 9. MANDATORY SANITY GATE
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# SELF-TEST
# ---------------------------------------------------------------------------
def _raises(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    fails = []

    def ck(label, cond, note=""):
        print(f"{'PASS' if cond else 'FAIL'}  {label}  {note}")
        if not cond:
            fails.append(label)

    ck("american_to_prob(-110)", abs(american_to_prob(-110) - 0.5238) < 1e-3)
    ck("hold(-110,-110) ~4.76%", abs(hold([-110, -110]) - 0.0476) < 1e-3)
    ck("devig symmetric -> 50/50", abs(devig([-110, -110])[0] - 0.5) < 1e-9)
    ck("power devig favors favorite vs multiplicative",
       devig([-300, 240], "power")[0] > devig([-300, 240], "multiplicative")[0],
       f"{devig([-300,240],'power')[0]:.4f} > {devig([-300,240],'multiplicative')[0]:.4f}")
    ck("underround market rejected without explicit flag", _raises(devig, [+450, +700, +900]))
    ck("fair complete market (+100/+100) accepted", abs(devig([100, 100])[0] - 0.5) < 1e-12)
    ck("additive devig never returns a negative probability",
       _raises(devig, [-200, -200, 10000], "additive"))
    ck("odds inside (-100, 100) rejected", _raises(american_to_prob, 50))

    g = normal_game(6.0, 225.0, "NBA")
    ck("NBA 6pt fav ML ~70%", 0.67 < g["p_home_ml"]() < 0.72, f"{g['p_home_ml']():.4f}")
    ck("cover at the number = 50%", abs(g["p_cover"](-6.0) - 0.5) < 1e-9)
    ck("margin_from_prob inverts", abs(margin_from_prob(g["p_home_ml"](), "NBA") - 6.0) < 1e-6)
    ck("explicit SD of zero rejected, not defaulted", _raises(normal_game, 0, 44, "NFL", margin_sd=0))

    proj = nba_projection(118, 110, 114, 112, 100, 98)
    ck("nba_projection total sane", 200 < proj["total"] < 250, f"{proj['total']:.1f}")
    h, a = sim_possessions(1.16, 1.12, 99)
    raw_margin_sd = (h - a).std()
    cal = calibrate_sd(h - a, EMPIRICAL_SD["NBA"]["margin_sd"])
    ck("naive IID margin sd is far too wide", raw_margin_sd > 15,
       f"{raw_margin_sd:.2f} vs empirical 11.5")
    ck("calibration fixes sd", abs(cal.std() - 11.5) < 1e-6, f"{cal.std():.4f}")
    ck("calibration materially changes probabilities",
       abs(((h - a) - 5.5 > 0).mean() - (cal - 5.5 > 0).mean()) > 0.01,
       f"{((h-a)-5.5>0).mean():.4f} -> {(cal-5.5>0).mean():.4f}")

    key = nfl_spread_cover_prob(7, -3)
    ck("key model reports moved moments", abs(key["mean"] - 5.9249) < 1e-3 and abs(key["sd"] - 12.5977) < 1e-3,
       f"mean {key['mean']:.4f} sd {key['sd']:.4f}")
    matched = nfl_spread_cover_prob(7, -3, match_moments=True)
    ck("key model moment matching", abs(matched["mean"] - 7) < 1e-7 and abs(matched["sd"] - 13.5) < 1e-7)
    ck("key model flagged uncalibrated", key["model_status"] == "uncalibrated_heuristic")

    lh, la = soccer_lambdas(1.15, 0.95, 1.00, 1.05)
    mp = market_probs_from_matrix(score_matrix(lh, la))
    ck("soccer 1X2 sums to 1", abs(mp["home"] + mp["draw"] + mp["away"] - 1) < 1e-9)
    ck("soccer draw 22-30%", 0.22 < mp["draw"] < 0.30, f"{mp['draw']:.3f}")

    ck("negbin recovers mean/sd",
       abs(stats.nbinom.mean(*nb_params(6.2, 2.6 ** 2)) - 6.2) < 1e-6
       and abs(stats.nbinom.std(*nb_params(6.2, 2.6 ** 2)) - 2.6) < 1e-6)
    ck("negbin has fatter tail than poisson",
       prop_over(6.2, 8.5, "negbin", 2.6) > prop_over(6.2, 8.5, "poisson"),
       f"{prop_over(6.2,8.5,'negbin',2.6):.4f} > {prop_over(6.2,8.5,'poisson'):.4f}")
    o, p_, u = prop_over_under_push(6.0, 6, "poisson")
    ck("push probabilities sum to 1", abs(o + p_ + u - 1) < 1e-12, f"O={o:.3f} P={p_:.3f} U={u:.3f}")
    nb_n, nb_p = nb_params(6, 9)
    ck("negbin half line keeps the mass at 7 in the over",
       abs(prop_over_under_push(6, 6.5, "negbin", sd=3)[0] - stats.nbinom.sf(6, nb_n, nb_p)) < 1e-12)
    o, p_, u = prop_over_under_push(50, 50, "normal", sd=15, settlement="integer")
    ck("integer-settled normal whole line is symmetric with push", abs(o - u) < 1e-12 and p_ > 0.02,
       f"O={o:.4f} P={p_:.4f} U={u:.4f}")
    ck("continuous family without settlement rejected", _raises(prop_over_under_push, 50, 50, "normal", 15))
    ck("lognormal < normal for right-skewed line below mean",
       prop_over(58, 49.5, "lognormal", 34) < prop_over(58, 49.5, "normal", 34))

    ck("independent copula ~ product",
       abs(correlated_parlay([0.55, 0.55], corr=0.0) - 0.3025) < 0.01)
    ck("positive correlation raises joint", correlated_parlay([0.55, 0.55], corr=0.35) > 0.34)
    ck("negative correlation lowers joint", correlated_parlay([0.55, 0.55], corr=-0.35) < 0.27)
    ck("non-unit-diagonal correlation matrix rejected",
       _raises(correlated_parlay, [0.8, 0.8], corr_matrix=np.eye(2) * 4))

    ck("kelly zero at fair odds", kelly(0.5238, -110, 1.0, 1.0) < 1e-3)
    ck("full kelly 55% at -110 ~5.5%", 0.05 < kelly(0.55, -110, 1.0, 1.0) < 0.06)
    ck("quarter kelly respects cap", kelly(0.60, -110) == 0.02)
    ck("no bet on negative edge", kelly(0.48, -110) == 0.0)
    ck("kelly rejects probability above 1", _raises(kelly, 2, -110))
    ck("push-aware EV counts pushes as refunds",
       abs(ev_with_push(0.48, 0.10, 0.42, -110) - (0.48 * 100 / 110 - 0.42)) < 1e-12)
    ck("2pp edge over fair can still lose at -110", ev_per_unit(0.52, -110) < 0,
       f"{ev_per_unit(0.52, -110):+.5f}")

    rng = np.random.default_rng(1)
    pt = rng.uniform(0.3, 0.8, 4000)
    y = (rng.uniform(size=4000) < pt).astype(int)
    ck("Brier: calibrated beats overconfident",
       brier(pt, y) < brier(np.clip(0.5 + (pt - 0.5) * 1.8, 0.01, 0.99), y))
    ck("Brier rejects misaligned shapes", _raises(brier, [[0.9], [0.1]], [1, 0]))
    ck("calibration table buckets align on calibrated data",
       max(abs(r["gap"]) for r in calibration_table(pt, y)) < 0.05)
    ck("shrinkage pulls toward market", abs(shrink_to_market(0.62, 0.55, 0.3) - 0.571) < 1e-3)
    ck("shrink weight above 1 rejected", _raises(shrink_to_market, 0.8, 0.5, 2))
    ck("2% edge needs >2000 bets", bets_needed(0.02) > 2000, f"{bets_needed(0.02):,}")

    fin, dd = drawdown_sim(0.545)
    ck("winning bettor still sees large drawdowns", np.median(dd) > 10,
       f"median max DD {np.median(dd):.1f}u on mean profit {fin.mean():.1f}u")
    ck("drawdown counts from the opening bankroll", drawdown_sim(0, n_bets=3, n_sims=2)[1].tolist() == [3, 3])

    ck("anchor check flags divergence",
       not market_anchor_check(14.0, 240.0, -3.5, 222.0)["passed"])
    ck("anchor check passes when aligned",
       market_anchor_check(6.2, 224.0, -5.5, 223.0)["passed"])
    ck("anchor check rejects NaN instead of passing",
       _raises(market_anchor_check, float("nan"), float("nan"), -3, 44))

    print("\n" + "=" * 60)
    print("ALL CHECKS PASSED" if not fails else f"FAILURES: {fails}")
    raise SystemExit(1 if fails else 0)
