"""Suggestion ledger: validation, grading, parlays, CLV and settle-from-logs, with fictional fixtures."""
import json
from datetime import date

import pytest

import bet_ledger as bl

SEEN = "2026-01-10T18:00:00-05:00"
FACTORS = [dict(factor="fictional recent form", kind="recent_form", points="toward", weight="primary", n=5),
           dict(factor="fictional blowout risk", kind="game_script", points="against", n=3)]
GAME = {"date": "2026-01-10", "away": "AAA", "home": "BBB"}


def prop(player="Test Player", stat="points", side="over", line=20.5, odds=-110, other=-110, **kw):
    e = dict(sport="nba", game=dict(GAME), market="player_prop",
             selection=dict(player=player, stat=stat, side=side, line=line),
             price=dict(odds=odds, other_side_odds=other, book="TestBook", seen_at=SEEN) if odds else None,
             stance="lean", reason="fictional", counterargument="fictional", falsifier="fictional",
             factors=FACTORS, projection=dict(value=line, method="fictional fixture projection"))
    e.update(kw)
    return e


def game_bet(market, side, line, team=None, odds=-110):
    sel = dict(side=side, line=line)
    if team:
        sel["team"] = team
    return dict(sport="nfl", game=dict(GAME), market=market, selection=sel,
                price=dict(odds=odds, book="TestBook", seen_at=SEEN), stance="solid",
                reason="r", counterargument="c", falsifier="f", factors=FACTORS,
                projection=dict(value=line or 0, method="fictional fixture projection"))


def run(tmp_path, *argv):
    return bl.main(["--ledger", str(tmp_path / "l.jsonl"), *argv])


def state(tmp_path):
    return bl.fold(bl.read_events(tmp_path / "l.jsonl"))


def write_board(tmp_path, entries, name="board.json"):
    p = tmp_path / name
    p.write_text(json.dumps({"entries": entries}))
    return str(p)


def test_windowed_parlay_uses_full_leg_state_without_counting_future_leg():
    first = bl.validate_single(prop(player="Fictional One", agent="claude"))
    second = bl.validate_single(prop(player="Fictional Two", agent="claude",
                                     game={"date": "2026-01-11", "away": "CCC", "home": "DDD"}))
    state = {e["id"]: e for e in (first, second)}
    parlay = bl.validate_parlay(dict(agent="claude", legs=list(state), stance="lean",
                                     reason="fictional", counterargument="fictional"), state)
    state[parlay["id"]] = parlay
    window = {k: e for k, e in state.items() if e["slate_date"] <= "2026-01-10"}
    summary = bl.summarize(window, full_state=state)
    assert summary["combined / single"]["entries"] == 1
    assert summary["combined / parlay"]["entries"] == 1
    assert "### 7 days" in bl.accuracy_windows(state, date(2026, 1, 10))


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

def test_picks_outside_preferred_odds_are_logged_and_flagged(tmp_path, capsys):
    odds = {"Edge": -250, "Steep": -251, "Almost": -499, "Leg": -500, "Plus": 120, "Unpriced": None, "Supplied": -900}
    board = [prop(player=name, odds=o, **({"from_user": True} if name == "Supplied" else {})) for name, o in odds.items()]
    path = tmp_path / "board.json"
    path.write_text(json.dumps(board), encoding="utf-8")
    assert bl.main(["--ledger", str(tmp_path / "l.jsonl"), "add", str(path)]) == 0
    out = capsys.readouterr().out.splitlines()
    assert sum(line.startswith("logged") for line in out) == 7
    assert [name for name in odds if any(name in line and "outside -250" in line for line in out)] == [
        "Steep", "Almost", "Leg", "Supplied"]
    assert [name for name in odds if any(name in line and "parlay leg" in line for line in out)] == ["Leg", "Supplied"]
    assert any("Steep over 20.5 points (-251, outside -250)" in line for line in out)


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
    assert bl._profit(p, st) == pytest.approx(2.6)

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
    assert bl._profit(p, state(tmp_path)) == pytest.approx(3.0)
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


def test_numeric_inputs_are_finite_and_canonical(tmp_path):
    assert bl.entry_id(bl.validate_single(prop(line=20))) == bl.entry_id(bl.validate_single(prop(line=20.0)))
    assert bl.entry_id(bl.validate_single(prop(line=-0.0))) == bl.entry_id(bl.validate_single(prop(line=0.0)))
    assert bl.entry_id(bl.validate_single(prop(line=20.00001))) != bl.entry_id(bl.validate_single(prop(line=20.00002)))
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(line=float("nan")))
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(line=True))
    run(tmp_path, "add", write_board(tmp_path, [prop()]))
    eid = next(iter(state(tmp_path)))
    assert run(tmp_path, "settle", "--stat", f"{eid}=nan", "--source", "box") == 2
    assert state(tmp_path)[eid]["settlement"] is None


def test_parlay_status_rules_and_outcome_independent_units(tmp_path):
    a = prop(player="A", odds=+100, other=-120)
    b = prop(player="B", odds=None, game=dict(date="2026-01-10", away="CCC", home="DDD"))
    run(tmp_path, "add", write_board(tmp_path, [a, b]))
    ids = list(state(tmp_path))
    unpriced = bl.validate_parlay(dict(legs=ids, stance="lean", reason="r", counterargument="c"), state(tmp_path))
    assert unpriced["status"] == "watchlist"
    with pytest.raises(bl.LedgerError):
        bl.validate_parlay(dict(legs=ids, stance="lean", reason="r", counterargument="c", status="conditional"),
                           state(tmp_path))
    st = state(tmp_path)
    parlay = dict(unpriced, settlement=dict(result="loss", legs={ids[0]: "loss", ids[1]: "win"}, graded_decimal=None))
    assert bl._profit(parlay, st) is None                 # an unpriced leg: no units, win or loss
    st[ids[1]]["price"] = dict(odds=+100)
    assert bl._profit(parlay, st) == -1.0


def test_substring_names_do_not_settle_and_neutral_scores_do():
    e = bl.validate_single(prop(player="Smith"))
    g = bl.validate_single(game_bet("total", "over", 40.5))
    logs = {"players": {"J.Smithson": {"name": "J.Smithson", "gaps": [], "games": [
        {"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00", "stats": {"points": 30},
         "context": {"team": "AAA", "opponent": "BBB", "venue": "neutral", "team_points": 21, "opponent_points": 24}}]}}}
    props, scores, _ = bl.results_from_logs(logs, {e["id"]: e})
    assert props == {}
    assert scores[bl.game_key(g)] == (21, 24) and scores["2026-01-10:BBB@AAA"] == (24, 21)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "27"])
def test_nonfinite_log_stats_and_scores_stay_open(bad):
    e = bl.validate_single(prop())
    g = bl.validate_single(game_bet("total", "over", 40.5))
    logs = {"players": {"Test Player": {"name": "Test Player", "gaps": [], "games": [
        {"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00", "stats": {"points": bad},
         "context": {"team": "AAA", "opponent": "BBB", "venue": "away", "team_points": bad, "opponent_points": 24}}]}}}
    props, scores, notes = bl.results_from_logs(logs, {e["id"]: e})
    assert props == {} and bl.game_key(g) not in scores
    assert any("not a finite number" in n for n in notes)


def test_void_leg_refreshes_parlay_and_note_only_clv_not_counted(tmp_path):
    a = prop(player="A", odds=+100, other=-120)
    b = prop(player="B", odds=+100, other=-120, game=dict(date="2026-01-10", away="CCC", home="DDD"),
             conditions=["Fictional teammate plays"])
    run(tmp_path, "add", write_board(tmp_path, [a, b]))
    ids = list(state(tmp_path))
    run(tmp_path, "add", write_board(tmp_path, [dict(kind="parlay", legs=ids, stance="lean", reason="r",
                                                     counterargument="c")], "p.json"))
    run(tmp_path, "settle", "--stat", f"{ids[0]}=25", "--stat", f"{ids[1]}=25", "--source", "box")
    assert run(tmp_path, "void", "--entry", ids[1], "--kind", "failed_condition", "--source", "box",
               "--reason", "fictional late scratch") == 0
    p = next(e for e in state(tmp_path).values() if e["kind"] == "parlay")
    assert p["settlement"]["legs"][ids[1]] == "void" and p["settlement"]["graded_decimal"] == pytest.approx(2.0)
    run(tmp_path, "close", "--entry", ids[0], "--book", "B", "--seen-at", SEEN, "--source", "x", "--odds", "-110")
    assert bl.summarize(state(tmp_path))["all singles"]["beat_close"] is None


def test_factors_required_and_typed():
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(factors=None))
    with pytest.raises(bl.LedgerError):        # no counter-factor
        bl.validate_single(prop(factors=[FACTORS[0]]))
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(factors=[dict(FACTORS[0], kind="vibes"), FACTORS[1]]))
    e = bl.validate_single(prop())
    assert e["factors"][1]["weight"] == "secondary"


def test_watchlist_graded_and_factor_breakdown_and_projection_error(tmp_path):
    w = prop(player="Watch One", odds=None, projection=dict(value=22.0, method="fictional"))
    run(tmp_path, "add", write_board(tmp_path, [w]))
    eid = next(iter(state(tmp_path)))
    assert state(tmp_path)[eid]["status"] == "watchlist"
    run(tmp_path, "settle", "--stat", f"{eid}=24", "--source", "fictional box")
    st = state(tmp_path)
    summary = bl.summarize(st)
    assert summary["status / watchlist"]["win"] == 1 and summary["status / watchlist"]["hit_rate"] == 1.0
    assert summary["status / watchlist"]["flat_units"] is None          # graded on the side, no units
    assert summary["factor / recent_form / toward"]["win"] == 1
    assert summary["factor / game_script / against / secondary"]["win"] == 1
    errs = bl.projection_errors(st)
    assert errs["nba / points"] == dict(n=1, mean_error=2.0, mean_abs_error=2.0, projection_side_right="1/1")


def test_annotate_before_result_only(tmp_path):
    run(tmp_path, "add", write_board(tmp_path, [prop()]))
    eid = next(iter(state(tmp_path)))
    ann = tmp_path / "ann.json"
    ann.write_text(json.dumps(dict(factors=[dict(FACTORS[0], kind="matchup"), FACTORS[1]],
                                   projection=dict(value=21.0, method="fictional"))))
    assert run(tmp_path, "annotate", "--entry", eid, "--file", str(ann)) == 0
    e = state(tmp_path)[eid]
    assert e["factors"][0]["kind"] == "matchup" and e["projection"]["value"] == 21.0
    run(tmp_path, "settle", "--stat", f"{eid}=25", "--source", "box")
    assert run(tmp_path, "annotate", "--entry", eid, "--file", str(ann)) == 2


def test_settle_ledger_runner_grades_from_repo_data(tmp_path, monkeypatch):
    import settle_ledger as sl
    a = prop(player="Alpha One", line=20.5)
    total = dict(game_bet("total", "over", 200.5), sport="nba")
    run(tmp_path, "add", write_board(tmp_path, [a, total]))
    logs = {"generated_at": "2026-01-11T12:00:00+00:00", "players": {"Alpha One": {"name": "Alpha One", "gaps": [],
            "games": [{"game_id": "g1", "completed_at": "2026-01-11T03:00:00+00:00", "stats": {"points": 18},
                       "participated": True, "context": {"team": "BBB", "opponent": "AAA", "venue": "home"}}]}}}
    monkeypatch.setattr(sl, "nba_inputs", lambda entries: (logs, {"2026-01-10:AAA@BBB": (99.0, 104.0)},
                                                           "fictional logs", []))
    assert sl.main(["--ledger", str(tmp_path / "l.jsonl"), "--sport", "nba", "--through", "2026-01-10"]) == 0
    results = {e["market"]: e["settlement"]["result"] for e in state(tmp_path).values()}
    assert results == {"player_prop": "loss", "total": "win"}
    assert sl.open_singles(state(tmp_path), "nba", "2026-01-10") == []
    assert sl.yesterday_eastern(bl.datetime(2026, 1, 11, 3, tzinfo=bl.timezone.utc)) == "2026-01-09"


def test_agent_picks_need_projection_and_conditional_status():
    with pytest.raises(bl.LedgerError, match="projection is required"):
        bl.validate_single(prop(agent="claude", projection=None))
    assert bl.validate_single(prop(projection=None))["projection"] is None          # pre-agent history still loads
    e = bl.validate_single(prop(agent="gpt", conditions=["fictional starter questionable"]))
    assert e["status"] == "conditional"
    for status in ("suggested", "watchlist"):
        with pytest.raises(bl.LedgerError, match="status conditional"):
            bl.validate_single(prop(agent="gpt", status=status, conditions=["fictional"]))
    ml = bl.validate_single(dict(game_bet("moneyline", "team", None, "AAA"), agent="claude",
                                 projection=dict(value=3.5, method="fictional picked-team margin")))
    assert ml["projection"]["value"] == 3.5


def test_attribute_fills_a_missing_author_and_keeps_the_grade(tmp_path):
    run(tmp_path, "add", write_board(tmp_path, [prop()]))                 # logged without an agent
    eid = next(iter(state(tmp_path)))
    assert run(tmp_path, "settle", "--stat", f"{eid}=25", "--source", "fictional box score") == 0
    before = state(tmp_path)[eid]
    assert run(tmp_path, "attribute", "--entry", eid, "--agent", "claude", "--reason", "fictional request") == 0
    after = state(tmp_path)[eid]
    assert after["agent"] == "claude" and after["attribution"]["reason"] == "fictional request"
    assert after["settlement"] == before["settlement"] and after["reason"] == before["reason"]
    assert eid in state(tmp_path)                                         # the id is unchanged
    ev = bl.read_events(tmp_path / "l.jsonl")[-1]
    assert ev["event"] == "annotate" and ev["annotation"]["agent"] == "claude"   # older readers fold it too
    n = len(bl.read_events(tmp_path / "l.jsonl"))
    assert run(tmp_path, "attribute", "--entry", eid, "--agent", "claude", "--reason", "again") == 0
    assert len(bl.read_events(tmp_path / "l.jsonl")) == n                 # already credited: nothing written
    assert run(tmp_path, "attribute", "--entry", eid, "--agent", "gpt", "--reason", "x") == 2
    assert run(tmp_path, "attribute", "--entry", "nope", "--agent", "gpt", "--reason", "x") == 2


def test_void_guards_and_wins_void_like_losses(tmp_path):
    cond = dict(conditions=["Fictional teammate plays"])
    run(tmp_path, "add", write_board(tmp_path, [prop(player="Win", **cond), prop(player="Loss", **cond),
                                                prop(player="Plain")]))
    win, loss, plain = state(tmp_path)
    run(tmp_path, "settle", "--stat", f"{win}=30", "--stat", f"{loss}=1", "--stat", f"{plain}=1", "--source", "box")
    failed = ("--kind", "failed_condition", "--reason", "teammate sat")
    assert run(tmp_path, "void", "--entry", win, *failed) == 2                       # no source
    assert run(tmp_path, "void", "--entry", plain, *failed, "--source", "box") == 2  # no condition to fail
    assert run(tmp_path, "void", "--entry", loss, "--reason", "changed my mind") == 2  # graded, never withdrawn
    for eid in (win, loss):
        assert run(tmp_path, "void", "--entry", eid, *failed, "--source", "box") == 0
    assert run(tmp_path, "void", "--entry", win, *failed, "--source", "box") == 2    # already void
    row = bl.summarize(state(tmp_path))["all singles"]
    assert (row["win"], row["loss"], row["void"]) == (0, 1, 2)
    assert state(tmp_path)[win]["settlement"]["result"] == "win"                     # history kept


def test_reinstate_puts_a_supplied_bet_back_in_the_record(tmp_path):
    cond = dict(conditions=["Fictional teammate plays"])
    run(tmp_path, "add", write_board(tmp_path, [prop(player="Hit"), prop(player="Miss"), prop(player="Sat", **cond)]))
    hit, miss, sat = state(tmp_path)
    for eid in (hit, miss):
        assert run(tmp_path, "void", "--entry", eid, "--reason", "review") == 0
    run(tmp_path, "void", "--entry", sat, "--kind", "failed_condition", "--reason", "sat", "--source", "box")
    back = ("--reason", "fictional request")
    assert run(tmp_path, "reinstate", "--entry", hit, "--entry", sat, *back) == 2    # a failed condition stays void
    assert state(tmp_path)[hit]["voided"]                                            # and nothing was half written
    assert run(tmp_path, "reinstate", "--entry", "nope", *back) == 2
    assert run(tmp_path, "reinstate", "--entry", hit, "--entry", miss, *back) == 0
    assert run(tmp_path, "reinstate", "--entry", hit, *back) == 2                    # no longer void
    e = state(tmp_path)[hit]
    assert e["voided"] is None and e["from_user"] and e["reinstated"]["was"]["reason"] == "review"
    assert bl.read_events(tmp_path / "l.jsonl")[-1]["event"] == "annotate"           # older readers fold it too
    run(tmp_path, "settle", "--stat", f"{hit}=30", "--stat", f"{miss}=1", "--source", "box")
    row = bl.summarize(state(tmp_path))["all singles"]
    assert (row["win"], row["loss"], row["void"]) == (1, 1, 1)
    assert "reinstated" in bl.accuracy_windows(state(tmp_path), bl.date(2026, 1, 11))


def test_reinstating_an_open_leg_reopens_its_parlay(tmp_path):
    run(tmp_path, "add", write_board(tmp_path, [prop(player="Back"), prop(player="Won")]))
    back, won = state(tmp_path)
    parlay = dict(kind="parlay", legs=[back, won], stance="lean", reason="r", counterargument="c",
                  correlation_note="fictional same game")
    assert run(tmp_path, "add", write_board(tmp_path, [parlay])) == 0
    pid = list(state(tmp_path))[-1]
    run(tmp_path, "void", "--entry", back, "--reason", "review")
    run(tmp_path, "settle", "--stat", f"{won}=30", "--source", "box")
    assert state(tmp_path)[pid]["settlement"]["result"] == "win"
    assert run(tmp_path, "reinstate", "--entry", back, "--reason", "fictional request") == 0
    assert state(tmp_path)[pid]["settlement"] is None
    run(tmp_path, "settle", "--stat", f"{back}=1", "--source", "box")
    assert state(tmp_path)[pid]["settlement"]["result"] == "loss"


def test_a_graded_supplied_bet_cannot_be_withdrawn(tmp_path):
    run(tmp_path, "add", write_board(tmp_path, [prop(from_user=True)]))
    eid, = state(tmp_path)
    review = dict(event="annotate", id=eid, at=bl._now(), annotation=dict(reviews=[dict(action="withdraw", at=bl._now())]))
    bl.append_events(tmp_path / "l.jsonl", [review])
    run(tmp_path, "settle", "--stat", f"{eid}=1", "--source", "box")
    assert run(tmp_path, "void", "--entry", eid, "--reason", "hindsight") == 2
    with pytest.raises(bl.LedgerError, match="from_user"):
        bl.validate_single(prop(from_user="yes"))


@pytest.mark.parametrize("bad", [[dict(player="A B", status="starts")], [dict(player="", status="out")],
                                 [dict(player=[], status="out")], dict(player="A B", status="out"), ["A B"]])
def test_requires_is_validated(bad):
    with pytest.raises(bl.LedgerError):
        bl.validate_single(prop(conditions=["c"], requires=bad))
    with pytest.raises(bl.LedgerError, match="conditions too"):
        bl.validate_single(prop(requires=[dict(player="A B", status="out")]))


@pytest.mark.parametrize("requires,want", [
    ([("Star Center", "plays")], "failed"), ([("Star Center", "out")], "met"),
    ([("Luka Doncic", "plays")], "met"), ([("Jimmy Butler III", "out")], "failed"),
    ([(["Star Center", "Jimmy Butler"], "out")], "met"), ([(["Luka Dončić", "Jimmy Butler"], "out")], "failed"),
    ([("Nobody Known", "plays")], "unknown"), ([("Nobody Known", "out")], "unknown"),
    ([("Nobody Known", "out"), ("Star Center", "plays")], "failed")])
def test_check_requires(requires, want):
    import settle_ledger as sl
    entry = dict(game=dict(date="2026-01-10", away="AAA", home="BBB"),
                 requires=[dict(player=p, status=s) for p, s in requires])
    here = {sl.person("Luka Dončić"), sl.person("Jimmy Butler")}
    seen = dict(games={"2026-01-10:AAA@BBB": here}, known=here | {sl.person("Star Center")})
    assert sl.check_requires(entry, seen)[0] == want
    assert sl.check_requires(entry, dict(seen, games={}))[0] == "unknown"


def test_runner_voids_failed_requires_whatever_the_result(tmp_path, monkeypatch):
    import settle_ledger as sl
    total = lambda side, line, player: dict(game_bet("total", side, line), sport="nba", conditions=["c"],  # noqa: E731
                                            requires=[dict(player=player, status="plays")])
    run(tmp_path, "add", write_board(tmp_path, [total("over", 100.5, "Star Out"), total("over", 300.5, "Star Out"),
                                                total("over", 101.5, "Star In"), total("over", 102.5, "Typo Name")]))
    key = "2026-01-10:AAA@BBB"
    seen = dict(games={key: {sl.person("Star In")}}, known={sl.person("Star In"), sl.person("Star Out")})
    monkeypatch.setattr(sl, "nba_inputs", lambda entries: (
        dict(generated_at="2026-01-11T12:00:00+00:00", players={}, appearances=seen), {key: (99.0, 104.0)}, "fixture", []))
    assert sl.main(["--ledger", str(tmp_path / "l.jsonl"), "--sport", "nba", "--through", "2026-01-10"]) == 0
    got = ["void" if e["voided"] else (e["settlement"] or {}).get("result", "open") for e in state(tmp_path).values()]
    assert got == ["void", "void", "win", "open"]


def test_nfl_snap_counts_decide_who_played(tmp_path):
    import settle_ledger as sl
    (tmp_path / "games.csv").write_text(
        "game_id,gameday,away_team,home_team,away_score,home_score\n2025_18_AAA_BBB,2026-01-10,AAA,BBB,23,10\n")
    call = dict(game=dict(date="2026-01-10", away="AAA", home="BBB"), slate_date="2026-01-10", market="total")
    csv_ = (b"game_id,player,offense_snaps,defense_snaps,st_snaps\n2025_18_AAA_BBB,Fiction Al,0,0,4\n"
            b"2025_18_AAA_BBB,Bench Ed,0,0,0\n2025_17_AAA_CCC,Other Bo,30,0,0\n")
    urls = []

    def verdict(player, status, fetcher=lambda url: urls.append(url) or csv_):
        e = dict(call, requires=[dict(player=player, status=status)])
        return sl.check_requires(e, sl.nfl_inputs([e], tmp_path, fetcher)[0]["appearances"])[0]

    assert verdict("Fiction Al Jr.", "out") == "failed" and "snap_counts_2025.csv" in urls[0]
    assert verdict(["Fiction Al", "Other Bo"], "out") == "met"
    assert verdict("Bench Ed", "plays") == "failed" and verdict("Bench Ed", "out") == "met"

    def offline(url):
        raise OSError("fixture outage")
    assert verdict("Fiction Al", "plays", offline) == "unknown"
    assert any("unavailable" in n for n in sl.nfl_inputs([dict(call, requires=[1])], tmp_path, offline)[3])
    sl.nfl_inputs([call], tmp_path, offline)          # no requires: nothing is downloaded


def test_manual_settle_does_not_bypass_requires(tmp_path):
    gated = dict(conditions=["Star plays"], requires=[dict(player="Star Center", status="plays")])
    total = dict(game_bet("total", "over", 100.5), sport="nba", **gated)
    run(tmp_path, "add", write_board(tmp_path, [prop(player="Gated", **gated), total]))
    a, b = state(tmp_path)
    results = ("--stat", f"{a}=30", "--score", "2026-01-10:AAA@BBB=99-104", "--source", "box")
    assert run(tmp_path, "settle", *results) == 0
    assert all(e["settlement"] is None for e in state(tmp_path).values())
    run(tmp_path, "settle", *results, "--requires-met", b)
    assert state(tmp_path)[a]["settlement"] is None and state(tmp_path)[b]["settlement"]["result"] == "win"


def test_player_match_ignores_accents():
    e = prop(player="Test Centeric")
    assert bl._player_match({"3": dict(name="Test Čenterić")}, e)["name"] == "Test Čenterić"
    assert bl._player_match({"3": dict(name="Test Čenterić"), "5": dict(name="Test Centeric")}, e) is None
