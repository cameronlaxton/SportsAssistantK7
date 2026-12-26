"""settle_ledger.nba_inputs: nba_api logs first, ESPN box scores when they are missing or stale."""
import csv
import io
import json
import sys
from pathlib import Path

import pytest

ENGINE = Path(__file__).resolve().parents[2] / "nba_reasoning_engine"
sys.path.insert(0, str(ENGINE))

import nba_game_logs as ngl  # noqa: E402
import settle_ledger as sl  # noqa: E402

COLS = ["game_id", "season_type", "game_date", "athlete_id", "athlete_display_name", "team_id",
        "team_abbreviation", "opponent_team_abbreviation", "home_away", "team_winner", "team_score",
        "minutes", "points", "rebounds", "assists", "did_not_play", "steals", "blocks", "turnovers", "fouls",
        "plus_minus", "field_goals_made", "field_goals_attempted", "three_point_field_goals_made",
        "three_point_field_goals_attempted", "free_throws_made", "free_throws_attempted",
        "offensive_rebounds", "defensive_rebounds"]


def box_csv(day="2026-12-16") -> bytes:
    rows = [dict(game_id="7", season_type="2", game_date=day, athlete_id="1", athlete_display_name="Fiction Al",
                 team_id="1", team_abbreviation="IND", opponent_team_abbreviation="BOS", home_away="home",
                 team_winner="True", team_score="110", minutes="30", points="20", rebounds="5", assists="3",
                 did_not_play="False"),
            dict(game_id="7", season_type="2", game_date=day, athlete_id="2", athlete_display_name="Other Bo",
                 team_id="2", team_abbreviation="BOS", opponent_team_abbreviation="IND", home_away="away",
                 team_winner="False", team_score="100", minutes="30", points="30", rebounds="5", assists="3",
                 did_not_play="False")]       # IND kept rows add to 20, not 110: a player row is missing
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLS, restval="", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def entries(day="2026-12-16"):
    return [dict(slate_date=day, market="player_prop", selection=dict(player="Fiction Al"))]


def pc_logs(root: Path, day: str):
    season_dir = root / "2026-27"
    season_dir.mkdir(parents=True)
    rows = [dict(PLAYER_ID=1, PLAYER_NAME="Fiction Al", TEAM_ABBREVIATION="IND", GAME_ID="0022600001",
                 GAME_DATE=f"{day}T00:00:00", MATCHUP="IND vs. BOS", WL="W", MIN=30.0, PTS=21, REB=5, AST=3)]
    (season_dir / "game_logs_2026-27.json").write_text(json.dumps(rows), encoding="utf-8")


@pytest.fixture
def data_root(tmp_path, monkeypatch):
    monkeypatch.setattr(ngl, "DATA_ROOT", tmp_path)
    return tmp_path


def test_missing_pc_logs_use_espn_and_say_so(data_root):
    logs, scores, source, notes = sl.nba_inputs(entries(), fetcher=lambda url: box_csv())
    assert source.startswith("ESPN player box scores") and "player_box_2027.csv" in source
    assert logs["players"]["Fiction Al"]["games"][0]["stats"]["points"] == 20
    assert scores == {"2026-12-16:BOS@IND": (100, 110)}     # final scores, though IND's kept rows add to 20
    assert any("missing" in n and "ESPN" in n for n in notes)


def test_fresh_pc_logs_are_used_without_downloading(data_root):
    pc_logs(data_root, "2026-12-16")
    def never(url):
        raise AssertionError("downloaded although the nba_api logs are current")
    _, _, source, notes = sl.nba_inputs(entries(), fetcher=never)
    assert source.startswith("nba_api league game logs") and not notes


def test_stale_pc_logs_fall_back_only_to_newer_espn(data_root):
    pc_logs(data_root, "2026-12-14")
    _, _, source, notes = sl.nba_inputs(entries(), fetcher=lambda url: box_csv())
    assert source.startswith("ESPN") and any("end 2026-12-14" in n for n in notes)
    _, _, source, _ = sl.nba_inputs(entries(), fetcher=lambda url: box_csv("2026-12-13"))
    assert source.startswith("nba_api")                      # ESPN is no newer: keep nba_api


def test_download_failure_keeps_pc_logs_and_notes_it(data_root):
    pc_logs(data_root, "2026-12-14")
    def down(url):
        raise SystemExit("error: HTTP 503")
    _, _, source, notes = sl.nba_inputs(entries(), fetcher=down)
    assert source.startswith("nba_api") and any("fallback unavailable" in n for n in notes)


def test_missing_older_season_uses_espn_without_dropping_fresh_season(data_root):
    pc_logs(data_root, "2026-12-16")
    seen_urls = []
    def fetch_old(url):
        seen_urls.append(url)
        return box_csv("2026-04-10")
    mixed = entries("2026-04-10") + entries("2026-12-16")
    _, scores, source, notes = sl.nba_inputs(mixed, fetcher=fetch_old)
    assert len(seen_urls) == 1 and "player_box_2026.csv" in seen_urls[0]
    assert "2026-04-10:BOS@IND" in scores and "nba_api league game logs" in source and "ESPN player box scores" in source
    assert any("missing" in n and "2026-04-10" in n for n in notes)


def test_team_score_ignores_missing_player_pts(data_root):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLS, restval="", extrasaction="ignore")
    w.writeheader()
    w.writerows([
        dict(game_id="8", season_type="2", game_date="2026-12-16", athlete_id="1", athlete_display_name="Fiction Al",
             team_id="1", team_abbreviation="IND", opponent_team_abbreviation="BOS", home_away="home",
             team_winner="True", team_score="112", minutes="30", points="", rebounds="5", assists="3",
             did_not_play="False"),
        dict(game_id="8", season_type="2", game_date="2026-12-16", athlete_id="2", athlete_display_name="Other Bo",
             team_id="2", team_abbreviation="BOS", opponent_team_abbreviation="IND", home_away="away",
             team_winner="False", team_score="105", minutes="30", points="30", rebounds="5", assists="3",
             did_not_play="False"),
    ])
    _, scores, _, _ = sl.nba_inputs(entries(), fetcher=lambda url: out.getvalue().encode())
    assert scores == {"2026-12-16:BOS@IND": (105, 112)}


def test_appearance_under_30_seconds_still_counts_as_playing(data_root):
    extra = "7,2,2026-12-16,3,Cameo Cy,1,IND,BOS,home,True,110,{},0,0,0,{}" + "," * 13 + "\n"
    call = dict(game=dict(date="2026-12-16", away="BOS", home="IND"), requires=[dict(player="Cameo Cy", status="out")])

    def verdict(row):
        return sl.check_requires(call, sl.nba_inputs(entries(), fetcher=lambda url: box_csv() + row.encode())[0]["appearances"])[0]

    assert verdict(extra.format("0", "False")) == "failed"
    assert verdict("") == "unknown"                       # never seen: not read as absent
    earlier = extra.replace("7,2,2026-12-16", "6,2,2026-12-15")
    assert verdict(earlier.format("20", "False") + extra.format("", "True")) == "met"


def test_a_brief_appearance_is_not_voided_as_a_dnp(data_root):
    row = "{},2,{},3,Cameo Cy,1,IND,BOS,home,True,110,{},4,0,0,{}" + "," * 13 + "\n"
    earlier = row.format("6", "2026-12-15", "20", "False")
    call = [dict(slate_date="2026-12-16", market="player_prop", selection=dict(player="Cameo Cy"))]

    def gaps(today):
        csv_ = box_csv() + (earlier + today).encode()
        logs, _, _, notes = sl.nba_inputs(call, fetcher=lambda url: csv_)
        return logs["players"]["Cameo Cy"]["gaps"], any("under 30 seconds" in n for n in notes)
    assert gaps(row.format("7", "2026-12-16", "0", "False")) == ([], True)      # seconds on the floor: left open
    absent, noted = gaps(row.format("7", "2026-12-16", "", "True"))
    assert [g["date"] for g in absent] == ["2026-12-16"] and not noted          # a real DNP still voids


def test_brief_appearances_survive_the_files_on_disk(data_root):
    import fetch_espn_game_logs as espn
    cameo = b"7,2,2026-12-16,3,Cameo Cy,1,IND,BOS,home,True,110,0,0,0,0,False" + b"," * 13 + b"\n"
    schedule = b"game_id,home_abbreviation,away_abbreviation,start_date,game_date,broadcast,neutral_site\n"
    espn.main(["--season", "2026-27", "--no-previous"], data_root=data_root,
              fetcher=lambda url: schedule if "schedule" in url else box_csv() + cameo)

    def no_network(url):
        raise OSError("fixture: must use the files on disk")
    seen = sl.nba_inputs(entries(), fetcher=no_network)[0]["appearances"]
    assert sl.person("Cameo Cy") in seen["games"]["2026-12-16:BOS@IND"]


def test_older_espn_files_without_brief_appearances_answer_nothing(data_root):
    import fetch_espn_game_logs as espn
    schedule = b"game_id,home_abbreviation,away_abbreviation,start_date,game_date,broadcast,neutral_site\n"
    espn.main(["--season", "2026-27", "--no-previous"], data_root=data_root,
              fetcher=lambda url: schedule if "schedule" in url else box_csv())
    path = data_root / "2026-27" / espn.SOURCE_FILE
    doc = json.loads(path.read_text(encoding="utf-8"))
    del doc["seasons"][0]["brief_appearances"]
    path.write_text(json.dumps(doc), encoding="utf-8")
    logs, scores, _, _ = sl.nba_inputs(entries())
    assert scores and logs["appearances"]["games"] == {}      # still settles; conditions stay unchecked


def test_a_box_score_that_misses_points_is_graded_from_espn(data_root, monkeypatch, tmp_path, capsys):
    import argparse
    import bet_ledger as bl
    import fetch_espn_game_logs as espn
    from test_bet_ledger import prop, run, state, write_board
    pc_logs(data_root, "2026-12-16")                                    # adds up to IND 21, not the real 110
    monkeypatch.setattr(espn, "download", lambda url: box_csv())
    call = prop(player="Fiction Al", line=20.5, game=dict(date="2026-12-16", away="BOS", home="IND"))
    assert run(tmp_path, "add", write_board(tmp_path, [call])) == 0
    path, args = tmp_path / "l.jsonl", argparse.Namespace(sport=["nba"], dry_run=False)
    key = bl.game_key(call)
    assert sl.grade(args, "2026-12-16", path, finals={key: (101, 110)}) == 0     # neither source has this final
    assert f"{key}: no box score matches the confirmed final" in capsys.readouterr().out
    assert not next(iter(state(tmp_path).values()))["settlement"]
    assert sl.grade(args, "2026-12-16", path, finals={key: (100, 110)}) == 0
    settled = next(iter(state(tmp_path).values()))["settlement"]
    assert (settled["result"], settled["actual"]) == ("loss", 20)       # ESPN's 20, not the 21 on disk
