"""nba_prop_projection on synthetic game logs: volume x rate, distributions, and the KBA 09 gates."""

import pytest

pytest.importorskip("scipy")  # sim_toolkit's math; see requirements.txt

import nba_prop_projection as pp
import sim_toolkit as st


def log_rows(pid, name, season, n, minutes, pts, reb=5, ast=3, fg3m=2, team="IND", start_day=1):
    year = int(season[:4])
    rows = []
    for i in range(n):
        wiggle = (i % 5) - 2  # deterministic spread: -2..2
        rows.append({"PLAYER_ID": pid, "PLAYER_NAME": name, "TEAM_ABBREVIATION": team,
                     "GAME_DATE": f"{year + 1}-0{1 + i // 28}-{(i % 28) + 1:02d}T00:00:00",
                     "MIN": minutes + wiggle * 0.5, "PTS": pts + 3 * wiggle, "REB": max(0, reb + wiggle),
                     "AST": max(0, ast + wiggle // 2), "FG3M": max(0, fg3m + wiggle // 2)})
    return rows


@pytest.fixture
def logs():
    return {"2025-26": log_rows(1, "Test Scorer", "2025-26", 60, 32.0, 24)
                       + log_rows(2, "Bench Guy", "2025-26", 40, 15.0, 6)
                       + log_rows(3, "Test Scorer Jr", "2025-26", 20, 20.0, 8)}


def test_projection_is_minutes_times_rate(logs):
    r = pp.project(logs, "Test Scorer", "points", 23.5, None, None)
    assert r.minutes == pytest.approx(32.0, abs=0.3)
    assert r.mean == pytest.approx(r.minutes * r.rate_per_min)
    assert r.mean == pytest.approx(24.0, abs=0.5)
    assert r.lean == "n/a" and "projection only" in r.notes[0]


def test_operator_minutes_and_context_need_reasons(logs):
    with pytest.raises(pp.ProjectionError, match="minutes-why"):
        pp.project(logs, "Test Scorer", "points", 23.5, -110, -110, minutes=28)
    with pytest.raises(pp.ProjectionError, match="context-why"):
        pp.project(logs, "Test Scorer", "points", 23.5, -110, -110, context=1.1)
    r = pp.project(logs, "Test Scorer", "points", 23.5, -110, -110, minutes=24, minutes_why="returning from injury")
    assert r.minutes == 24 and "returning from injury" in r.minutes_basis
    assert r.mean == pytest.approx(24 * r.rate_per_min)


def test_player_lookup(logs):
    assert pp.find_player(logs, "bench guy") == (2, "Bench Guy")
    assert pp.find_player(logs, "Test Scorer") == (1, "Test Scorer")  # exact beats substring
    with pytest.raises(pp.ProjectionError, match="not found uniquely"):
        pp.find_player(logs, "Test")


def test_whole_line_can_push_and_probabilities_sum_to_one(logs):
    r = pp.project(logs, "Test Scorer", "rebounds", 5, -110, -110)
    p = r.p_model
    assert p["push"] > 0.05 and sum(p.values()) == pytest.approx(1.0)
    r = pp.project(logs, "Test Scorer", "points", 24, -110, -110)
    assert r.p_model["push"] > 0 and sum(r.p_model.values()) == pytest.approx(1.0)
    r = pp.project(logs, "Test Scorer", "points", 23.5, -110, -110)
    assert r.p_model["push"] == 0


def test_market_math_matches_sim_toolkit(logs):
    r = pp.project(logs, "Test Scorer", "points", 23.5, -120, 100)
    fair = st.devig([-120, 100], method="power")
    assert r.p_market_fair["over"] == pytest.approx(fair[0])
    model_over = r.p_model["over"] / (r.p_model["over"] + r.p_model["under"])
    assert r.p_shrunk["over"] == pytest.approx(st.shrink_to_market(model_over, fair[0], w=pp.SHRINK_W))


def test_large_gap_is_a_note_not_a_block(logs):
    # Line far below the projection: the lean is still reported, with a heads-up about the gap.
    r = pp.project(logs, "Test Scorer", "points", 15.5, -110, -110)
    assert r.lean == "over" and r.disagreement > pp.LARGE_GAP
    assert any("market may know something" in n for n in r.notes)
    assert r.edge == pytest.approx(pp.SHRINK_W * r.disagreement)


def test_lean_labels_follow_the_edge(logs):
    # Projection set exactly at the line: no lean.
    r = pp.project(logs, "Test Scorer", "points", 24.5, -110, -110, context=24.5 / 24, context_why="t")
    assert r.lean == "none" and "coin flip" in r.notes[0]
    leans = set()
    for i in range(60):
        r = pp.project(logs, "Test Scorer", "points", 23.5, -110, -110, context=1 + i * 0.002,
                       context_why="sweep")
        leans.add(r.lean)
        if r.edge >= pp.MEANINGFUL_EDGE:
            assert r.lean == "over"
        if pp.NOTABLE_GAP < r.disagreement <= pp.LARGE_GAP:
            assert any("say what you think it's missing" in n for n in r.notes)
    assert "over" in leans and leans & {"slight over", "none"}


def test_ev_treats_a_push_as_a_refund(logs):
    r = pp.project(logs, "Test Scorer", "rebounds", 5, 100, -130)
    side_p = r.p_shrunk[r.best_side] * (r.p_model["over"] + r.p_model["under"])
    lose_p = (1 - r.p_shrunk[r.best_side]) * (r.p_model["over"] + r.p_model["under"])
    price = 100 if r.best_side == "over" else -130
    assert r.ev_per_unit == pytest.approx(side_p * (st.american_to_decimal(price) - 1) - lose_p)


def test_blowout_and_thin_sample_warnings(logs):
    r = pp.project(logs, "Test Scorer", "points", 23.5, -110, -110, spread=-13.5)
    assert any("blowout" in w for w in r.warnings)
    logs["2026-27"] = log_rows(1, "Test Scorer", "2026-27", 4, 36.0, 34)
    r = pp.project(logs, "Test Scorer", "points", 25.5, -110, -110)
    assert "blended with 2025-26" in r.rate_basis
    assert any("only 4 games" in w for w in r.warnings)
    cur_rate = sum(g["PTS"] for g in logs["2026-27"]) / sum(g["MIN"] for g in logs["2026-27"])
    assert r.rate_per_min < cur_rate  # pulled toward last season's lower rate


def test_cameos_are_excluded(logs):
    logs["2025-26"] += [{**logs["2025-26"][0], "GAME_DATE": "2026-04-30T00:00:00", "MIN": 3.0, "PTS": 0}]
    r = pp.project(logs, "Test Scorer", "points", 23.5, None, None)
    assert r.games_used["2025-26"] == 60
