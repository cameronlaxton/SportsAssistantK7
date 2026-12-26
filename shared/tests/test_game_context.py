"""Fictional games: what each graded pick's game was like."""
import csv

import pytest

import bet_ledger as bl
import game_context as gc
from test_bet_ledger import game_bet, prop, run, state, write_board

KEY = "2026-01-10:AAA@BBB"
PBP = ("game_date away_team home_team away_score home_score roof weather qtr desc posteam play_type two_point_attempt "
       "sack rush_attempt complete_pass incomplete_pass interception fixed_drive drive_time_of_possession").split()


def pbp(tmp_path, *, weather="Rain Temp: 41° F, Humidity: 90%, Wind: NW 18 mph", roof="outdoors", finished=True):
    base = dict.fromkeys(PBP, "0") | dict(game_date="2026-01-10", away_team="AAA", home_team="BBB", away_score="10",
                                          home_score="30", roof=roof, weather=weather, qtr="1", desc="a play")
    plays = [dict(posteam="AAA", play_type="pass", complete_pass="1", fixed_drive="1", drive_time_of_possession="5:30"),
             dict(posteam="AAA", play_type="pass", sack="1", fixed_drive="1", drive_time_of_possession="5:30"),
             dict(posteam="AAA", play_type="pass", two_point_attempt="1", complete_pass="1", fixed_drive="1",
                  drive_time_of_possession="5:30"),
             dict(posteam="BBB", play_type="run", rush_attempt="1", fixed_drive="2", drive_time_of_possession="4:00"),
             dict(posteam="AAA", play_type="", fixed_drive="1", drive_time_of_possession=""),
             dict(posteam="", desc="END GAME" if finished else "a play", drive_time_of_possession="")]
    path = tmp_path / "2025.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, PBP)
        writer.writeheader()
        writer.writerows(base | p for p in plays)
    return path


def row(player, team, day, minutes, *, home=False, opp="BBB", game=None, pts=10):
    return dict(PLAYER_NAME=player, TEAM_ABBREVIATION=team, GAME_ID=game or day, GAME_DATE=day + "T00:00:00",
                MATCHUP=f"{team} vs. {opp}" if home else f"{team} @ {opp}", MIN=minutes, PTS=pts, FGA=8, FTA=2,
                OREB=1, TOV=1)


def test_nfl_facts_and_tags(tmp_path):
    facts = gc.nfl_facts({KEY: set()}, [pbp(tmp_path)])[KEY]
    assert facts["score"] == [10, 30] and not facts["overtime"]
    assert facts["weather"] == dict(roof="outdoors", sky="Rain", temp_f=41, wind_mph=18)
    # a sack is not a pass attempt, a two-point try is neither, and a drive's clock counts once, blank rows aside
    assert facts["teams"]["AAA"] == dict(pass_attempts=1, sacks_taken=1, rushes=0, possession_s=330)
    assert gc.game_tags("nfl", facts) == {"rain", "wind_15", "blowout"}


def test_unfinished_game_waits(tmp_path):
    assert gc.nfl_facts({KEY: set()}, [pbp(tmp_path, finished=False)]) == {}


@pytest.mark.parametrize("weather, roof, expected", [
    ("Rainy Temp: 61° F, Wind: NW 20 mph", "closed", {"indoors"}),      # outdoor weather under a closed roof
    ("Cloudy Temp: 28° F, Wind: W 3 mph", "outdoors", {"dry", "cold"}),
    ("Cloudy, chance of rain Temp: 50° F, Wind: 5 mph", "outdoors", set()),   # neither rain nor known dry
    ("Temp: 50° F, Humidity: 41%, Wind: mph", "outdoors", set()),       # sky not reported is not dry
    ("Light Snow Temp: 30° F, Wind: 5 mph", "open", {"snow", "cold"}),
])
def test_weather_is_not_guessed(tmp_path, weather, roof, expected):
    facts = gc.nfl_facts({KEY: set()}, [pbp(tmp_path, weather=weather, roof=roof)])[KEY]
    assert gc.game_tags("nfl", facts) - {"blowout"} == expected


def test_nba_facts(tmp_path):
    days = [f"2026-01-0{d}" for d in range(4, 10)]
    rows = [r for d in days for r in (row("Pat Doe", "AAA", d, 30), row("Sam Roe", "CCC", d, 30, home=True, opp="AAA"))]
    rows += [row("Pat Doe", "AAA", "2026-01-10", 12, pts=99), row("Lee Poe", "BBB", "2026-01-10", 30, home=True, opp="AAA", pts=98)]
    facts = gc.nba_facts({KEY: {"Pat Doe", "Not Listed"}}, rows)[KEY]
    assert facts["score"] == [99, 98] and facts["back_to_back"] == ["AAA"]
    assert facts["players"]["Not Listed"] is None
    assert facts["players"]["Pat Doe"] == dict(team="AAA", min=12, fga=8, usual_min=30, usual_fga=8, usual_games=6)
    entry = dict(sport="nba", selection=dict(player="Pat Doe", side="over"))
    assert {"low_minutes", "back_to_back", "close"} <= gc.pick_tags(entry, facts)
    assert "back_to_back" not in gc.pick_tags(dict(sport="nba", selection=dict(team="BBB")), facts)


def test_overtime_from_rounded_minutes():
    assert gc._length([dict(MIN=v) for v in [48] * 9 + [50]]) == 48
    assert gc._length([dict(MIN=53)] * 10) == 53
    assert gc._minutes("31:30") == 31.5


def graded_ledger(tmp_path):
    board = [dict(game_bet("total", "over", 44.5), agent="gpt"), dict(game_bet("total", "under", 39.5), agent="claude"),
             dict(game_bet("spread", "team", 3, "BBB"), agent="claude")]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    assert run(tmp_path, "settle", "--score", f"{KEY}=10-30", "--source", "fixture") == 0
    return tmp_path / "l.jsonl"


def test_update_covers_wins_and_losses_once(tmp_path):
    path = graded_ledger(tmp_path)
    sport = next(iter(state(tmp_path).values()))["sport"]
    assert sport == "nfl"
    assert gc.update(path, "nfl", nfl_pbp=[pbp(tmp_path, finished=False)]) == (0, [KEY])
    assert not gc.context_path(path).exists()
    assert gc.update(path, "nfl", nfl_pbp=[pbp(tmp_path)]) == (1, [])
    first = gc.context_path(path).read_bytes()
    assert gc.update(path, "nfl", nfl_pbp=[pbp(tmp_path)]) == (0, [])
    assert gc.context_path(path).read_bytes() == first
    rows = gc.record(state(tmp_path), gc.read(path))["nfl", "rain"]
    assert len(rows["games"]) == 1
    assert (rows["over"], rows["under"], rows["team"]) == ({"loss": 1}, {"loss": 1}, {"win": 1})
    bl.update_report(path)
    assert "| NFL | rain | 1 | 0-1 | 0-1 | 1-0 |" in (tmp_path / "REPORT.md").read_text()


def test_show_hides_the_current_slate(tmp_path):
    path = graded_ledger(tmp_path)
    gc.update(path, "nfl", nfl_pbp=[pbp(tmp_path)])
    st, games = state(tmp_path), gc.read(path)
    assert gc.show(st, games, before="2026-01-10") == "No graded games match."
    assert "Rain, 41 F, wind 18 mph" in gc.show(st, games, tag="rain", before="2026-01-11")


def test_notes_need_a_picked_game_and_a_source(tmp_path):
    path = graded_ledger(tmp_path)
    good = dict(game=KEY, note="Starter left hurt", source="https://example.com/recap")
    assert gc.add_notes(path, [good, good]) == 1
    assert gc.add_notes(path, [good]) == 0
    assert gc.read(path)["nfl", KEY]["facts"] is None          # a note alone does not stop the facts from being saved
    assert KEY in gc.missing(state(tmp_path), gc.read(path), "nfl")
    for bad in (dict(good, game="2026-01-10:CCC@DDD"), dict(good, source=""), dict(good, note=" "),
                dict(good, entry="nope")):
        with pytest.raises(bl.LedgerError):
            gc.add_notes(path, [bad])


def test_void_and_open_picks_do_not_count(tmp_path):
    graded_ledger(tmp_path)
    st = state(tmp_path)
    assert set(gc.missing(st, {}, "nfl")) == {KEY}
    for e in st.values():
        e["voided"] = dict(kind="withdrawn")
    assert gc.missing(st, {}, "nfl") == {}
    for e in st.values():
        e.update(voided=None, settlement=None)
    assert gc.missing(st, {}, "nfl") == {}


def test_same_matchup_in_both_leagues_stays_apart(tmp_path):
    path = graded_ledger(tmp_path)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", player="Pat Doe")])) == 0
    note = dict(game=KEY, note="Starter left hurt", source="https://example.com/recap")
    with pytest.raises(bl.LedgerError, match="both leagues"):
        gc.add_notes(path, [note])
    assert gc.add_notes(path, [dict(note, sport="nba")]) == 1
    gc.append(path, [dict(game=KEY, sport="nba", source="fixture", facts=dict(
        score=[99, 98], overtime=False, players={}, back_to_back=[], possessions=99, season_possessions=99))])
    assert set(gc.missing(state(tmp_path), gc.read(path), "nfl")) == {KEY}     # NBA facts do not stand in
    assert gc.update(path, "nfl", nfl_pbp=[pbp(tmp_path)]) == (1, [])
    assert "weather" in gc.read(path)["nfl", KEY]["facts"] and not gc.read(path)["nfl", KEY]["notes"]
    assert "rain" in gc.render(state(tmp_path), gc.read(path))


def test_bad_context_file_never_blocks_the_report(tmp_path):
    path = graded_ledger(tmp_path)
    gc.context_path(path).write_text("{broken")
    bl.update_report(path)
    report = (tmp_path / "REPORT.md").read_text()
    assert "context.jsonl could not be read" in report and "## Accuracy windows" in report
    assert gc.context_path(path).read_text() == "{broken"


def test_stale_season_folder_falls_through_to_the_next(tmp_path, monkeypatch):
    import settle_ledger
    monkeypatch.syspath_prepend(str(settle_ledger.NBA_ENGINE))
    import nba_game_logs as ngl
    path = tmp_path / "l.jsonl"
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", player="Pat Doe")])) == 0
    assert run(tmp_path, "settle", "--stat", f"{next(iter(state(tmp_path)))}=9", "--source", "fixture",
               "--source-at", "2026-01-11T12:00:00Z") == 0
    old = [row("Pat Doe", "AAA", "2026-01-08", 30), row("Lee Poe", "BBB", "2026-01-08", 30, home=True, opp="AAA")]
    new = [row("Pat Doe", "AAA", "2026-01-10", 30), row("Lee Poe", "BBB", "2026-01-10", 30, home=True, opp="AAA")]
    folders = {"2025-26": old, "2026-27": old + new}
    monkeypatch.setattr(ngl, "load_logs", lambda folder: {"2025-26": folders[folder.name]})
    assert gc.update(path, "nba") == (1, [])
    assert gc.read(path)["nba", KEY]["facts"]["players"]["Pat Doe"]["usual_games"] == 1


def test_a_box_score_that_does_not_add_up_uses_espn(tmp_path, monkeypatch):
    import settle_ledger
    monkeypatch.syspath_prepend(str(settle_ledger.NBA_ENGINE))
    import fetch_espn_game_logs as espn
    import nba_game_logs as ngl
    path = tmp_path / "l.jsonl"
    run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", player="Pat Doe")]))
    run(tmp_path, "settle", "--stat", f"{next(iter(state(tmp_path)))}=9", "--source", "fixture",
        "--source-at", "2026-01-11T12:00:00Z")

    def box(pts, **extra):
        return [dict(row("Pat Doe", "AAA", "2026-01-10", 30, pts=pts), PLUS_MINUS=-10, **extra),
                dict(row("Lee Poe", "BBB", "2026-01-10", 30, home=True, opp="AAA", pts=22), PLUS_MINUS=10, **extra)]
    monkeypatch.setattr(ngl, "load_logs", lambda folder: {"2025-26": box(15)})
    down = lambda *a: (_ for _ in ()).throw(OSError("fixture outage"))  # noqa: E731
    monkeypatch.setattr(espn, "fetch_logs", down)
    assert gc.update(path, "nba") == (0, [KEY])                          # 7 apart, plus/minus says 2: wait
    blank = [dict(r, TEAM_SCORE=s, FGA=None) for r, s in zip(box(20), (96, 98))]
    monkeypatch.setattr(espn, "fetch_logs", lambda season, fetcher: (blank, [], {}))
    assert gc.update(path, "nba") == (0, [KEY])                          # a blank counter waits, without an error
    before = dict(row("Pat Doe", "AAA", "2026-01-08", 30), FGA=None, TEAM_SCORE=90)   # blank in an earlier game
    monkeypatch.setattr(espn, "fetch_logs", lambda season, fetcher: ([before] + [
        dict(r, TEAM_SCORE=s) for r, s in zip(box(20), (96, 98))], [], {}))
    assert gc.update(path, "nba") == (1, [])
    saved = gc.read(path)["nba", KEY]
    assert saved["facts"]["players"]["Pat Doe"]["usual_games"] == 0
    assert saved["facts"]["score"] == [96, 98] and saved["source"] == "ESPN player box scores"
    assert gc._adds_up(box(20), "AAA", "BBB")
