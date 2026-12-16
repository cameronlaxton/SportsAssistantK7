"""Suggestion ledger: validation, grading, parlays, CLV and settle-from-logs, with fictional fixtures."""
import json

import pytest

import bet_ledger as bl

SEEN = "2026-01-10T18:00:00-05:00"
GAME = {"date": "2026-01-10", "away": "AAA", "home": "BBB"}


def prop(player="Test Player", stat="points", side="over", line=20.5, odds=-110, other=-110, **kw):
    e = dict(sport="nba", game=dict(GAME), market="player_prop",
             selection=dict(player=player, stat=stat, side=side, line=line),
             price=dict(odds=odds, other_side_odds=other, book="TestBook", seen_at=SEEN) if odds else None,
             stance="lean", reason="fictional", counterargument="fictional", falsifier="fictional")
    e.update(kw)
    return e


def game_bet(market, side, line, team=None, odds=-110):
    sel = dict(side=side, line=line)
    if team:
        sel["team"] = team
    return dict(sport="nfl", game=dict(GAME), market=market, selection=sel,
                price=dict(odds=odds, book="TestBook", seen_at=SEEN), stance="solid",
                reason="r", counterargument="c", falsifier="f")


def run(tmp_path, *argv):
    return bl.main(["--ledger", str(tmp_path / "l.jsonl"), *argv])


def state(tmp_path):
    return bl.fold(bl.read_events(tmp_path / "l.jsonl"))


def write_board(tmp_path, entries, name="board.json"):
    p = tmp_path / name
    p.write_text(json.dumps({"entries": entries}))
    return str(p)


# ---------------------------------------------------------------- validation

def test_unpriced_entry_becomes_watchlist_and_priced_needs_book_time():
    e = bl.validate_single(prop(odds=None))
    assert e["status"] == "watchlist" and e["id"].startswith("nba-2026-01-10-")
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(price=dict(odds=-110, book="X", seen_at="2026-01-10T18:00:00")))
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(status="suggested", odds=None))


def test_pick_standard_fields_and_conditional_need_conditions():
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(counterargument=""))
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(status="conditional"))
    assert bl.validate_single(prop(status="conditional", conditions=["X plays"]))["status"] == "conditional"


def test_team_must_be_in_game():
    with pytest.raises(bl.LedgerError):
        bl.validate_single(game_bet("spread", "team", -3.5, team="ZZZ"))


# ---------------------------------------------------------------- grading

@pytest.mark.parametrize("side,line,actual,want", [
    ("over", 20.5, 21, "win"), ("over", 20.5, 20, "loss"), ("under", 20, 20, "push"), ("under", 20.5, 0, "win")])
def test_grade_value(side, line, actual, want):
    assert bl.grade_value(side, line, actual) == want


@pytest.mark.parametrize("market,side,line,team,want", [
    ("spread", "team", -3.5, "BBB", "win"),     # home wins 24-20 by 4
    ("spread", "team", -4, "BBB", "push"),
    ("spread", "team", 3.5, "AAA", "loss"),
    ("total", "over", 43.5, None, "win"),
    ("total", "under", 44, None, "push"),
    ("moneyline", "team", None, "AAA", "loss"),
    ("team_total", "under", 20.5, "AAA", "win"),
])
def test_grade_game(market, side, line, team, want):
    e = bl.validate_single(game_bet(market, side, line if line is not None else 0, team=team))
    assert bl.grade_game(e, 20, 24) == want


# ---------------------------------------------------------------- CLV (shadow only)

def test_clv_line_and_price():
    e = bl.validate_single(prop(line=20.5, odds=-110))
    e["close"] = dict(line=21.5, odds=-110, other_side_odds=-110)
    c = bl.clv(e)
    assert c["line_points"] == 1.0 and "price_prob" not in c and "price_note" in c
    e["close"] = dict(line=20.5, odds=-130, other_side_odds=+110)
    c = bl.clv(e)
    assert c["line_points"] == 0 and c["price_prob"] > 0       # market moved toward our side
    under = bl.validate_single(prop(side="under", line=20.5))
    under["close"] = dict(line=19.5)
    assert bl.clv(under)["line_points"] == 1.0
    fav = bl.validate_single(game_bet("spread", "team", -3.5, team="BBB"))
    fav["close"] = dict(line=-4.5)
    assert bl.clv(fav)["line_points"] == 1.0


# ---------------------------------------------------------------- end to end

def test_add_settle_parlay_report(tmp_path):
    a = prop(player="Alpha One", line=20.5)
    b = prop(player="Beta Two", stat="rebounds", side="under", line=8.5, odds=+100, other=-120)
    c = prop(player="Gamma Three", line=10.5, odds=None)
    board = write_board(tmp_path, [a, b, c])
    assert run(tmp_path, "add", board) == 0
    assert run(tmp_path, "add", board) == 0          # re-adding is skipped, not duplicated
    st = state(tmp_path)
    assert len(st) == 3
    ida, idb = (bl.entry_id(bl.validate_single(x)) for x in (a, b))
    parlay = dict(kind="parlay", legs=[ida, idb], stance="lean", reason="r", counterargument="c",
                  price=dict(odds=+260, book="TestBook", seen_at=SEEN))
    assert run(tmp_path, "add", write_board(tmp_path, [parlay], "p.json")) == 2   # same game needs a note
    parlay["correlation_note"] = "fictional: legs barely related"
    assert run(tmp_path, "add", write_board(tmp_path, [parlay], "p.json")) == 0

    logs = {"generated_at": "2026-01-11T12:00:00+00:00", "players": {
        "Alpha One": {"name": "Alpha One", "games": [
            {"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00",
             "stats": {"points": 25}, "participated": True,
             "context": {"team": "BBB", "opponent": "AAA", "venue": "home",
                         "team_points": 110, "opponent_points": 100}}], "gaps": []},
        "Beta Two": {"name": "Beta Two", "games": [
            {"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00",
             "stats": {"rebounds": 6}, "participated": True,
             "context": {"team": "AAA", "opponent": "BBB", "venue": "away",
                         "team_points": 100, "opponent_points": 110}}], "gaps": []},
        "Gamma Three": {"name": "Gamma Three", "games": [],
                        "gaps": [{"game_id": "g1", "date": "2026-01-10", "team": "AAA"}]}}}
    lp = tmp_path / "logs.json"
    lp.write_text(json.dumps(logs))
    assert run(tmp_path, "settle", "--logs", str(lp)) == 0
    st = state(tmp_path)
    results = {e["selection"]["player"] if e["kind"] == "single" else "parlay": e["settlement"]["result"]
               for e in st.values()}
    assert results == {"Alpha One": "win", "Beta Two": "win", "Gamma Three": "void", "parlay": "win"}
    p = next(e for e in st.values() if e["kind"] == "parlay")
    assert bl._profit(p) == pytest.approx(2.6)

    md = tmp_path / "r.md"
    assert run(tmp_path, "report", "--markdown", str(md)) == 0
    summary = bl.summarize(state(tmp_path))
    assert summary["all singles"]["win"] == 2 and summary["all singles"]["void"] == 1
    assert summary["parlays"]["win"] == 1
    assert "not a stake size" in md.read_text()


def test_parlay_with_void_leg_reprices_and_loss_dominates(tmp_path):
    a, b, c = (prop(player=n, line=10.5, odds=+100, other=-120,
                    game=dict(GAME, away=aw)) for n, aw in (("A", "AAA"), ("B", "CCC"), ("C", "DDD")))
    for x, aw in zip((a, b, c), ("AAA", "CCC", "DDD")):
        x["game"] = dict(date="2026-01-10", away=aw, home="BBB" if aw == "AAA" else "EEE" if aw == "CCC" else "FFF")
    run(tmp_path, "add", write_board(tmp_path, [a, b, c]))
    ids = list(state(tmp_path))
    parlay = dict(kind="parlay", legs=ids, stance="watch", reason="r", counterargument="c")
    run(tmp_path, "add", write_board(tmp_path, [parlay], "p.json"))
    run(tmp_path, "settle", "--stat", f"{ids[0]}=12", "--stat", f"{ids[1]}=11", "--dnp", ids[2],
        "--source", "fictional box score", "--source-at", SEEN)
    p = next(e for e in state(tmp_path).values() if e["kind"] == "parlay")
    assert p["settlement"]["result"] == "win" and p["settlement"]["graded_decimal"] == pytest.approx(4.0)
    assert bl._profit(p) == pytest.approx(3.0)
    assert bl.grade_parlay(dict(legs=ids), {ids[0]: dict(settlement=dict(result="loss")),
                                            ids[1]: dict(settlement=dict(result="win")),
                                            ids[2]: dict(voided=dict(reason="x"))})["result"] == "loss"


def test_manual_results_need_source_and_settled_entries_need_regrade(tmp_path):
    run(tmp_path, "add", write_board(tmp_path, [prop()]))
    eid = next(iter(state(tmp_path)))
    assert run(tmp_path, "settle", "--stat", f"{eid}=25") == 2
    assert run(tmp_path, "settle", "--stat", f"{eid}=25", "--source", "box") == 0
    assert run(tmp_path, "settle", "--stat", f"{eid}=15", "--source", "box") == 0
    assert state(tmp_path)[eid]["settlement"]["result"] == "win"          # not silently changed
    assert run(tmp_path, "settle", "--stat", f"{eid}=15", "--source", "box", "--regrade") == 0
    assert state(tmp_path)[eid]["settlement"]["result"] == "loss"


def test_game_bets_settle_from_score_and_close_records_clv(tmp_path):
    spread = game_bet("spread", "team", -3.5, team="BBB")
    run(tmp_path, "add", write_board(tmp_path, [spread]))
    eid = next(iter(state(tmp_path)))
    assert run(tmp_path, "close", "--entry", eid, "--line", "-4.5", "--odds", "-110", "--other-odds", "-110",
               "--book", "TestBook", "--seen-at", SEEN, "--source", "fictional") == 0
    run(tmp_path, "settle", "--score", "2026-01-10:AAA@BBB=17-24", "--source", "fictional final")
    e = state(tmp_path)[eid]
    assert e["settlement"]["result"] == "win" and bl.clv(e)["line_points"] == 1.0


def test_game_day_from_completed_at():
    assert bl._game_day({"completed_at": "2026-01-11T03:00:00+00:00"}) == "2026-01-10"   # 7 pm ET tip + 3 h
    assert bl._game_day({"completed_at": "2026-01-11T09:00:00+00:00"}) == "2026-01-10"   # no-schedule fallback
    assert bl._game_day({"completed_at": "2026-01-11T06:30:00+00:00"}) == "2026-01-10"   # late west tip
    assert bl._game_day({"completed_at": "2026-10-12T18:30:00+00:00"}) == "2026-10-12"   # London kickoff


def test_ledger_rejects_unknown_events():
    with pytest.raises(bl.LedgerError):
        bl.fold([dict(event="settle", id="nope", settlement={})])


def test_nfl_gap_stays_open_and_nba_gap_voids():
    nfl = bl.validate_single(dict(prop(player="Receiver X", stat="receptions", line=2.5), sport="nfl"))
    nba = bl.validate_single(prop(player="Guard Y"))
    logs = {"players": {k: {"name": k, "games": [], "gaps": [{"date": "2026-01-10", "team": "AAA"}]}
                        for k in ("Receiver X", "Guard Y")}}
    props, _, notes = bl.results_from_logs(logs, {nfl["id"]: nfl, nba["id"]: nba})
    assert props == {nba["id"]: ("void", None)} and any(nfl["id"] in n for n in notes)


def test_regrade_flows_through_logs_and_parlays(tmp_path):
    a = prop(player="Alpha One", line=20.5)
    b = prop(player="Beta Two", line=5.5, game=dict(date="2026-01-10", away="CCC", home="DDD"))
    run(tmp_path, "add", write_board(tmp_path, [a, b]))
    ids = list(state(tmp_path))
    run(tmp_path, "add", write_board(tmp_path, [dict(kind="parlay", legs=ids, stance="lean", reason="r",
                                                     counterargument="c")], "p.json"))

    def logs(points):
        lp = tmp_path / f"logs{points}.json"
        lp.write_text(json.dumps({"players": {"Alpha One": {"name": "Alpha One", "gaps": [], "games": [
            {"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00", "stats": {"points": points},
             "participated": True, "context": {"team": "BBB", "opponent": "AAA", "venue": "home"}}]}}}))
        return str(lp)

    run(tmp_path, "settle", "--logs", logs(25), "--stat", f"{ids[1]}=9", "--source", "box")
    parlay = next(e for e in state(tmp_path).values() if e["kind"] == "parlay")
    assert parlay["settlement"]["result"] == "win"
    run(tmp_path, "settle", "--logs", logs(18))                       # no --regrade: unchanged
    assert state(tmp_path)[ids[0]]["settlement"]["result"] == "win"
    run(tmp_path, "settle", "--logs", logs(18), "--regrade")
    st = state(tmp_path)
    assert st[ids[0]]["settlement"]["result"] == "loss"
    assert next(e for e in st.values() if e["kind"] == "parlay")["settlement"]["result"] == "loss"
