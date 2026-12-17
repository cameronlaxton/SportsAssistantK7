"""Brief, recap and dashboard views over a fictional ledger. Never reads the private ledger."""
import json

import pytest

import bet_ledger as bl
import ledger_brief as lb
from test_bet_ledger import prop, game_bet, write_board, state, run

DAY = "2026-01-10"


def _ledger(tmp_path, with_gpt=True):
    board = [prop(agent="claude", projection=dict(value=23.0, method="fictional volume x rate")),
             dict(game_bet("spread", "team", -3, "AAA"), agent="claude",
                  projection=dict(value=5.0, method="fictional margin"))]
    if with_gpt:
        board += [prop(agent="gpt", side="under", line=19, projection=dict(value=17.0, method="fictional")),
                  dict(game_bet("total", "over", 41.5), agent="gpt")]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    return state(tmp_path)


def test_cushion_sides_and_scores(tmp_path):
    st = _ledger(tmp_path)
    over, spread, under, total = st.values()
    assert lb.cushion(over, 23.0) == 2.5
    assert lb.cushion(under, 17.0) == 2.0
    assert lb.cushion(spread, 5.0) == 2.0                 # AAA margin 5 on -3
    assert lb.cushion(spread, "21-17") == 1.0             # away AAA wins by 4
    assert lb.cushion(total, "21-17") == -3.5
    assert lb.cushion(over, None) is None
    tt = dict(total, market="team_total", selection=dict(team="AAA", side="over", line=20.5))
    assert lb.cushion(tt, "21-17") == 0.5
    assert lb.cushion(dict(tt, selection=dict(team="BBB", side="under", line=20.5)), "21-17") == 3.5
    assert lb._scaled(over, 2.5) == round(250 / 20.5, 1)


def test_brief_covers_both_agents_and_absence(tmp_path):
    st = _ledger(tmp_path, with_gpt=False)
    text = lb.brief(st, DAY)
    assert "## Claude" in text and "## GPT" in text
    assert "No GPT picks are logged" in text
    assert "Projection 23 vs line 20.5 (cushion +2.5)" in text
    for e in st.values():
        assert e["id"] in text
    words = set(text.lower().replace(".", " ").split())
    assert not words & {"ev", "+ev", "edge", "edges", "stake", "units"}
    empty = lb.brief(st, "2026-01-11")
    assert empty.count("picks are logged") == 2


def test_recap_lists_misses_with_counterarguments(tmp_path):
    _ledger(tmp_path)
    over_id = next(i for i, e in state(tmp_path).items() if e["agent"] == "claude" and e["market"] == "player_prop")
    assert run(tmp_path, "settle", "--stat", f"{over_id}=18", "--source", "fixture") == 0
    assert run(tmp_path, "settle", "--score", f"{DAY}:AAA@BBB=21-17", "--source", "fixture") == 0
    st = state(tmp_path)
    text, misses = lb.recap(st, DAY)
    assert "| Claude | 1-1-0 |" in text
    ids = {m["id"] for m in misses}
    assert over_id in ids and all(m["counterargument"] for m in misses)
    open_ids = [i for i, e in st.items() if lb.result(e) == "open"]
    assert all(i in text for i in open_ids)


def test_dashboard_shows_conditions(tmp_path):
    board = [prop(agent="claude", status="conditional", conditions=["Fictional star listed questionable"])]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    page = lb.dashboard(state(tmp_path))
    assert "<b>conditional</b>" in page and "Fictional star listed questionable" in page


def test_dashboard_and_cli(tmp_path):
    _ledger(tmp_path)
    out = tmp_path / "out"
    ledger = str(tmp_path / "l.jsonl")
    assert lb.main(["--ledger", ledger, "brief", "--date", DAY, "--out", str(out)]) == 0
    assert lb.main(["--ledger", ledger, "recap", "--date", DAY, "--out", str(out)]) == 0
    assert lb.main(["--ledger", ledger, "dashboard", "--out", str(out)]) == 0
    page = (out / "dashboard.html").read_text(encoding="utf-8")
    assert page.startswith("<!DOCTYPE html>") and DAY in page and "Hit rate by factor kind" in page
    assert "[data-key]" in page                                    # tab bars never hide themselves
    assert (out / "brief-chart.svg").read_text(encoding="utf-8").startswith("<svg")
    assert json.loads((out / "misses.json").read_text(encoding="utf-8")) == []
    assert len(bl.read_events(tmp_path / "l.jsonl")) == 4          # read-only


def test_run_records_separate_no_run_from_no_picks(tmp_path):
    st = _ledger(tmp_path, with_gpt=False)
    runs = bl.read_runs(tmp_path / "l.jsonl")
    assert [(r["agent"], r["status"], r["added"]) for r in runs] == [("claude", "ok", 2)]
    assert "no GPT picks run was recorded" in lb.brief(st, lb.today_et(), [])
    assert lb.no_picks_text("GPT", DAY, None).endswith("worth a call.")
    assert run(tmp_path, "run", "--agent", "gpt", "--sport", "nba", "--summary", "fictional: no line cleared") == 0
    runs = bl.read_runs(tmp_path / "l.jsonl")
    today = lb.today_et()
    text = lb.brief(st, today, runs)
    assert "1 run(s) recorded" in text and "fictional: no line cleared" in text and "no_picks" in text
    with pytest.raises(bl.LedgerError):
        bl.record_run(tmp_path / "l.jsonl", "other", "ok", source="fixture")


def test_failed_runs_collapse_to_the_error_message():
    raw = '{"is_error":true,"api_error":"usage_limit_reached","result":"You have hit your fictional limit"}'
    runs = [dict(at=f"2026-01-10T21:{m:02d}:00+00:00", agent="claude", status="failed", sport="nba",
                 source="K7-predictions", summary=f"RuntimeError: {raw}") for m in (0, 5, 10)]
    text = lb._runs_text(runs)
    assert text == "3 failed runs 4:00 PM to 4:10 PM ET failed: You have hit your fictional limit"
