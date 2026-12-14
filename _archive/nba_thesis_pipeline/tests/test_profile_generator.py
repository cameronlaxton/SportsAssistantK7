"""Offline tests for nba_team_profile_generator. No test touches the network or nba_api."""

import json
from datetime import date
from pathlib import Path

import pytest

import nba_team_profile_generator as gen

FIXTURE = Path(__file__).parent / "fixtures" / "bos_2026-27_preseason"
BOS, NYK, MIA = 1, 2, 3
TEAM = {"id": BOS, "abbreviation": "BOS", "full_name": "Boston Celtics"}


# --------------------------------------------------------------------------------------------
# A fake nba_api client: league tables per (season, measure), everything else configurable
# --------------------------------------------------------------------------------------------

def league_rows(gp=82, include_bos=True):
    rows = {
        "Base": [{"TEAM_ID": t, "GP": gp, "W": w, "L": gp - w, "FGA": fga, "FG3A": f3, "PLUS_MINUS": pm,
                  "MIN": 48.0}
                 for t, w, fga, f3, pm in ((BOS, 60, 90.0, 45.0, 7.7), (NYK, 50, 88.0, 33.0, 2.0),
                                           (MIA, 40, 86.0, 36.0, -1.0))],
        # EFG_PCT here is a decoy: the metric is owned by Four Factors, so this must never be used.
        "Advanced": [{"TEAM_ID": t, "GP": gp, "OFF_RATING": o, "DEF_RATING": d, "NET_RATING": o - d,
                      "PACE": p, "AST_PCT": 0.6, "EFG_PCT": 0.99, "MIN": 3946.0}
                     for t, o, d, p in ((BOS, 120.0, 110.0, 97.0), (NYK, 118.0, 110.0, 99.0),
                                        (MIA, 112.0, 108.0, 98.0))],
        "Four Factors": [{"TEAM_ID": t, "GP": gp, "EFG_PCT": e, "TM_TOV_PCT": 0.13}
                         for t, e in ((BOS, 0.55), (NYK, 0.55), (MIA, 0.52))],
        "Opponent": [{"TEAM_ID": t, "GP": gp, "OPP_FGA": 88.0, "OPP_FG3A": f3, "PLUS_MINUS": -7.7}
                     for t, f3 in ((BOS, 40.0), (NYK, 30.0), (MIA, 35.0))],
    }
    if not include_bos:
        rows = {m: [r for r in rs if r["TEAM_ID"] != BOS] for m, rs in rows.items()}
    return rows


class FakeClient:
    def __init__(self, seasons, roster=None, failing_playtypes=(), missing_dataset=None):
        self.seasons = seasons  # season -> league_rows(...) or None for an empty (unplayed) season
        self.roster = roster if roster is not None else [
            {"PLAYER_ID": 10, "PLAYER": "Starter One", "NUM": "0", "POSITION": "F", "AGE": 28.0},
            {"PLAYER_ID": 30, "PLAYER": "New Signing", "NUM": "5", "POSITION": "G", "AGE": 24.0}]
        self.failing_playtypes = set(failing_playtypes)
        self.missing_dataset = missing_dataset
        self.calls = []

    def fetch(self, endpoint, **params):
        self.calls.append((endpoint, params))
        if endpoint == self.missing_dataset:
            return {"SomethingElse": []}
        season = params.get("season")
        if endpoint == "team_stats":
            tables = self.seasons.get(season)
            rows = tables[params["measure_type_detailed_defense"]] if tables else \
                [{"TEAM_ID": t, "GP": 0} for t in (BOS, NYK, MIA)]
            return {"LeagueDashTeamStats": rows}
        if endpoint == "roster":
            return {"CommonTeamRoster": self.roster,
                    "Coaches": [{"COACH_NAME": "Head Coach", "COACH_TYPE": "Head Coach"},
                                {"COACH_NAME": "A Trainer", "COACH_TYPE": "Trainer"}]}
        if endpoint == "player_stats":
            if params.get("team_id_nullable") == BOS:
                base = [{"PLAYER_ID": 10, "PLAYER_NAME": "Starter One", "TEAM_ABBREVIATION": "BOS",
                         "GP": 70, "MIN": 36.0, "PTS": 27.0, "FG3A": 8.0},
                        {"PLAYER_ID": 20, "PLAYER_NAME": "Traded Away", "TEAM_ABBREVIATION": "BOS",
                         "GP": 82, "MIN": 20.0, "PTS": 8.0, "FG3A": 2.0}]
            else:
                base = [{"PLAYER_ID": 30, "PLAYER_NAME": "New Signing", "TEAM_ABBREVIATION": "NYK",
                         "GP": 60, "MIN": 25.0, "PTS": 12.0, "FG3A": 4.0}]
            if params["measure_type_detailed_defense"] == "Advanced":
                base = [{"PLAYER_ID": p["PLAYER_ID"], "USG_PCT": 0.25, "TS_PCT": 0.6} for p in base]
            return {"LeagueDashPlayerStats": base}
        if endpoint == "playtypes":
            key = (params["type_grouping_nullable"], params["play_type_nullable"])
            if key in self.failing_playtypes or params["play_type_nullable"] in self.failing_playtypes:
                raise gen.FetchError(f"boom {key}")
            return {"SynergyPlayType": [{
                "TEAM_ID": BOS, "PLAY_TYPE": params["play_type_nullable"],
                "TYPE_GROUPING": params["type_grouping_nullable"].title(), "GP": 80, "POSS": 10.0,
                "POSS_PCT": 0.1, "PPP": 1.05, "PERCENTILE": 0.5}]}
        raise AssertionError(endpoint)


def run_fetch(tmp_path, client, season="2026-27", **kw):
    return gen.fetch_raw(client, TEAM, season, tmp_path / "raw", **kw)


def metric(packet, key):
    return next(m for m in packet["metrics"] if m["key"] == key)


# --------------------------------------------------------------------------------------------
# Seasons
# --------------------------------------------------------------------------------------------

def test_current_season_switches_in_october():
    assert gen.current_season(date(2026, 10, 6)) == "2026-27"
    assert gen.current_season(date(2026, 9, 30)) == "2025-26"
    assert gen.previous_season("2000-01") == "1999-00"


# --------------------------------------------------------------------------------------------
# Fetch states (finding 5, 6, 16)
# --------------------------------------------------------------------------------------------

def test_preseason_falls_back_when_no_team_has_played(tmp_path):
    raw = run_fetch(tmp_path, FakeClient({"2026-27": None, "2025-26": league_rows()}), playtypes=False)
    meta = raw["meta"]
    assert meta["stats_season"] == "2025-26" and meta["status"] == "complete"
    assert "no 2026-27 regular-season games found for any team" in meta["fallback_reason"]
    assert meta["baseline_season"] is None
    assert json.loads((tmp_path / "raw" / "meta.json").read_text())["stats_season"] == "2025-26"


def test_lone_missing_team_is_an_error_not_a_fallback(tmp_path):
    client = FakeClient({"2026-27": league_rows(gp=5, include_bos=False)})
    with pytest.raises(gen.FetchError, match="refusing to fall back"):
        run_fetch(tmp_path, client)
    saved = json.loads((tmp_path / "raw" / "meta.json").read_text())
    assert saved["status"] == "failed" and "refusing" in saved["error"]
    assert not any(p.get("season") == "2025-26" for _, p in client.calls)


def test_small_sample_keeps_prior_season_baseline(tmp_path):
    client = FakeClient({"2026-27": league_rows(gp=5), "2025-26": league_rows()})
    raw = run_fetch(tmp_path, client, playtypes=False)
    assert raw["meta"]["stats_season"] == "2026-27" and raw["meta"]["baseline_season"] == "2025-26"
    packet = gen.build_packet(raw)
    assert metric(packet, "OFF_RATING")["baseline"]["rank"] == 1
    prompt = gen.build_prompt(packet)
    assert "Only 5 games played" in prompt and "2025-26 baseline columns" in prompt
    assert "| Metric | 2026-27 value | League rank | Type | 2025-26 value | 2025-26 rank |" in prompt


def test_full_sample_has_no_baseline(tmp_path):
    raw = run_fetch(tmp_path, FakeClient({"2026-27": league_rows(gp=40)}), playtypes=False)
    assert raw["meta"]["baseline_season"] is None
    assert "baseline" not in metric(gen.build_packet(raw), "PACE")


def test_empty_roster_is_unavailable_not_substituted(tmp_path):
    client = FakeClient({"2026-27": None, "2025-26": league_rows()}, roster=[])
    raw = run_fetch(tmp_path, client, playtypes=False)
    assert raw["meta"]["roster_available"] is False and raw["meta"]["status"] == "partial"
    assert [p for e, p in client.calls if e == "roster"] == [{"team_id": BOS, "season": "2026-27"}]
    packet = gen.build_packet(raw)
    assert all(p["on_current_roster"] is None for p in packet["players"])
    prompt = gen.build_prompt(packet)
    assert "roster was unavailable" in prompt and "| unknown |" in prompt


def test_playtype_failures_keep_successes_and_stop_after_repeats(tmp_path):
    client = FakeClient({"2026-27": None, "2025-26": league_rows()},
                        failing_playtypes={("offensive", "Isolation")})
    raw = run_fetch(tmp_path, client)
    offensive = {r["PLAY_TYPE"] for r in raw["playtypes_offensive"]}
    assert "Isolation" not in offensive and {"Transition", "Spotup"} <= offensive
    assert any("offensive Isolation: unavailable" in w for w in raw["meta"]["warnings"])

    client = FakeClient({"2026-27": None, "2025-26": league_rows()}, failing_playtypes=set(gen.PLAY_TYPES))
    raw = run_fetch(tmp_path / "second", client)
    attempted = [p for e, p in client.calls if e == "playtypes"]
    assert len(attempted) == gen.PLAYTYPE_FAILURE_LIMIT
    assert raw["meta"]["status"] == "partial"


def test_missing_dataset_fails_loudly(tmp_path):
    client = FakeClient({"2026-27": None, "2025-26": league_rows()}, missing_dataset="roster")
    with pytest.raises(gen.FetchError, match="lacks dataset"):
        run_fetch(tmp_path, client)
    assert (tmp_path / "raw" / "league_base_2025-26.json").is_file()  # earlier results survived


# --------------------------------------------------------------------------------------------
# Packet (findings 4, 17)
# --------------------------------------------------------------------------------------------

@pytest.fixture
def synthetic(tmp_path):
    return gen.build_packet(run_fetch(tmp_path, FakeClient({"2026-27": None, "2025-26": league_rows()})))


def test_each_metric_reads_only_its_owning_table(synthetic):
    assert metric(synthetic, "EFG_PCT")["value"] == 0.55  # Four Factors, not Advanced's 0.99 decoy
    assert metric(synthetic, "FG3A_RATE")["value"] == pytest.approx(0.5)
    assert metric(synthetic, "OPP_FG3A_RATE")["value"] == pytest.approx(40 / 88)


def test_rank_direction_and_ties(synthetic):
    assert metric(synthetic, "OFF_RATING")["rank"] == 1
    assert metric(synthetic, "DEF_RATING")["rank"] == 2 and metric(synthetic, "DEF_RATING")["tied"]
    assert metric(synthetic, "PACE")["rank"] == 3 and metric(synthetic, "PACE")["kind"] == "style"
    assert metric(synthetic, "OREB_PCT")["value"] is None and metric(synthetic, "OREB_PCT")["rank"] is None


def test_players_roster_history_and_coaches(synthetic):
    players = {p["name"]: p for p in synthetic["players"]}
    assert players["Traded Away"]["on_current_roster"] is False
    assert players["Starter One"]["usg_pct"] == 0.25
    roster = {p["name"]: p for p in synthetic["roster"]}
    assert roster["New Signing"]["history"]["team"] == "NYK" and not roster["New Signing"]["with_team"]
    assert [c["name"] for c in synthetic["coaches"]] == ["Head Coach"]


# --------------------------------------------------------------------------------------------
# Real response shapes (trimmed BOS preseason run, 2026-10-06)
# --------------------------------------------------------------------------------------------

@pytest.fixture
def real():
    return gen.build_packet(gen.load_raw(FIXTURE))


def test_real_run_includes_current_roster_beyond_top_minutes(real):
    players = {p["name"]: p for p in real["players"]}
    tatum = players["Jayson Tatum"]
    assert (tatum["gp"], tatum["ppg"], tatum["fg3a"]) == (16, 21.8, 8.9) and not tatum["top_minutes"]
    assert players["Jaylen Brown"]["on_current_roster"] is False


def test_real_run_metrics_and_playtype_coverage(real):
    assert (metric(real, "NET_RATING")["value"], metric(real, "NET_RATING")["rank"]) == (8.3, 4)
    assert metric(real, "PACE")["rank"] == 30
    assert {r["gp"] for r in real["playtypes"]["offensive"]} == {80}


def test_real_run_prompt(real):
    prompt = gen.build_prompt(real, guide="GUIDE TEXT", source_run="BOS_run")
    for header in ("## Offensive Philosophy", "## Defensive Scheme", "## Key Rotation",
                   "## Exploitable Weaknesses"):
        assert header in prompt
    assert "# Boston Celtics — Tactical Identity (2026-27)" in prompt and "source run BOS_run" in prompt
    assert "no 2026-27 regular-season games found for any team" in prompt
    assert "| eFG% | 55.3% | 11/30 | quality |" in prompt
    assert "| Paul George | PHI | 37 |" in prompt
    assert "No NBA regular-season sample in 2025-26: Milos Uzan" in prompt
    assert "| Spotup | 80 | 25.4 | 23.1% | 1.10 | 0.83 |" in prompt
    assert "GUIDE TEXT" in prompt


def test_version1_run_still_builds(tmp_path):
    raw = {
        "meta": {"team": TEAM, "requested_season": "2026-27", "stats_season": "2025-26",
                 "roster_season": "2026-27", "fetched_at": "2026-10-06T11:29:27", "errors": []},
        **{f"league_{gen._measure_key(m)}": rows for m, rows in league_rows().items()},
        "roster": [], "coaches": [], "players_base": [], "players_advanced": [],
        "playtypes_offensive": [], "playtypes_defensive": [],
    }
    packet = gen.build_packet(raw)
    assert packet["generator_version"] == "1" and "version-1 run" in packet["fallback_reason"]
    assert not packet["history_available"]


def test_from_raw_rebuild_never_overwrites_the_original(tmp_path):
    run_dir = tmp_path / "BOS_run"
    raw = run_fetch(run_dir.parent / "BOS_run", FakeClient({"2026-27": None, "2025-26": league_rows()}))
    (run_dir / "prompt.md").write_text("ORIGINAL", encoding="utf-8")
    assert gen.main(["--from-raw", str(run_dir)]) == 0
    assert (run_dir / "prompt.md").read_text(encoding="utf-8") == "ORIGINAL"
    rebuilt = list(run_dir.glob("rebuild-*/prompt.md"))
    assert len(rebuilt) == 1 and "source run BOS_run" in rebuilt[0].read_text(encoding="utf-8")
    assert raw["meta"]["generator_version"] == gen.GENERATOR_VERSION
