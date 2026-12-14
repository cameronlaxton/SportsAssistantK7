"""Offline fixtures for the Track A decision boundary (synthetic numbers, no real games)."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest
from scipy import stats

try:  # the NFL engine's package when it is on the path, else the shared standalone copy
    import sports_sim as ss
except ImportError:
    import sim_toolkit as ss
from track_a_evaluator import (LOG_COLUMNS, CriticalInput, Evidence, GameProjection, MarketLines, ModelResult,
                               Policy, Quote, Scenario, Settlement, DisagreementReview,
                               evaluate, prop_model, spread_model, total_model)

NOW = datetime(2026, 10, 11, 15, 0, tzinfo=timezone.utc)


def ev(ref="captured source", kind="observed", minutes=10):
    return Evidence(ref, kind, NOW - timedelta(minutes=minutes))


CRITICAL = (CriticalInput("HOME starting QB", "confirmed", "QB1 listed active", ev("team report", minutes=300)),
            CriticalInput("AWAY starting QB", "confirmed", "QB1 listed active", ev("team report", minutes=300)))
INPUTS = (ev("team_profiles/2026/home.json"), ev("league_ppg prior", "assumption"))


def projection(margin=3.5, total=46.4, **kw):
    return GameProjection(**dict(dict(home="HOME", away="AWAY", margin=margin, total=total, venue="home",
                                      hfa=1.7, sample_window="2026 Weeks 1-4", opponent_adjusted=True,
                                      strength_prior="2025 opponent-adjusted EPA, regressed"), **kw))


LINES = MarketLines(spread_home=-3.0, total=44.5, evidence=ev("book screen", minutes=5))


def total_quote(odds=-110, other=-110, line=44.5, kind="observed", minutes=5):
    return Quote("2026_05_AWAY_HOME", "total", f"Over {line}", line, odds, other, "BookA",
                 ev("book screen", kind, minutes))


def bet_case(**overrides):
    """A total that clears every gate: projected 46.4 vs 44.5, -110/-110, w = 0.35."""
    args = dict(quote=total_quote(),
                model=total_model(46.4, line=44.5, side="over", inputs=INPUTS, method="normal total"),
                critical_inputs=CRITICAL, projection=projection(), market_lines=LINES, shrink_weight=0.35,
                market_gap_explanation="market has not moved on the confirmed OL return", now=NOW)
    args.update(overrides)
    return evaluate(args.pop("quote"), args.pop("model"), **args)


def test_eligible_bet():
    e = bet_case()
    p_model = float(stats.norm.sf(44.5, 46.4, 10.5))
    shrunk = 0.35 * p_model + 0.65 * 0.5
    assert e.status == "BET" and e.actionable, e.to_brief()
    assert e.numbers["p_fair"] == pytest.approx(0.5)
    assert e.numbers["p_shrunk_given_settled"] == pytest.approx(shrunk)
    assert e.numbers["edge"] == pytest.approx(shrunk - 0.5) and e.numbers["edge"] >= 0.02
    assert e.numbers["ev_per_unit"] == pytest.approx(shrunk * 100 / 110 - (1 - shrunk)) and e.numbers["ev_per_unit"] > 0
    assert not (e.pass_reasons or e.diagnostic_reasons or e.errors)
    brief = e.to_brief()
    for heading in ("**Inputs**", "**Method**", "**Anchor check**", "**Numbers**", "**Verdict: BET**"):
        assert heading in brief
    assert "opponent-adjusted: yes" in brief and "Kelly reference" in brief
    assert "team-strength prior: 2025 opponent-adjusted EPA" in brief


@pytest.mark.parametrize("kw", [dict(opponent_adjusted=False), dict(strength_prior=""),
                                dict(strength_prior="   ")])
def test_projection_without_team_prior_is_diagnostic(kw):
    # League-average shrinkage compresses spreads; such a projection is never stakeable.
    e = bet_case(projection=projection(**kw))
    assert e.status == "DIAGNOSTIC" and not e.actionable
    assert any("team-strength prior" in r for r in e.diagnostic_reasons)
    assert any(c.name == "strength_prior" and c.passed is False for c in e.checks)
    if "strength_prior" in kw:
        assert "team-strength prior: NONE" in e.to_brief()


def test_ordinary_pass_when_model_agrees_with_market():
    e = bet_case(model=total_model(44.8, line=44.5, side="over", inputs=INPUTS, method="normal total"),
                 projection=projection(total=44.8))
    assert e.status == "PASS" and not e.actionable
    assert any("post-shrink edge" in r for r in e.pass_reasons)


def test_two_point_edge_without_positive_ev_is_a_pass():
    model = prop_model((0.58, 0.0, 0.42), side="over", line=64.5, model="lognormal_yards_v1",
                       inputs=INPUTS, method="receiving yards", )
    quote = Quote("2026_05_AWAY_HOME", "player_prop", "WR1 rec yds Over 64.5", 64.5, -110, -110, "BookA", ev(minutes=5))
    e = evaluate(quote, model, critical_inputs=CRITICAL, shrink_weight=0.25, now=NOW,
                 market_gap_explanation="role change after injury")
    assert e.numbers["edge"] == pytest.approx(0.02)
    assert e.numbers["ev_per_unit"] == pytest.approx(-0.0072727, abs=1e-6)
    assert e.status == "PASS"
    assert any("EV at the offered price" in r for r in e.pass_reasons)
    assert not any("post-shrink edge" in r for r in e.pass_reasons)


def test_critical_unknown_blocks_bet():
    critical = CRITICAL[:1] + (CriticalInput("AWAY starting QB", "unknown", "QB1 questionable (ankle)"),)
    e = bet_case(critical_inputs=critical)
    assert e.status == "PASS" and any("AWAY starting QB" in r for r in e.pass_reasons)
    assert bet_case(critical_inputs=()).status == "PASS"


def test_stale_quote_and_stale_status():
    assert bet_case(quote=total_quote(minutes=90)).status == "PASS"
    old = tuple(replace(c, evidence=ev("team report", minutes=60 * 30)) for c in CRITICAL)
    e = bet_case(critical_inputs=old)
    assert e.status == "PASS" and any("stale" in r for r in e.pass_reasons)


def test_assumed_price_is_diagnostic_only():
    # The September 24 Penix line: "odds UNVERIFIED, -110 assumed".
    e = bet_case(quote=total_quote(kind="assumption"))
    assert e.status == "DIAGNOSTIC" and not e.actionable
    assert "edge" in e.numbers  # the numbers are still computed and reported
    assert bet_case(mode="diagnostic").status == "DIAGNOSTIC"


def test_uncalibrated_key_number_model_is_diagnostic_and_moment_checked():
    result = ss.nfl_spread_cover_prob(7.0, -3.0)  # latent 7 prices a mean of ~5.92
    model = spread_model(result, side="home", line=-3.0, inputs=INPUTS, method="key-number margin")
    quote = Quote("2026_05_AWAY_HOME", "spread", "HOME -3", -3.0, -110, -110, "BookA", ev(minutes=5))
    e = evaluate(quote, model, critical_inputs=CRITICAL, projection=projection(margin=7.0, total=44.5),
                 market_lines=MarketLines(-6.5, 44.5, ev(minutes=5)), now=NOW)
    assert e.status == "DIAGNOSTIC"
    assert any("uncalibrated" in r for r in e.diagnostic_reasons)
    assert any("centred" in r for r in e.pass_reasons)


def test_whole_number_line_needs_push_mass():
    result = ss.nfl_spread_cover_prob(3.2, -3.0, key_adjust=False)
    model = spread_model(result, side="home", line=-3.0, inputs=INPUTS, method="normal margin")
    quote = Quote("2026_05_AWAY_HOME", "spread", "HOME -3", -3.0, -110, -110, "BookA", ev(minutes=5))
    e = evaluate(quote, model, critical_inputs=CRITICAL, projection=projection(margin=3.2, total=44.5),
                 market_lines=LINES, now=NOW)
    assert e.status == "PASS" and any("whole-number line" in r for r in e.pass_reasons)


def test_away_side_spread_settlement_is_mirrored():
    result = ss.nfl_spread_cover_prob(3.2, -3.5, key_adjust=False)
    away = spread_model(result, side="away", line=3.5, inputs=INPUTS, method="normal margin")
    assert away.settlement.p_win == pytest.approx(result["p_loss"])
    with pytest.raises(ValueError):
        spread_model(result, side="away", line=-3.5, inputs=INPUTS, method="normal margin")


def test_failed_independent_anchor_is_a_pass_even_after_blending():
    far = projection(margin=12.0, total=46.4)
    e = bet_case(projection=far)
    assert e.status == "PASS" and any("market anchor" in r for r in e.pass_reasons)
    assert any(c.name == "anchor" and c.passed is False for c in e.checks)


def test_large_disagreement_rules():
    model = total_model(49.0, line=44.5, side="over", inputs=INPUTS, method="normal total")
    e = bet_case(model=model, projection=projection(total=49.0))
    assert any("anchor" in r for r in e.pass_reasons)  # 4.5 points off the market total
    assert any("DisagreementReview" in r for r in e.pass_reasons)  # investigation, not a permanent veto
    e = bet_case(market_gap_explanation=None)
    assert e.status == "PASS" and any("name what the market is missing" in r for r in e.pass_reasons)


def test_decision_flip_under_a_scenario_is_a_pass():
    backup = Settlement(*(lambda o: (o, 0.0, 1 - o))(float(stats.norm.sf(44.5, 44.0, 10.5))))
    model = total_model(46.4, line=44.5, side="over", inputs=INPUTS, method="normal total",
                        scenarios=(Scenario("QB1 out, backup starts", backup),))
    e = bet_case(model=model)
    assert e.status == "PASS" and any("flips" in r for r in e.pass_reasons)
    assert e.scenarios[0]["qualifies"] is False


def test_parlays_are_research_only():
    quote = Quote("2026_05_AWAY_HOME", "parlay", "SGP: QB over + WR over", 0.5, 250, -350, "BookA", ev(minutes=5))
    model = prop_model((0.3, 0.0, 0.7), side="over", line=0.5, model="gaussian_copula_assumed",
                       inputs=INPUTS, method="assumed latent correlation")
    assert evaluate(quote, model, critical_inputs=CRITICAL, now=NOW).status == "DIAGNOSTIC"


@pytest.mark.parametrize("overrides,fragment", [
    (dict(shrink_weight=0.5), "outside the policy range"),
    (dict(model=total_model(46.4, line=45.5, side="over", inputs=INPUTS, method="t")), "priced line"),
    (dict(projection=None), "independent projection"),
    (dict(now=NOW.replace(tzinfo=None)), "timezone-aware"),
    (dict(quote=Quote("g", "total", "Over 44.5", 44.5, -110, -110, "B",
                      Evidence("book", "observed", NOW + timedelta(hours=2)))), "future"),
])
def test_operational_errors_are_not_verdicts(overrides, fragment):
    e = bet_case(**overrides)
    assert e.status == "ERROR" and not e.actionable and not e.pass_reasons
    assert any(fragment in msg for msg in e.errors), e.errors


@pytest.mark.parametrize("build", [
    lambda: Settlement(float("nan"), 0.0, 0.5),
    lambda: Settlement(0.6, 0.0, 0.6),
    lambda: Evidence("x", "rumour", NOW),
    lambda: Evidence("x", "observed", NOW.replace(tzinfo=None)),
    lambda: Quote("g", "spread", "X", None, -110, -110, "B", ev()),
    lambda: Quote("g", "moneyline", "X", 3.5, -110, -110, "B", ev()),
    lambda: Quote("g", "total", "X", 44.5, 50, -110, "B", ev()),
    lambda: GameProjection("H", "A", 3, 44, "neutral", 1.7, "w", False),
    lambda: CriticalInput("QB", "confirmed"),
    lambda: CriticalInput("QB", "confirmed", evidence=ev(kind="assumption")),
    lambda: ModelResult(Settlement(0.5, 0, 0.5), "m", "baseline", "x", 1.5, inputs=()),
    lambda: ModelResult(Settlement(0.5, 0, 0.5), "m", "trusted", "x", 1.5, inputs=INPUTS),
])
def test_invalid_records_cannot_be_built(build):
    with pytest.raises(ValueError):
        build()


@pytest.mark.parametrize("loosened", [dict(min_edge=0.01), dict(shrink_high=0.5), dict(review_gap=0.1),
                                      dict(margin_tol=8.0), dict(max_quote_age=timedelta(days=3))])
def test_policy_can_only_be_tightened(loosened):
    with pytest.raises(ValueError):
        Policy(**loosened)
    assert Policy(min_edge=0.03).min_edge == 0.03


def test_record_and_log_row_are_serializable():
    e = bet_case()
    record = json.loads(e.to_json())
    assert record["status"] == "BET" and record["context"]["quote"]["other_side_odds"] == -110
    row = e.log_row()
    assert tuple(row) == LOG_COLUMNS
    assert row["odds"] == -110 and row["other_side_odds"] == -110 and row["line"] == 44.5
    assert row["result"] is None and row["closing_odds"] is None


def reviewed_gap():
    return DisagreementReview(
        explanation="Confirmed workload change explains the model's larger probability.",
        quote_check="Same book, selection and 3.5 line; over/under prices captured together.",
        input_check="Current role, starting QB and availability checked against the captured report.",
        distribution_check="Zero games, dispersion and a lower-volume scenario were inspected.",
        evidence=(ev("synthetic workload and quote capture"),))


def large_prop_case(probability=0.60, **kwargs):
    model = prop_model((probability, 0, 1-probability), side="over", line=3.5,
                       model="synthetic_receptions", inputs=INPUTS, method="synthetic policy fixture")
    quote = Quote("synthetic", "player_prop", "WR receptions over 3.5", 3.5, -110, -110, "BookA", ev())
    options = dict(critical_inputs=CRITICAL, now=NOW)
    options.update(kwargs)
    return evaluate(quote, model, **options)


def test_default_policy_can_qualify_reviewed_minus_110_market():
    result = large_prop_case(disagreement_review=reviewed_gap())
    assert result.status == "BET", result.to_brief()
    assert result.numbers["p_shrunk_given_settled"] == pytest.approx(0.525)
    assert result.numbers["ev_per_unit"] > 0
    assert result.context["disagreement_review"]["evidence"][0]["ref"]
    assert json.loads(result.to_json())["context"]["disagreement_review"]["quote_check"]
    assert any(c.name == "disagreement_review" and c.passed for c in result.checks)


def test_large_gap_needs_investigation_not_just_a_persuasive_string():
    result = large_prop_case(market_gap_explanation="It sounds like a good spot")
    assert result.status == "PASS"
    assert any("DisagreementReview" in r for r in result.pass_reasons)
    assert "does not discard the research candidate" in result.to_brief()


def test_review_cannot_override_negative_ev_stale_status_or_failed_anchor():
    assert large_prop_case(0.58, disagreement_review=reviewed_gap()).status == "PASS"
    unknown = (CriticalInput("QB", "unknown", "not confirmed"),)
    assert large_prop_case(disagreement_review=reviewed_gap(), critical_inputs=unknown).status == "PASS"
    stale = tuple(replace(c, evidence=ev("old status", minutes=60 * 30)) for c in CRITICAL)
    assert large_prop_case(disagreement_review=reviewed_gap(), critical_inputs=stale).status == "PASS"
    far_model = total_model(49, line=44.5, side="over", inputs=INPUTS, method="normal total")
    result = bet_case(model=far_model, projection=projection(total=49), disagreement_review=reviewed_gap())
    assert result.status == "PASS" and any("anchor" in r for r in result.pass_reasons)


def test_eight_point_boundary_does_not_fail_due_to_float_rounding():
    result = large_prop_case(0.58, shrink_weight=0.35, market_gap_explanation="confirmed volume change")
    assert result.status == "BET", result.to_brief()
    assert not any("DisagreementReview" in r for r in result.pass_reasons)


def test_price_threshold_is_based_on_adjusted_conditional_probability():
    result = large_prop_case(disagreement_review=reviewed_gap())
    n = result.numbers
    assert n["break_even_decimal_odds"] == pytest.approx(1 / 0.525)
    assert n["break_even_american_odds"] == pytest.approx(-110.526315789)
    assert "better than -110.53" in result.to_brief()


def test_price_reference_refunds_pushes_instead_of_treating_them_as_losses():
    model = prop_model((0.56, 0.1, 0.34), side="over", line=3,
                       model="synthetic_integer_count", inputs=INPUTS, method="push-aware fixture")
    quote = Quote("synthetic", "player_prop", "WR over 3", 3, -110, -110, "BookA", ev())
    result = evaluate(quote, model, critical_inputs=CRITICAL, now=NOW, disagreement_review=reviewed_gap())
    n = result.numbers
    settlement = n["shrunk_settlement"]
    assert n["break_even_decimal_odds"] == pytest.approx(1 + settlement["p_loss"] / settlement["p_win"])
    assert n["break_even_decimal_odds"] != pytest.approx(1 / settlement["p_win"])


def test_invalid_or_future_review_is_not_an_eligibility_bypass():
    with pytest.raises(ValueError, match="observed or user-supplied"):
        replace(reviewed_gap(), evidence=(ev("assumption", "assumption"),))
    with pytest.raises(ValueError, match="quote_check"):
        replace(reviewed_gap(), quote_check=" ")
    assert large_prop_case(disagreement_review="trust me").status == "ERROR"
    future = Evidence("future report", "observed", NOW + timedelta(hours=1))
    result = large_prop_case(disagreement_review=replace(reviewed_gap(), evidence=(future,)))
    assert result.status == "ERROR" and any("future" in e for e in result.errors)
