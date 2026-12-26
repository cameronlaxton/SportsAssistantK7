"""nba_game_logs on synthetic league logs: tags, teammates, gaps, schedule, prop_research handoff."""
from datetime import datetime, timezone
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
pytest.importorskip("scipy")  # prop_research imports the shared math

import nba_game_logs as gl  # noqa: E402
from prop_research import report_from_dict  # noqa: E402

AS_OF = "2026-12-01T12:00:00+00:00"


def row(pid, name, team, gid, day, matchup, pts, minutes=30, reb=5, ast=4, fg3m=2, wl="W"):
    return {"PLAYER_ID": pid, "PLAYER_NAME": name, "TEAM_ABBREVIATION": team, "GAME_ID": gid,
            "GAME_DATE": f"{day}T00:00:00", "MATCHUP": matchup, "WL": wl, "MIN": minutes,
            "PTS": pts, "REB": reb, "AST": ast, "FG3M": fg3m, "STL": 1, "BLK": 0, "TOV": 2,
            "FGM": 8, "FGA": 16, "FG3A": 5, "FTM": 3, "FTA": 4, "OREB": 1, "DREB": 4,
            "PLUS_MINUS": 5, "DD2": 0, "TD3": 0}


@pytest.fixture
def logs():
    rows = [
        # IND home vs BOS on day 1; star and scorer both play
        row(1, "Test Scorer", "IND", "G1", "2026-11-01", "IND vs. BOS", 24),
        row(2, "Star Guard", "IND", "G1", "2026-11-01", "IND vs. BOS", 20, ast=10),
        row(9, "Opp Wing", "BOS", "G1", "2026-11-01", "BOS @ IND", 30, wl="L"),
        # back-to-back at BOS on day 2; star sits
        row(1, "Test Scorer", "IND", "G2", "2026-11-02", "IND @ BOS", 31, wl="L"),
        row(9, "Opp Wing", "BOS", "G2", "2026-11-02", "BOS vs. IND", 40),
        # day 5: scorer DNP (no row), star plays
        row(2, "Star Guard", "IND", "G3", "2026-11-05", "IND vs. NYK", 25),
        row(8, "Opp Big", "NYK", "G3", "2026-11-05", "NYK @ IND", 18, wl="L"),
        # day 7: both play at NYK; minutes as MM:SS text
        row(1, "Test Scorer", "IND", "G4", "2026-11-07", "IND @ NYK", 18, minutes="28:30"),
        row(2, "Star Guard", "IND", "G4", "2026-11-07", "IND @ NYK", 22),
        row(8, "Opp Big", "NYK", "G4", "2026-11-07", "NYK vs. IND", 12, wl="L"),
    ]
    return {"2026-27": rows}


SCHEDULE = {"G4": dict(tip_utc=datetime(2026, 11, 8, 0, 30, tzinfo=timezone.utc), national_tv=True,
                       neutral=False, home="NYK", away="IND", source="fixture"),
            "G5": dict(tip_utc=datetime(2026, 11, 9, 0, 0, tzinfo=timezone.utc), national_tv=False,
                       neutral=False, home="IND", away="MIA", source="fixture")}


def build(logs, **kwargs):
    args = dict(teammates=("Star Guard",), schedules=SCHEDULE, as_of=AS_OF)
    args.update(kwargs)
    return gl.build_logs(logs, ["Test Scorer"], **args)["Test Scorer"]


def test_stats_and_context_tags(logs):
    games = build(logs)["games"]
    assert [g["game_id"] for g in games] == ["G1", "G2", "G4"]
    g1, g2, g4 = games
    assert (g1["stats"]["points"], g1["stats"]["pra"], g1["stats"]["stocks"]) == (24, 33, 1)
    assert g4["stats"]["minutes"] == 28.5
    assert (g1["context"]["venue"], g1["context"]["opponent"], g2["context"]["venue"]) == ("home", "BOS", "away")
    assert (g1["context"]["team_points"], g1["context"]["opponent_points"], g1["context"]["result_margin"]) == (44, 30, 14)
    assert (g2["context"]["rest"], g2["context"]["back_to_back"]) == ("back-to-back", True)
    assert (g4["context"]["rest_days"], g4["context"]["rest"]) == (1, "1 day")  # team played G3 on day 5
    assert g1["context"]["rest_days"] is None


def test_teammate_and_schedule_tags(logs):
    g1, g2, g4 = build(logs)["games"]
    assert [g["context"]["with:Star Guard"] for g in (g1, g2, g4)] == [True, False, True]
    assert (g4["context"]["national_tv"], g4["context"]["tip_et"]) == (True, "19:30")
    assert g4["completed_at"] == "2026-11-08T03:30:00+00:00"   # tip + 3 hours
    assert g1["context"]["national_tv"] is None                 # not in a downloaded schedule
    assert g1["completed_at"] == "2026-11-02T09:00:00+00:00"   # date-only fallback


def test_dnp_is_a_gap_not_a_zero(logs):
    data = build(logs)
    assert [g["game_id"] for g in data["gaps"]] == ["G3"]
    assert "not a zero" in data["gaps"][0]["reason"]
    assert data["gaps"][0]["season"] == "2026-27"     # stamped, so Prop Lab never has to infer it


def test_players_file_adds_selectors_once(tmp_path):
    ap = gl.argparse.ArgumentParser()
    names = tmp_path / "players.txt"
    names.write_text("# IND\nTest Scorer\n\nStar Guard\nTest Scorer\n", encoding="utf-8")
    assert gl._selectors(ap, ["Star Guard"], names) == ["Star Guard", "Test Scorer"]
    with pytest.raises(SystemExit):
        gl._selectors(ap, [], None)


def test_custom_date_tags_and_next_game(logs):
    data = build(logs, date_tags={"rivalry_week": {"2026-11-02"}}, next_date="2026-11-08")
    assert [g["context"]["rivalry_week"] for g in data["games"]] == [False, True, False]
    assert data["upcoming"]["situations"] == {"opponent": "MIA", "venue": "home", "rest": "back-to-back",
                                              "back_to_back": True, "national_tv": False}


def test_unknown_players_warn_and_teammates_must_exist(logs):
    out = gl.build_logs(logs, ["Nobody Here"], schedules=SCHEDULE, as_of=AS_OF)
    assert out["Nobody Here"]["games"] == [] and "not found" in out["Nobody Here"]["warnings"][0]
    with pytest.raises(SystemExit):
        gl.build_logs(logs, ["Test Scorer"], teammates=("Ghost",), as_of=AS_OF)


def test_feeds_the_shared_prop_research_tool(logs):
    data = build(logs, next_date="2026-11-08")
    spec = dict(player="Test Scorer", stat="points", season="2026-27", current_role="IND",
                as_of=AS_OF, games=data["games"],
                situations={"with:Star Guard": False, "back_to_back": True},
                reference_lines=[{"label": "Fictional line", "line": 22.5}],
                projection={"volume_stat": "minutes"})
    report = report_from_dict(json.loads(json.dumps(spec)))
    without = next(s for s in report["situations"] if s["label"] == "Without Star Guard")
    assert [g["game_id"] for g in without["games"]] == ["G2"]
    vs = report["line_comparison"][0]["windows"]["season"]
    assert (vs["over"], vs["under"]) == (2, 1)
    assert report["projection"]["error"] is None and report["projection"]["mean"] > 0


def test_feeds_the_shared_prop_lab(logs):
    import prop_lab
    players = gl.build_logs(logs, ["Test Scorer", "Star Guard"], schedules=SCHEDULE, as_of=AS_OF)
    doc = json.loads(json.dumps(dict(tool_version=gl.TOOL_VERSION, sport="NBA", generated_at=AS_OF, seasons=["2026-27"],
                                     sources=[dict(path="data/nba/2026-27/game_logs_2026-27.json", retrieved_at=AS_OF)],
                                     players=players)))
    legs = [dict(player="Test Scorer", stat="points", **prop_lab.parse_line("20+")),
            dict(player="Star Guard", stat="assists", **prop_lab.parse_line("10+"))]
    snap = prop_lab.build_snapshot([doc], legs, now=datetime(2026, 12, 1, 13, tzinfo=timezone.utc))
    ref = snap["reference"]
    assert ref["scorable"] == ["NBA:2026-27:G1", "NBA:2026-27:G4"]
    assert ref["excluded"] == [dict(g="NBA:2026-27:G2", player="NBA:2", reason="dnp"),
                               dict(g="NBA:2026-27:G3", player="NBA:1", reason="dnp")]
    assert ref["tiles"]["all"] == dict(n=2, cleared=1, one=0, two_plus=1, push=0)
    assert snap["games"]["NBA:2026-27:G1"]["date"] == "2026-11-01" and snap["games"]["NBA:2026-27:G4"]["date"] == "2026-11-07"
    assert snap["games"]["NBA:2026-27:G4"]["matchup"] == "IND at NYK" and snap["freshness"]["status"] == "current"


def test_slate_takes_the_eastern_date_and_the_rostered_players(logs):
    games, ids, roster = gl.slate(logs, SCHEDULE, "2026-11-08")       # G5 tips 7 PM ET on Nov 8 (00:00 UTC Nov 9)
    assert games == [dict(game_id="G5", away="MIA", home="IND", neutral=False, tip_utc="2026-11-09T00:00:00+00:00")]
    assert ids == [1, 2] and roster is None                          # no roster: latest team from the logs
    snap = dict(source="fixture", retrieved_at=AS_OF, players={
        "1": dict(name="Test Scorer", team="IND"), "2": dict(name="Star Guard", team="BOS"),
        "77": dict(name="No Logs", team="MIA"), "9": dict(name="Opp Wing", team="BOS")})
    _, ids, roster = gl.slate(logs, SCHEDULE, "2026-11-08", snap)
    assert ids == [1]                                                # traded away; no log rows for 77
    assert set(roster["players"]) == {"1", "77"} and roster["source"] == "fixture"
    assert gl.slate(logs, SCHEDULE, "2026-11-09")[0] == []
    espn = dict(snap, players={"4431": dict(name="Test Scorer", team="IND")})    # other id namespace
    assert gl.slate(logs, SCHEDULE, "2026-11-08", espn)[1:] == ([1, 2], None)


def test_load_roster_reads_the_newest_snapshot(tmp_path):
    assert gl.load_roster(tmp_path) is None
    for stamp, team in (("20261201-090000", "BOS"), ("20261205-090000", "IND")):
        folder = tmp_path / "raw" / stamp
        folder.mkdir(parents=True)
        (folder / "all_players.json").write_text(json.dumps([
            dict(PERSON_ID=2, DISPLAY_FIRST_LAST="Star Guard", TEAM_ABBREVIATION=team, ROSTERSTATUS=1),
            dict(PERSON_ID=5, DISPLAY_FIRST_LAST="Free Agent", TEAM_ABBREVIATION="", ROSTERSTATUS=0)]))
        (folder / "meta.json").write_text(json.dumps(dict(fetched_at=f"{stamp[:4]}-12-0{stamp[7]}T14:00:00+00:00")))
    roster = gl.load_roster(tmp_path)
    assert roster["players"] == {"2": dict(name="Star Guard", team="IND"), "5": dict(name="Free Agent", team=None)}
    assert roster["retrieved_at"] == "2026-12-05T14:00:00+00:00" and "20261205-090000" in roster["source"]


def test_player_ids_select_players(logs):
    assert gl.find_player(logs["2026-27"], "2") == (2, "Star Guard")


def test_player_id_uses_latest_name_across_seasons(logs):
    logs["2025-26"] = [row(1, "Old Spelling", "BOS", "G0", "2025-11-03", "BOS @ IND", 11)]
    player = gl.build_logs(logs, ["1"], as_of=AS_OF)["1"]
    assert player["ids"] == [1] and player["name"] == "Test Scorer"
    assert [g["game_id"] for g in player["games"]] == ["G0", "G1", "G2", "G4"]


def test_unmatched_roster_falls_back_only_for_disjoint_id_sets(logs):
    roster = dict(source="fixture", retrieved_at=AS_OF, players={"88": dict(name="Other", team="IND")})
    _, ids, _ = gl.slate(logs, SCHEDULE, "2026-11-08", roster)
    assert ids == [1, 2]
    # A compatible roster can legitimately have no logged players on the slate.
    roster["players"]["1"] = dict(name="Test Scorer", team="BOS")
    _, ids, _ = gl.slate(logs, SCHEDULE, "2026-11-08", roster)
    assert ids == []


def test_names_match_without_accents():
    rows = [row(3, "Test Čenterić", "DEN", "G9", "2026-11-01", "DEN @ GSW", 20),
            row(4, "Test Center", "GSW", "G9", "2026-11-01", "GSW vs. DEN", 10)]
    assert gl.find_player(rows, "test centeric") == gl.find_player(rows, "Čenterić") == (3, "Test Čenterić")
    assert gl.find_player(rows, "Test Center") == (4, "Test Center")          # exact still wins over a longer name
    twins = [*rows, row(5, "Test Centeric", "BOS", "G8", "2026-11-01", "BOS @ IND", 9)]
    assert gl.find_player(twins, "Test Centeric") == (5, "Test Centeric")
    with pytest.raises(LookupError):
        gl.find_player(twins, "TEST CENTERIĆ")                                 # two players fit: refuse to guess
