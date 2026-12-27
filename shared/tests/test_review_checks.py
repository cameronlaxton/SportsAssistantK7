"""A review may only confirm a pick after checking the players whose news would cancel it."""
import csv
import gzip
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

import bet_ledger as bl
import daily as d
import ledger_brief
import review_checks as rc
from test_bet_ledger import prop, run, write_board
from test_daily import GAME, KEY, fake, state

AT = datetime(2026, 1, 10, 18, 20, tzinfo=ZoneInfo("America/New_York"))
TEAMS = {"AAA": {"Test Player", "Rui Example", "Tim Hill", "Sam Hill", "Nick Alpha-Walker", "José Peña"},
         "BBB": {"Lee Walker", "Ann Green Jr."}, "CCC": {"Far Away"}}


def entry(**kw):
    return {**dict(game=dict(away="AAA", home="BBB"), market="player_prop",
                   selection=dict(player="Test Player")), **kw}


def names(e):
    return [(n["players"], n["status"]) for n in rc.needed(e, TEAMS)]


@pytest.mark.parametrize("text,expected", [
    ("News that Example or Hill is out.", ["Hill (AAA/BBB)", "Rui Example"]),  # two Hills
    ("Sam Hill sitting.", ["Sam Hill"]),
    ("Alpha-Walker sitting.", ["Nick Alpha-Walker"]),                     # not Lee Walker
    ("Pena's return, or a green light.", ["José Peña"]),
    ("Green on a limit.", ["Ann Green Jr."]),
    ("Player on a minutes limit, or a line of 5.5. Away wins.", []),      # own player; another game's player
])
def test_names_in_the_falsifier(text, expected):
    assert names(entry(falsifier=text)) == [([n], None) for n in expected]


def test_requires_and_conditions():
    e = entry(requires=[dict(player="Test Player", status="plays"), dict(player=["Sam Hill", "Lee Walker"], status="out")],
              conditions=["Test Player plays", "Hill or Walker out", d.NBA_CONDITION], falsifier="Example back.")
    assert names(e) == [(["Sam Hill", "Lee Walker"], "out"), (["Rui Example"], None)]


def test_a_group_with_the_props_own_player():
    group = lambda status: names(entry(requires=[dict(player=["Test Player", "Sam Hill"], status=status)],  # noqa: E731
                                       conditions=["Test Player or Sam Hill"]))
    assert group("out") == [(["Sam Hill"], "out")]        # if he plays, the other must be out
    assert group("plays") == []                           # his own absence voids the prop anyway


@pytest.mark.parametrize("verified", [True, False, None])
def test_nfl_unlisted_needs_the_official_inactives(monkeypatch, tmp_path, verified):
    fake(monkeypatch, tmp_path)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", sport="nfl", falsifier="Example out.")])) == 0
    eid, = state(tmp_path)
    at = GAME["start"] - d.timedelta(minutes=70)
    for name, value in dict(now=lambda: at, guard=lambda: None, captures=lambda *a: tmp_path,
                            matchup_evidence=lambda *a: "").items():
        monkeypatch.setattr(d, name, value)
    monkeypatch.setattr(rc, "nfl_names", lambda path: {"AAA": {"R.Example"}})
    answers = [dict(availability="fixture", markets=["fixture"], candidates=[], report_verified=verified,
                    player_status=[row("unlisted", player="R.Example", as_of=at.isoformat())]),
               dict(entries=[], reviews=[dict(id=eid, action="confirm", reason="x")])]
    monkeypatch.setattr(d, "ask", lambda *a: answers.pop(0))
    d.analyze("nfl", {KEY: GAME}, "final", at.date(), "gpt")
    assert state(tmp_path)[eid]["reviews"][0]["action"] == ("confirm" if verified else "unconfirmed")


def row(status="plays", **kw):
    return {**dict(player="Rui Example", status=status, source="https://example.invalid/a",
                   as_of="2026-01-10T17:30:00-05:00"), **kw}


@pytest.mark.parametrize("rows,official,ok", [
    ([row()], False, True), ([row("out")], False, True),
    ([row("unlisted")], False, False), ([row("unlisted")], True, True),   # absence counts only on the official report
    ([row("unknown")], True, False), ([row("questionable")], True, False),
    ([row(source="")], True, False), ([row(as_of="2026-01-09T20:00:00-05:00")], True, False),
    ([row(as_of="2026-01-10T19:00:00-05:00")], True, False), ([row(as_of="6 PM")], True, False),
    ([row(), row("out")], True, False), ([], True, False), (None, True, False), (["Rui Example"], True, False),
])
def test_what_counts_as_checked(rows, official, ok):
    gaps = rc.unchecked([dict(players=["Rui Example"], status=None)], rows, official=official, at=AT)
    assert gaps == ([] if ok else ["Rui Example"])


def test_required_status_must_match():
    need = [dict(players=["Rui Example", "Sam Hill"], status="plays")]
    check = lambda *rows: rc.unchecked(need, list(rows), official=False, at=AT)  # noqa: E731
    assert check(row()) == []                                             # any one of them is enough
    assert check(row("out")) == ["Rui Example or Sam Hill"]
    assert check(row("out"), row("out", player="Sam Hill")) == ["Rui Example or Sam Hill (reported out)"]


def test_downgrade():
    review = dict(action="confirm", reason="fine", unchecked="Luka")
    rc.downgrade(review, ["Hill"])
    assert review == dict(action="unconfirmed", unchecked=["Hill", "Luka"], reason="Could not check: Hill; Luka. fine")
    for action, after in (("revise", "revise"), ("withdraw", "withdraw")):
        review = dict(action=action, reason="x")
        rc.downgrade(review, ["Hill"])
        assert review["action"] == after and ("unchecked" in review) == (action == "revise")
    review = dict(action="confirm", reason="x", unchecked=[])
    rc.downgrade(review, [])
    assert review == dict(action="confirm", reason="x")


def test_name_sources(tmp_path):
    old, new = tmp_path / "raw/1", tmp_path / "raw/2"
    for folder, name in ((old, "Old Roster"), (new, "New Roster")):
        folder.mkdir(parents=True)
        (folder / "all_players.json").write_text(json.dumps([dict(DISPLAY_FIRST_LAST=name, TEAM_ABBREVIATION="AAA"),
                                                             dict(DISPLAY_FIRST_LAST="Retired", TEAM_ABBREVIATION="")]))
    (tmp_path / "game_logs_2025-26.json").write_text(json.dumps([dict(PLAYER_NAME="Played", TEAM_ABBREVIATION="AAA")]))
    assert rc.nba_names(tmp_path) == {"AAA": {"New Roster", "Played"}}
    with gzip.open(tmp_path / "p.csv.gz", "wt", newline="") as f:
        out = csv.writer(f)
        out.writerows([["posteam", *rc.PBP_NAMES], ["AAA", "J.Hill", "", "T.Example Jr."], ["", "", "", ""]])
    teams = rc.nfl_names(tmp_path / "p.csv.gz")
    assert teams == {"AAA": {"J.Hill", "T.Example Jr."}} and rc.nfl_names(tmp_path / "none.gz") == {}
    assert [n["players"] for n in rc.needed(entry(falsifier="Example inactive."), teams)] == [["T.Example Jr."]]


@pytest.mark.parametrize("agent", bl.AGENTS)
@pytest.mark.parametrize("sport", ["nba", "nfl"])
@pytest.mark.parametrize("checked", [True, False])
def test_review_without_the_injury_is_unconfirmed_and_still_graded(monkeypatch, tmp_path, agent, sport, checked):
    fake(monkeypatch, tmp_path)
    call = prop(agent=agent, sport=sport, falsifier="News that Example is out.")
    assert run(tmp_path, "add", write_board(tmp_path, [call])) == 0
    eid, = state(tmp_path)
    at = GAME["start"] - d.timedelta(minutes=40 if sport == "nba" else 70)
    for name, value in dict(now=lambda: at, guard=lambda: None, nba_ready=lambda day: None, nba_report=lambda day: None,
                            captures=lambda *a: tmp_path, matchup_evidence=lambda *a: "").items():
        monkeypatch.setattr(d, name, value)
    monkeypatch.setattr(rc, f"{sport}_names", lambda path: {call["game"]["away"]: {"Rui Example"}})
    prompts = []

    def model(prompt, who):
        prompts.append(prompt)
        if len(prompts) == 1:
            return dict(availability="fixture", markets=["fixture"], candidates=[],
                        player_status=[row(as_of=at.isoformat())] if checked else [row("unknown")])
        return dict(entries=[], reviews=[dict(id=eid, action="confirm", reason="not on the lists I saw")])
    monkeypatch.setattr(d, "ask", model)
    d.analyze(sport, {KEY: GAME}, "final", at.date(), agent)
    assert '["Rui Example"]' in prompts[0] and "player_status" in prompts[0]
    saved = state(tmp_path)[eid]
    review, = saved["reviews"]
    assert saved["voided"] is None
    if checked:
        assert review["action"] == "confirm" and "unchecked" not in review
    else:
        assert (review["action"], review["unchecked"]) == ("unconfirmed", ["Rui Example"])
        assert review["reason"] == "Could not check: Rui Example. not on the lists I saw"
    assert (" · unconfirmed · " in ledger_brief._pick_block(saved, {eid: saved})[0]) != checked
    assert ledger_brief._bet_row(saved, {eid: saved}, {})["unchecked"] == ([] if checked else ["Rui Example"])


def test_an_unconfirmed_review_must_name_someone(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="claude")])) == 0
    eid, = state(tmp_path)
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - d.timedelta(minutes=40))
    with pytest.raises(ValueError, match="Invalid review"):
        d.publish(dict(entries=[], reviews=[dict(id=eid, action="unconfirmed", reason="x")]),
                  {KEY: GAME}, "nba", "final", AT.date())


def test_brief_lists_a_runs_gaps():
    line = ledger_brief._run_line(dict(at="2026-01-10T18:00:00-05:00", status="ok", added=1, sport="nfl", stage="final",
                                       source="K7-predictions", summary="Done.", gaps=["No team totals.", "b", "c", "d"]))
    assert "1 added, 4 gaps: No team totals; b; c; ... (Done.)" in line
