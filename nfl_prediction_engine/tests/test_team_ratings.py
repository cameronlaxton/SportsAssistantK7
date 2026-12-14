"""Team-strength ratings: prior-centred shrinkage, opponent adjustment, projection, capture checks."""

import numpy as np
import pytest

import sports_sim as ss
import team_ratings_build as tb

TEAMS = ("A", "B", "C", "D")


def schedule(true_off, true_def, pairs, plays_per_side=60, noise=0.0, seed=1):
    """Plays for each (home, away) pair: EPA = off[offense] + def[defense] (+ noise)."""
    rng = np.random.default_rng(seed)
    off, dfn, sign, epa = [], [], [], []
    for home, away in pairs:
        for o, d, s in ((home, away, 1.0), (away, home, -1.0)):
            off += [o] * plays_per_side
            dfn += [d] * plays_per_side
            sign += [s] * plays_per_side
            epa += list(true_off[o] + true_def[d] + noise * rng.standard_normal(plays_per_side))
    return off, dfn, np.array(sign), np.array(epa)


def test_no_plays_returns_the_prior():
    xtx, xty = np.zeros((10, 10)), np.zeros(10)
    prior_off = {"A": 0.1, "B": -0.05}
    r = ss.solve_ratings(TEAMS, xtx, xty, prior_off=prior_off, prior_def={"C": 0.07}, lam_off=300, lam_def=600,
                         prior_intercept=-0.02)
    assert r.off["A"] == pytest.approx(0.1) and r.off["B"] == pytest.approx(-0.05)
    assert r.off["C"] == pytest.approx(0.0) and r.def_["C"] == pytest.approx(0.07)
    assert r.intercept == pytest.approx(-0.02) and r.plays_off["A"] == 0


def test_opponent_adjustment_removes_schedule_strength():
    # Every offense is average; C's defense is bad and D's is good. A faces C twice, B faces D twice.
    # (A at D links the two halves of the schedule; without it A vs B is not identified.)
    true_off = dict.fromkeys(TEAMS, 0.0)
    true_def = {"A": 0.0, "B": 0.0, "C": 0.2, "D": -0.2}
    pairs = [("A", "C"), ("C", "A"), ("B", "D"), ("D", "B"), ("A", "B"), ("C", "D"), ("D", "A")]
    off, dfn, sign, epa = schedule(true_off, true_def, pairs)
    raw_a = epa[np.array(off) == "A"].mean()
    raw_b = epa[np.array(off) == "B"].mean()
    assert raw_a - raw_b > 0.15  # raw EPA credits A's offense for its schedule
    r = ss.fit_ratings(TEAMS, off, dfn, sign, epa, lam_off=1.0, lam_def=1.0)
    assert abs(r.off["A"] - r.off["B"]) < 0.01
    assert r.def_["C"] - r.def_["D"] == pytest.approx(0.4, abs=0.01)


def test_shrinks_toward_the_team_prior_not_league_average():
    # A strong team (prior +0.10) has one average game: it should stay well above average.
    true_off = dict.fromkeys(TEAMS, 0.0)
    true_def = dict.fromkeys(TEAMS, 0.0)
    off, dfn, sign, epa = schedule(true_off, true_def, [("A", "B"), ("C", "D")])
    with_prior = ss.fit_ratings(TEAMS, off, dfn, sign, epa, prior_off={"A": 0.10}, lam_off=600, lam_def=600)
    league_avg = ss.fit_ratings(TEAMS, off, dfn, sign, epa, lam_off=600, lam_def=600)
    assert with_prior.off["A"] > 0.07
    assert abs(league_avg.off["A"]) < 0.01
    # More data moves it toward what it shows.
    off4, dfn4, sign4, epa4 = schedule(true_off, true_def, [("A", "B"), ("C", "D")] * 12)
    more = ss.fit_ratings(TEAMS, off4, dfn4, sign4, epa4, prior_off={"A": 0.10}, lam_off=600, lam_def=600)
    assert 0 < more.off["A"] < with_prior.off["A"]


def test_normal_equations_are_additive():
    true_off = {"A": 0.1, "B": -0.1, "C": 0.0, "D": 0.05}
    true_def = {"A": 0.0, "B": 0.05, "C": -0.05, "D": 0.0}
    off, dfn, sign, epa = schedule(true_off, true_def, [("A", "B"), ("C", "D"), ("A", "D")], noise=1.0)
    n = len(epa) // 2
    a1, b1 = ss.normal_equations(TEAMS, off[:n], dfn[:n], sign[:n], epa[:n])
    a2, b2 = ss.normal_equations(TEAMS, off[n:], dfn[n:], sign[n:], epa[n:])
    a, b = ss.normal_equations(TEAMS, off, dfn, sign, epa)
    assert np.allclose(a1 + a2, a) and np.allclose(b1 + b2, b)


@pytest.mark.parametrize("bad", [
    lambda: ss.normal_equations(TEAMS, ["Z"], ["A"], [1.0], [0.1]),
    lambda: ss.normal_equations(TEAMS, ["A"], ["B"], [0.0], [0.1]),
    lambda: ss.normal_equations(TEAMS, ["A"], ["B"], [1.0], [float("nan")]),
    lambda: ss.normal_equations(("A", "A"), ["A"], ["A"], [1.0], [0.1]),
    lambda: ss.solve_ratings(TEAMS, np.zeros((10, 10)), np.zeros(10), lam_off=0, lam_def=1),
    lambda: ss.regress_ratings({"A": 0.1}, 1.5),
])
def test_invalid_inputs_raise(bad):
    with pytest.raises(ValueError):
        bad()


def test_regress_ratings_centres_and_scales():
    out = ss.regress_ratings({"A": 0.3, "B": 0.1}, 0.5)
    assert out == pytest.approx({"A": 0.05, "B": -0.05})


def test_rating_projection():
    p = ss.nfl_rating_projection(0.10, -0.05, 0.0, 0.02, points_per_epa=46.0, hfa=2.0,
                                 total_intercept=46.0, total_per_epa=36.0)
    home_edge, away_edge = 0.10 + 0.02, 0.0 - 0.05
    assert p["margin"] == pytest.approx(46.0 * (home_edge - away_edge) + 2.0)
    assert p["total"] == pytest.approx(46.0 + 36.0 * (home_edge + away_edge))
    assert p["points_home"] - p["points_away"] == pytest.approx(p["margin"])
    neutral = ss.nfl_rating_projection(0.10, -0.05, 0.0, 0.02, points_per_epa=46.0, hfa=0.0,
                                       total_intercept=46.0, total_per_epa=36.0)
    assert p["margin"] - neutral["margin"] == pytest.approx(2.0) and p["total"] == neutral["total"]
    with pytest.raises(ValueError):
        ss.nfl_rating_projection(2.0, -2.0, -2.0, 2.0, points_per_epa=46.0, hfa=0.0,
                                 total_intercept=40.0, total_per_epa=0.0)


def _game(gid, week, home, away, result=10.0, qbs=(("h", "Home QB"), ("a", "Away QB"))):
    return dict(game_id=gid, season=2026, week=week, gameday="", home=home, away=away, neutral=False,
                result=result, total=40.0, spread_line=3.0, total_line=44.0, home_qb=qbs[0], away_qb=qbs[1])


def test_capture_missing_completed_games_is_detected():
    # The Oct 3 capture: week 4 had only Thursday's game while Sunday's results were in.
    games = [_game("2026_04_A_B", 4, "B", "A"), _game("2026_04_C_D", 4, "D", "C"),
             _game("2026_05_A_C", 5, "C", "A"), _game("2026_05_B_D", 5, "D", "B", result=None)]
    plays = tb.Plays(np.array([4, 4]), ["2026_04_A_B", "2026_04_A_B"], ["A", "B"], ["B", "A"],
                     np.array([-1.0, 1.0]), np.array([0.1, -0.1]))
    assert tb.completed_missing(games, 2026, plays, before_week=5) == ["2026_04_C_D"]
    # Week 5's completed game is not required for week 5 projections, but is for week 6.
    assert tb.completed_missing(games, 2026, plays, before_week=6) == ["2026_04_C_D", "2026_05_A_C"]


def test_qb_flags_compare_the_listed_starter_with_what_the_ratings_reflect():
    from collections import Counter
    burrow, flacco, backup = ("1", "Burrow"), ("2", "Flacco"), ("3", "Backup")
    # Prior season split between QBs (the CIN 2025 case): flagged even though the starter is back.
    flags = tb.qb_flags("CIN", burrow, Counter({burrow: 8, flacco: 9 - 3, backup: 3}), Counter({burrow: 4}))
    assert len(flags) == 1 and "8/17" in flags[0]
    # A backup starts: the 2026 ratings mostly reflect the usual starter.
    flags = tb.qb_flags("CIN", backup, Counter({burrow: 16, backup: 1}), Counter({burrow: 4}))
    assert any("prior reflects 2025 starter Burrow" in f for f in flags)
    assert any("2026 ratings mostly reflect Burrow (4/4 starts): critical input" in f for f in flags)
    # Same starter all along: nothing to flag.
    assert tb.qb_flags("CIN", burrow, Counter({burrow: 17}), Counter({burrow: 4})) == []
    assert tb.qb_flags("CIN", ("", ""), None, None) == ["CIN: starter not listed in games.csv"]


def test_qb_change_flags():
    def g(season, week, home, away, hq, aq):
        return dict(_game(f"{season}_{week}_{home}", week, home, away, qbs=(hq, aq)), season=season)
    q1, q2, q3 = ("1", "Starter"), ("2", "Backup"), ("3", "New")
    games = [g(2025, 1, "A", "B", q1, q3), g(2025, 2, "B", "A", q3, q1), g(2025, 3, "A", "B", q2, q3),
             g(2026, 1, "A", "B", q1, ("4", "Signed")), g(2026, 2, "A", "B", q2, ("4", "Signed"))]
    assert tb.qb_changes(games, 2026) == {"B": {"previous": "New", "first_start": "Signed"}}
