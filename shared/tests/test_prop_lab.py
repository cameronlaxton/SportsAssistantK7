"""Prop Lab: shared-game counts against chosen lines, on fictional builder-shaped game logs.

The acceptance table (PROP-LAB.md, "Acceptance"): Forward A points 15+, Guard B assists 5+,
Forward C points 10+ over games A-F, where Forward C did not play game D and scored 0 in F.
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess

import pytest

import prop_lab as pl
from prop_research import report_from_dict

NOW = datetime(2026, 12, 12, 14, tzinfo=timezone.utc)
DAYS = ["2026-12-01", "2026-12-03", "2026-12-05", "2026-12-07", "2026-12-09", "2026-12-11"]
OPPS = ["RVR", "MSA", "LKP", "PNC", "SLT", "CPA"]
LABEL = dict(zip("ABCDEF", (f"NBA:2026-27:00999000{i:02d}" for i in range(1, 7))))
# (points, assists, rebounds[, minutes]); None = no log row (a gap)
ROWS = {
    "Forward A": (9000001, [(15, 3, 6), (15, 2, 7), (14, 4, 5), (18, 1, 8), (20, 5, 6), (17, 2, 9)]),
    "Guard B": (9000002, [(12, 5, 3), (9, 5, 4), (14, 6, 2), (11, 5, 3), (16, 4, 5), (10, 6, 4)]),
    "Forward C": (9000003, [(8, 2, 5), (10, 1, 6), (11, 3, 4), None, (9, 2, 7), (0, 1, 3, 11)]),
}


# --------------------------------------------------------------------------------------
# Fictional inputs shaped like the builders' output
# --------------------------------------------------------------------------------------

def nba_game(gid, day, team, opp, venue, pts, ast, reb, minutes=30, season="2026-27"):
    y, m, d = map(int, day.split("-"))
    done = datetime(y, m, d, tzinfo=timezone.utc) + timedelta(hours=27, minutes=30)  # 7:30 PM ET tip + 3 h
    return dict(game_id=gid, completed_at=done.isoformat(), season=season, role=team,
                stats=dict(points=pts, assists=ast, rebounds=reb, minutes=minutes),
                context=dict(team=team, opponent=opp, venue=venue), participated=minutes > 0,
                evidence=dict(ref="fictional fixture", kind="observed", as_of="2026-12-12T12:00:00+00:00",
                              note="fictional"))


def nba_player(pid, name, rows, team="HCH"):
    games, gaps = [], []
    for i, row in enumerate(rows):
        gid = f"00999000{i + 1:02d}"
        if row is None:
            gaps.append(dict(game_id=gid, date=DAYS[i], team=team, reason="no game-log row: did not play"))
        else:
            games.append(nba_game(gid, DAYS[i], team, OPPS[i], "home" if i % 2 == 0 else "away", *row))
            if games[-1]["participated"] is False:   # the NBA builder also lists a no-minutes row as a gap
                gaps.append(dict(game_id=gid, date=DAYS[i], team=team, reason="no game-log row: did not play"))
    return dict(ids=[pid], name=name, games=games, gaps=gaps, upcoming=None, warnings=[])


def nba_doc(rows=None, extra=None, retrieved="2026-12-12T12:00:00+00:00"):
    rows = rows or ROWS
    players = {name: nba_player(pid, name, r) for name, (pid, r) in rows.items()}
    players.update(extra or {})
    return dict(tool_version="1.0.0", sport="NBA", generated_at="2026-12-12T13:00:00+00:00", seasons=["2026-27"],
                sources=[dict(path="C:/Users/someone/betting-kb/nba_reasoning_engine/data/nba/2026-27/game_logs_2026-27.json",
                              retrieved_at=retrieved)], players=players,
                notes=["fictional"])


def nfl_doc():
    """The same acceptance numbers as NFL builder output: no sport field, year seasons, no name or
    participated fields, gaps with an opponent."""
    stat_names = ("receiving_yards", "receptions", "rushing_yards")
    players = {}
    for name, (pid, rows) in ROWS.items():
        selector = name.replace(" ", ".")
        games, gaps = [], []
        for i, row in enumerate(rows):
            gid = f"2026_{i + 1:02d}_HCH_{OPPS[i]}"
            if row is None:
                gaps.append(dict(game_id=gid, date=DAYS[i], team="HCH", opponent=OPPS[i], reason="no play-by-play event"))
                continue
            y, m, d = map(int, DAYS[i].split("-"))
            done = datetime(y, m, d, 18, tzinfo=timezone.utc) + timedelta(hours=4)  # 1 PM ET kickoff + 4 h
            games.append(dict(game_id=gid, completed_at=done.isoformat(), season=2026, role="HCH with QB Q.One",
                              stats=dict(zip(stat_names, row[:3])),
                              context=dict(team="HCH", opponent=OPPS[i], venue="home" if i % 2 == 0 else "away"),
                              evidence=dict(ref="fictional", kind="derived", as_of="2026-12-12T12:00:00+00:00", note="x")))
        players[selector] = dict(ids=[f"00-00{pid}"], games=games, gaps=gaps, upcoming=None, warnings=[])
    return dict(tool_version="1.0.0", generated_at="2026-12-12T13:00:00+00:00", seasons=[2026], postseason=False,
                sources=[dict(path="/home/someone/pbp-2026.csv.gz", sha256="0" * 64, retrieved_at="2026-12-08T12:00:00+00:00",
                              retrieved_from_metadata=True)], players=players, notes=["fictional"])


def leg(player, stat, line):
    return dict(player=player, stat=stat, **pl.parse_line(line))


START = [("Forward A", "points", "15+"), ("Guard B", "assists", "5+"), ("Forward C", "points", "10+")]


def snapshot(doc=None, legs=START, **kwargs):
    return pl.build_snapshot([doc or nba_doc()], [leg(*x) for x in legs], now=NOW, **kwargs)


def legs_of(snap, *lines):
    """The snapshot's legs, with new lines by index: legs_of(snap, None, None, '8+')."""
    out = [dict(x) for x in snap["legs"]]
    for i, line in enumerate(lines):
        if line:
            out[i].update(pl.parse_line(line))
    return out


def labels(keys):
    inverse = {v: k for k, v in LABEL.items()}
    return "".join(sorted(inverse[k] for k in keys))


# --------------------------------------------------------------------------------------
# §3.5 acceptance table
# --------------------------------------------------------------------------------------

def test_shared_sample_excludes_did_not_play_and_keeps_a_real_zero():
    snap = snapshot()
    ref = snap["reference"]
    assert labels(ref["scorable"]) == "ABCEF"
    assert ref["excluded"] == [dict(g=LABEL["D"], player="NBA:9000003", reason="dnp")]
    lab = pl.Lab(snap)
    assert lab.evaluate(snap["legs"], LABEL["F"])["values"][2] == 0      # eligible, counted as a miss
    assert lab.evaluate(snap["legs"], LABEL["F"])["outcomes"][2] == "miss"


def test_ten_plus_clears_one_of_five_with_blockers():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    assert snap["reference"]["tiles"]["all"] == dict(n=5, cleared=1, one=3, two_plus=1, push=0)
    assert labels(g for g, r in snap["reference"]["results"].items() if r == "cleared") == "B"
    blockers = lab.blockers(snap["legs"], ids)
    assert {j: labels(gs) for j, gs in blockers.items()} == {0: "C", 2: "AF"}
    assert lab.evaluate(snap["legs"], LABEL["E"])["missed"] == [1, 2]


def test_eight_plus_with_legs_one_and_two_held():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    after = legs_of(snap, None, None, "8+")
    assert lab.tiles(after, ids) == dict(n=5, cleared=2, one=3, two_plus=0, push=0)
    change = lab.compare(snap["legs"], after, ids)
    assert labels(change["gained"]) == "A" and change["lost"] == [] and (change["before"], change["after"]) == (1, 2)
    assert {j: labels(gs) for j, gs in lab.blockers(after, ids).items()} == {0: "C", 1: "E", 2: "F"}
    assert lab.sample(after)["scorable"] == ids          # the sample never moves with a line


def test_over_fifteen_pushes_at_fifteen():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    over = legs_of(snap, "o15")
    assert lab.tiles(over, ids) == dict(n=5, cleared=0, one=3, two_plus=1, push=1)
    assert lab.evaluate(over, LABEL["B"])["result"] == "push"
    assert lab.evaluate(over, LABEL["A"])["outcomes"][0] == "push"


def test_moving_onto_a_whole_number_turns_misses_into_pushes_not_wins():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    change = lab.compare(legs_of(snap, "o15.5"), legs_of(snap, "o15"), ids)
    assert change["gained"] == [] and change["lost"] == [] and labels(change["to_push"]) == "B"
    back = lab.compare(legs_of(snap, "o15"), legs_of(snap, "o15.5"), ids)
    assert labels(back["from_push"]) == "B" and back["to_push"] == []


def test_fifteen_plus_equals_over_fourteen_and_a_half():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    half = legs_of(snap, "o14.5")
    assert [lab.evaluate(half, g) for g in ids] == [lab.evaluate(snap["legs"], g) for g in ids]
    assert all(lab.evaluate(half, g)["outcomes"][0] != "push" for g in ids)


def test_own_games_counts():
    ref = snapshot()["reference"]
    assert ref["legs"][0]["own"] == dict(hit=5, push=0, n=6, missing=0, dnp=0, no_minutes=0)
    assert ref["legs"][2]["own"] == dict(hit=2, push=0, n=5, missing=0, dnp=1, no_minutes=0)


def test_alternate_lines_and_nearest_easier_line():
    ref = snapshot()["reference"]
    assert ref["legs"][2]["alternates"] == [dict(value=6, all=2, alone=4), dict(value=8, all=2, alone=4),
                                            dict(value=10, all=1, alone=2), dict(value=12, all=0, alone=0),
                                            dict(value=14, all=0, alone=0)]
    assert ref["legs"][2]["easier"] == 8


def test_each_alternate_line_equals_a_single_line_evaluation():
    snap = snapshot()
    lab, ids = pl.Lab(snap), snap["reference"]["scorable"]
    for j, l in enumerate(snap["legs"]):
        for row in lab.alternates(snap["legs"], j, ids):
            trial = [dict(x, value=row["value"]) if i == j else x for i, x in enumerate(snap["legs"])]
            assert row["all"] == lab.tiles(trial, ids)["cleared"]
            assert row["alone"] == sum(pl.outcome(lab.value(trial[j], g), trial[j]) == "hit" for g in ids)


def test_tiles_add_up_to_n_in_every_window():
    snap = snapshot(legs=[("Forward A", "points", "o15"), ("Guard B", "assists", "u5"), ("Forward C", "points", "o9")])
    for t in snap["reference"]["tiles"].values():
        assert t["cleared"] + t["one"] + t["two_plus"] + t["push"] == t["n"]


def test_window_keeps_the_latest_scorable_games():
    snap = snapshot()
    ids = snap["reference"]["scorable"]
    assert pl.Lab.window(ids, 3) == ids[-3:] and labels(pl.Lab.window(ids, 3)) == "CEF"
    assert pl.Lab.window(ids, 10) == ids and pl.Lab.window(ids) == ids
    assert snap["reference"]["tiles"]["5"] == snap["reference"]["tiles"]["all"]


def test_mean_and_median_over_the_games_shown():
    leg3 = snapshot()["reference"]["legs"][2]
    assert leg3["mean"] == pytest.approx((8 + 10 + 11 + 9 + 0) / 5) and leg3["median"] == 9


# --------------------------------------------------------------------------------------
# Lines, samples and refusals
# --------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("15+", dict(type="at_least", value=15)), ("o14.5", dict(type="over", value=14.5)),
    ("Over 15", dict(type="over", value=15)), ("u5.5", dict(type="under", value=5.5)),
    ("under 3", dict(type="under", value=3)), ("0+", dict(type="at_least", value=0))])
def test_parse_line(text, expected):
    assert pl.parse_line(text) == expected


@pytest.mark.parametrize("text", ["15", "14.5+", "o14.2", "-3+", "over", "x5"])
def test_parse_line_refuses_unclear_lines(text):
    with pytest.raises(ValueError):
        pl.parse_line(text)


def test_outcome_rules():
    assert [pl.outcome(v, dict(type="at_least", value=5)) for v in (4, 5, 6)] == ["miss", "hit", "hit"]
    assert [pl.outcome(v, dict(type="over", value=5)) for v in (4, 5, 6)] == ["miss", "push", "hit"]
    assert [pl.outcome(v, dict(type="under", value=5)) for v in (4, 5, 6)] == ["hit", "push", "miss"]
    assert pl.outcome(None, dict(type="over", value=5)) is None


def test_n_plus_equals_the_half_point_over_only_for_whole_numbers():
    for v in (14, 15, 16):
        assert pl.outcome(v, pl.parse_line("15+")) == pl.outcome(v, pl.parse_line("o14.5"))
    assert pl.outcome(14.8, pl.parse_line("15+")) == "miss"        # e.g. 14.8 minutes
    assert pl.outcome(14.8, pl.parse_line("o14.5")) == "hit"


def test_a_missing_stat_leaves_the_shared_sample_and_is_listed():
    rows = dict(ROWS, **{"Guard B": (9000002, [(12, 5, 3), (9, 5, 4), (14, None, 2), (11, 5, 3), (16, 4, 5), (10, 6, 4)])})
    snap = snapshot(nba_doc(rows))
    ref = snap["reference"]
    assert labels(ref["scorable"]) == "ABEF" and ref["shared"] == 5
    assert ref["missing"] == [dict(g=LABEL["C"], legs=[1])]
    assert ref["legs"][1]["own"]["missing"] == 1
    # The same game counts for a leg that does not use the missing stat.
    points = pl.Lab(snap).sample([leg_ for leg_ in legs_of(snap)[:1]] + [dict(snap["legs"][1], stat="points")])
    assert LABEL["C"] in points["scorable"]


def test_a_stat_change_can_change_the_sample_but_a_line_cannot():
    rows = dict(ROWS, **{"Guard B": (9000002, [(12, 5, 3), (9, 5, 4), (14, None, 2), (11, 5, 3), (16, 4, 5), (10, 6, 4)])})
    snap = snapshot(nba_doc(rows))
    lab = pl.Lab(snap)
    base = lab.sample(snap["legs"])["scorable"]
    assert lab.sample(legs_of(snap, "25+", "o9.5", "u2"))["scorable"] == base
    assert lab.sample([snap["legs"][0], dict(snap["legs"][1], stat="rebounds"), snap["legs"][2]])["scorable"] != base


def test_a_duplicate_game_is_refused_with_player_and_game():
    doc = nba_doc()
    games = doc["players"]["Forward A"]["games"]
    games.append(dict(games[1]))
    with pytest.raises(pl.SnapshotError, match=r"Forward A has game 0099900002 \(2026-27\) twice"):
        snapshot(doc)


def test_no_minutes_row_is_excluded_once_with_its_reason():
    rows = dict(ROWS, **{"Forward C": (9000003, [(8, 2, 5), (10, 1, 6), (11, 3, 4), (0, 0, 0, 0), (9, 2, 7), (0, 1, 3, 11)])})
    ref = snapshot(nba_doc(rows))["reference"]
    assert ref["excluded"] == [dict(g=LABEL["D"], player="NBA:9000003", reason="no_minutes")]
    assert ref["legs"][2]["own"]["no_minutes"] == 1 and ref["legs"][2]["own"]["dnp"] == 0


def test_no_shared_games_still_gives_own_counts():
    rival = nba_player(9000004, "Center D", [(13, 2, 11)] * 6, team="NGT")
    for i, g in enumerate(rival["games"]):
        g["game_id"] = f"00999002{i + 1:02d}"
    snap = snapshot(nba_doc(extra={"Center D": rival}), legs=START[:2] + [("Center D", "rebounds", "10+")])
    ref = snap["reference"]
    assert ref["shared"] == 0 and ref["scorable"] == [] and ref["tiles"]["all"]["n"] == 0
    assert ref["legs"][2]["own"] == dict(hit=6, push=0, n=6, missing=0, dnp=0, no_minutes=0)
    assert ref["legs"][2]["alternates"][0]["all"] == 0


def test_opposing_players_join_only_on_the_game_they_shared():
    rival = dict(ids=[9000005], name="Wing R", games=[nba_game("0099900001", DAYS[0], "RVR", "HCH", "away", 21, 3, 4)],
                 gaps=[], upcoming=None, warnings=[])
    snap = snapshot(nba_doc(extra={"Wing R": rival}), legs=[("Forward A", "points", "15+"), ("Wing R", "points", "20+")])
    assert snap["reference"]["scorable"] == [LABEL["A"]]
    assert snap["games"][LABEL["A"]]["matchup"] == "RVR at HCH"


def test_the_same_player_can_carry_two_legs():
    snap = snapshot(legs=[("Forward A", "points", "15+"), ("Forward A", "rebounds", "7+")])
    assert snap["reference"]["shared"] == 6 and snap["reference"]["tiles"]["all"]["cleared"] == 3


def test_mixed_sports_and_unknown_inputs_are_refused():
    with pytest.raises(pl.SnapshotError, match="mix sports"):
        pl.build_snapshot([nba_doc(), nfl_doc()], [leg("Forward A", "points", "15+")], now=NOW)
    with pytest.raises(pl.SnapshotError, match="no 'steals' values"):
        snapshot(legs=[("Forward A", "steals", "1+")])
    with pytest.raises(pl.SnapshotError, match="matches none"):
        snapshot(legs=[("Nobody", "points", "1+")])
    doc = nba_doc(extra={"Ghost": dict(ids=[], games=[], gaps=[], upcoming=None, warnings=["player 'Ghost' not found"])})
    with pytest.raises(pl.SnapshotError, match="could not resolve 'Ghost'"):
        snapshot(doc, legs=[("Ghost", "points", "1+")])
    with pytest.raises(pl.SnapshotError, match="1 to 6 legs"):
        snapshot(legs=[])


def test_season_filter_and_gap_seasons():
    old = nba_player(9000001, "Forward A", [(30, 1, 1)] * 2)
    for i, g in enumerate(old["games"]):
        g.update(game_id=f"00999001{i:02d}", season="2025-26",
                 completed_at=(datetime(2026, 3, 1 + i, 3, 30, tzinfo=timezone.utc)).isoformat())
    doc = nba_doc()
    doc["players"]["Forward A"]["games"] = old["games"] + doc["players"]["Forward A"]["games"]
    snap = snapshot(doc, legs=[("Forward A", "points", "15+")])
    assert snap["filters"]["seasons"] == ["2025-26", "2026-27"] and snap["reference"]["shared"] == 8
    assert any(g["label"].endswith("'25") for g in snap["games"].values()) is False   # one calendar year (2026)
    only = snapshot(doc, legs=[("Forward A", "points", "15+")], seasons=["2026-27"])
    assert only["reference"]["shared"] == 6 and only["filters"]["left_out"] == 2
    gap_season = snapshot(legs=[("Forward C", "points", "10+")])["players"][2]["gaps"][0]["g"]
    assert gap_season == LABEL["D"]


def old_games(gid_prefix, days, row=(30, 1, 1)):
    """2025-26 games for the season-filter tests, completed the night of each March 2026 day."""
    return [dict(nba_game(f"{gid_prefix}{i:02d}", f"2026-03-{d:02d}", "HCH", "RVR", "home", *row, season="2025-26"))
            for i, d in enumerate(days)]


def test_a_gap_takes_its_season_before_the_season_filter():
    doc = nba_doc()
    c = doc["players"]["Forward C"]
    c["games"] = old_games("00999002", [1, 2]) + c["games"]
    c["gaps"].append(dict(game_id="0099900299", date="2026-03-05", team="HCH", reason="no game-log row: did not play"))
    legs = [("Forward C", "points", "10+")]
    every = snapshot(doc, legs=legs)["players"][2]["gaps"]
    assert [g["g"] for g in every] == ["NBA:2025-26:0099900299", LABEL["D"]]
    kept = snapshot(doc, legs=legs, seasons=["2026-27"])
    assert [g["g"] for g in kept["players"][2]["gaps"]] == [LABEL["D"]]        # the March gap stays out
    assert kept["filters"]["left_out"] == 3                                     # two games and the gap
    assert "NBA:2026-27:0099900299" not in kept["games"]


def test_a_player_with_no_games_in_the_filter_is_left_out():
    doc = nba_doc()
    doc["players"]["Center D"] = dict(ids=[9000004], name="Center D", games=old_games("00999003", [1, 2]),
                                      gaps=[], upcoming=None, warnings=[])
    snap = snapshot(doc, seasons=["2026-27"])
    assert [p["name"] for p in snap["players"]] == ["Forward A", "Guard B", "Forward C"]
    assert snap["filters"]["players_left_out"] == ["Center D"]
    assert snapshot(doc)["filters"]["players_left_out"] == []
    with pytest.raises(pl.SnapshotError, match="Center D has no 'points' values"):
        snapshot(doc, legs=[("Center D", "points", "10+")], seasons=["2026-27"])


def test_game_date_is_the_eastern_game_day():
    assert pl.game_date("2026-12-02T03:30:00+00:00") == "2026-12-01"     # 7:30 PM ET tip + 3 h
    assert pl.game_date("2026-12-02T06:30:00+00:00") == "2026-12-01"     # 10:30 PM ET tip + 3 h
    assert pl.game_date("2026-10-01T22:00:00+00:00") == "2026-10-01"     # 2 PM ET kickoff + 4 h (daylight time)


def test_source_label_comes_from_the_builder_evidence():
    assert snapshot()["source_label"] == "fictional fixture"
    doc = nba_doc()
    for entry in doc["players"].values():
        for g in entry["games"]:
            g["evidence"]["ref"] = ("ESPN player box scores via sportsdataverse-data releases (game_logs_2026-27.json) "
                                    "written by fetch_espn_game_logs.py")
    snap = snapshot(doc)
    assert snap["source_label"] == "ESPN player box scores via sportsdataverse-data releases"
    assert snap["inputs"][0]["feeds"] == [snap["source_label"]]
    assert "fetch_espn" not in json.dumps(snap)


def test_freshness_status():
    assert snapshot()["freshness"]["status"] == "current"
    stale = snapshot(nba_doc(retrieved="2026-12-10T12:00:00+00:00"))["freshness"]
    assert stale["status"] == "stale" and stale["age_hours"] == 50.0 and stale["threshold_hours"] == 36
    assert snapshot()["freshness"]["completed_through"] == "2026-12-11"


def split_inputs(c_retrieved):
    ab = {k: ROWS[k] for k in ("Forward A", "Guard B")}
    return [nba_doc(rows=ab), nba_doc(rows={"Forward C": ROWS["Forward C"]}, retrieved=c_retrieved)]


def test_freshness_is_judged_by_the_oldest_input():
    legs = [leg(*x) for x in START]
    both = pl.build_snapshot(split_inputs("2026-12-12T10:00:00+00:00"), legs, now=NOW)["freshness"]
    assert both["status"] == "current" and both["inputs"] == 2 and both["age_hours"] == 4.0
    old = pl.build_snapshot(split_inputs("2026-12-01T12:00:00+00:00"), legs, now=NOW)
    f = old["freshness"]
    assert f["status"] == "stale" and f["age_hours"] == 266.0 and f["retrieved_at"] == "2026-12-01T12:00:00+00:00"
    assert [i["retrieved_at"] for i in old["inputs"]] == ["2026-12-12T12:00:00+00:00", "2026-12-01T12:00:00+00:00"]
    assert old["reference"] == snapshot()["reference"]           # splitting the inputs changes no count
    none = pl.build_snapshot(split_inputs(None), legs, now=NOW)["freshness"]
    assert none["status"] == "stale" and none["unknown_inputs"] == 1 and none["age_hours"] == 2.0


# --------------------------------------------------------------------------------------
# NFL parity
# --------------------------------------------------------------------------------------

def test_nfl_builder_output_gives_the_same_counts():
    legs = [leg("Forward.A", "receiving_yards", "15+"), leg("Guard.B", "receptions", "5+"), leg("Forward.C", "receiving_yards", "10+")]
    snap = pl.build_snapshot([nfl_doc()], legs, now=NOW)
    ref = snap["reference"]
    assert snap["sport"] == "NFL" and snap["filters"]["seasons"] == [2026]
    assert ref["tiles"]["all"] == dict(n=5, cleared=1, one=3, two_plus=1, push=0)
    assert ref["excluded"] == [dict(g="NFL:2026:2026_04_HCH_PNC", player="NFL:00-009000003", reason="unconfirmed")]
    assert snap["stats"]["receiving_yards"]["step"] == 5          # yards lines step by 5
    assert ref["legs"][2]["alternates"] == [dict(value=0, all=3, alone=5), dict(value=5, all=2, alone=4),
                                            dict(value=10, all=1, alone=2), dict(value=15, all=0, alone=0),
                                            dict(value=20, all=0, alone=0)]
    assert ref["legs"][2]["easier"] == 5
    assert snap["freshness"]["status"] == "current" and snap["freshness"]["threshold_hours"] == 192
    assert snap["players"][0]["name"] == "Forward.A"


# --------------------------------------------------------------------------------------
# Agreement with shared/prop_research.py
# --------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, stat, line", [("Forward A", "points", 15), ("Guard B", "assists", 5),
                                              ("Forward C", "points", 10), ("Forward C", "rebounds", 5)])
def test_own_counts_agree_with_prop_research(name, stat, line):
    doc = nba_doc()
    entry = doc["players"][name]
    report = report_from_dict(dict(player=name, stat=stat, games=entry["games"], season="2026-27", current_role="HCH",
                                   as_of="2026-12-13T00:00:00+00:00", thresholds=[line],
                                   reference_lines=[dict(label="check", line=line)]))
    snap = snapshot(doc, legs=[(name, stat, f"{line}+")])
    own = snap["reference"]["legs"][0]["own"]
    hits = report["thresholds"][0]["windows"]["season"]
    assert (own["hit"], own["n"], own["missing"]) == (hits["hits"], hits["observed"], hits["missing"])
    over = pl.Lab(snap).own(dict(snap["legs"][0], type="over", value=line))
    vs = report["line_comparison"][0]["windows"]["season"]
    assert (over["hit"], over["push"], over["n"] - over["hit"] - over["push"]) == (vs["over"], vs["push"], vs["under"])


# --------------------------------------------------------------------------------------
# Page, command line and safety
# --------------------------------------------------------------------------------------

def embedded(page):
    """The snapshot the page carries, unpacked as the page unpacks it."""
    block = re.search(r'<script id="lab-data" type="application/json">(.*?)</script>', page, re.S)
    return pl.unpack_snapshot(json.loads(block.group(1)))


def test_page_embeds_the_snapshot_safely_and_loads_nothing_from_elsewhere():
    doc = nba_doc()
    doc["players"]["Forward A"]["name"] = "Forward </script><script>alert(1)</script> A"
    snap = snapshot(doc)
    page = pl.render_page(snap)
    assert embedded(page) == json.loads(json.dumps(snap))
    assert "alert(1)</script>" not in page and "__LAB_DATA__" not in page
    assert "<script src" not in page and "innerHTML" not in page and "outerHTML" not in page
    assert "insertAdjacentHTML" not in page and "document.write" not in page


def test_template_rules(monkeypatch, tmp_path):
    text = pl.TEMPLATE.read_text(encoding="utf-8")
    assert text.count(pl.SLOT) == 1
    missing = tmp_path / "nope.html"
    monkeypatch.setattr(pl, "TEMPLATE", missing)
    with pytest.raises(FileNotFoundError, match="must ship beside prop_lab.py"):
        pl.render_page(snapshot())
    twice = tmp_path / "twice.html"
    twice.write_text(text.replace("<title>", f"<title>{pl.SLOT}"), encoding="utf-8")
    monkeypatch.setattr(pl, "TEMPLATE", twice)
    with pytest.raises(ValueError, match="exactly once"):
        pl.render_page(snapshot())


def test_the_page_mirrors_every_engine_function():
    text = pl.TEMPLATE.read_text(encoding="utf-8")
    for name in ("outcome", "sample", "evaluate", "tiles", "own", "levels", "easier", "alternates", "describe", "pairs",
                 "reference"):
        assert re.search(rf"function {name}\(", text), name
    assert "SNAP.reference" in text      # the page checks itself before it shows a number


def test_cli_writes_snapshot_and_page_without_local_paths(tmp_path, capsys):
    logs = tmp_path / "logs.json"
    logs.write_text(json.dumps(nba_doc()), encoding="utf-8")
    out = tmp_path / "lab"
    code = pl.main(["build", "--logs", str(logs), "--leg", "Forward A:points:15+", "--leg", "Guard B:assists:5+",
                    "--leg", "Forward C:points:10+", "--title", "Fictional matchup", "--out", str(out)])
    assert code == 0
    text = (out / "lab.json").read_text(encoding="utf-8")
    snap = json.loads(text)
    assert snap["title"] == "Fictional matchup" and snap["inputs"][0]["sources"][0]["label"] == "game_logs_2026-27.json"
    assert "someone" not in text and str(tmp_path) not in text and "C:/" not in text
    assert embedded((out / "prop-lab.html").read_text(encoding="utf-8")) == snap
    assert "cleared all 1" in capsys.readouterr().out


def test_picks_link_is_https_only_and_optional(tmp_path):
    logs = tmp_path / "logs.json"
    logs.write_text(json.dumps(nba_doc()), encoding="utf-8")
    args = ["build", "--logs", str(logs), "--leg", "Forward A:points:15+"]
    plain = tmp_path / "plain"
    assert pl.main([*args, "--out", str(plain)]) == 0
    assert json.loads((plain / "lab.json").read_text(encoding="utf-8"))["picks_url"] is None
    linked = tmp_path / "linked"
    url = "https://example.invalid/artifact/picks"
    assert pl.main([*args, "--picks-url", url, "--out", str(linked)]) == 0
    assert embedded((linked / "prop-lab.html").read_text(encoding="utf-8"))["picks_url"] == url
    for bad in ("javascript:alert(1)", "file:///C:/Users/x/picks.html", "http://example.invalid/p", "https://u:p@example.invalid/p"):
        out = tmp_path / "bad"
        assert pl.main([*args, "--picks-url", bad, "--out", str(out)]) == 2
        assert not out.exists()


def test_builder_view_never_hands_replace_children_a_null():
    """replaceChildren(null) prints the text "null" on the page; the builder filters its optional parts."""
    text = pl.TEMPLATE.read_text(encoding="utf-8")
    start = text.index("function builderView(c)")
    body = text[start:text.index("\n}\n", start)]
    assert "replaceChildren(...[" in body and ".filter(Boolean))" in body


def test_cli_reports_bad_input_without_writing(tmp_path, capsys):
    logs = tmp_path / "logs.json"
    logs.write_text(json.dumps(nba_doc()), encoding="utf-8")
    out = tmp_path / "lab"
    assert pl.main(["build", "--logs", str(logs), "--leg", "Forward A:blocks:1+", "--out", str(out)]) == 2
    assert "no 'blocks' values" in capsys.readouterr().err and not out.exists()
    with pytest.raises(SystemExit):
        pl.main(["build", "--logs", str(logs), "--leg", "Forward A:points:15", "--out", str(out)])


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def git_repo(path, ignore):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True, env=pl.git_env())
    (path / ".gitignore").write_text(ignore, encoding="utf-8")
    return path


def test_output_inside_a_working_tree_must_be_ignored(tmp_path):
    repo = git_repo(tmp_path / "repo", "_analysis_runtime/\n")
    with pytest.raises(pl.SnapshotError, match="refusing to write"):
        pl.check_output_dir(repo / "shared" / "labs")
    pl.check_output_dir(repo / "_analysis_runtime" / "prop-lab" / "x")


def test_output_guard_needs_both_files_ignored(tmp_path):
    repo = git_repo(tmp_path / "repo", "*.json\n")          # lab.json ignored, prop-lab.html not
    with pytest.raises(pl.SnapshotError, match="refusing to write"):
        pl.check_output_dir(repo / "labs")


def test_output_guard_ignores_inherited_git_location(tmp_path, monkeypatch):
    repo = git_repo(tmp_path / "repo", "_analysis_runtime/\n")
    other = git_repo(tmp_path / "other", "labs/\n")          # another repository that ignores labs/
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    with pytest.raises(pl.SnapshotError, match="refusing to write"):
        pl.check_output_dir(repo / "labs")


def test_prop_lab_never_touches_the_ledger():
    source = Path(pl.__file__).read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+(bet_ledger|ledger_io|ledger_brief|settle_ledger)\b", source, re.M)
    assert "BET_LEDGER" not in source and "ledger.jsonl" not in source



# --------------------------------------------------------------------------------------
# Phase 1.5: player pool, current teams, rotation, pair history, duplicate legs
# --------------------------------------------------------------------------------------

def rvr_player(pid, name, games, minutes=30, opp="HCH"):
    """An RVR player: (index into DAYS, game id) pairs against opp."""
    rows = [nba_game(gid, DAYS[i], "RVR", opp, "away", 20, 4, 5, minutes) for i, gid in games]
    return dict(ids=[pid], name=name, games=rows, gaps=[], upcoming=None, warnings=[])


def two_team_doc():
    """HCH (the acceptance trio) against RVR: Wing R shared game A with them; Bench R played it in
    garbage time; Rookie R only played RVR games against other teams; Mover M played for RVR, and
    the roster now lists him with HCH."""
    doc = nba_doc()
    doc["players"].update({
        "Wing R": rvr_player(9000011, "Wing R", [(0, "0099900001")]),
        "Bench R": rvr_player(9000012, "Bench R", [(0, "0099900001")], minutes=6),
        "Rookie R": rvr_player(9000013, "Rookie R", [(2, "0099900301"), (4, "0099900302")], opp="SLT"),
        "Mover M": rvr_player(9000014, "Mover M", [(1, "0099900401"), (3, "0099900402")], opp="SLT")})
    return doc


ROSTER = dict(source="fictional roster", retrieved_at="2026-12-12T11:00:00+00:00", players={
    "9000001": dict(name="Forward A", team="HCH"), "9000002": dict(name="Guard B", team="HCH"),
    "9000003": dict(name="Forward C", team="HCH"), "9000014": dict(name="Mover M", team="HCH"),
    "9000011": dict(name="Wing R", team="RVR"), "9000012": dict(name="Bench R", team="RVR"),
    "9000013": dict(name="Rookie R", team="RVR"), "9000099": dict(name="Unlogged R", team="RVR")})


def test_pool_holds_both_teams_apart_from_the_starting_legs():
    snap = snapshot(two_team_doc(), roster=ROSTER, matchup=pl.parse_matchup("RVR at HCH"))
    pool = snap["pool"]
    assert [l["player"] for l in snap["legs"]] == ["NBA:9000001", "NBA:9000002", "NBA:9000003"]   # starting selections
    assert len(snap["players"]) == 7                                                          # the pool
    assert pool["matchup"] == dict(away="RVR", home="HCH", teams=["RVR", "HCH"], neutral=False)
    assert [t["team"] for t in pool["teams"]] == ["RVR", "HCH"]
    names = [p["name"] for p in snap["players"]]
    assert names[:3] == ["Rookie R", "Wing R", "Bench R"]          # RVR: rotation first, then the rest
    by = {p["name"]: p for p in snap["players"]}
    assert by["Wing R"]["rotation"] and not by["Bench R"]["rotation"] and by["Bench R"]["usage"] == 6
    assert pool["teams"][0]["not_in_pool"] == ["Unlogged R"] and pool["teams"][0]["roster"] == 4
    assert "15+ minutes" in pool["rotation_rule"]


def test_roster_sets_the_current_team_and_games_keep_their_team():
    by = {p["name"]: p for p in snapshot(two_team_doc(), roster=ROSTER)["players"]}
    mover = by["Mover M"]
    assert (mover["team"], mover["latest_team"], mover["team_source"]) == ("HCH", "RVR", "roster")
    assert mover["history"] == [dict(team="RVR", first=DAYS[1], last=DAYS[3], games=2)]
    assert {r["team"] for r in mover["games"]} == {"RVR"}
    plain = {p["name"]: p for p in snapshot(two_team_doc())["players"]}
    assert (plain["Mover M"]["team"], plain["Mover M"]["team_source"]) == ("RVR", "games")
    assert snapshot(two_team_doc())["pool"]["roster"] is None


def test_a_roster_with_other_ids_falls_back_to_the_games_and_says_so():
    other = dict(ROSTER, players={"espn-1": dict(name="Forward A", team="RVR")})
    snap = snapshot(two_team_doc(), roster=other)
    assert snap["pool"]["roster"]["matched"] == 0 and "ids differ" in snap["pool"]["roster"]["warning"]
    assert {p["team_source"] for p in snap["players"]} == {"games"}


def test_rotation_needs_recent_games():
    doc = two_team_doc()
    old = doc["players"]["Rookie R"]["games"][0]
    doc["players"]["Rookie R"]["games"] = [dict(old, completed_at="2026-11-01T03:30:00+00:00", game_id="0099900309")]
    by = {p["name"]: p for p in snapshot(doc)["players"]}
    assert by["Rookie R"]["last_played"] == "2026-10-31" and by["Rookie R"]["rotation"] is False


def test_nfl_rotation_counts_games_in_the_teams_last_four():
    by = {p["name"]: p for p in snapshot(nfl_doc(), legs=[("Forward.A", "receptions", "1+")])["players"]}
    assert (by["Forward.A"]["usage"], by["Forward.C"]["usage"]) == (4, 3)
    assert by["Forward.A"]["rotation"] and by["Forward.C"]["rotation"]
    doc = nfl_doc()
    c = doc["players"]["Forward.C"]
    gone = c["games"].pop(-1)
    c["gaps"].append(dict(game_id=gone["game_id"], date=DAYS[5], team="HCH", opponent=OPPS[5], reason="none"))
    by = {p["name"]: p for p in snapshot(doc, legs=[("Forward.A", "receptions", "1+")])["players"]}
    assert by["Forward.C"]["usage"] == 2 and not by["Forward.C"]["rotation"]


def test_matchup_is_read_from_the_next_game_only_when_both_teams_are_in_the_pool():
    doc = two_team_doc()
    up = dict(game_id="0099900777", team="HCH", date="2026-12-14", situations=dict(opponent="RVR", venue="away"))
    for name in ("Forward A", "Guard B"):
        doc["players"][name]["upcoming"] = up
    assert snapshot(doc)["pool"]["matchup"]["home"] == "RVR"
    doc["players"]["Forward A"]["upcoming"] = doc["players"]["Guard B"]["upcoming"] = dict(up, situations=dict(opponent="MSA", venue="home"))
    assert snapshot(doc)["pool"]["matchup"] is None        # MSA has no players here: not the lab's matchup


def test_parse_matchup():
    assert pl.parse_matchup("lac@ind") == dict(away="LAC", home="IND", teams=["LAC", "IND"], neutral=False)
    assert pl.parse_matchup("IND v LAC")["neutral"] is True
    for bad in ("IND", "IND at IND", "Indiana Pacers at LA"):
        with pytest.raises(pl.SnapshotError, match="AWAY at HOME"):
            pl.parse_matchup(bad)


def test_pair_history_explains_thin_and_empty_shared_samples():
    doc = two_team_doc()
    ref = snapshot(doc, roster=ROSTER, legs=[("Forward A", "points", "15+"), ("Guard B", "assists", "5+"),
                                             ("Wing R", "points", "20+"), ("Rookie R", "points", "20+")])["reference"]
    pairs = {(x["a"], x["b"]): x for x in ref["pairs"]}
    assert pairs[("NBA:9000001", "NBA:9000002")] == dict(a="NBA:9000001", b="NBA:9000002", shared=6, together=6,
                                                         against=0, met=None)
    assert pairs[("NBA:9000001", "NBA:9000011")] == dict(a="NBA:9000001", b="NBA:9000011", shared=1, together=0,
                                                         against=1, met=1)
    assert pairs[("NBA:9000001", "NBA:9000013")]["shared"] == 0 and pairs[("NBA:9000001", "NBA:9000013")]["met"] == 1
    assert pairs[("NBA:9000011", "NBA:9000013")] == dict(a="NBA:9000011", b="NBA:9000013", shared=0, together=0,
                                                         against=0, met=None)
    assert ref["shared"] == 0 and len(ref["pairs"]) == 6


def test_identical_legs_are_refused_but_a_second_stat_is_fine():
    with pytest.raises(pl.SnapshotError, match="leg 2 repeats Forward A points"):
        snapshot(legs=[("Forward A", "points", "15+"), ("Forward A", "points", "o20.5")])
    assert len(snapshot(legs=[("Forward A", "points", "15+"), ("Forward A", "rebounds", "7+")])["legs"]) == 2


def test_a_stamped_gap_season_beats_inference():
    doc = nba_doc()
    c = doc["players"]["Forward C"]
    c["gaps"][0]["season"] = "2025-26"                      # the builder says so, whatever the dates suggest
    kept = snapshot(doc, legs=[("Forward C", "points", "10+")], seasons=["2026-27"])
    assert kept["players"][2]["gaps"] == [] and kept["filters"]["left_out"] == 1
    every = snapshot(doc, legs=[("Forward C", "points", "10+")])
    assert [g["g"] for g in every["players"][2]["gaps"]] == ["NBA:2025-26:0099900004"]


def big_pool_doc(players=32, games=100):
    """Two teams over two seasons with every NBA stat filled; with the acceptance trio, 35 players
    (the size of Codex's IND/LAC check)."""
    stats = list(pl.STAT_ORDER["NBA"])
    out = {}
    for k in range(players):
        team, opp = ("HCH", "RVR") if k % 2 else ("RVR", "HCH")
        rows = []
        for i in range(games):
            day = (datetime(2025, 10, 21, tzinfo=timezone.utc) + timedelta(days=2 * i))
            rows.append(dict(game_id=f"G{i:04d}{team}", completed_at=(day + timedelta(hours=27)).isoformat(),
                             season="2025-26" if i < 60 else "2026-27", role=team,
                             stats={s: (i * 7 + k) % 31 + 0.25 * (s == "minutes") for s in stats},
                             context=dict(team=team, opponent=opp, venue="home"), participated=True,
                             evidence=dict(ref="fictional", kind="observed", as_of="2026-12-12T12:00:00+00:00", note="x")))
        out[f"Player {k:02d}"] = dict(ids=[9100000 + k], name=f"Player {k:02d}", games=rows,
                                      gaps=[dict(game_id=f"X{k}", date="2026-11-30", season="2026-27", team=team,
                                                 reason="dnp")], upcoming=None, warnings=[])
    return nba_doc(rows={}, extra=out)


def test_a_two_team_pool_page_stays_under_one_megabyte_and_round_trips():
    snap = snapshot(big_pool_doc(), legs=[("Player 01", "points", "10+"), ("Player 02", "assists", "5+"),
                                          ("Player 03", "rebounds", "o5.5")])
    page = pl.render_page(snap)
    assert len(page.encode("utf-8")) < 1_000_000 and len(snap["players"]) == 35
    back, snap = embedded(page), json.loads(json.dumps(snap))
    assert {k: v for k, v in back.items() if k != "players"} == {k: v for k, v in snap.items() if k != "players"}
    for p, q in zip(snap["players"], back["players"], strict=True):
        assert {k: v for k, v in p.items() if k != "games"} == {k: v for k, v in q.items() if k != "games"}
        for r, t in zip(p["games"], q["games"], strict=True):   # a stat a game did not carry comes back as None
            assert dict(r, stats={k: r["stats"].get(k) for k in snap["stats"]}) == t


def test_selectors_list_both_rosters(tmp_path, capsys):
    folder = tmp_path / "raw" / "20261216-172325"
    folder.mkdir(parents=True)
    rows = [dict(PERSON_ID=1, DISPLAY_FIRST_LAST="Zed Home", TEAM_ABBREVIATION="HCH", ROSTERSTATUS=1),
            dict(PERSON_ID=2, DISPLAY_FIRST_LAST="Amy Away", TEAM_ABBREVIATION="RVR", ROSTERSTATUS=1),
            dict(PERSON_ID=3, DISPLAY_FIRST_LAST="Al Home", TEAM_ABBREVIATION="HCH", ROSTERSTATUS=1),
            dict(PERSON_ID=4, DISPLAY_FIRST_LAST="Free Agent", TEAM_ABBREVIATION="", ROSTERSTATUS=0)]
    (folder / "all_players.json").write_text(json.dumps(rows), encoding="utf-8")
    (folder / "meta.json").write_text(json.dumps(dict(fetched_at="2026-12-16T17:23:28-05:00")), encoding="utf-8")
    roster = pl.load_roster(folder / "all_players.json")
    assert roster["retrieved_at"] == "2026-12-16T17:23:28-05:00" and roster["players"]["4"]["team"] is None
    assert pl.main(["selectors", "--roster", str(folder / "all_players.json"), "--team", "RVR", "--team", "hch"]) == 0
    assert capsys.readouterr().out.splitlines() == ["Amy Away", "Al Home", "Zed Home"]
    plain = tmp_path / "nfl.json"
    plain.write_text(json.dumps(dict(source="hand roster", retrieved_at="2026-12-10T00:00:00Z",
                                     players=[dict(id="00-0033288", name="G.Kittle", team="SF")])), encoding="utf-8")
    assert pl.main(["selectors", "--sport", "NFL", "--roster", str(plain), "--team", "SF"]) == 0
    assert capsys.readouterr().out.strip() == "00-0033288"
    assert pl.main(["selectors", "--roster", str(plain), "--team", "KC"]) == 2


def test_cli_builds_a_two_team_pool_with_roster_and_matchup(tmp_path, capsys):
    logs, roster = tmp_path / "logs.json", tmp_path / "roster.json"
    logs.write_text(json.dumps(two_team_doc()), encoding="utf-8")
    roster.write_text(json.dumps(dict(ROSTER, players=[dict(id=k, **v) for k, v in ROSTER["players"].items()])), encoding="utf-8")
    out = tmp_path / "lab"
    assert pl.main(["build", "--logs", str(logs), "--roster", str(roster), "--matchup", "RVR at HCH",
                    "--leg", "Forward A:points:15+", "--leg", "Wing R:points:20+", "--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert "7 players in the pool" in text and "RVR 3 (2 rotation), HCH 4" in text and "matchup RVR at HCH" in text
    snap = json.loads((out / "lab.json").read_text(encoding="utf-8"))
    assert snap["lab_version"] == 2 and snap["pool"]["roster"]["source"] == "fictional roster"


# --------------------------------------------------------------------------------------
# Daily slate page: every game of the day, each with default legs
# --------------------------------------------------------------------------------------

def slate_doc(*games, extra=None):
    doc = two_team_doc()
    doc["players"].update(extra or {})
    doc["slate"] = dict(date="2026-12-18", games=[
        dict(game_id=f"S{i}", away=a, home=h, neutral=False, tip_utc=f"2026-12-19T0{i}:00:00+00:00")
        for i, (a, h) in enumerate(games)])
    doc["roster"] = ROSTER
    return doc


def test_slate_lab_holds_each_game_with_its_own_default_legs():
    snap = snapshot(slate_doc(("RVR", "HCH"), ("SLT", "MSA")), legs=[])
    assert snap["title"] == "NBA slate, Dec 18, 2026"
    assert snap["slate"] == dict(date="2026-12-18", skipped=["SLT at MSA"])       # no players logged for either
    (m,) = snap["matchups"]
    assert (m["away"], m["home"], m["game_id"]) == ("RVR", "HCH", "S0")
    assert snap["legs"] == m["legs"] and snap["pool"]["matchup"]["teams"] == ["RVR", "HCH"]
    assert snap["pool"]["roster"]["source"] == "fictional roster"                   # the input's roster block
    lab = pl.Lab(snap)
    team = {p["key"]: p["team"] for p in snap["players"]}
    # RVR's top player shares no game with HCH's top two, so the third leg is HCH's third.
    assert [team[l["player"]] for l in m["legs"]] == ["HCH"] * 3
    for l in m["legs"]:
        assert (l["stat"], l["type"]) == ("points", "at_least")
        assert l["value"] == pl.default_line(lab, l["player"], "points")
    assert m["reference"] == lab.reference(m["legs"]) and snap["reference"] == m["reference"]


def test_slate_default_takes_an_opponent_who_shares_enough_games():
    twin = dict(ids=[9000021], name="Twin X", gaps=[], upcoming=None, warnings=[],
                games=[nba_game(f"00999000{i + 1:02d}", DAYS[i], "XYZ", "HCH", "away", 10 + i, 1, 1) for i in range(6)])
    snap = snapshot(slate_doc(("XYZ", "HCH"), extra={"Twin X": twin}), legs=[])
    names = {p["key"]: p["name"] for p in snap["players"]}
    legs = snap["matchups"][0]["legs"]
    assert names[legs[2]["player"]] == "Twin X" and {names[l["player"]] for l in legs[:2]} <= {"Forward A", "Guard B", "Forward C", "Mover M"}


def test_slate_without_any_playable_game_is_refused():
    with pytest.raises(pl.SnapshotError, match="no game on 2026-12-18 has players"):
        snapshot(slate_doc(("SLT", "MSA")), legs=[])


def test_slate_custom_legs_and_reference_belong_to_the_current_team_matchup():
    # Mover M last played for RVR but is now on HCH. A skipped game precedes both playable games.
    doc = slate_doc(("SLT", "MSA"), ("RVR", "ABC"), ("XYZ", "HCH"))
    snap = snapshot(doc, legs=[("Mover M", "assists", "o2.5")])
    page = embedded(pl.render_page(snap))
    first, second = page["matchups"]
    assert [first["game_id"], second["game_id"]] == ["S1", "S2"]
    assert page["pool"]["matchup"]["game_id"] == "S2"
    assert page["pool"]["matchup"]["teams"] == ["XYZ", "HCH"]
    assert second["legs"] == page["legs"] == [leg("NBA:9000014", "assists", "o2.5")]
    lab = pl.Lab(snap)
    assert second["reference"] == page["reference"] == lab.reference(second["legs"])
    assert first["reference"] == lab.reference(first["legs"])


@pytest.mark.skipif(not shutil.which("node"), reason="optional JavaScript runtime for page state checks")
def test_slate_page_selects_and_restores_the_custom_game():
    doc = slate_doc(("RVR", "ABC"), ("XYZ", "HCH"))
    page = pl.render_page(snapshot(doc, legs=[("Mover M", "assists", "o2.5")]))
    # Run the page's own initialization and change handler, stubbing only the browser and drawing.
    data = re.search(r'<script id="lab-data" type="application/json">(.*?)</script>', page, re.S).group(1)
    script = re.search(r"<script>(.*?)</script>", page, re.S).group(1)
    harness = """
        const assert = require('node:assert/strict');
        const document = {getElementById: () => ({textContent: %s}), addEventListener() {}};
        const matchMedia = () => ({addEventListener() {}});
        render = () => {};
        %s
        assert.equal(CHECK, null);
        assert.equal(M().game_id, 'S1');
        assert.ok(inPool(PLAYERS[S.legs[0].player]));
        useMatchup(0);
        assert.equal(M().game_id, 'S0');
        useMatchup(1);
        assert.equal(M().ok, true);
        assert.deepEqual(plain(S.legs), SNAP.legs);
    """ % (json.dumps(data), script)
    subprocess.run(["node", "-"], input=harness, encoding="utf-8", check=True, timeout=15)


def test_slate_rejects_legs_from_different_games_or_an_inconsistent_matchup():
    doc = slate_doc(("RVR", "ABC"), ("XYZ", "HCH"))
    with pytest.raises(pl.SnapshotError, match="matchup"):
        snapshot(doc, legs=[("Forward A", "points", "15+"), ("Wing R", "points", "10+")])
    with pytest.raises(pl.SnapshotError, match="matchup"):
        snapshot(doc, matchup=pl.parse_matchup("RVR at ABC"))
    snap = snapshot(doc, legs=[], matchup=pl.parse_matchup("XYZ at HCH"))
    assert snap["legs"] == snap["matchups"][1]["legs"]


def test_slate_page_embeds_every_matchup(tmp_path):
    snap = snapshot(slate_doc(("RVR", "HCH")), legs=[])
    back = embedded(pl.render_page(snap))
    assert back["matchups"] == snap["matchups"] and back["slate"] == snap["slate"]
    assert "Earlier slate" in pl.render_page(snap)          # the page says when it is not today's slate
