"""Brief, recap and dashboard views over a fictional ledger. Never reads the private ledger."""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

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


@pytest.mark.parametrize("conditions", ["Starter plays", ["Starter plays", "No minutes limit"]])
def test_dashboard_shows_conditions(tmp_path, conditions):
    board = [prop(agent="claude", status="conditional", conditions=conditions)]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    st = state(tmp_path)
    page = lb.dashboard(st)
    pick, = _dash_data(page)["bets"]
    expected = [conditions] if isinstance(conditions, str) else conditions
    assert pick["status"] == "conditional" and pick["conditions"] == expected
    assert "- Conditions: " + "; ".join(expected) in lb.brief(st, DAY)
    assert "Only if" in page                                       # the card renders the conditions


def _logs(players):
    """A fictional builder output: {name: (team, [(completed_at, weekday, opponent, venue, stat value)])}."""
    out = {}
    for name, (team, games) in players.items():
        out[name] = dict(name=name, games=[dict(completed_at=done, season="2025-26", participated=True,
                                                 context=dict(team=team, opponent=opp, venue=venue, weekday=wd),
                                                 stats={} if v is None else dict(points=v),
                                                 evidence=dict(ref="fictional logs", as_of="2026-01-10T12:00:00Z"))
                                            for done, wd, opp, venue, v in games])
    return dict(players=out)


def test_pick_history_only_counts_games_finished_before_the_pick(tmp_path):
    games = [("2026-01-06T02:30:00+00:00", "Monday", "CCC", "home", 18),        # Jan 5 ET
             ("2026-01-08T02:30:00+00:00", "Wednesday", "DDD", "away", 0),      # a real zero stays in
             ("2026-01-09T02:30:00+00:00", "Thursday", "EEE", "home", None),    # stat not recorded
             ("2026-01-11T03:30:00+00:00", "Saturday", "BBB", "away", 40)]      # after the pick
    logs = tmp_path / "logs.json"
    logs.write_text(json.dumps(_logs({"T. Player": ("AAA", games), "Tara Player": ("ZZZ", games)})))
    history = lb.load_history([f"nba={logs}"])
    e = bl.validate_single(prop(agent="claude"))
    e["created_at"] = "2026-01-10T17:00:00-05:00"
    h, missing = lb.pick_history(e, history)
    assert missing is None and h["team"] == "AAA" and h["venue"] == "away"   # ZZZ is not in the game
    assert [(g["day"], g["value"]) for g in h["games"]] == [("2026-01-05", 18), ("2026-01-07", 0)]
    assert h["missing_stat"] == 1 and h["cutoff"] == e["created_at"]
    e["selection"]["player"] = "Nobody Here"
    assert lb.pick_history(e, history)[1].startswith("No game log for Nobody Here")
    assert lb.pick_history(e, {})[1] == "No game-log file was supplied to this build."
    with pytest.raises(ValueError):
        lb.load_history(["mlb=x.json"])


def test_untagged_entries_become_issues_until_attributed(tmp_path):
    st = _ledger(tmp_path)
    loose = bl.validate_single(prop(player="Loose Pick"))                 # logged without an agent
    loose["settlement"] = dict(result="win", actual=25, source="C:\\Users\\x\\logs.json")
    st[loose["id"]] = loose
    data = lb.dashboard_data(st)
    assert [i["id"] for i in data["issues"]] == [loose["id"]]
    assert loose["id"] not in {b["id"] for b in data["bets"]}
    assert {a["name"] for a in data["agents"]} == {"Claude", "GPT"}
    applied = lb.apply_attribution(st, {loose["id"]: "claude"})
    assert applied == [dict(id=loose["id"], agent="claude")] and lb.apply_attribution(st, {loose["id"]: "claude"}) == []
    with pytest.raises(ValueError, match="already credited"):
        lb.apply_attribution(st, {loose["id"]: "gpt"})
    row = next(b for b in lb.dashboard_data(st)["bets"] if b["id"] == loose["id"])
    assert row["agent"] == "claude" and row["result"] == "win"
    assert row["result_source"] is None                                  # a local file path is not shown
    page = lb.dashboard(st, attributed=applied)
    assert "Untagged" not in page and "unattributed" not in page


def test_dashboard_rows_carry_no_line_or_price_in_labels():
    ml = bl.validate_single(dict(game_bet("moneyline", "team", None, "AAA"), agent="claude"))
    ml["settlement"] = dict(result="win", actual="21-17")
    sp = bl.validate_single(dict(game_bet("spread", "team", -3.5, "AAA"), agent="gpt"))
    sp["settlement"] = dict(result="win", actual="21-17")
    pr = bl.validate_single(prop(agent="claude", stat="threes", line=2.5))
    pr["settlement"] = dict(result="loss", actual=0)
    st = {e["id"]: e for e in (ml, sp, pr)}
    rows = {b["id"]: b for b in lb.dashboard_data(st)["bets"]}
    assert (rows[ml["id"]]["name"], rows[ml["id"]]["pick"], rows[ml["id"]]["market"]) == ("AAA", "Moneyline", "NFL moneylines")
    assert rows[ml["id"]]["actual_text"] == "21-17"
    assert rows[sp["id"]]["fkey"] == "NFL|Picked team's margin" and rows[sp["id"]]["actual"] == 4
    assert rows[pr["id"]]["pick"] == "Over · Three-pointers made" and rows[pr["id"]]["actual"] == 0
    for r in rows.values():
        assert not re.search(r"\d", r["name"] + r["pick"])                 # no line or price in a label


def _json_block(page, block):
    tag = f'<script id="{block}" type="application/json">'
    assert page.count(tag) == 1
    start = page.index(tag) + len(tag)
    blob = page[start:page.index("</script>", start)]
    assert "</" not in blob                                        # data can never close the script tag
    return json.loads(blob.replace("<\\/", "</"))


def _dash_data(page):
    return _json_block(page, "dash-data")


def test_dashboard_template_ships_beside_the_generator():
    page = lb.TEMPLATE.read_text(encoding="utf-8")
    assert lb.TEMPLATE.parent == Path(lb.__file__).resolve().parent
    assert page.count("__DASH_DATA__") == 1 and page.count("__DASH_META__") == 1
    assert "<script src" not in page and "innerHTML" not in page   # no outside scripts; text only via textContent


def test_dashboard_embeds_ledger_text_safely(tmp_path):
    reason = "Fictional </script><script>alert(1)</script> and a __DASH_META__ lookalike\n\nSecond paragraph"
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="claude", reason=reason)])) == 0
    st = state(tmp_path)
    page = lb.dashboard(st)
    assert "<script src" not in page and "__DASH_DATA__" not in page and "alert(1)</script>" not in page
    data = _dash_data(page)
    assert data["bets"][0]["reason"] == reason                            # verbatim, paragraphs kept
    expected = lb.dashboard_data(st)
    assert {k: v for k, v in data.items() if k != "generated"} == {k: v for k, v in expected.items() if k != "generated"}


def test_dashboard_meta_keeps_build_revision_apart_from_data_cutoff(tmp_path):
    st = _ledger(tmp_path)
    first = next(iter(st.values()))
    first["settlement"] = dict(result="win", actual=25, graded_at="2026-01-11T03:15:00+00:00")
    meta = _json_block(lb.dashboard(st), "dash-meta")
    assert re.fullmatch(r"[0-9a-f]{12}", meta["revision"]) and meta["revision"] == lb.build_revision()
    assert meta["graded_through"] == "Jan 10, 2026 10:15 PM ET"
    assert meta["logged_through"].endswith(" ET")
    assert lb.dashboard_meta({})["graded_through"] is None


def test_build_revision_ignores_line_endings(tmp_path, monkeypatch):
    copy = tmp_path / "dashboard_template.html"
    copy.write_bytes(lb.TEMPLATE.read_bytes().replace(b"\r\n", b"\n"))
    monkeypatch.setattr(lb, "TEMPLATE", copy)
    lf = lb.build_revision()
    copy.write_bytes(copy.read_bytes().replace(b"\n", b"\r\n"))
    assert lb.build_revision() == lf


def test_dashboard_fails_loudly_without_a_usable_template(tmp_path, monkeypatch):
    monkeypatch.setattr(lb, "TEMPLATE", tmp_path / "dashboard_template.html")
    with pytest.raises(FileNotFoundError, match="must ship beside"):
        lb.render_dashboard({}, {})
    bad = tmp_path / "bad.html"
    bad.write_text("__DASH_DATA__ __DASH_DATA__ __DASH_META__", encoding="utf-8")
    monkeypatch.setattr(lb, "TEMPLATE", bad)
    with pytest.raises(ValueError, match="exactly once"):
        lb.render_dashboard({}, {})


def test_dashboard_cli_from_a_copied_folder_and_another_directory(tmp_path):
    """The scheduled render extracts shared/ into a temp folder and runs from elsewhere."""
    _ledger(tmp_path)
    src = tmp_path / "src"
    src.mkdir()
    for f in Path(lb.__file__).resolve().parent.iterdir():
        if f.is_file():
            shutil.copy(f, src / f.name)
    elsewhere, out = tmp_path / "elsewhere", tmp_path / "out"
    elsewhere.mkdir()
    r = subprocess.run([sys.executable, str(src / "ledger_brief.py"), "--ledger", str(tmp_path / "l.jsonl"),
                        "dashboard", "--out", str(out)], cwd=elsewhere, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    page = (out / "dashboard.html").read_text(encoding="utf-8")
    assert "__DASH_" not in page and "<script src" not in page
    assert _json_block(page, "dash-meta")["revision"] == lb.build_revision()


def test_dashboard_dates_share_one_clock(monkeypatch):
    stamps = iter([datetime(2026, 1, 13, 23, 59, 59, tzinfo=lb.ET), datetime(2026, 1, 14, 0, 0, 1, tzinfo=lb.ET)])

    class TickingNow(datetime):
        @classmethod
        def now(cls, tz=None):
            return next(stamps)          # a second call would land after midnight
    monkeypatch.setattr(lb, "datetime", TickingNow)
    st = {}
    for day in ("2026-01-07", "2026-01-06"):
        e = bl.validate_single(prop(player=f"Player {day}", agent="claude", slate_date=day))
        st[e["id"]] = e
    data = lb.dashboard_data(st)
    assert data["generated"] == "Jan 13, 2026 11:59 PM ET" and data["today"] == "2026-01-13"
    assert data["first_day"] == "2026-01-06"


def test_bet_row_keeps_factors_sources_and_reasoning(tmp_path):
    entry = prop(agent="claude", evidence=[dict(ref="fictional box scores", as_of="2026-01-10T15:00:00Z")],
                 data_note="fictional note")
    assert run(tmp_path, "add", write_board(tmp_path, [entry])) == 0
    row, = lb.dashboard_data(state(tmp_path))["bets"]
    assert [f["factor"] for f in row["factors"]] == ["fictional recent form", "fictional blowout risk"]
    assert row["factors"][1]["points"] == "against" and row["factors"][0]["n"] == 5
    assert row["sources"] == [dict(ref="fictional box scores", as_of="2026-01-10T15:00:00Z")]
    assert row["data_note"] == "fictional note"
    assert (row["reason"], row["against"], row["falsifier"]) == ("fictional", "fictional", "fictional")


def test_latest_et_skips_stamps_it_cannot_show_in_et():
    assert lb._latest_et(["0001-01-01T00:00:00+00:00", "2026-01-11T03:15:00+00:00", "bad", "2026-01-12T00:00:00"]) \
        == "Jan 10, 2026 10:15 PM ET"
    assert lb._latest_et(["0001-01-01T00:00:00+00:00"]) is None
    # compared by instant, not text: 02:00+05:00 is earlier than 23:00Z the day before
    assert lb._latest_et(["2026-01-11T02:00:00+05:00", "2026-01-10T23:00:00+00:00"]) == "Jan 10, 2026 6:00 PM ET"


def test_dashboard_rejects_swapped_placeholders(tmp_path, monkeypatch):
    page = lb.TEMPLATE.read_text(encoding="utf-8")
    swapped = page.replace("__DASH_META__", "__TMP__").replace("__DASH_DATA__", "__DASH_META__").replace("__TMP__", "__DASH_DATA__")
    bad = tmp_path / "swapped.html"
    bad.write_text(swapped, encoding="utf-8")
    monkeypatch.setattr(lb, "TEMPLATE", bad)
    with pytest.raises(ValueError, match="JSON block"):
        lb.render_dashboard({}, {})


def test_dashboard_template_labels_every_section_it_references():
    page = lb.TEMPLATE.read_text(encoding="utf-8")
    for ref in set(re.findall(r'aria-labelledby="([^"]+)"', page)):
        assert page.count(f'id="{ref}"') == 1, ref


def test_template_has_four_pages_and_writes_ledger_text_as_text():
    page = lb.TEMPLATE.read_text(encoding="utf-8")
    for label in ("Overview", "Picks by day", "Ledger", "Forecasts", "Factors and sources",
                  "What could go against it", "What would change the pick"):
        assert label in page, label
    assert "innerHTML" not in page                                       # ledger text only via textContent
    assert "Untagged" not in page and "claude:export" in page


def test_dashboard_and_cli(tmp_path):
    _ledger(tmp_path)
    out = tmp_path / "out"
    ledger = str(tmp_path / "l.jsonl")
    assert lb.main(["--ledger", ledger, "brief", "--date", DAY, "--out", str(out)]) == 0
    assert lb.main(["--ledger", ledger, "recap", "--date", DAY, "--out", str(out)]) == 0
    assert lb.main(["--ledger", ledger, "dashboard", "--out", str(out)]) == 0
    page = (out / "dashboard.html").read_text(encoding="utf-8")
    assert page.startswith("<!DOCTYPE html>") and "Picks by day" in page
    data = _dash_data(page)
    assert {b["day"] for b in data["bets"]} == {DAY} and {a["key"] for a in data["agents"]} == {"claude", "gpt"}
    assert data["issues"] == []
    assert (out / "brief-chart.svg").read_text(encoding="utf-8").startswith("<svg")
    assert json.loads((out / "misses.json").read_text(encoding="utf-8")) == []
    assert len(bl.read_events(tmp_path / "l.jsonl")) == 4          # read-only
    eid = next(iter(state(tmp_path)))
    with pytest.raises(SystemExit):                                 # one entry, two authors: refused
        lb.main(["--ledger", ledger, "dashboard", "--out", str(out), "--attribute", f"{eid}=gpt",
                 "--attribute", f"{eid}=claude"])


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
    assert text == "3 failed runs 4:00 PM to 4:10 PM ET: You have hit your fictional limit"
    # same error, different due games -> one group; escaped quotes decode; long messages survive
    keyed = [dict(r, summary=f"RuntimeError: limit reached ({k})") for r, k in
             zip(runs, ("2026-01-10:AAA@BBB", "2026-01-10:AAA@BBB, 2026-01-10:CCC@DDD", "2026-01-10:CCC@DDD"))]
    assert lb._runs_text(keyed) == "3 failed runs 4:00 PM to 4:10 PM ET: RuntimeError: limit reached"
    assert lb._error_message('x {"result":"Unable to use \\"model\\"; try again"}') == 'Unable to use "model"; try again'
    long = "a" * 170
    assert lb._error_message('{"result":"%s"}' % long) == long
    assert lb._error_message("RuntimeError: 0,\"budget\":0},\"by_type\"") == "RuntimeError (details cut off in the run record)"
    assert lb._error_message("TimeoutExpired: Command '['x.exe', '-p']' timed out after 420 seconds (2026-01-10:AAA@BBB)") == \
        "TimeoutExpired: the model call timed out after 420 s"
    assert lb._error_message("RuntimeError:  (2026-01-10:AAA@BBB)") == "RuntimeError (no message)"
    a, b = (dict(runs[0], summary="RuntimeError: " + "x" * 158 + t) for t in ("one", "two"))
    assert lb._runs_text([a, b]).count("failed") == 2           # compared in full, not truncated
