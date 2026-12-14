"""Player-prop distributions (KBA 05, section 5)."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

__all__ = ["nb_params", "prop_over", "prop_over_under_push",
           "anytime_touchdown_prob", "prop_poisson_push"]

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
