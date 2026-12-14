"""Pytest suite for the refactored sports_sim toolkit (KBA 05).

Covers:

1. Devigging (-110/-110 and -300/+240; power vs multiplicative; fair and underround markets).
2. Normal-model margin and total cover probabilities at sd 13.5 / 10.5.
3. Lognormal, normal and negative-binomial prop over/under/push settlement.
4. The market anchor helper's arithmetic (tests that pass margin_tol=8.0 exercise the
   parameter; the KBA 09 policy tolerances are enforced by track_a_evaluator).
5. Shrinkage, EV and Kelly, including push-aware settlement.
6. Input validation, copula validation, calibration diagnostics and key-number moments.

Expected values are closed-form or computed independently of the implementation
(scipy distributions, direct sums), asserted with tight tolerances. The October 6
review counterexamples are pinned in TestReviewCounterexamples.
"""

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from sports_sim import (
    NFL_KEY_NUMBERS,
    nfl_projection,
    nfl_spread_cover_prob,
    nfl_spread_push_prob,
    anytime_touchdown_prob,
    prop_poisson_push,
    american_to_prob,
    bets_needed,
    brier,
    calibration_table,
    correlated_parlay,
    devig,
    drawdown_sim,
    ev_per_unit,
    ev_with_push,
    hold,
    kelly,
    kelly_with_push,
    log_loss,
    margin_from_prob,
    market_anchor_check,
    nb_params,
    normal_game,
    overround,
    prop_over,
    prop_over_under_push,
    shrink_to_market,
)

ROOT = Path(__file__).resolve().parents[1]

# --------------------------------------------------------------------------- #
# 1. Devigging
# --------------------------------------------------------------------------- #

class TestDevig:
    def test_implied_probabilities_known(self):
        assert american_to_prob(-110) == pytest.approx(110 / 210, abs=1e-9)
        assert american_to_prob(-300) == pytest.approx(0.75, abs=1e-9)
        assert american_to_prob(240) == pytest.approx(100 / 340, abs=1e-9)

    def test_hold_symmetric_110(self):
        # Two -110 sides carry the standard ~4.76% hold.
        assert hold([-110, -110]) == pytest.approx(0.047619, abs=1e-5)

    def test_symmetric_market_devigs_to_fifty_fifty(self):
        for method in ("power", "multiplicative", "additive"):
            p = devig([-110, -110], method)
            assert p[0] == pytest.approx(0.5, abs=1e-9)
            assert p[1] == pytest.approx(0.5, abs=1e-9)

    def test_multiplicative_300_240(self):
        p = devig([-300, 240], "multiplicative")
        assert p.sum() == pytest.approx(1.0, abs=1e-12)
        # 0.75 / (0.75 + 0.294117...) = 0.718405
        assert p[0] == pytest.approx(0.718405, abs=1e-4)
        assert p[1] == pytest.approx(0.281595, abs=1e-4)

    def test_power_vs_multiplicative_300_240(self):
        power = devig([-300, 240], "power")
        mult = devig([-300, 240], "multiplicative")
        # Power devig shifts more of the vig onto the favorite than multiplicative.
        assert power[0] > mult[0]
        assert power.sum() == pytest.approx(1.0, abs=1e-9)
        # Solving 0.75**k + 0.294117**k == 1 gives k ~= 1.079, favorite ~= 0.7331.
        assert power[0] == pytest.approx(0.7331, abs=2e-3)

    def test_incomplete_market_raises(self):
        # Three longshots whose raw probabilities sum to < 1: cannot be devigged.
        with pytest.raises(ValueError):
            devig([450, 700, 900])

    def test_unknown_method_raises(self):
        with pytest.raises(ValueError):
            devig([-110, -110], "nonsense")


# --------------------------------------------------------------------------- #
# 2. Normal margin / total cover probabilities at sd 13.5 and 10.5
# --------------------------------------------------------------------------- #

class TestNormalGame:
    def test_default_nfl_sds(self):
        g = normal_game(0.0, 44.0, "NFL")
        assert g["margin_sd"] == 13.5
        assert g["total_sd"] == 10.5

    def test_explicit_sds_override(self):
        g = normal_game(0.0, 44.0, "NFL", margin_sd=13.5, total_sd=10.5)
        assert g["margin_sd"] == 13.5
        assert g["total_sd"] == 10.5

    def test_pick_em_is_fifty_fifty(self):
        g = normal_game(0.0, 44.0, "NFL")
        assert g["p_home_ml"]() == pytest.approx(0.5, abs=1e-9)
        assert g["p_cover"](0.0) == pytest.approx(0.5, abs=1e-9)
        assert g["p_over"](44.0) == pytest.approx(0.5, abs=1e-9)

    def test_three_point_favorite_moneyline(self):
        g = normal_game(3.0, 44.0, "NFL")
        # 1 - Phi(0; 3, 13.5) = Phi(3 / 13.5)
        expected = float(stats.norm.cdf(3.0 / 13.5))
        assert g["p_home_ml"]() == pytest.approx(expected, abs=1e-9)
        assert g["p_home_ml"]() == pytest.approx(0.58793, abs=1e-4)

    def test_cover_sign_convention(self):
        # Home projected +3 and laying exactly 3 => cover is a coin flip.
        g = normal_game(3.0, 44.0, "NFL")
        assert g["p_cover"](-3.0) == pytest.approx(0.5, abs=1e-9)
        # Laying only 2.5 with a +3 projection tips the cover slightly over 50%.
        assert g["p_cover"](-2.5) == pytest.approx(float(stats.norm.cdf(0.5 / 13.5)), abs=1e-9)
        assert g["p_cover"](-2.5) == pytest.approx(0.51477, abs=1e-4)

    def test_total_over_probability(self):
        g = normal_game(0.0, 44.0, "NFL")
        # 1 - Phi(37.5; 44, 10.5) = Phi(6.5 / 10.5)
        assert g["p_over"](37.5) == pytest.approx(float(stats.norm.cdf(6.5 / 10.5)), abs=1e-9)
        assert g["p_over"](37.5) == pytest.approx(0.73209, abs=1e-4)

    def test_margin_from_prob_inverts_moneyline(self):
        g = normal_game(3.0, 44.0, "NFL")
        assert margin_from_prob(g["p_home_ml"](), "NFL") == pytest.approx(3.0, abs=1e-6)


# --------------------------------------------------------------------------- #
# 3. Lognormal and negative-binomial props (over / under / push)
# --------------------------------------------------------------------------- #

class TestLognormalProps:
    def test_lognormal_over_probability(self):
        # mean 58, line 49.5, sd 34 -> P(over) ~= 0.5079
        p = prop_over(58, 49.5, "lognormal", sd=34)
        sigma2 = math.log(1 + (34 / 58) ** 2)
        mu = math.log(58) - sigma2 / 2
        expected = float(1 - stats.lognorm.cdf(49.5, s=math.sqrt(sigma2), scale=math.exp(mu)))
        assert p == pytest.approx(expected, abs=1e-9)
        assert p == pytest.approx(0.5079, abs=2e-3)

    def test_lognormal_below_normal_for_line_under_mean(self):
        # Right-skew pulls mass below the mean, so a sub-mean line is less likely to go over.
        assert prop_over(58, 49.5, "lognormal", 34) < prop_over(58, 49.5, "normal", 34)

    def test_continuous_family_requires_explicit_settlement(self):
        with pytest.raises(ValueError):
            prop_over_under_push(50, 50, "lognormal", sd=15)
        with pytest.raises(ValueError):
            prop_over_under_push(50, 50, "normal", sd=15, settlement="rounded")

    def test_lognormal_genuinely_continuous_has_no_push(self):
        d = TestLognormalProps._lognorm(50, 15)
        over, push, under = prop_over_under_push(50, 50, "lognormal", sd=15, settlement="continuous")
        assert push == 0.0
        assert over == pytest.approx(float(d.sf(50)), abs=1e-12)
        assert over + push + under == pytest.approx(1.0, abs=1e-12)

    def test_lognormal_integer_settlement_uses_both_boundaries(self):
        d = TestLognormalProps._lognorm(50, 15)
        over, push, under = prop_over_under_push(50, 50, "lognormal", sd=15, settlement="integer")
        assert over == pytest.approx(float(d.sf(50.5)), abs=1e-12)
        assert under == pytest.approx(float(d.cdf(49.5)), abs=1e-12)
        assert push == pytest.approx(float(d.cdf(50.5) - d.cdf(49.5)), abs=1e-12)

    @staticmethod
    def _lognorm(mean, sd):
        s2 = math.log(1 + (sd / mean) ** 2)
        return stats.lognorm(s=math.sqrt(s2), scale=math.exp(math.log(mean) - s2 / 2))


class TestNormalProps:
    def test_integer_settled_whole_line_is_symmetric_with_push(self):
        # Review counterexample: the old path returned 48.67 / 0 / 51.33.
        over, push, under = prop_over_under_push(50, 50, "normal", sd=15, settlement="integer")
        assert over == pytest.approx(0.486704, abs=1e-6)
        assert push == pytest.approx(0.026591, abs=1e-6)
        assert under == pytest.approx(0.486704, abs=1e-6)

    def test_continuous_whole_line_is_fifty_fifty(self):
        assert prop_over_under_push(50, 50, "normal", sd=15, settlement="continuous") == pytest.approx((0.5, 0, 0.5))

    @pytest.mark.parametrize("line", [49.5, 50.5, 49.25])
    def test_integer_settled_fractional_line_has_no_push(self, line):
        over, push, under = prop_over_under_push(50, line, "normal", sd=15, settlement="integer")
        assert push == pytest.approx(0, abs=1e-12)
        assert over == pytest.approx(float(stats.norm.sf(math.floor(line) + 0.5, 50, 15)))

    @pytest.mark.parametrize("kwargs", [dict(sd=0), dict(sd=-1), dict(sd=float("nan"))])
    def test_invalid_sd(self, kwargs):
        with pytest.raises(ValueError):
            prop_over(50, 49.5, "normal", **kwargs)

    def test_lognormal_requires_sd(self):
        with pytest.raises(ValueError):
            prop_over(58, 49.5, "lognormal")


class TestNegativeBinomialProps:
    def test_nb_params_recovers_mean_and_sd(self):
        n, p = nb_params(6.2, 2.6 ** 2)
        assert float(stats.nbinom.mean(n, p)) == pytest.approx(6.2, abs=1e-9)
        assert float(stats.nbinom.std(n, p)) == pytest.approx(2.6, abs=1e-9)

    def test_nb_requires_overdispersion(self):
        # var <= mean is invalid for a negative binomial.
        with pytest.raises(ValueError):
            nb_params(6.0, 4.0)
        with pytest.raises(ValueError):
            prop_over(6.0, 8.5, "negbin", sd=2.0)  # var = 4 <= mean 6

    def test_negbin_over_under_push_sums_to_one(self):
        over, push, under = prop_over_under_push(6, 6, "negbin", sd=3.0)
        n, p = nb_params(6, 3.0 ** 2)
        assert push == pytest.approx(float(stats.nbinom.pmf(6, n, p)), abs=1e-12)
        assert push > 0.0
        assert over + push + under == pytest.approx(1.0, abs=1e-12)

    def test_negbin_has_fatter_tail_than_poisson(self):
        assert prop_over(6.2, 8.5, "negbin", 2.6) > prop_over(6.2, 8.5, "poisson")

    def test_negbin_half_line_keeps_mass_at_seven_in_the_over(self):
        # Review counterexample: the old path moved P(X=7) = 11.2153% into the under.
        n, p = nb_params(6, 9)
        over, push, under = prop_over_under_push(6, 6.5, "negbin", sd=3)
        assert over == pytest.approx(float(sum(stats.nbinom.pmf(k, n, p) for k in range(7, 400))), abs=1e-10)
        assert over == pytest.approx(0.391490, abs=1e-6)
        assert push == 0
        assert under == pytest.approx(float(sum(stats.nbinom.pmf(k, n, p) for k in range(0, 7))), abs=1e-12)

    @pytest.mark.parametrize("line", [0, 2, 5.5, 6, 6.25, 9])
    def test_negbin_strict_settlement_matches_pmf_sums(self, line):
        n, p = nb_params(6, 9)
        over, push, under = prop_over_under_push(6, line, "negbin", sd=3)
        ks = np.arange(0, 400)
        pmf = stats.nbinom.pmf(ks, n, p)
        assert over == pytest.approx(float(pmf[ks > line].sum()), abs=1e-10)
        assert push == pytest.approx(float(pmf[ks == line].sum()), abs=1e-12)
        assert under == pytest.approx(float(pmf[ks < line].sum()), abs=1e-12)

    def test_discrete_rejects_continuous_settlement(self):
        with pytest.raises(ValueError):
            prop_over_under_push(6, 6, "negbin", sd=3, settlement="continuous")

    def test_poisson_push_matches_pmf(self):
        over, push, under = prop_over_under_push(6, 6, "poisson")
        assert push == pytest.approx(float(stats.poisson.pmf(6, 6)), abs=1e-12)
        assert push == pytest.approx(0.16062, abs=1e-4)
        assert over + push + under == pytest.approx(1.0, abs=1e-12)


# --------------------------------------------------------------------------- #
# 4. Market anchor check (flag margin disagreements > 8.0)
# --------------------------------------------------------------------------- #

class TestMarketAnchorCheck:
    def test_sign_convention(self):
        # market_spread_home = -3.5 implies a market margin of +3.5.
        res = market_anchor_check(3.5, 44.0, -3.5, 44.0)
        assert res["margin_diff"] == pytest.approx(0.0, abs=1e-9)

    def test_flags_large_margin_disagreement(self):
        res = market_anchor_check(14.0, 44.0, -3.5, 44.0, margin_tol=8.0, total_tol=3.0)
        assert res["margin_diff"] == pytest.approx(10.5, abs=1e-9)
        assert res["passed"] is False
        assert any("margin" in f for f in res["flags"])

    def test_passes_within_tolerance(self):
        res = market_anchor_check(7.0, 44.0, -3.5, 44.0, margin_tol=8.0, total_tol=3.0)
        assert res["margin_diff"] == pytest.approx(3.5, abs=1e-9)
        assert res["passed"] is True
        assert res["flags"] == []

    def test_boundary_is_not_flagged(self):
        # dm exactly 8.0 is not > 8.0, so it must not flag.
        res = market_anchor_check(11.5, 44.0, -3.5, 44.0, margin_tol=8.0, total_tol=3.0)
        assert res["margin_diff"] == pytest.approx(8.0, abs=1e-9)
        assert res["passed"] is True


# --------------------------------------------------------------------------- #
# 5. Shrinkage at w = 0.25
# --------------------------------------------------------------------------- #

class TestShrinkage:
    def test_shrink_quarter_weight(self):
        # 0.25 * 0.60 + 0.75 * 0.52 = 0.54
        assert shrink_to_market(0.60, 0.52, w=0.25) == pytest.approx(0.54, abs=1e-12)

    def test_shrink_quarter_weight_other_values(self):
        # 0.25 * 0.62 + 0.75 * 0.55 = 0.5675
        assert shrink_to_market(0.62, 0.55, w=0.25) == pytest.approx(0.5675, abs=1e-12)

    def test_shrink_endpoints(self):
        assert shrink_to_market(0.62, 0.55, w=0.0) == pytest.approx(0.55, abs=1e-12)
        assert shrink_to_market(0.62, 0.55, w=1.0) == pytest.approx(0.62, abs=1e-12)


class TestNFLProjection:
    def test_league_baseline_and_hfa(self):
        p = nfl_projection(-0.037, -0.042, -0.037, -0.042)
        assert p["points_home"] == pytest.approx(22.85)
        assert p["points_away"] == pytest.approx(21.15)
        assert p["margin"] == pytest.approx(1.7)
        assert p["total"] == pytest.approx(44)

    def test_weighted_deviations_and_defensive_sign(self):
        p = nfl_projection(0.1, -0.1, -0.2, 0.05, league_epa_off=0,
                           league_epa_def=0, w_off=0.25, w_def=0.15, hfa=2)
        assert p["points_home"] == pytest.approx(24.95)
        assert p["points_away"] == pytest.approx(17.1)
        assert p["margin"] == pytest.approx(7.85)
        assert p["total"] == pytest.approx(42.05)

    def test_zero_weights_pace_and_neutral_venue(self):
        p = nfl_projection(0.1, -0.1, -0.2, 0.05, plays_home=66, plays_away=54,
                           w_off=0, w_def=0, hfa=0)
        assert p["points_home"] == pytest.approx(24.2)
        assert p["points_away"] == pytest.approx(19.8)
        assert p["total"] == pytest.approx(44)

    @pytest.mark.parametrize("kwargs", [{"w_off": -0.1}, {"w_def": 1.1},
        {"plays_home": 0}, {"hfa": float("nan")}, {"league_ppg": -1}])
    def test_invalid_inputs(self, kwargs):
        with pytest.raises(ValueError):
            nfl_projection(0, 0, 0, 0, **kwargs)


class TestNFLKeyNumbers:
    @pytest.mark.parametrize("key,rate", [(3, .15), (7, .095), (6, .06),
                                        (10, .055), (4, .048), (14, .046)])
    def test_absolute_prior_and_signed_model_mass(self, key, rate):
        assert NFL_KEY_NUMBERS[key] == rate
        assert nfl_spread_push_prob(-key) == rate
        assert nfl_spread_push_prob(key) == rate
        assert nfl_spread_push_prob(-key - .5) == 0
        assert nfl_spread_cover_prob(0, -key)["p_push"] == pytest.approx(rate / 2)

    @pytest.mark.parametrize("mean", [-20, -7, 0, 3, 14, 30])
    @pytest.mark.parametrize("spread", [-14, -7.5, -7, -6.5, -3, -2.5, 0, 3, 7])
    def test_probability_conservation_and_symmetry(self, mean, spread):
        p = nfl_spread_cover_prob(mean, spread)
        assert all(0 <= p[k] <= 1 for k in ("p_cover", "p_push", "p_loss"))
        assert p["p_cover"] + p["p_push"] + p["p_loss"] == pytest.approx(1)
        reverse = nfl_spread_cover_prob(-mean, -spread)
        assert p["p_cover"] == pytest.approx(reverse["p_loss"])
        assert p["p_push"] == pytest.approx(reverse["p_push"])
        assert p["p_cover_no_push"] == pytest.approx(p["p_cover"] / (p["p_cover"] + p["p_loss"]))

    @pytest.mark.parametrize("key", [3, 7])
    def test_crossing_key_moves_exact_push_mass(self, key):
        whole = nfl_spread_cover_prob(5, -key)
        easier = nfl_spread_cover_prob(5, -key + .5)
        harder = nfl_spread_cover_prob(5, -key - .5)
        assert easier["p_cover"] - harder["p_cover"] == pytest.approx(whole["p_push"])
        assert whole["p_cover"] == pytest.approx(harder["p_cover"])
        assert easier["p_push"] == harder["p_push"] == 0

    def test_non_key_integer_can_push(self):
        assert nfl_spread_push_prob(5) == 0
        assert nfl_spread_cover_prob(5, -5)["p_push"] > 0

    def test_continuous_opt_out(self):
        p = nfl_spread_cover_prob(3, -2.5, key_adjust=False)
        assert p["p_cover"] == pytest.approx(stats.norm.cdf(.5 / 13.5))
        assert p["p_push"] == 0

    @pytest.mark.parametrize("args", [(0, 0, 0), (0, 0, -1),
        (float("nan"), 0, 13.5), (0, float("inf"), 13.5)])
    def test_invalid_inputs(self, args):
        with pytest.raises(ValueError):
            nfl_spread_cover_prob(*args)


class TestNFLPoissonProps:
    @pytest.mark.parametrize("mean", [0, 1e-12, .5, 2, 100])
    def test_anytime_probability(self, mean):
        assert anytime_touchdown_prob(mean) == pytest.approx(-math.expm1(-mean))
        assert anytime_touchdown_prob(mean) == pytest.approx(prop_poisson_push(mean, .5)[0])

    @pytest.mark.parametrize("line", [-1, 0, .5, 1, 1.25, 1.5, 2, 2.5])
    def test_strict_over_under_and_push(self, line):
        over, push, under = prop_poisson_push(1.2, line)
        assert over == pytest.approx(stats.poisson.sf(math.floor(line), 1.2))
        assert push == pytest.approx(stats.poisson.pmf(line, 1.2) if float(line).is_integer() else 0)
        assert under == pytest.approx(stats.poisson.cdf(math.ceil(line) - 1, 1.2))
        assert over + push + under == pytest.approx(1)
        assert prop_over_under_push(1.2, line) == pytest.approx((over, push, under))

    def test_zero_mean(self):
        assert prop_poisson_push(0, 0) == (0, 1, 0)
        assert prop_poisson_push(0, .5) == (0, 0, 1)

    @pytest.mark.parametrize("mean", [-1, float("nan"), float("inf")])
    def test_invalid_means(self, mean):
        with pytest.raises(ValueError):
            anytime_touchdown_prob(mean)
        with pytest.raises(ValueError):
            prop_poisson_push(mean, 1)


class TestKeyNumberMoments:
    @staticmethod
    def _pmf(mean, sd=13.5, **kw):
        """Independent reconstruction: the push mass of every integer spread is P(margin = m)."""
        grid = np.arange(-160, 161)
        masses = np.array([nfl_spread_cover_prob(mean, -int(m), sd, **kw)["p_push"] for m in grid])
        mu = float(grid @ masses)
        return masses.sum(), mu, float(np.sqrt(((grid - mu) ** 2) @ masses))

    @pytest.mark.parametrize("mean,exp_mean,exp_sd", [(7, 5.9249, 12.5977), (0, 0.0, 12.3323)])
    def test_latent_inputs_report_actual_moments(self, mean, exp_mean, exp_sd):
        total, mu, sd = self._pmf(mean)
        assert total == pytest.approx(1, abs=1e-12)
        assert mu == pytest.approx(exp_mean, abs=1e-4) and sd == pytest.approx(exp_sd, abs=1e-4)
        r = nfl_spread_cover_prob(mean, -3)
        assert r["mean"] == pytest.approx(mu, abs=1e-9) and r["sd"] == pytest.approx(sd, abs=1e-9)
        assert r["latent_mean"] == mean and r["latent_sd"] == 13.5
        assert r["model"] == "nfl_key_number_v1" and r["model_status"] == "uncalibrated_heuristic"

    @pytest.mark.parametrize("mean,sd", [(7, 13.5), (0, 13.5), (-3, 12), (14, 15)])
    def test_match_moments_prices_the_requested_mean_and_sd(self, mean, sd):
        _, mu, s = self._pmf(mean, sd, match_moments=True)
        assert mu == pytest.approx(mean, abs=1e-7) and s == pytest.approx(sd, abs=1e-7)

    def test_match_moments_preserves_coherence(self):
        p = nfl_spread_cover_prob(5, -3, match_moments=True)
        q = nfl_spread_cover_prob(-5, 3, match_moments=True)
        assert p["p_cover"] == pytest.approx(q["p_loss"], abs=1e-9)
        easier = nfl_spread_cover_prob(5, -2.5, match_moments=True)
        harder = nfl_spread_cover_prob(5, -3.5, match_moments=True)
        assert easier["p_cover"] - harder["p_cover"] == pytest.approx(p["p_push"], abs=1e-9)

    def test_result_records_the_priced_spread(self):
        assert nfl_spread_cover_prob(3, -2.5)["spread_home"] == -2.5
        assert nfl_spread_cover_prob(3, -2.5, key_adjust=False)["spread_home"] == -2.5


class TestReviewCounterexamples:
    """Each October 6 review probe, pinned so it cannot silently return."""

    def test_two_point_edge_can_lose_at_minus_110(self):
        assert devig([-110, -110])[0] == pytest.approx(0.5)
        assert ev_per_unit(0.52, -110) == pytest.approx(-0.0072727, abs=1e-6)

    def test_push_aware_ev_and_kelly(self):
        win, push, loss = 0.48, 0.10, 0.42
        assert ev_with_push(win, push, loss, -110) == pytest.approx(win * 100 / 110 - loss, abs=1e-12)
        assert ev_with_push(win, push, loss, -110) == pytest.approx(0.0163636, abs=1e-6)
        assert ev_per_unit(win, -110) == pytest.approx(-0.0836364, abs=1e-6)  # binary misuse, documented
        assert kelly_with_push(win, push, loss, -110) == kelly(win / (win + loss), -110)
        with pytest.raises(ValueError):
            ev_with_push(0.5, 0.1, 0.5, -110)

    def test_nan_anchor_is_an_error_not_a_pass(self):
        with pytest.raises(ValueError):
            market_anchor_check(float("nan"), float("nan"), -3, 44)
        with pytest.raises(ValueError):
            market_anchor_check(3, 44, -3, 44, margin_tol=0)

    @pytest.mark.parametrize("call", [
        lambda: shrink_to_market(0.8, 0.5, 2),
        lambda: shrink_to_market(float("nan"), 0.5, 0.25),
        lambda: kelly(2, -110),
        lambda: kelly(0.55, -110, fraction=0),
        lambda: kelly(0.55, 50),
        lambda: normal_game(0, 44, "NFL", margin_sd=0),
        lambda: margin_from_prob(1.0, "NFL"),
        lambda: american_to_prob(float("inf")),
        lambda: ev_per_unit(1.2, -110),
        lambda: bets_needed(0),
    ])
    def test_invalid_inputs_raise(self, call):
        with pytest.raises(ValueError):
            call()

    def test_fair_complete_market_and_underround(self):
        assert devig([100, 100]).tolist() == pytest.approx([0.5, 0.5])
        with pytest.raises(ValueError):
            devig([450, 700, 900])
        fair = devig([105, 105], allow_underround=True)
        assert fair.tolist() == pytest.approx([0.5, 0.5])

    def test_additive_devig_cannot_return_a_negative_probability(self):
        with pytest.raises(ValueError):
            devig([-200, -200, 10000], "additive")

    def test_overround_alias(self):
        assert overround([-110, -110]) == hold([-110, -110]) == pytest.approx(0.0476190, abs=1e-6)

    def test_non_unit_diagonal_copula_is_rejected(self):
        with pytest.raises(ValueError):
            correlated_parlay([0.8, 0.8], corr_matrix=np.eye(2) * 4)

    def test_drawdown_counts_from_opening_bankroll(self):
        _, dd = drawdown_sim(0, n_bets=3, n_sims=2)
        assert dd.tolist() == [3, 3]

    def test_brier_refuses_broadcast_shapes(self):
        with pytest.raises(ValueError):
            brier([[0.9], [0.1]], [1, 0])
        assert brier([0.9, 0.1], [1, 0]) == pytest.approx(0.01)


class TestCopulaValidation:
    @pytest.mark.parametrize("matrix", [
        [[1, 0.5], [0.2, 1]],                       # asymmetric
        [[1, 1.2], [1.2, 1]],                       # entry outside [-1, 1]
        [[1, 0.9, 0.9], [0.9, 1, -0.9], [0.9, -0.9, 1]],  # not PSD
        [[1, 0], [0, 1], [0, 0]],                   # wrong shape
    ])
    def test_invalid_matrices(self, matrix):
        k = len(matrix[0])
        with pytest.raises(ValueError):
            correlated_parlay([0.6] * k, corr_matrix=matrix)

    def test_invalid_probabilities_and_sims(self):
        for probs in ([0.6], [0.6, 1.0], [0.6, float("nan")]):
            with pytest.raises(ValueError):
                correlated_parlay(probs)
        with pytest.raises(ValueError):
            correlated_parlay([0.6, 0.6], n_sims=100)

    def test_details_recover_marginals_and_report_mc_error(self):
        d = correlated_parlay([0.8, 0.6], corr=0.3, return_details=True)
        assert d["marginals_recovered"] == pytest.approx([0.8, 0.6], abs=0.005)
        assert 0 < d["mc_se"] < 0.002
        assert d["joint"] > 0.8 * 0.6

    def test_perfect_correlation_is_allowed(self):
        assert correlated_parlay([0.7, 0.6], corr=1.0) == pytest.approx(0.6, abs=0.005)


class TestScoringValidation:
    def test_outcomes_must_be_binary(self):
        with pytest.raises(ValueError):
            brier([0.6, 0.4], [1, 0.5])  # a push is not an outcome
        with pytest.raises(ValueError):
            log_loss([0.6, 1.2], [1, 0])
        with pytest.raises(ValueError):
            calibration_table([0.6], [1, 0])


def test_standalone_self_test_exits_zero():
    run = subprocess.run([sys.executable, str(ROOT.parent / "shared" / "sim_toolkit.py")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-2000:]
    assert "ALL CHECKS PASSED" in run.stdout


def test_package_and_standalone_nfl_parity():
    import sim_toolkit as standalone
    assert standalone.NFL_KEY_NUMBERS == NFL_KEY_NUMBERS
    args = (.12, -.06, -.02, .04)
    assert standalone.nfl_projection(*args) == nfl_projection(*args)
    for mean, spread in [(0, -3), (3, -3.5), (7, 7), (-10, -6.5)]:
        assert standalone.nfl_spread_cover_prob(mean, spread) == nfl_spread_cover_prob(mean, spread)
        assert (standalone.nfl_spread_cover_prob(mean, spread, match_moments=True)
                == nfl_spread_cover_prob(mean, spread, match_moments=True))
        assert standalone.nfl_spread_push_prob(spread) == nfl_spread_push_prob(spread)
    assert standalone.anytime_touchdown_prob(.7) == anytime_touchdown_prob(.7)
    for line in (0, .5, 1, 1.25, 2):
        assert standalone.prop_poisson_push(1.2, line) == prop_poisson_push(1.2, line)
        assert standalone.prop_over_under_push(1.2, line) == prop_over_under_push(1.2, line)


def test_package_and_standalone_shared_parity():
    import sim_toolkit as standalone
    import sports_sim
    cases = [
        ("devig", ([-300, 240],), {}), ("devig", ([100, 100],), {}),
        ("devig", ([105, 105],), {"allow_underround": True}),
        ("overround", ([-110, -105],), {}), ("ev_per_unit", (0.55, -110), {}),
        ("ev_with_push", (0.48, 0.1, 0.42, -110), {}), ("kelly", (0.56, -105), {}),
        ("kelly_with_push", (0.48, 0.1, 0.42, -110), {}), ("shrink_to_market", (0.6, 0.52, 0.25), {}),
        ("market_anchor_check", (6.2, 224.0, -5.5, 223.0), {}),
        ("prop_over", (58, 49.5, "lognormal", 34), {}), ("prop_over", (6.2, 8.5, "negbin", 2.6), {}),
        ("prop_over_under_push", (50, 50, "normal", 15), {"settlement": "integer"}),
        ("prop_over_under_push", (6, 6.5, "negbin", 3), {}),
        ("correlated_parlay", ([0.55, 0.6],), {"corr": 0.35, "return_details": True}),
        ("brier", ([0.9, 0.2, 0.6], [1, 0, 1]), {}), ("log_loss", ([0.9, 0.2], [1, 0]), {}),
        ("bets_needed", (0.03,), {}),
    ]
    for name, args, kwargs in cases:
        a, b = getattr(sports_sim, name)(*args, **kwargs), getattr(standalone, name)(*args, **kwargs)
        if isinstance(a, np.ndarray):
            assert a.tolist() == b.tolist(), name
        else:
            assert a == b, name
    (fa, da), (fb, db) = (m.drawdown_sim(0.54, n_bets=50, n_sims=20) for m in (sports_sim, standalone))
    assert np.array_equal(fa, fb) and np.array_equal(da, db)
    assert (sports_sim.normal_game(3, 44, "NFL")["p_cover"](-2.5)
            == standalone.normal_game(3, 44, "NFL")["p_cover"](-2.5))


def test_continuous_integer_settlement_half_point_has_no_negative_push():
    """Regression (2026-10-19): lognormal at a .5 line returned push -1.1e-16."""
    import sports_sim as ss
    import sim_toolkit as st
    for mod in (ss, st):
        over, push, under = mod.prop_over_under_push(43.1, 37.5, "lognormal", 23.7, settlement="integer")
        assert push == 0.0 and over >= 0 and under >= 0 and abs(over + push + under - 1) < 1e-12
        over, push, under = mod.prop_over_under_push(43.1, 38.0, "lognormal", 23.7, settlement="integer")
        assert push > 0 and abs(over + push + under - 1) < 1e-12
