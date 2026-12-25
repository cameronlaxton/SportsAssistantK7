"""nfl_team_data.py on a tiny fictional season (offline): ATS/OU, efficiency, usage, tempo, ranks."""

from datetime import datetime, timezone
import csv
import gzip
import io

import nfl_team_data as td

PBP_COLS = ["game_id", "play_id", "order_sequence", "season_type", "week", "posteam", "defteam", "pass", "rush",
            "epa", "success", "yards_gained", "sack", "interception", "fumble_lost", "pass_oe", "qb_dropback",
            "pass_attempt", "complete_pass", "passer_id", "passer_player_id", "passer", "passing_yards", "pass_touchdown", "cpoe",
            "air_yards", "receiver_player_id", "receiver_player_name", "receiving_yards", "rusher_player_id",
            "rusher_player_name", "rushing_yards", "rush_touchdown", "qtr", "drive", "score_differential",
            "half_seconds_remaining", "game_seconds_remaining", "timeout", "qb_spike", "qb_kneel",
            "two_point_attempt", "play_deleted"]


def play(gid, pid, off, de, kind, epa, *, secs, yards=5, rec=None, sack=0, drive=1, extra=None):
    r = dict.fromkeys(PBP_COLS, "")
    r.update(game_id=gid, play_id=pid, order_sequence=pid, season_type="REG", week=gid.split("_")[1].lstrip("0"),
             posteam=off, defteam=de, epa=epa, success=int(epa > 0), yards_gained=yards, sack=sack,
             interception=0, fumble_lost=0, qtr=1, drive=drive, score_differential=0,
             half_seconds_remaining=1500, game_seconds_remaining=secs, timeout=0, qb_spike=0, qb_kneel=0,
             two_point_attempt=0, play_deleted=0, rush=0)
    r["pass"] = 0
    if kind == "pass":
        r.update({"pass": 1, "qb_dropback": 1, "pass_attempt": 1, "passer_id": f"{off}-QB", "passer": f"{off}.QB",
                  "pass_oe": 10})
        if rec and not sack:
            r.update(receiver_player_id=rec, receiver_player_name=rec, air_yards=8, complete_pass=1,
                     receiving_yards=yards, passing_yards=yards, cpoe=5)
    else:
        r.update(rush=1, rusher_player_id=f"{off}-RB", rusher_player_name=f"{off}.RB", rushing_yards=yards,
                 pass_oe=-10)
    r.update(extra or {})
    return r


def write_pbp(path, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=PBP_COLS)
    w.writeheader()
    w.writerows(rows)
    path.write_bytes(gzip.compress(buf.getvalue().encode()))


GAMES = (
    "game_id,season,game_type,week,gameday,weekday,gametime,away_team,away_score,home_team,home_score,location,"
    "result,total,spread_line,total_line,away_rest,home_rest,away_qb_name,home_qb_name,roof,stadium,div_game\n"
    "2031_01_SF_SEA,2031,REG,1,2031-09-07,Sunday,13:00,SF,20,SEA,17,Home,-3,37,3,40.5,7,7,A,B,outdoors,X,1\n"
    "2031_02_SEA_SF,2031,REG,2,2031-09-14,Sunday,16:25,SEA,10,SF,13,Home,3,23,3,44,7,7,B,A,outdoors,Y,1\n"
    "2031_03_SF_SEA,2031,REG,3,2031-09-21,Sunday,20:20,SF,,SEA,,Home,,,-2.5,41,7,7,A,B,dome,X,1\n"
)


def build(tmp_path, rows):
    pbp, games = tmp_path / "pbp.csv.gz", tmp_path / "games.csv"
    write_pbp(pbp, rows)
    games.write_text(GAMES)
    return td.build(pbp, games, 2031, generated_at=datetime(2031, 9, 16, tzinfo=timezone.utc))


def rows_fixture():
    g1, g2 = "2031_01_SF_SEA", "2031_02_SEA_SF"
    return [
        play(g1, 1, "SF", "SEA", "pass", 0.5, secs=3000, yards=25, rec="WR1"),
        play(g1, 2, "SF", "SEA", "pass", -0.2, secs=2970, rec="WR2"),
        play(g1, 3, "SF", "SEA", "run", 0.1, secs=2940, yards=12),
        play(g1, 4, "SF", "SEA", "pass", -1.0, secs=2900, sack=1),           # 40 s gap counted
        play(g1, 5, "SF", "SEA", "run", 2.0, secs=2895, extra={"two_point_attempt": 1}),  # excluded
        play(g1, 6, "SEA", "SF", "run", -0.3, secs=2800, drive=2),
        play(g2, 1, "SF", "SEA", "pass", 0.4, secs=3000, rec="WR1"),
        play(g2, 2, "SEA", "SF", "pass", 0.2, secs=2900, drive=2, rec="TE"),
    ]


def test_results_against_the_line(tmp_path):
    data = build(tmp_path, rows_fixture())
    sf = data["teams"]["SF"]["results"]
    # W1: SF away, home line +3 means SF underdog by 3 (team line -3); won by 3 -> covers.
    assert [(r["team_line"], r["margin"], r["ats"], r["ou"]) for r in sf] == [(-3.0, 3.0, "W", "U"), (3.0, 3.0, "P", "U")]
    sea = data["teams"]["SEA"]["results"]
    assert [r["ats"] for r in sea] == ["L", "P"]
    assert td.record(sf, "ats", "WLP") == "1-0-1"
    nxt = data["teams"]["SF"]["next"]
    assert nxt["week"] == 3 and nxt["team_line"] == 2.5 and nxt["venue"] == "away"


def test_efficiency_excludes_two_point_tries_and_counts_sacks_as_dropbacks(tmp_path):
    data = build(tmp_path, rows_fixture())
    off = data["teams"]["SF"]["stats"]["season"]["off"]
    assert off["n_plays"] == 5 and off["n_dropbacks"] == 4 and off["n_runs"] == 1
    assert round(off["epa_play"], 3) == round((0.5 - 0.2 + 0.1 - 1.0 + 0.4) / 5, 3)
    assert off["sack_rate"] == 0.25
    assert off["explosive"] == 2 / 5  # 25-yd completion and 12-yd run
    de = data["teams"]["SF"]["stats"]["season"]["de"]
    assert de["n_plays"] == 2 and round(de["epa_play"], 3) == -0.05


def test_tempo_and_last_window(tmp_path):
    data = build(tmp_path, rows_fixture())
    off = data["teams"]["SF"]["stats"]["season"]["off"]
    assert off["n_tempo"] == 3 and off["tempo"] == (30 + 30 + 40) / 3


def test_usage_shares_and_missing_is_not_zero(tmp_path):
    data = build(tmp_path, rows_fixture())
    u = data["teams"]["SF"]["usage"]["season"]
    assert u["team_targets"] == 3 and u["rec"]["WR1"]["targets"] == 2
    page = td.render_team("SF", data)
    assert "| WR1 | 2 | 2 | 66.7% |" in page
    assert "Stats window:** 2031 regular season Weeks 1–2, 2 games (2-0)" in page
    # A team with no games has no values, shown as dashes, not zeros.
    blank = td.render_team("BUF", data)
    assert "| EPA/play | — |" in blank and "no completed games" in blank


def test_ranks_use_competition_ties():
    assert td.ranks({"A": 0.1, "B": 0.1, "C": 0.3, "D": None}, higher_first=True) == {"A": "T-2", "B": "T-2", "C": "1"}


def test_slugs_match_written_profiles():
    season = td.PROFILES_ROOT / "2026"
    assert all((season / f"{slug}.md").exists() for slug in td.TEAMS.values())
    assert td.team_name("san-francisco-49ers") == "San Francisco 49ers"


def test_turnover_counted_once_and_spike_counts_as_attempt(tmp_path):
    rows = rows_fixture()
    rows.append(play("2031_02_SEA_SF", 3, "SF", "SEA", "pass", -3.0, secs=2850, rec="WR1",
                     extra={"interception": 1, "fumble_lost": 1}))
    spike = play("2031_02_SEA_SF", 4, "SF", "SEA", "pass", -0.1, secs=2840,
                 extra={"qb_spike": 1, "receiver_player_id": "", "complete_pass": 0, "passer_id": "",
                        "passer_player_id": "SF-QB"})
    rows.append(spike)
    data = build(tmp_path, rows)
    off = data["teams"]["SF"]["stats"]["season"]["off"]
    assert off["turnovers_g"] == 0.5 and off["n_dropbacks"] == 5  # spike is not a dropback
    qb = data["teams"]["SF"]["usage"]["season"]["qbs"]["SF-QB"]
    assert qb["att"] == 5 and qb["dropbacks"] == 5  # 4 non-sack attempts + spike; 4 dropbacks + interception play
    page = td.render_team("SF", data)
    assert "SF.QB 3" in page and "First game without a final score" in page


def test_next_game_rest_uses_dates_not_the_schedule_files_stale_value(tmp_path):
    games = tmp_path / "games.csv"
    games.write_text(GAMES.replace("2031-09-21,Sunday", "2031-09-20,Saturday"))  # moved; file still says 7
    nxt = td.next_games(td.load_games(games, 2031))
    assert nxt["SF"]["rest"] == nxt["SF"]["opp_rest"] == 6
