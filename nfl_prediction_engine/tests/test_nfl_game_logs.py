"""nfl_game_logs on a tiny fictional play-by-play and schedule: stats, tags, gaps, handoff."""
import csv
from datetime import date, datetime, timezone
import gzip
import json

import pytest

import nfl_game_logs as gl
from prop_research import report_from_dict

SCHEDULE_COLS = ["game_id", "season", "game_type", "week", "gameday", "weekday", "gametime",
                 "away_team", "away_score", "home_team", "home_score", "location", "away_rest",
                 "home_rest", "spread_line", "total_line", "div_game", "roof", "surface", "temp",
                 "wind", "away_qb_name", "home_qb_name", "away_coach", "home_coach"]
PBP_COLS = ["season", "season_type", "game_id", "posteam", "play_type", "two_point_attempt",
            "play_deleted", "sack", "qb_scramble", "pass_attempt", "complete_pass", "pass_touchdown",
            "receiver_player_id", "receiver_player_name", "air_yards", "receiving_yards",
            "passer_player_id", "passer_player_name", "passing_yards", "interception",
            "rusher_player_id", "rusher_player_name", "rushing_yards", "rush_touchdown", "qb_kneel"]

GAMES = [
    dict(game_id="2026_01_AAA_BBB", season=2026, game_type="REG", week=1, gameday="2026-09-13",
         weekday="Sunday", gametime="13:00", away_team="AAA", away_score=20, home_team="BBB",
         home_score=24, location="Home", away_rest=7, home_rest=7, spread_line=3.5, total_line=44.5,
         div_game=1, roof="outdoors", surface="grass", temp=70, wind=12, away_qb_name="Fictional A QB",
         home_qb_name="Q Back", away_coach="Coach A", home_coach="Coach B"),
    dict(game_id="2026_02_BBB_CCC", season=2026, game_type="REG", week=2, gameday="2026-09-21",
         weekday="Monday", gametime="20:15", away_team="BBB", away_score=17, home_team="CCC",
         home_score=10, location="Home", away_rest=8, home_rest=6, spread_line=-2, total_line=41,
         div_game=0, roof="dome", surface="turf", temp="", wind="", away_qb_name="Q Back",
         home_qb_name="Fictional C QB", away_coach="Coach B", home_coach="Coach C"),
    dict(game_id="2026_03_AAA_BBB", season=2026, game_type="REG", week=3, gameday="2026-09-24",
         weekday="Thursday", gametime="20:15", away_team="AAA", away_score=13, home_team="BBB",
         home_score=16, location="Home", away_rest=4, home_rest=3, spread_line=1, total_line=40,
         div_game=1, roof="outdoors", surface="grass", temp=60, wind=5, away_qb_name="Fictional A QB",
         home_qb_name="Q Back", away_coach="Coach A", home_coach="Coach B"),
    dict(game_id="2026_04_DDD_BBB", season=2026, game_type="REG", week=4, gameday="2026-10-04",
         weekday="Sunday", gametime="20:20", away_team="DDD", away_score="", home_team="BBB",
         home_score="", location="Neutral", away_rest=10, home_rest=10, spread_line=0, total_line=47,
         div_game=0, roof="closed", surface="turf", temp="", wind="", away_qb_name="",
         home_qb_name="", away_coach="Coach D", home_coach="Coach B"),
]


def play(game_id, team, play_type, **fields):
    row = {c: "" for c in PBP_COLS}
    row.update(season=2026, season_type="REG", game_id=game_id, posteam=team, play_type=play_type,
               two_point_attempt=0, play_deleted=0, sack=0, qb_scramble=0, pass_attempt=0,
               complete_pass=0, pass_touchdown=0, interception=0, rush_touchdown=0, qb_kneel=0)
    row.update(fields)
    return row


def target(game_id, team, yards=None, td=False, **extra):
    return play(game_id, team, "pass", pass_attempt=1, complete_pass=int(yards is not None),
                pass_touchdown=int(td), receiver_player_id="R1", receiver_player_name="X.Receiver",
                passer_player_id="Q1", passer_player_name="Q.Back", air_yards=8,
                receiving_yards="" if yards is None else yards, passing_yards="" if yards is None else yards,
                **extra)


PLAYS = [
    target("2026_01_AAA_BBB", "BBB", 10),
    target("2026_01_AAA_BBB", "BBB", 25, td=True),
    target("2026_01_AAA_BBB", "BBB"),
    target("2026_01_AAA_BBB", "BBB", 30, two_point_attempt=1),       # two-point try: excluded
    target("2026_01_AAA_BBB", "BBB", 40, play_deleted=1),            # deleted play: excluded
    play("2026_01_AAA_BBB", "BBB", "run", rusher_player_id="R1", rusher_player_name="X.Receiver", rushing_yards=5),
    play("2026_01_AAA_BBB", "BBB", "pass", sack=1, pass_attempt=0, passer_player_id="Q1", passer_player_name="Q.Back"),
    play("2026_01_AAA_BBB", "BBB", "qb_spike", pass_attempt=1, passer_player_id="Q1", passer_player_name="Q.Back"),
    play("2026_01_AAA_BBB", "BBB", "run", qb_scramble=1, rusher_player_id="Q1", rusher_player_name="Q.Back", rushing_yards=9),
    play("2026_01_AAA_BBB", "BBB", "run", qb_kneel=1, rusher_player_id="Q1", rusher_player_name="Q.Back", rushing_yards=-1),
    play("2026_01_AAA_BBB", "AAA", "run", rusher_player_id="S1", rusher_player_name="J.Same", rushing_yards=4),
    target("2026_02_BBB_CCC", "BBB"),
    play("2026_02_BBB_CCC", "CCC", "run", rusher_player_id="S2", rusher_player_name="J.Same", rushing_yards=3),
    play("2026_03_AAA_BBB", "BBB", "pass", pass_attempt=1, passer_player_id="Q1", passer_player_name="Q.Back"),
]


@pytest.fixture
def sources(tmp_path):
    games_path = tmp_path / "games.csv"
    with open(games_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, SCHEDULE_COLS)
        writer.writeheader()
        writer.writerows(GAMES)
    pbp_path = tmp_path / "pbp.csv.gz"
    with gzip.open(pbp_path, "wt", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, PBP_COLS)
        writer.writeheader()
        writer.writerows(PLAYS)
    (tmp_path / "pbp.csv.gz.metadata.json").write_text(
        json.dumps({"retrieved_at": "2026-09-30T12:00:00+00:00"}), encoding="utf-8")
    (tmp_path / "games.csv.metadata.json").write_text(
        json.dumps({"retrieved_at": "2026-09-30T11:00:00+00:00"}), encoding="utf-8")
    return pbp_path, games_path


def build(sources, selectors, **kwargs):
    pbp, games = sources
    return gl.build_logs([pbp], games, selectors, **kwargs)


def test_receiver_stats_exclude_two_point_and_deleted_plays(sources):
    rows = build(sources, ["X.Receiver"])["players"]["X.Receiver"]["games"]
    assert [r["game_id"] for r in rows] == ["2026_01_AAA_BBB", "2026_02_BBB_CCC"]
    s = rows[0]["stats"]
    assert (s["targets"], s["receptions"], s["receiving_yards"], s["receiving_tds"]) == (3, 2, 35, 1)
    assert (s["longest_reception"], s["rushing_attempts"], s["rushing_yards"]) == (25, 1, 5)
    assert (s["rushing_receiving_yards"], s["anytime_tds"]) == (40, 1)
    second = rows[1]["stats"]
    assert (second["targets"], second["receptions"], second["receiving_yards"]) == (1, 0, 0)


def test_quarterback_counts_spikes_sacks_and_scrambles(sources):
    s = build(sources, ["Q1"])["players"]["Q1"]["games"][0]["stats"]
    assert (s["passing_attempts"], s["passing_completions"], s["passing_yards"]) == (4, 2, 35)
    assert (s["passing_tds"], s["sacks_taken"]) == (1, 1)
    assert (s["rushing_attempts"], s["rushing_yards"], s["scrambles"]) == (1, 9, 1)  # kneel excluded
    assert (s["team_pass_attempts"], s["team_dropbacks"]) == (4, 5)
    assert s["passing_rushing_yards"] == 44


def test_situational_tags_from_the_schedule(sources):
    first, second = build(sources, ["X.Receiver"])["players"]["X.Receiver"]["games"]
    c = first["context"]
    assert (c["team"], c["opponent"], c["venue"], c["division"]) == ("BBB", "AAA", "home", True)
    assert (c["prime_time"], c["slot"], c["kickoff_et"]) == (False, "Sunday early", "13:00")
    assert (c["team_spread"], c["spread_role"], c["spread_band"]) == (-3.5, "favorite", "favored by 3-6.5")
    assert (c["implied_team_total"], c["result_margin"], c["qb"], c["wind"]) == (24.0, 4, "Q Back", 12)
    assert first["role"] == "BBB with QB Q Back"
    assert first["completed_at"] == "2026-09-13T21:00:00+00:00"  # 13:00 EDT kickoff + 4 hours
    c2 = second["context"]
    assert (c2["venue"], c2["prime_time"], c2["slot"], c2["division"]) == ("away", True, "Monday night", False)
    assert (c2["team_spread"], c2["spread_band"], c2["wind"], c2["temp"]) == (-2.0, "favored by under 3", None, None)


def test_games_without_events_become_gaps_not_zeros(sources):
    data = build(sources, ["X.Receiver"])["players"]["X.Receiver"]
    assert [g["game_id"] for g in data["gaps"]] == ["2026_03_AAA_BBB"]  # unplayed week 4 is not a gap
    assert "Confirm with snap counts" in data["gaps"][0]["reason"]
    assert data["gaps"][0]["season"] == 2026          # stamped, so Prop Lab never has to infer it
    assert all(r["game_id"] != "2026_03_AAA_BBB" for r in data["games"])


def test_next_game_suggests_situations(sources):
    up = build(sources, ["X.Receiver"], next_game="2026_04_DDD_BBB")["players"]["X.Receiver"]["upcoming"]
    assert up["team"] == "BBB"
    assert up["situations"] == {"opponent": "DDD", "venue": "neutral", "prime_time": True,
                                "division": False, "spread_role": "pick", "spread_band": "pick'em",
                                "slot": "Sunday night", "roof": "closed"}


def test_ambiguous_names_need_a_team_or_id(sources):
    players = build(sources, ["J.Same", "J.Same@AAA", "Nobody"])["players"]
    assert players["J.Same"]["games"] == [] and "several players" in players["J.Same"]["warnings"][0]
    assert players["J.Same@AAA"]["ids"] == ["S1"] and len(players["J.Same@AAA"]["games"]) == 1
    assert "No play-by-play events" in players["Nobody"]["warnings"][0]


def test_output_feeds_prop_research_with_suggested_situations(sources):
    data = build(sources, ["X.Receiver"], next_game="2026_04_DDD_BBB")
    player = data["players"]["X.Receiver"]
    assert data["sources"][0]["retrieved_at"] == "2026-09-30T12:00:00+00:00"
    spec = dict(player="X.Receiver (fictional)", stat="receptions", season=2026,
                current_role="BBB with QB Q Back", as_of="2026-10-01T12:00:00+00:00",
                thresholds=[2], games=player["games"],
                situations={k: v for k, v in player["upcoming"]["situations"].items()
                            if k in ("prime_time", "venue")},
                reference_lines=[{"label": "Fictional line", "line": 1.5}])
    report = report_from_dict(json.loads(json.dumps(spec)))
    prime = next(s for s in report["situations"] if s["label"] == "Prime time")
    assert [g["game_id"] for g in prime["games"]] == ["2026_02_BBB_CCC"]
    assert report["line_comparison"][0]["windows"]["season"]["over"] == 1


def test_players_file_adds_selectors_once(tmp_path):
    ap = gl.argparse.ArgumentParser()
    ids = tmp_path / "players.txt"
    ids.write_text("# AAA\nS1\nX.Receiver\nS1\n", encoding="utf-8")
    assert gl._selectors(ap, ["X.Receiver"], ids) == ["X.Receiver", "S1"]
    with pytest.raises(SystemExit):
        gl._selectors(ap, [], None)


def test_eastern_offset_follows_us_dst():
    assert gl.eastern_offset(date(2026, 3, 7)).total_seconds() == -5 * 3600
    assert gl.eastern_offset(date(2026, 3, 8)).total_seconds() == -4 * 3600
    assert gl.eastern_offset(date(2026, 10, 31)).total_seconds() == -4 * 3600
    assert gl.eastern_offset(date(2026, 11, 1)).total_seconds() == -5 * 3600
    assert gl.kickoff_utc("2026-12-14", "20:15") == datetime(2026, 12, 15, 1, 15, tzinfo=timezone.utc)


def test_cli_refuses_to_overwrite_inputs(sources, capsys):
    pbp, games = sources
    with pytest.raises(SystemExit):
        gl.main(["--pbp", str(pbp), "--games", str(games), "--player", "X.Receiver", "--output", str(games)])
    assert gl.main(["--pbp", str(pbp), "--games", str(games), "--player", "X.Receiver"]) == 0
    assert "X.Receiver: 2 games, 1 gaps" in capsys.readouterr().out


def test_output_feeds_the_shared_prop_lab(sources):
    import prop_lab
    data = json.loads(json.dumps(build(sources, ["X.Receiver", "Q1"])))
    legs = [dict(player="X.Receiver", stat="receptions", **prop_lab.parse_line("1+")),
            dict(player="Q1", stat="passing_attempts", **prop_lab.parse_line("2+"))]
    snap = prop_lab.build_snapshot([data], legs, now=datetime(2026, 10, 1, 12, tzinfo=timezone.utc))
    ref = snap["reference"]
    assert snap["sport"] == "NFL" and snap["filters"]["seasons"] == [2026]
    assert ref["scorable"] == ["NFL:2026:2026_01_AAA_BBB", "NFL:2026:2026_02_BBB_CCC"]
    assert ref["excluded"] == [dict(g="NFL:2026:2026_03_AAA_BBB", player="NFL:R1", reason="unconfirmed")]
    assert ref["tiles"]["all"] == dict(n=2, cleared=1, one=0, two_plus=1, push=0)
    assert [g["date"] for g in snap["games"].values()] == ["2026-09-13", "2026-09-21", "2026-09-24"]
    assert snap["inputs"][0]["sources"][0]["label"] == "pbp.csv.gz"


def test_slate_adds_the_players_of_that_gamedays_teams(sources):
    out = build(sources, [], slate_day="2026-10-04")
    assert out["slate"] == dict(date="2026-10-04", games=[dict(
        game_id="2026_04_DDD_BBB", away="DDD", home="BBB", neutral=True, tip_utc="2026-10-05T00:20:00+00:00")])
    assert sorted(out["players"]) == ["Q1", "R1"]       # latest game for BBB; J.Same last played for AAA and CCC
    assert "slate" not in build(sources, ["R1"])


def test_slate_gsis_ids_keep_searchable_names_in_prop_lab(sources):
    import prop_lab

    doc = build(sources, [], slate_day="2026-10-04")
    legs = [dict(player="Q.Back", stat="passing_attempts", **prop_lab.parse_line("2+")),
            dict(player="X.Receiver", stat="receptions", **prop_lab.parse_line("1+"))]
    snap = prop_lab.build_snapshot([doc], legs)
    assert {p["key"]: p["name"] for p in snap["players"]} == {"NFL:Q1": "Q.Back", "NFL:R1": "X.Receiver"}
    assert [l["player"] for l in snap["legs"]] == ["NFL:Q1", "NFL:R1"]


def test_slate_combines_explicit_names_and_ids_by_identity(sources):
    import prop_lab

    doc = build(sources, ["X.Receiver@BBB", "J.Same"], slate_day="2026-10-04")
    assert set(doc["players"]) == {"X.Receiver@BBB", "Q1", "J.Same"}
    assert "several players" in doc["players"]["J.Same"]["warnings"][0]
    assert len(prop_lab.build_snapshot([doc], [])["players"]) == 2


def test_rest_days_follow_game_dates_when_a_game_is_moved():
    games = [
        dict(season="2026", gameday="2026-12-26", away_team="AAA", home_team="CCC", away_rest="7", home_rest="7"),
        dict(season="2026", gameday="2026-12-20", away_team="AAA", home_team="BBB", away_rest="7", home_rest="9"),
        dict(season="2025", gameday="2025-12-28", away_team="BBB", home_team="AAA", away_rest="7", home_rest="7"),
    ]
    gl.set_rest_from_dates(games)
    assert (games[0]["away_rest"], games[0]["home_rest"]) == ("6", "7")  # CCC has no earlier game
    assert (games[1]["away_rest"], games[1]["home_rest"]) == ("7", "9")  # first game listed that season
