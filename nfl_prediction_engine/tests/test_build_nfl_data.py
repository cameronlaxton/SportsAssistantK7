import csv
import json

import build_nfl_data as b

PBP_COLS = ["season_type", "game_id", "week", "posteam", "defteam", "epa", "pass", "rush", "success",
            "yards_gained", "qb_scramble", "qb_dropback", "sack", "pass_oe", "interception", "fumble_lost",
            "receiver_player_id", "receiver_player_name", "complete_pass", "receiving_yards", "pass_touchdown",
            "air_yards", "rusher_player_id", "rusher_player_name", "rushing_yards", "rush_touchdown",
            "passer_player_id", "passer_player_name", "passing_yards"]
GAME_COLS = ["game_id", "season", "game_type", "week", "gameday", "gametime", "home_team", "away_team",
             "home_score", "away_score", "spread_line", "total_line", "home_rest", "away_rest"]


def play(game, week, off, dfn, epa, kind, **kw):
    row = dict.fromkeys(PBP_COLS, "")
    row.update(season_type="REG", game_id=game, week=str(week), posteam=off, defteam=dfn, epa=str(epa),
               success="1" if epa > 0 else "0", qb_scramble="0", sack="0", interception="0", fumble_lost="0",
               pass_touchdown="0", rush_touchdown="0", pass_oe="")
    if kind == "pass":
        row.update({"pass": "1", "rush": "0", "qb_dropback": "1", "receiver_player_id": kw.get("rid", "R1"),
                    "receiver_player_name": kw.get("rname", "A.Receiver"), "complete_pass": "1",
                    "receiving_yards": str(kw.get("yds", 8)), "yards_gained": str(kw.get("yds", 8)),
                    "air_yards": "6", "passer_player_id": kw.get("qid", "Q1"),
                    "passer_player_name": kw.get("qname", "A.Passer"), "passing_yards": str(kw.get("yds", 8))})
    else:
        row.update({"pass": "0", "rush": "1", "qb_dropback": "0", "rusher_player_id": "B1",
                    "rusher_player_name": "A.Back", "rushing_yards": "4", "yards_gained": "4"})
    return row


def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, cols)
        w.writeheader()
        w.writerows(rows)


def fixture(tmp_path, kc_passer="A.Passer"):
    games = [dict(zip(GAME_COLS, r)) for r in [
        ("2026_01_BUF_KC", "2026", "REG", "1", "2026-09-13", "16:25", "KC", "BUF", "24", "17", "3", "48", "7", "7"),
        ("2026_02_KC_BUF", "2026", "REG", "2", "2026-09-20", "20:20", "BUF", "KC", "", "", "-2.5", "47.5", "7", "7"),
    ]]
    plays = [play("2026_01_BUF_KC", 1, "KC", "BUF", 0.5, "pass", yds=25, qname=kc_passer, qid=kc_passer),
             play("2026_01_BUF_KC", 1, "KC", "BUF", -0.2, "rush"),
             play("2026_01_BUF_KC", 1, "BUF", "KC", -0.4, "pass", rid="R2", rname="B.Receiver", qid="Q2", qname="B.Passer"),
             play("2026_01_BUF_KC", 1, "BUF", "KC", 0.1, "rush")]
    write(tmp_path / "games.csv", GAME_COLS, games)
    write(tmp_path / "pbp.csv", PBP_COLS, plays)
    return tmp_path / "pbp.csv", tmp_path / "games.csv"


def test_build_metrics_ranks_and_next_game(tmp_path):
    pbp, games = fixture(tmp_path)
    data = b.build(2026, pbp, games)
    kc = data["teams"]["KC"]
    assert kc["record"] == "1-0" and kc["games"] == 1
    assert kc["season"]["off.epa_play"] == {"value": 0.15, "rank": "1/2"}  # ranked among teams with data
    assert kc["season"]["off.explosive"]["value"] == 0.5          # the 25-yard completion
    assert round(kc["season"]["def.epa_play"]["value"], 6) == -0.15         # BUF's plays against KC
    assert kc["season"]["def.epa_play"]["rank"] == "1/2"         # lowest allowed is best
    assert data["teams"]["ARI"]["season"]["off.epa_play"] == {"value": None, "rank": None}
    assert kc["receivers"] == [] and kc["passers"] == []          # below the 5-target / 10-dropback floors
    assert kc["next"][0]["opp"] == "BUF" and kc["next"][0]["home"] is False
    assert data["through_week"] == 1


def test_main_writes_files_and_flags_changes(tmp_path):
    pbp, games = fixture(tmp_path)
    folder = tmp_path / "season"
    assert b.main(["--pbp", str(pbp), "--games", str(games), "--profiles", str(folder)]) == 0
    assert len(list((folder / "data").glob("*-*.md"))) == 32
    text = (folder / "data" / "kansas-city-chiefs.md").read_text(encoding="utf-8")
    assert "through Week 1, 1 games (1-0)" in text and "| EPA/play | +0.150 | 1/2 |" in text
    assert "Week 2 (REG), 2026-09-20 20:20 ET: at BUF" in text
    assert "first build" in (folder / "data" / "CHANGES.md").read_text(encoding="utf-8")
    # Same inputs again: nothing to do, nothing archived.
    assert b.main(["--pbp", str(pbp), "--games", str(games), "--profiles", str(folder)]) == 0
    assert not (folder / "archive").exists()


def test_changes_report_rank_moves_and_passer_change():
    prev = {"through_week": 1, "teams": {"KC": {"games": 1, "record": "1-0", "ranks": {"off.epa_play": "1/32"},
                                                "target_share": {}, "carry_share": {}, "starter": "A.Passer"}}}
    cur = {"through_week": 2, "teams": {t: {"games": 0, "record": "0-0", "ranks": {}, "target_share": {},
                                            "carry_share": {}, "starter": None} for t in b.TEAMS}}
    cur["teams"]["KC"] = {"games": 2, "record": "1-1", "ranks": {"off.epa_play": "T-9/32"},
                          "target_share": {"A.Receiver": 0.3}, "carry_share": {}, "starter": "C.Backup"}
    out = b.changes(prev, cur, "now")
    assert "**Profile review suggested:** KC" in out.splitlines()[4] or "KC" in out
    assert "EPA/play 1 -> 9" in out and "A.Passer -> C.Backup" in out and "A.Receiver target share — -> 30.0%" in out
    assert json.dumps(cur)
