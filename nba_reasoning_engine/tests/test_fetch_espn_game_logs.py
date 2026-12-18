"""fetch_espn_game_logs on synthetic ESPN release CSVs: row shape, filters, schedule, provenance."""
import csv
import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))

import fetch_espn_game_logs as fx  # noqa: E402
import nba_game_logs as gl  # noqa: E402

BOX_COLS = ["game_id", "season_type", "game_date", "athlete_id", "athlete_display_name", "team_id",
            "team_abbreviation", "opponent_team_abbreviation", "home_away", "team_winner", "team_score",
            "minutes", "points", "rebounds", "assists", "steals", "blocks", "turnovers", "fouls",
            "plus_minus", "field_goals_made", "field_goals_attempted", "three_point_field_goals_made",
            "three_point_field_goals_attempted", "free_throws_made", "free_throws_attempted",
            "offensive_rebounds", "defensive_rebounds", "did_not_play"]
SCHED_COLS = ["game_id", "game_date", "start_date", "neutral_site", "broadcast", "home_abbreviation",
              "away_abbreviation", "type_abbreviation"]


def box(**kw):
    base = dict(game_id="1", season_type="2", game_date="2026-11-01", athlete_id="10.0",
                athlete_display_name="Test Scorer", team_id="11", team_abbreviation="NY",
                opponent_team_abbreviation="SA", home_away="home", team_winner="True", team_score="100",
                minutes="30.0", points="25.0", rebounds="10.0", assists="4.0", steals="1.0", blocks="0.0",
                turnovers="2.0", fouls="3.0", plus_minus="5.0", field_goals_made="9.0",
                field_goals_attempted="18.0", three_point_field_goals_made="2.0",
                three_point_field_goals_attempted="6.0", free_throws_made="5.0", free_throws_attempted="6.0",
                offensive_rebounds="2.0", defensive_rebounds="8.0", did_not_play="False")
    base.update({k: str(v) for k, v in kw.items()})
    return base


def to_csv(cols, rows) -> bytes:
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=cols, restval="", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


ROWS = [
    box(),                                                                         # kept: double-double
    box(athlete_id="11.0", athlete_display_name="Bench Guy", points="75.0", minutes="12.0",
        rebounds="1.0", assists="0.0"),                                            # makes the team add up to 100
    box(athlete_id="12.0", athlete_display_name="Sat Out", minutes="", points="", did_not_play="True"),
    box(athlete_id="13.0", athlete_display_name="Playoff", season_type="3"),       # not regular season
    box(athlete_id="14.0", athlete_display_name="Star", team_abbreviation="WORLD"),  # All-Star team
    box(game_id="2", athlete_id="10.0", game_date="2026-11-03", team_abbreviation="NY",
        opponent_team_abbreviation="SA", home_away="away", team_winner="False", team_score="90",
        points="20.0", rebounds="3.0"),                                            # short: no teammate row
]
SCHEDULE = [
    dict(game_id="1", game_date="2026-11-01", start_date="2026-11-02T00:30Z", neutral_site="False",
         broadcast="NBC", home_abbreviation="NY", away_abbreviation="SA", type_abbreviation="STD"),
    dict(game_id="3", game_date="2026-11-05", start_date="2026-11-06T00:00Z", neutral_site="True",
         broadcast="", home_abbreviation="GS", away_abbreviation="UTAH", type_abbreviation="CC"),
    dict(game_id="9", game_date="2027-02-15", start_date="2027-02-16T00:00Z", neutral_site="False",
         broadcast="", home_abbreviation="WORLD", away_abbreviation="STARS", type_abbreviation="ASG"),
]


def test_rows_have_the_playergamelogs_shape_and_filters():
    rows, warnings = fx.build_rows(to_csv(BOX_COLS, ROWS), "2026-27")
    assert [r["PLAYER_NAME"] for r in rows] == ["Test Scorer", "Bench Guy", "Test Scorer"]
    first = rows[0]
    assert first["TEAM_ABBREVIATION"] == "NYK" and first["MATCHUP"] == "NYK vs. SAS"
    assert first["WL"] == "W" and first["GAME_DATE"] == "2026-11-01T00:00:00"
    assert (first["PTS"], first["REB"], first["AST"], first["FG3M"], first["MIN"]) == (25, 10, 4, 2, 30.0)
    assert first["DD2"] == 1 and first["TD3"] == 0
    assert rows[2]["MATCHUP"] == "NYK @ SAS" and rows[2]["WL"] == "L"
    assert any("game 2" in w and "90" in w for w in warnings)   # 20 kept points vs 90 final
    assert rows[2]["TEAM_SCORE"] == 90 and rows[0]["TEAM_SCORE"] == 100
    assert not any("game 1" in w for w in warnings)            # 25 + 75 == 100


def test_schedule_uses_cdn_shape_and_nba_tricodes():
    doc = fx.build_schedule(to_csv(SCHED_COLS, SCHEDULE))
    games = [g for day in doc["leagueSchedule"]["gameDates"] for g in day["games"]]
    assert [g["gameId"] for g in games] == ["1", "3"]           # All-Star game dropped
    assert games[0]["broadcasters"]["nationalBroadcasters"] == ["NBC"]
    assert games[1]["broadcasters"]["nationalBroadcasters"] == [] and games[1]["isNeutral"]
    assert (games[1]["homeTeam"]["teamTricode"], games[1]["awayTeam"]["teamTricode"]) == ("GSW", "UTA")


def run_main(tmp_path, monkeypatch):
    def fetcher(url):
        return to_csv(BOX_COLS, ROWS) if "player_box" in url else to_csv(SCHED_COLS, SCHEDULE)
    fx.main(["--season", "2026-27", "--no-previous"], fetcher=fetcher, data_root=tmp_path)
    return tmp_path / "2026-27"


def test_main_writes_what_nba_game_logs_reads(tmp_path, monkeypatch):
    season_dir = run_main(tmp_path, monkeypatch)
    source = json.loads((season_dir / "espn_source.json").read_text())
    info = source["seasons"][0]
    assert info["rows"] == 3 and info["latest_game_date"] == "2026-11-03" and info["box_bytes"] > 0
    assert "player_box_2027.csv" in info["box_url"]             # ESPN names 2026-27 as 2027
    logs = gl.load_logs(season_dir)                             # espn_source.json must not look like a log
    assert list(logs) == ["2026-27"]
    schedules = gl.load_schedules(tmp_path)
    assert schedules["1"]["national_tv"] is True and schedules["3"]["neutral"] is True
    out = gl.build_logs(logs, ["Test Scorer"], schedules=schedules, as_of="x",
                        **gl.source_labels(season_dir, sorted(season_dir.glob("game_logs_*.json"))))
    game = out["Test Scorer"]["games"][0]
    assert game["context"]["opponent"] == "SAS" and game["context"]["national_tv"] is True
    assert "ESPN" in game["evidence"]["ref"] and "nba_api" not in game["evidence"]["note"]


def test_provenance_ignored_once_logs_are_rewritten(tmp_path, monkeypatch):
    season_dir = run_main(tmp_path, monkeypatch)
    files = sorted(season_dir.glob("game_logs_*.json"))
    assert gl.espn_source(season_dir, files) is not None
    files[0].write_text("[]", encoding="utf-8")                 # e.g. update_nba_data.py ran afterwards
    assert gl.espn_source(season_dir, files) is None
    assert "update_nba_data.py" in gl.source_labels(season_dir, files)["source_ref"]


def build_slate(tmp_path, monkeypatch, *args):
    monkeypatch.setattr(gl, "DATA_ROOT", tmp_path)
    path = tmp_path / "slate.json"
    gl.main(["--season", "2026-27", "--slate", "2026-11-01", "--output", str(path), *args])
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("roster_id", [999, 10])  # disjoint ids, or an accidental numeric collision
def test_espn_slate_ignores_retained_nba_roster_and_warns(tmp_path, monkeypatch, roster_id):
    import prop_lab

    raw = tmp_path / "2026-27" / "raw" / "20261101-090000"
    raw.mkdir(parents=True)
    (raw / "all_players.json").write_text(json.dumps([
        dict(PERSON_ID=roster_id, DISPLAY_FIRST_LAST="Other Player", TEAM_ABBREVIATION="SAS")]))
    run_main(tmp_path, monkeypatch)
    doc = build_slate(tmp_path, monkeypatch)
    assert set(doc["players"]) == {"10", "11"}
    assert doc["roster"] is None and "players" not in doc["slate"]["ignored_roster"]
    snap = prop_lab.build_snapshot([doc], [])
    assert {p["team"] for p in snap["players"]} == {"NYK"}
    assert snap["pool"]["roster"]["matched"] == 0
    assert "ids differ" in prop_lab.render_page(snap)
    assert all(not t["not_in_pool"] for t in snap["pool"]["teams"])


def test_slate_uses_the_schedule_for_the_current_log_source(tmp_path, monkeypatch):
    season = run_main(tmp_path, monkeypatch)
    raw = season / "raw" / "20261101-090000"
    raw.mkdir()
    other = dict(SCHEDULE[0], game_id="888", start_date="2026-11-02T01:00Z")
    (raw / "schedule.json").write_text(json.dumps(fx.build_schedule(to_csv(SCHED_COLS, [other]))))
    doc = build_slate(tmp_path, monkeypatch, "--next-date", "2026-11-01")
    game, = doc["slate"]["games"]
    assert (game["game_id"], game["tip_utc"]) == ("1", "2026-11-02T00:30:00+00:00")
    assert doc["players"]["10"]["upcoming"]["game_id"] == "1"

    # Replacing the logs invalidates the ESPN provenance, even if both schedules stay.
    path = season / "game_logs_2026-27.json"
    rows = json.loads(path.read_text())
    for r in rows:
        if r["GAME_ID"] == "1":
            r["GAME_ID"] = "888"
    path.write_text(json.dumps(rows))
    game, = build_slate(tmp_path, monkeypatch)["slate"]["games"]
    assert (game["game_id"], game["tip_utc"]) == ("888", "2026-11-02T01:00:00+00:00")
    (raw / "schedule.json").unlink()
    game, = build_slate(tmp_path, monkeypatch)["slate"]["games"]
    assert game["game_id"] == "1"


def test_nba_slate_keeps_explicit_selectors_once_per_id(tmp_path, monkeypatch):
    import prop_lab

    run_main(tmp_path, monkeypatch)
    names = tmp_path / "names.txt"
    names.write_text("Bench Guy\n", encoding="utf-8")
    doc = build_slate(tmp_path, monkeypatch, "--player", "Test Scorer", "--players-file", str(names))
    assert list(doc["players"]) == ["Test Scorer", "Bench Guy"]
    assert len(prop_lab.build_snapshot([doc], [])["players"]) == 2


def test_season_naming():
    assert fx.espn_year("2026-27") == 2027 and fx.previous_season("2026-27") == "2025-26"
    assert fx.tricode("UTAH") == "UTA" and fx.tricode("BOS") == "BOS"


def test_na_values_and_non_nba_rows_handled_safely(tmp_path):
    csv_rows = [
        box(team_id="11.0", steals="NA", plus_minus="NaN"),
        box(game_id="9", athlete_id="", team_abbreviation="WORLD", opponent_team_abbreviation="STARS"),
    ]
    rows, warnings = fx.build_rows(to_csv(BOX_COLS, csv_rows), "2026-27")
    assert len(rows) == 1 and rows[0]["TEAM_ID"] == 11 and rows[0]["STL"] is None and rows[0]["PLUS_MINUS"] is None
    assert not any("no ESPN player id" in w for w in warnings)

    sched = fx.build_schedule(to_csv(SCHED_COLS, [
        dict(game_id="1", game_date="2026-11-01", start_date="2026-11-02T00:30Z", neutral_site="False",
             broadcast="NA", home_abbreviation="NY", away_abbreviation="SA", type_abbreviation="STD"),
        dict(game_id="2", game_date="2026-11-02", start_date="NA", neutral_site="False",
             broadcast="ESPN", home_abbreviation="NY", away_abbreviation="SA", type_abbreviation="STD"),
    ]))
    games = [g for day in sched["leagueSchedule"]["gameDates"] for g in day["games"]]
    assert [g["gameId"] for g in games] == ["1"]
    assert games[0]["broadcasters"]["nationalBroadcasters"] == []

    bad_sched = tmp_path / "2026-27" / "raw" / "espn" / "schedule.json"
    bad_sched.parent.mkdir(parents=True)
    sched["leagueSchedule"]["gameDates"][0]["games"].append({
        "gameId": "99", "gameDateTimeUTC": "not-a-date", "homeTeam": {"teamTricode": "NYK"}, "awayTeam": {"teamTricode": "SAS"},
    })
    bad_sched.write_text(json.dumps(sched), encoding="utf-8")
    assert list(gl.load_schedules(tmp_path)) == ["1"]

    season_dir = tmp_path / "2026-27"
    log = season_dir / "game_logs_2026-27.json"
    log.write_text("[]", encoding="utf-8")
    (season_dir / "espn_source.json").write_text(json.dumps({"seasons": []}), encoding="utf-8")
    assert gl.espn_source(season_dir, [log]) is None
