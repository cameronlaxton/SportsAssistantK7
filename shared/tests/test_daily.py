"""Fictional games and isolated ledgers. No network or model credentials."""
import argparse
import gzip
import json
import re
import subprocess
import sys
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path

import pytest
import bet_ledger as bl
import daily as d
from test_bet_ledger import prop, game_bet, run, state, write_board

AT = datetime(2026, 1, 10, 16, 30, tzinfo=d.ET)
KEY = "2026-01-10:AAA@BBB"
GAME = dict(scheduled=True, start=AT.replace(hour=19, minute=30))


@pytest.mark.parametrize("sport,hour,lead,expected", [
    ("nba", 19, 150, "initial"), ("nba", 13, 180, "initial"),
    ("nba", 19, 45, "final"), ("nfl", 9, 240, "initial"),
    ("nfl", 9, 75, "final"), ("nfl", 9, 76, "initial"), ("nfl", 20, 0, None),
    ("nba", 16, -10, None), ("nba", 19, 301, None), ("nba", 19, 300, "initial"),
    ("nba", 22, 331, None), ("nba", 22, 330, "initial")])
def test_windows(sport, hour, lead, expected):
    start = AT.replace(hour=hour, minute=0)
    assert d.phase(dict(GAME, start=start), start-timedelta(minutes=lead), sport) == expected


def test_dst():
    for stamp in ("2026-07-06T04:10:00Z", "2026-01-06T05:10:00Z"):
        assert d.settle.yesterday_eastern(datetime.fromisoformat(stamp)).endswith("-05")


def fake(monkeypatch, tmp_path):
    monkeypatch.setattr(d, "runtime", tmp_path, raising=False)
    monkeypatch.setattr(d, "wait_for_network", lambda: None)
    monkeypatch.setattr(d, "nba_report", lambda day: dict(url="https://example.invalid/fixture.pdf", edition=AT, games=None))
    monkeypatch.setattr(d, "ledger", tmp_path / "l.jsonl", raising=False)
    monkeypatch.setattr(d, "now", lambda: AT)
    monkeypatch.setattr(d, "scoreboard", lambda *args: {KEY: GAME})


@pytest.mark.parametrize("agent", bl.AGENTS)
def test_review_without_double_count(monkeypatch, tmp_path, agent):
    fake(monkeypatch, tmp_path)
    call = prop(odds=None, projection=dict(value=23, method="fixture"), sources=["fixture"])
    d.publish(dict(entries=[call], reviews=[]), {KEY: GAME}, "nba", "initial", AT.date(), agent)
    eid, = state(tmp_path)
    with pytest.raises(ValueError):
        d.publish(dict(entries=[prop(**{"projection": call["projection"], "sources": ["fixture"],
                                        "line": 21, "odds": None})], reviews=[]),
                  {KEY: GAME}, "nba", "initial", AT.date(), agent)
    monkeypatch.setattr(d, "now", lambda: GAME["start"]-timedelta(minutes=40))
    d.publish(dict(entries=[], reviews=[dict(action="withdraw", id=eid, reason="injury")]),
              {KEY: GAME}, "nba", "final", AT.date(), agent)
    record, = state(tmp_path).values()
    assert record["reviews"][0]["action"] == "withdraw"
    assert record["voided"]["kind"] == "withdrawn" and bl.summarize(state(tmp_path))["all singles"]["void"] == 1
    assert record["created_at"] == AT.isoformat() and record["status"] == "watchlist"
    assert record["selection"]["line"] == 20.5 and record["agent"] == agent
    runs = bl.read_runs(tmp_path / "l.jsonl")
    assert [(r["status"], r["added"], r["reviewed"], r["stage"]) for r in runs] == [
        ("ok", 1, 0, "initial"), ("no_picks", 0, 1, "final")]
    assert all(r["agent"] == agent and r["source"] == "K7-predictions" for r in runs)


def test_review_leaves_supplied_bets_alone(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    facts = dict(odds=None, projection=dict(value=23, method="fixture"), sources=["fixture"], agent="gpt")
    path = tmp_path / "board.json"
    path.write_text(json.dumps([prop(player="Pasted", from_user=True, **facts), prop(player="Own", **facts)]))
    assert bl.main(["--ledger", str(d.ledger), "add", str(path)]) == 0
    pasted, own = state(tmp_path)
    monkeypatch.setattr(d, "now", lambda: GAME["start"]-timedelta(minutes=40))
    final = lambda entries, *reviews: d.publish(dict(entries=entries, reviews=list(reviews)),  # noqa: E731
                                                {KEY: GAME}, "nba", "final", AT.date(), "gpt")
    keep, drop = dict(action="confirm", id=own, reason="fine"), dict(action="withdraw", id=pasted, reason="weak")
    with pytest.raises(ValueError, match="Invalid review target"):
        final([], keep, drop)
    facts.pop("agent")
    with pytest.raises(ValueError, match="existing market"):
        final([prop(player="Pasted", line=21.5, **facts)], keep)
    final([], keep)                                     # complete without a review of the pasted bet
    after = state(tmp_path)
    assert after[pasted]["voided"] is None and not after[pasted].get("reviews")
    assert after[own]["reviews"][0]["action"] == "confirm"


@pytest.mark.parametrize("agent", bl.AGENTS)
def test_failed_run_is_recorded(monkeypatch, tmp_path, agent):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "analyze", lambda *args: (_ for _ in ()).throw(ValueError("fixture outage")))
    with pytest.raises(ValueError, match="fixture outage"):
        d.scan("nba", AT.date(), agent)
    run, = bl.read_runs(tmp_path / "l.jsonl")
    assert run["agent"] == agent and run["source"] == "K7-predictions"
    assert run["status"] == "failed" and "fixture outage" in run["summary"]


def test_scan_once(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    calls = []
    monkeypatch.setattr(d, "analyze", lambda *args: calls.append(args))
    for _ in range(2):
        d.scan("nba", AT.date())
    assert len(calls) == 1


def test_final_required(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    board = [dict(game_bet("spread", "team", -3, "AAA"), agent=a) for a in d.bl.AGENTS]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    monkeypatch.setattr(d.settle, "nfl_inputs", lambda entries: (
        dict(generated_at=AT.isoformat(), players={}), {KEY: (21, 10)}, "fixture", []))
    args = argparse.Namespace(sport=["nfl"], dry_run=False)
    for finals in ({}, {KEY: (14, 10)}, {KEY: (21, 10)}):
        assert d.settle.grade(args, str(AT.date()), d.ledger, finals=finals) == 0
        assert all(bool(e["settlement"]) == (finals.get(KEY) == (21, 10)) for e in state(tmp_path).values())
    report = d.bl.accuracy_windows(state(tmp_path), AT.date())
    for text in ("7 days", "30 days", "NFL since 2025-08-01", "consensus", "100.0%", "combined"):
        assert text in report


def test_incomplete_play_by_play(tmp_path):
    with gzip.open(tmp_path / "2025.csv.gz", "wt") as f:
        f.write("game_date,away_team,home_team,desc\n2026-01-10,AAA,BBB,END GAME\n2026-01-10,CCC,DDD,pass\n")
    assert d.finished_pbp(tmp_path, [2025]) == {KEY}


def test_no_post_start_writes(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "scoreboard", lambda *args: {KEY: dict(GAME, scheduled=False)})
    with pytest.raises(ValueError):
        d.publish(dict(entries=[], reviews=[]), {KEY: GAME}, "nba", "initial", AT.date())
    assert not d.ledger.exists()


def test_subscription_gate(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fixture")
    with pytest.raises(ValueError):
        d.auth("unused")


def test_schedule_aliases(monkeypatch):
    c = dict(date="2026-01-10T22:00:00Z", status={"type": dict(name="STATUS_FINAL", completed=True)},
             competitors=[dict(homeAway=k, team=dict(abbreviation=v), score="99")
                          for k, v in [("away", "NY"), ("home", "GS")]])
    monkeypatch.setattr(d, "fetch", lambda _: json.dumps(dict(events=[dict(competitions=[c])])))
    assert d.scoreboard("nba", AT.date())["2026-01-10:NYK@GSW"]["score"] == (99, 99)


def test_simulated_prediction_cycle(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "guard", lambda: None)
    monkeypatch.setattr(d, "nba_ready", lambda day: None)
    monkeypatch.setattr(d, "matchup_evidence", lambda *args: "fictional matchup")
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", reason="secret-gpt")])) == 0
    call = prop(odds=None, projection=dict(value=23, method="fixture"), sources=["fixture"])
    candidate = dict(player="Test Player", stat="points", line=20.5)
    requests = []
    def model(prompt, agent="claude"):
        assert "secret-gpt" not in prompt
        assert "fictional matchup" in prompt
        requests.append(prompt)
        if len(requests) % 2:
            return dict(availability="fixture", report_verified=True, markets=["fixture"], candidates=[candidate])
        assert "fixture stats" in prompt
        if len(requests) == 2:
            return dict(entries=[call], reviews=[])
        eid = next(k for k in state(tmp_path) if k.startswith("claude-"))
        assert eid in prompt
        return dict(entries=[], reviews=[dict(id=eid, action="confirm", reason="fixture")])
    monkeypatch.setattr(d, "ask", model)
    monkeypatch.setattr(d, "research", lambda *args: "fixture stats")
    d.scan("nba", AT.date())
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - timedelta(minutes=43))
    d.scan("nba", AT.date())
    assert len(requests) == 4
    assert len(state(tmp_path)) == 2
    assert sum(len(e.get("reviews", [])) for e in state(tmp_path).values()) == 1


@pytest.mark.parametrize("sport", ["nba", "nfl"])
def test_gpt_own_calls_and_reviews(monkeypatch, tmp_path, sport):
    fake(monkeypatch, tmp_path)
    claude = prop(agent="claude", reason="secret-claude", sport=sport)
    gpt = prop(agent="gpt", reason="own-gpt", sport=sport)
    assert run(tmp_path, "add", write_board(tmp_path, [claude, gpt])) == 0
    monkeypatch.setattr(d, "guard", lambda: None)
    monkeypatch.setattr(d, "nba_ready", lambda day: None)
    monkeypatch.setattr(d, "captures", lambda *args: tmp_path)
    monkeypatch.setattr(d, "matchup_evidence", lambda *args: "fictional matchup")
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - timedelta(minutes=40 if sport == "nba" else 70))
    requests = []
    def model(prompt, agent):
        assert agent == "gpt" and "secret-claude" not in prompt and "own-gpt" in prompt
        requests.append(prompt)
        if len(requests) == 1:
            return dict(availability="fixture", report_verified=True, markets=["fixture"], candidates=[])
        eid = next(k for k, e in state(tmp_path).items() if e["agent"] == "gpt")
        return dict(entries=[], reviews=[dict(id=eid, action="confirm", reason="fictional")])
    monkeypatch.setattr(d, "ask", model)
    d.analyze(sport, {KEY: GAME}, "final", AT.date(), "gpt")
    assert len(requests) == 2
    entries = state(tmp_path).values()
    assert [len(e.get("reviews", [])) for e in entries if e["agent"] == "gpt"] == [1]
    assert [len(e.get("reviews", [])) for e in entries if e["agent"] == "claude"] == [0]


def test_agent_retry_state_is_independent(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    calls = []
    def analyze(sport, games, stage, day, agent):
        calls.append(agent)
        if agent == "claude":
            raise RuntimeError("fictional failure")
    monkeypatch.setattr(d, "analyze", analyze)
    with pytest.raises(RuntimeError):
        d.scan("nba", AT.date(), "claude")
    d.scan("nba", AT.date(), "gpt")
    d.scan("nba", AT.date(), "gpt")
    assert calls == ["claude", "gpt"]


def test_codex_subscription_and_read_only_web(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "config", {"gpt": "codex.exe"}, raising=False)
    seen = []
    def invoke(args, **kwargs):
        if args == ["codex.exe", "login", "status"]:
            assert kwargs["stderr"] == subprocess.STDOUT
            return subprocess.CompletedProcess(args, 0, "warning\nLogged in using ChatGPT\n")
        seen.append((args, kwargs))
        Path(args[args.index("--output-last-message") + 1]).write_text('{"ready":true}')
        return subprocess.CompletedProcess(args, 0, "progress\nnot JSON", "")
    monkeypatch.setattr(d.subprocess, "run", invoke)
    assert d.ask('Return {"ready":true}', "gpt") == {"ready": True}
    args, kwargs = seen[0]
    assert args[:2] == ["codex.exe", "exec"]
    assert kwargs["timeout"] == 600
    assert "--ignore-user-config" in args and args[args.index("--sandbox") + 1] == "read-only"
    assert 'web_search="live"' in args and kwargs["input"] == 'Return {"ready":true}'
    assert not Path(args[args.index("--output-last-message") + 1]).exists()


@pytest.mark.parametrize("code,status", [(0, "Logged in using an API key"), (0, "Unknown mode"),
                                         (1, "Logged in using ChatGPT")])
def test_codex_requires_verified_login(monkeypatch, code, status):
    monkeypatch.setattr(d.subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess(a, code, status))
    with pytest.raises(ValueError, match="codex login status"):
        d.codex_auth("codex.exe")


@pytest.mark.parametrize("event,expected", [("item.started", 2), ("item.completed", 0)])
def test_gpt_install_requires_completed_search(monkeypatch, tmp_path, event, expected):
    fake(monkeypatch, tmp_path)
    config = tmp_path / "candidate.json"
    config.write_text(json.dumps({"ledger": str(d.ledger), "gpt": sys.executable}))
    monkeypatch.setattr(sys, "argv", ["daily.py", "check", str(config)])
    monkeypatch.setattr(d, "guard", lambda: None)
    monkeypatch.setattr(d, "git", lambda *a: None)
    monkeypatch.setattr(d, "codex_auth", lambda exe: None)
    def invoke(args, **kwargs):
        assert "--json" in args and "web search" in kwargs["input"]
        Path(args[args.index("--output-last-message") + 1]).write_text('{"ready":true}')
        events = [dict(type=event, item=dict(type="web_search")),
                  dict(type="item.completed", item=dict(type="agent_message"))]
        return subprocess.CompletedProcess(args, 0, "\n".join(map(json.dumps, events)), "")
    monkeypatch.setattr(d.subprocess, "run", invoke)
    assert d.main() == expected


def test_codex_rejects_api_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fictional")
    with pytest.raises(ValueError, match="API credentials"):
        d.codex_auth("unused")


def prediction_worker(monkeypatch, tmp_path, **agents):
    fake(monkeypatch, tmp_path)
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"ledger": str(d.ledger), **dict.fromkeys(agents, sys.executable)}))
    monkeypatch.setattr(sys, "argv", ["daily.py", "predictions", str(config)])
    monkeypatch.setattr(d, "exclusive", lambda *a, **kw: nullcontext())
    monkeypatch.setattr(d, "guard", lambda: None)


def test_worker_continues_after_agent_failure(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe", gpt="codex.exe")
    monkeypatch.setattr(d, "scoreboard", lambda sport, day: {
        KEY: GAME if sport == "nba" else dict(GAME, start=AT + timedelta(hours=4))})
    calls = []
    def analyze(sport, games, stage, day, agent):
        calls.append((sport, agent))
        if sport == "nba" and agent == "claude":
            raise RuntimeError("fictional failure")
    monkeypatch.setattr(d, "analyze", analyze)
    assert d.main() == 2
    assert calls == [("nba", "claude"), ("nba", "gpt"),
                     ("nfl", "claude"), ("nfl", "gpt")]


def test_worker_prioritizes_earliest_deadline_for_each_agent(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe", gpt="codex.exe")
    # NFL initial closes in 10 minutes, NBA final in 20, and NBA initial in 135.
    early = dict(GAME, start=AT + timedelta(minutes=25))
    nfl = dict(GAME, start=AT + timedelta(minutes=85))
    monkeypatch.setattr(d, "scoreboard", lambda sport, day: (
        {"early": early, KEY: GAME} if sport == "nba" else {"football": nfl}))
    path, _ = d.retry_state("nfl", AT.date(), "claude")
    path.write_text(json.dumps({"footballinitial": {"start": str(nfl["start"]), "tries": 0}}))
    calls = []
    def analyze(sport, games, stage, day, agent):
        calls.append((sport, agent, stage))
        if len(calls) == 2:
            monkeypatch.setattr(d, "now", lambda: AT + timedelta(minutes=21))
    monkeypatch.setattr(d, "analyze", analyze)
    assert d.main() == 0
    assert calls == [("nfl", "gpt", "initial"), ("nba", "claude", "final"),
                     ("nba", "claude", "initial"), ("nba", "gpt", "initial")]
    assert "earlyfinal" not in d.retry_state("nba", AT.date(), "gpt")[1]


def test_logged_game_does_not_move_initial_batch_ahead_of_final(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe")
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="claude")])) == 0
    # The logged NBA game closes in 5 minutes, NFL final in 10, remaining NBA in 135.
    early = dict(GAME, start=AT + timedelta(minutes=50))
    nfl = dict(GAME, start=AT + timedelta(minutes=15))
    monkeypatch.setattr(d, "scoreboard", lambda sport, day: (
        {KEY: early, "late": GAME} if sport == "nba" else {"football": nfl}))
    calls = []
    def analyze(sport, games, stage, day, agent):
        calls.append((sport, stage, list(games)))
        monkeypatch.setattr(d, "now", lambda: AT + timedelta(minutes=11))
    monkeypatch.setattr(d, "analyze", analyze)
    assert d.main() == 0
    assert calls == [("nfl", "final", ["football"]), ("nba", "initial", ["late"])]
    assert d.retry_state("nba", AT.date(), "claude")[1][KEY + "initial"]["skipped"] == "already logged"


def test_initial_rechecks_ledger_after_scheduling(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    assert list(d.prediction_windows("nba", {KEY: GAME}, AT.date(), "gpt"))
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt")])) == 0
    monkeypatch.setattr(d, "analyze", lambda *args: pytest.fail("duplicate first pass"))
    d.scan("nba", AT.date(), "gpt", "initial")
    assert not list(d.prediction_windows("nba", {KEY: GAME}, AT.date(), "gpt"))


@pytest.mark.parametrize("bad_pause", ["{", "{}", '{"until":"invalid"}'])
def test_bad_pause_file_is_isolated_to_one_agent(monkeypatch, tmp_path, caplog, bad_pause):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe", gpt="codex.exe")
    d.pause_path("gpt").write_text(bad_pause)
    calls = []
    monkeypatch.setattr(d, "analyze", lambda sport, games, stage, day, agent: calls.append((sport, agent)))
    assert d.main() == 2
    assert calls == [("nfl", "claude"), ("nba", "claude")]
    assert "gpt scheduling failed" in caplog.text


def test_gpt_entries_keep_watchlist_and_conditional(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    watch = prop(odds=None, projection={"value": 23, "method": "fixture"}, sources=["fixture"])
    conditional = prop(player="Another Player", odds=-110,
                       price={"odds": -110, "book": "Fixture", "seen_at": AT.isoformat()},
                       conditions=["Starter active"], projection={"value": 19, "method": "fixture"},
                       sources=["fixture"])
    d.publish({"entries": [watch, conditional], "reviews": []}, {KEY: GAME},
              "nba", "initial", AT.date(), "gpt")
    entries = list(state(tmp_path).values())
    assert {e["status"] for e in entries} == {"watchlist", "conditional"}
    assert all(e["agent"] == "gpt" for e in entries)


@pytest.mark.parametrize("agent", bl.AGENTS)
def test_conditional_without_price_and_stale_price(monkeypatch, tmp_path, agent):
    fake(monkeypatch, tmp_path)
    call = prop(odds=None, conditions=["Starter active"], projection={"value": 19, "method": "fixture"},
                sources=["fixture"])
    entry = d.validate(call, "nba", {KEY: GAME}, AT, agent)
    assert entry["status"] == "conditional" and entry["agent"] == agent
    call["price"] = {"odds": -110, "book": "Fixture", "seen_at": (AT - timedelta(hours=2)).isoformat()}
    assert d.validate(call, "nba", {KEY: GAME}, AT, agent)["price"] is None
    call["price"]["seen_at"] = AT.isoformat()
    assert d.validate(call, "nba", {KEY: GAME}, AT, agent)["price"]["odds"] == -110


def test_stale_nba_release(monkeypatch, tmp_path):
    monkeypatch.setattr(d, "NBA", tmp_path)
    monkeypatch.setattr(d, "now", lambda: AT)
    root = tmp_path / "data/nba/2025-26"
    root.mkdir(parents=True)
    (root / "game_logs_2025-26.json").write_text("[]")
    (root / "state.json").write_text(json.dumps(dict(stats_season="2025-26",
                                                     fetched_at=(AT-timedelta(days=1)).isoformat())))
    with pytest.raises(ValueError):
        d.nba_ready(AT.date())


def test_opening_day_nba_prior_season_fallback(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "NBA", tmp_path)
    root = tmp_path / "data/nba/2025-26"
    root.mkdir(parents=True)
    (root / "game_logs_2024-25.json").write_text("[]")
    (root / "state.json").write_text(json.dumps(dict(stats_season="2024-25",
                                                     fetched_at=AT.replace(hour=9, minute=15).isoformat())))
    d.nba_ready(AT.date())
    (root / "state.json").write_text(json.dumps(dict(stats_season="2023-24",
                                                     fetched_at=AT.replace(hour=9, minute=15).isoformat())))
    with pytest.raises(ValueError, match="Stale NBA release"):
        d.nba_ready(AT.date())


def test_nba_ready_takes_the_newest_of_state_and_fetch_stamp(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "NBA", tmp_path)
    root = tmp_path / "data/nba/2025-26"
    root.mkdir(parents=True)
    (root / "game_logs_2025-26.json").write_text("[]")
    (root / "state.json").write_text(json.dumps(dict(stats_season="2025-26",
                                                     fetched_at=(AT - timedelta(days=2)).isoformat())))
    with pytest.raises(d.NotReady):
        d.nba_ready(AT.date())
    (root / "fetch_stamp.json").write_text(json.dumps(dict(stats_season="2025-26",
                                                           fetched_at=AT.replace(hour=9, minute=25).isoformat())))
    d.nba_ready(AT.date())
    (root / "state.json").unlink()
    d.nba_ready(AT.date())
    (root / "fetch_stamp.json").unlink()
    with pytest.raises(d.NotReady):
        d.nba_ready(AT.date())


def test_grading_looks_up_game_date_and_nfl_capture_season(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "transaction", lambda ledger: nullcontext())
    monkeypatch.setattr(d.bl, "read_events", lambda ledger: [])
    monkeypatch.setattr(d.bl, "fold", lambda events: {})
    game = {"date": "2025-12-31", "away": "AAA", "home": "BBB"}
    entry = dict(id="fixture", game=game, slate_date="2026-08-01", market="player_prop")
    monkeypatch.setattr(d.settle, "open_singles", lambda *args: [entry])
    seen = []
    monkeypatch.setattr(d, "scoreboard", lambda sport, day: (
        seen.append(day) or {d.bl.game_key(entry): {"score": (21, 14)}}))
    monkeypatch.setattr(d, "captures", lambda years, day, force: (
        seen.append(years) or tmp_path))
    monkeypatch.setattr(d, "finished_pbp", lambda folder, years: set())
    monkeypatch.setattr(d.settle, "grade", lambda *args, **kwargs: 0)
    monkeypatch.setattr(d.bl, "update_report", lambda ledger: None)
    monkeypatch.setattr(d, "audit", lambda *args: None)
    d.grade("nfl", datetime(2026, 8, 2).date())
    assert seen == [datetime(2025, 12, 31).date(), {2025}]


def test_grading_reports_separate_agent_counts(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "nba_ready", lambda day: None)
    monkeypatch.setattr(d, "transaction", lambda ledger: nullcontext())
    monkeypatch.setattr(d.bl, "read_events", lambda ledger: [])
    monkeypatch.setattr(d.bl, "fold", lambda events: {})
    game = dict(date="2026-01-09", away="AAA", home="BBB")
    claude, gpt = [dict(id=agent, agent=agent, game=game, market="spread") for agent in d.bl.AGENTS]
    monkeypatch.setattr(d, "scoreboard", lambda *args: {d.bl.game_key(claude): {"score": (21, 14)}})
    open_lists = iter([[claude, gpt], [gpt]])
    monkeypatch.setattr(d.settle, "open_singles", lambda *args: next(open_lists))
    monkeypatch.setattr(d.settle, "grade", lambda *args, **kwargs: 0)
    monkeypatch.setattr(d.bl, "update_report", lambda ledger: None)
    d.grade("nba", AT.date())
    log = (tmp_path / "grading.log").read_text()
    assert "2 eligible, 1 settled, 1 still open" in log
    assert "claude: 1 settled, 0 open" in log and "gpt: 0 settled, 1 open" in log


def test_grading_saves_game_context_and_survives_its_failure(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    key = "2026-01-09:AAA@BBB"
    monkeypatch.setattr(d.bl, "read_events", lambda ledger: [])
    monkeypatch.setattr(d.bl, "fold", lambda events: {})
    monkeypatch.setattr(d.game_context, "read", lambda ledger: {})
    monkeypatch.setattr(d.game_context, "missing", lambda state, games, sport: {key: set()})
    monkeypatch.setattr(d, "captures", lambda years, day, force: tmp_path)
    seen = []
    monkeypatch.setattr(d.game_context, "update",
                        lambda ledger, sport, state, nfl_pbp: seen.append(nfl_pbp) or (0, [key]))
    d.save_context("nfl", AT.date(), None)
    assert seen == [[tmp_path / "2025.csv.gz"]]          # January belongs to the season that began in 2025
    assert f"0 saved; waiting on {key}" in (tmp_path / "grading.log").read_text()
    def offline(*args, **kwargs):
        raise OSError("offline")
    monkeypatch.setattr(d, "captures", offline)
    d.save_context("nfl", AT.date(), None)
    assert "game context not saved: offline" in (tmp_path / "grading.log").read_text()


def test_final_reviews_every_prior_id_with_same_market_key(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    two = [prop(agent="claude", line=line) for line in (20.5, 21.5)]
    assert run(tmp_path, "add", write_board(tmp_path, two)) == 0
    ids = list(state(tmp_path))
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - timedelta(minutes=43))
    reviews = [dict(id=eid, action="confirm", reason="fictional") for eid in ids]
    d.publish(dict(entries=[], reviews=reviews), {KEY: GAME}, "nba", "final", AT.date())
    assert all(len(e.get("reviews", [])) == 1 for e in state(tmp_path).values())


def test_nfl_result_feed(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    def feed(url):
        if url == d.GAMES:
            return b"game_id,gameday,away_team,home_team,away_score,home_score\n1,2026-01-10,AAA,BBB,23,10\n"
        return gzip.compress(b"game_id,game_date,away_team,home_team,desc\n1,2026-01-10,AAA,BBB,END GAME\n")
    monkeypatch.setattr(d, "fetch", feed)
    folder = d.captures({2025}, AT.date())
    assert d.finished_pbp(folder, [2025]) == {KEY}
    assert d.settle.nfl_inputs([], folder)[1][KEY] == (23, 10)


@pytest.mark.parametrize("completed", [True, False])
def test_grading_reuses_valid_same_day_nfl_cache_on_download_failure(monkeypatch, tmp_path, completed):
    fake(monkeypatch, tmp_path)
    games = b"game_id,gameday,away_team,home_team,away_score,home_score\n1,2026-01-10,AAA,BBB,23,10\n"
    pbp = gzip.compress(b"game_id,game_date,away_team,home_team,desc\n1,2026-01-10,AAA,BBB," +
                        (b"END GAME" if completed else b"IN PROGRESS") + b"\n")
    monkeypatch.setattr(d, "fetch", lambda url: games if url == d.GAMES else pbp)
    folder = d.captures({2025}, AT.date())
    old_mtime = (folder / "2025.csv.gz").stat().st_mtime_ns
    monkeypatch.setattr(d, "fetch", lambda url: (_ for _ in ()).throw(ConnectionResetError("fixture outage")))
    assert d.captures({2025}, AT.date(), force=True) == folder
    assert d.finished_pbp(folder, [2025]) == ({KEY} if completed else set())
    assert (folder / "2025.csv.gz").stat().st_mtime_ns == old_mtime
    assert "using same-day cached 2025.csv.gz" in (tmp_path / "grading.log").read_text()
    with pytest.raises(ConnectionResetError):
        d.captures({2025}, AT.date() + timedelta(days=1), force=True)
    (folder / "games.csv").write_bytes(b"invalid")
    with pytest.raises(ValueError, match="Invalid NFL feed"):
        d.captures({2025}, AT.date(), force=True)


def _repo(path, *args):
    subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True)


def test_guard_fast_forwards_clean_production_but_refuses_local_commits(monkeypatch, tmp_path):
    origin, prod, priv = tmp_path / "origin.git", tmp_path / "prod", tmp_path / "ledger"
    _repo(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    _repo(tmp_path, "clone", "-q", str(origin), str(prod))
    for repo in (prod,):
        _repo(repo, "config", "user.email", "t@example.invalid")
        _repo(repo, "config", "user.name", "t")
    (prod / "a.txt").write_text("1\n")
    _repo(prod, "add", "a.txt"); _repo(prod, "commit", "-qm", "one"); _repo(prod, "push", "-q", "origin", "main")
    other = tmp_path / "other"
    _repo(tmp_path, "clone", "-q", str(origin), str(other))
    _repo(other, "config", "user.email", "t@example.invalid"); _repo(other, "config", "user.name", "t")
    (other / "a.txt").write_text("2\n")
    _repo(other, "commit", "-qam", "two"); _repo(other, "push", "-q", "origin", "main")
    _repo(prod, "fetch", "-q", "origin")

    _repo(tmp_path, "init", "-q", "-b", "main", str(priv))
    _repo(priv, "remote", "add", "origin", "https://github.com/cameronlaxton/sportsassistant-ledger.git")
    (priv / "ledger.jsonl").write_text("")
    monkeypatch.setattr(d, "ROOT", prod)
    monkeypatch.setattr(d, "ledger", priv / "ledger.jsonl", raising=False)
    monkeypatch.setattr(d, "runtime", tmp_path, raising=False)
    monkeypatch.setattr(d.bl, "managed", lambda path: True)

    d.guard()
    assert (prod / "a.txt").read_text() == "2\n"
    assert "fast-forwarded" in (tmp_path / "sync.log").read_text()

    (prod / "a.txt").write_text("local\n")
    _repo(prod, "commit", "-qam", "local only")
    (other / "a.txt").write_text("3\n")
    _repo(other, "commit", "-qam", "three"); _repo(other, "push", "-q", "origin", "main")
    _repo(prod, "fetch", "-q", "origin")
    with pytest.raises(ValueError, match="differs from origin/main"):
        d.guard()


def test_every_child_process_is_windowless():
    # pythonw has no console, so a child without CREATE_NO_WINDOW pops a window on Windows.
    import ast
    import ledger_io
    for mod in (d, ledger_io):
        tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                 and n.func.value.id == "subprocess"
                 and n.func.attr in ("run", "Popen", "call", "check_call", "check_output")]
        assert calls
        for c in calls:
            assert any(k.arg == "creationflags" for k in c.keywords), f"{mod.__name__}:{c.lineno}"


def test_git_passes_no_window(monkeypatch, tmp_path):
    import ledger_io
    seen = {}
    def run(*a, **k):
        seen.update(k)
        return subprocess.CompletedProcess(a, 0, "ok", "")
    monkeypatch.setattr(ledger_io.subprocess, "run", run)
    assert ledger_io.git(tmp_path, "status") == "ok"
    assert seen["creationflags"] == ledger_io.NO_WINDOW


def test_usage_limit_waits_for_reset_without_spending_a_try(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    calls = []
    def analyze(sport, games, stage, day, agent):
        calls.append(agent)
        d.limit_check('API Error: 429 {"type":"error","error":{"type":"usage_limit_reached",'
                      '"message":"You\'ve hit your 5-hour limit · resets 6pm · out of usage credits"}}')
    monkeypatch.setattr(d, "analyze", analyze)
    d.scan("nba", AT.date())
    _, done = d.retry_state("nba", AT.date(), "claude")
    assert done[KEY + "initial"]["tries"] == 0
    assert d.paused("claude") == AT.replace(hour=18, minute=1)
    assert d.paused("gpt") is None
    d.scan("nba", AT.date())  # still paused: no model call
    assert calls == ["claude"]
    run_record, = bl.read_runs(tmp_path / "l.jsonl")
    assert run_record["status"] == "failed" and "UsageLimit: retry after 18:01" in run_record["summary"]
    monkeypatch.setattr(d, "now", lambda: AT.replace(hour=18, minute=2))
    monkeypatch.setattr(d, "analyze", lambda *args: calls.append("again"))
    d.scan("nba", AT.date())
    assert calls == ["claude", "again"]


@pytest.mark.parametrize("text, minutes", [
    ("You've hit your limit · resets 4:30pm", 30),  # next 4:30 PM is a day away: past the six-hour cap
    ("You've hit your limit · resets 7pm", 151),
    ("rate_limit_error", 30),
    ("Codex usage limit reached. Try again later.", 30),
    ("API Error: 429", 30),
    ("HTTP 429", 30),
    ("unexpected status 429 Too Many Requests", 30),
])
def test_limit_check_reset_times(monkeypatch, tmp_path, text, minutes):
    fake(monkeypatch, tmp_path)
    with pytest.raises(d.UsageLimit) as err:
        d.limit_check(text)
    assert err.value.until == AT + timedelta(minutes=minutes)


def test_ordinary_failure_is_not_a_usage_limit(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    d.limit_check("Invalid JSON in model output")
    d.limit_check("Invalid request at character 429")
    d.limit_check("")


@pytest.mark.parametrize("stdout,stderr", [
    ('{"type":"result","is_error":true,"api_error":"usage_limit_reached","result":"resets 6pm"}', ""),
    ('{"type":"thread.started"}\n{"type":"turn.failed","error":{"message":"HTTP 429 resets 6pm"}}', ""),
    ('{"type":"item.completed"}', "ERROR: Usage limit reached, resets 6pm"),
    ('{"error":{"status_code":429,"message":"resets 6pm"}}', ""),
])
def test_cli_limit_preserves_reset_time(monkeypatch, tmp_path, stdout, stderr):
    fake(monkeypatch, tmp_path)
    with pytest.raises(d.UsageLimit) as err:
        d.raise_cli_error(subprocess.CompletedProcess([], 1, stdout, stderr))
    assert err.value.until == AT.replace(hour=18, minute=1)


@pytest.mark.parametrize("agent,stdout,stderr", [
    ("claude", '{"is_error":true,"result":"Invalid request","duration_ms":429}', ""),
    ("claude", '{"is_error":true,"result":"Invalid request","metadata":"rate_limit_error"}', ""),
    ("gpt", "", "took 429 ms\nERROR: Invalid request"),
    ("gpt", "", "trying after HTTP 429\nERROR: Invalid request"),
])
def test_nonzero_exit_with_unrelated_metadata_counts_as_a_try(monkeypatch, tmp_path, agent, stdout, stderr):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "config", {agent: "fixture.exe"}, raising=False)
    monkeypatch.setattr(d, "auth", lambda exe: None)
    monkeypatch.setattr(d, "codex_auth", lambda exe: None)
    monkeypatch.setattr(d.subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess([], 1, stdout, stderr))
    monkeypatch.setattr(d, "analyze", lambda *args: d.ask("fixture", agent))
    with pytest.raises(RuntimeError, match="Invalid request"):
        d.scan("nba", AT.date(), agent)
    assert d.paused(agent) is None
    assert d.retry_state("nba", AT.date(), agent)[1][KEY + "initial"]["tries"] == 1


def test_first_pass_skips_games_with_hand_logged_calls_but_final_review_runs(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    call = prop(odds=None, projection=dict(value=23, method="fixture"), sources=["fixture"])
    d.publish(dict(entries=[call], reviews=[]), {KEY: GAME}, "nba", "initial", AT.date(), "claude")
    calls = []
    monkeypatch.setattr(d, "analyze", lambda sport, games, stage, day, agent: calls.append((agent, stage)))
    d.scan("nba", AT.date(), "claude")
    d.scan("nba", AT.date(), "gpt")  # the other agent's first pass is unaffected
    _, done = d.retry_state("nba", AT.date(), "claude")
    assert done[KEY + "initial"]["skipped"] == "already logged"
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - timedelta(minutes=40))
    d.scan("nba", AT.date(), "claude")
    assert calls == [("gpt", "initial"), ("claude", "final")]


def test_grading_rebuilds_prop_lab_after_grades_and_ignores_its_failure(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"ledger": str(d.ledger)}))
    monkeypatch.setattr(sys, "argv", ["daily.py", "grading", str(config)])
    monkeypatch.setattr(d, "exclusive", lambda *a, **kw: nullcontext())
    monkeypatch.setattr(d, "guard", lambda: None)
    calls = []
    monkeypatch.setattr(d, "grade", lambda sport, day: calls.append(("grade", sport)))
    def lab(day):
        calls.append(("lab", day))
        raise RuntimeError("no game on that day")
    monkeypatch.setattr(d, "prop_lab", lab)
    assert d.main() == 0
    assert calls == [("grade", "nba"), ("grade", "nfl"), ("lab", AT.date())]
    assert "not built: no game on that day" in (tmp_path / "prop-lab.log").read_text()


def test_prop_lab_builds_slate_logs_then_page(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "ROOT", tmp_path)
    monkeypatch.setattr(d, "config", {}, raising=False)
    runs = []
    def run(args, **kw):
        runs.append(args)
        return subprocess.CompletedProcess(args, 0, "", "")
    monkeypatch.setattr(d.subprocess, "run", run)
    d.prop_lab(AT.date())
    out = tmp_path / "_analysis_runtime" / "prop-lab" / "today"
    assert runs[0][1:] == [str(d.NBA / "nba_game_logs.py"), "--slate", str(AT.date()), "--output", str(out / "logs.json")]
    assert runs[1][1:] == [str(tmp_path / "shared" / "prop_lab.py"), "build", "--logs", str(out / "logs.json"),
                           "--out", str(out)]
    assert "prop-lab.html" in (tmp_path / "prop-lab.log").read_text()
    # an optional worker-config key links the page header to the published Picks dashboard
    monkeypatch.setattr(d, "config", {"picks_url": "https://example.invalid/picks"}, raising=False)
    runs.clear()
    d.prop_lab(AT.date())
    assert runs[1][-2:] == ["--picks-url", "https://example.invalid/picks"]
    monkeypatch.setattr(d.subprocess, "run", lambda args, **kw: subprocess.CompletedProcess(args, 1, "", "error: no game"))
    with pytest.raises(RuntimeError, match="nba_game_logs.py exited 1: error: no game"):
        d.prop_lab(AT.date())


@pytest.mark.parametrize("bad", [None, "", "n/a", True, float("nan"), float("inf"), 10**400, [1]])
def test_candidate_without_numeric_line_or_volume_is_skipped_not_fatal(bad):
    good = dict(player="A", stat="pts", line=20.5, volume="31", volume_stat="min", volume_why="role")
    assert (d.candidate_number(good, "line"), d.candidate_number(good, "volume")) == (20.5, 31.0)
    for key in ("line", "volume"):
        with pytest.raises(ValueError, match=f"numeric {key}"):
            d.candidate_number(dict(good, **{key: bad}), key)
    with pytest.raises(ValueError, match="numeric line"):
        d.candidate_number({k: v for k, v in good.items() if k != "line"}, "line")


@pytest.mark.parametrize("sport,candidate,flags", [
    ("nba", dict(), ["--volume-stat", "minutes"]),
    ("nba", dict(volume=None, volume_stat="minutes", volume_why=""), ["--volume-stat", "minutes"]),
    ("nba", dict(volume="34-36", volume_stat="minutes", volume_why="Coach"), ["--volume-stat", "minutes"]),
    ("nba", dict(volume=34, volume_stat="minutes"), ["--volume-stat", "minutes"]),
    ("nba", dict(volume=34, volume_why="Coach"), ["--volume-stat", "minutes", "--volume", "34.0", "--volume-why", "Coach"]),
    ("nba", dict(volume=20, volume_stat="fga", volume_why="Usage"), ["--volume-stat", "minutes"]),
    ("nfl", dict(stat="receiving_yards"), ["--volume-stat", "targets"]),
    ("nfl", dict(stat="rushing_yards", volume_stat="carries", volume=18, volume_why="x"),
     ["--volume-stat", "rushing_attempts", "--volume", "18.0", "--volume-why", "x"]),
    ("nfl", dict(stat="receptions", volume_stat="targets", volume=8, volume_why="x"),
     ["--volume-stat", "targets", "--volume", "8.0", "--volume-why", "x"]),
    ("nfl", dict(stat="anytime_tds"), []), ("nfl", dict(stat="targets"), []),
    ("nba", dict(stat="minutes", volume=20, volume_stat="minutes", volume_why="Coach"),
     ["--volume-stat", "minutes", "--volume", "20.0", "--volume-why", "Coach"]),
])
def test_volume_is_optional(sport, candidate, flags):
    assert d.projection_args(sport, dict(dict(stat="points", player="A"), **candidate)) == flags


def test_stat_names():
    assert [d.stat_name("nba", s) for s in ("points", "PTS", "3PM", "Pts + Reb + Ast")] == ["points", "points", "threes", "pra"]
    assert [d.stat_name("nfl", s) for s in ("Rushing Yards", "rec yds")] == ["rushing_yards", "receiving_yards"]
    for sport, bad in (("nba", "fouls"), ("nfl", "points"), ("nba", None)):
        with pytest.raises(ValueError, match="unknown stat"):
            d.stat_name(sport, bad)
    for sport, names in d.STAT_ALIASES.items():
        assert set(names.values()) <= set(d.STAT_NAMES[sport].split())
    # Every documented stat is accepted, so the name check never narrows what can be researched.
    guide = (d.ROOT / "shared/PROP-RESEARCH.md").read_text(encoding="utf8")
    nfl, nba = guide.split("**Stats:** NFL")[1].split("**Gaps:**")[0].split("NBA")
    for sport, text in (("nfl", nfl), ("nba", nba)):
        assert set(re.findall(r"[a-z][a-z0-9_]+", text)) == set(d.STAT_NAMES[sport].split())


def test_research_builds_logs_once_and_survives_a_bad_volume(monkeypatch, tmp_path):
    calls = []
    def run_tools(cmd, **k):
        name = d.Path(cmd[1]).name
        calls.append((name, "--volume-stat" in cmd))
        if name == "nba_game_logs.py":
            d.Path(cmd[cmd.index("--output") + 1]).write_text("{}")
        elif "--volume-stat" in cmd and "assists" in cmd:
            raise subprocess.CalledProcessError(1, cmd, "", "Traceback\nerror: no volume")
        return "tables"
    monkeypatch.setattr(d.subprocess, "check_output", run_tools)
    for stat in ("PTS", "assists"):
        assert d.research("nba", dict(player="A B", stat=stat, line=5.5), AT.date(), None, tmp_path) == "tables"
    assert calls == [("nba_game_logs.py", False), ("prop_research.py", True), ("prop_research.py", True), ("prop_research.py", False)]
    monkeypatch.setattr(d.subprocess, "check_output", lambda cmd, **k: (_ for _ in ()).throw(
        subprocess.CalledProcessError(1, cmd, "", "error: no games for A B")))
    with pytest.raises(ValueError, match="^prop_research.py: error: no games for A B$"):
        d.research("nba", dict(player="A B", stat="points", line=5.5), AT.date(), None, tmp_path)


def test_a_refused_volume_falls_back_to_the_players_own_history(monkeypatch, tmp_path):
    flags = []
    def run_tools(cmd, **k):
        if d.Path(cmd[1]).name == "prop_research.py":
            flags.append([f for f in cmd if f in ("--volume-stat", "--volume")])
            if "--volume" in cmd:
                raise subprocess.CalledProcessError(1, cmd, "", "error: volume must be positive")
        return "tables"
    monkeypatch.setattr(d.subprocess, "check_output", run_tools)
    candidate = dict(player="A B", stat="points", line=5.5, volume=-5, volume_why="typo")
    assert d.research("nba", candidate, AT.date(), None, tmp_path) == "tables"
    assert flags == [["--volume-stat", "--volume"], ["--volume-stat"]]


def test_long_candidate_lists_fit_a_stored_gap():
    names = [f"Fictional Player{i} points {i}.5" for i in range(40)]
    line = d.short_list("No host research: ", names)
    assert len(line) <= 300 and line.endswith(" more") and int(line.split()[-2]) + line.count("points") == 40
    assert d.short_list("Few: ", names[:2]) == f"Few: {names[0]}, {names[1]}"


def test_draft_shapes_the_models_send(monkeypatch, tmp_path):
    facts = dict(price=None, sources=["fixture"])
    spread = dict(game_bet("spread", "BBB", 10.5), **facts)
    spread["selection"].pop("team", None)
    points = prop(odds=None, player="Star", projection=dict(value=23, method="fixture"), sources=["fixture"])
    points["selection"]["stat"] = "PTS"
    _, go = analyzer(monkeypatch, tmp_path, "nba", 40, dict(
        markets=["fixture"], availability=["fixture"], report_verified=True,
        candidates=[dict(player="Star", stat="Pts", line=20.5, volume=None)]), dict(entries=[spread, points], reviews=[]))
    go()
    first, second = (e["selection"] for e in state(tmp_path).values())
    assert (first["side"], first["team"], second["stat"]) == ("team", "BBB", "points")


def test_price_that_ages_out_before_publishing(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="claude", player="Old")])) == 0
    eid, = state(tmp_path)
    monkeypatch.setattr(d, "now", lambda: GAME["start"] - timedelta(minutes=40))
    facts = dict(projection=dict(value=23, method="fixture"), sources=["fixture"])
    stale = dict(odds=-110, book="Fixture", seen_at=(d.now() - timedelta(minutes=61)).isoformat())
    d.publish(dict(entries=[dict(prop(odds=None, player="New", **facts), price=stale), prop(odds=None, player="Fine", **facts)],
                   gaps=["a"], reviews=[dict(id=eid, action="revise", reason="moved",
                                             replacement=dict(prop(odds=None, player="Old", line=21.5, **facts), price=stale))]),
              {KEY: GAME}, "nba", "final", AT.date())
    after = state(tmp_path)
    assert [e["selection"]["player"] for e in after.values()] == ["Old", "New", "Fine"]
    new = next(e for e in after.values() if e["selection"]["player"] == "New")
    assert new["status"] == "watchlist" and new["price"] is None
    review, = after[eid]["reviews"]
    assert review["action"] == "revise" and review["replacement"]["price"] is None
    assert bl.read_runs(tmp_path / "l.jsonl")[-1]["gaps"] == [
        "Price dropped, not seen within the last hour: New over 20.5 points, Old over 21.5 points", "a"]


def test_preferred_odds_are_asked_for_and_flagged_not_enforced(monkeypatch, tmp_path):
    def quoted(player, odds, age=5):
        seen = (GAME["start"] - timedelta(minutes=40 + age)).isoformat()
        return dict(prop(odds=None, player=player, projection=dict(value=23, method="fixture"), sources=["fixture"]),
                    price=dict(odds=odds, book="Fixture", seen_at=seen))
    entries = [quoted("Edge", -250), quoted("Steep", -660), quoted("OldSteep", -1500, age=300)]
    prompts, go = analyzer(monkeypatch, tmp_path, "nba", 40, dict(
        markets=["fixture"], availability=["fixture"], report_verified=True,
        candidates=[dict(player=p, stat="points", line=20.5) for p in ("Edge", "Steep", "OldSteep")]),
        dict(entries=entries, reviews=[]))
    go()
    assert all("Odds of -250 or better are preferred, not" in p for p in prompts) and len(prompts) == 2
    assert "At -500 or steeper a call is a parlay leg" in prompts[1]
    assert [e["selection"]["player"] for e in state(tmp_path).values()] == ["Edge", "Steep", "OldSteep"]
    gap, = [g for g in bl.read_runs(tmp_path / "l.jsonl")[-1]["gaps"] if "preferred -250" in g]
    assert gap == "Outside the preferred -250 or better: Steep over 20.5 points (-660), OldSteep over 20.5 points (-1500)"


def test_long_gap_lists_say_how_many_are_left_out(tmp_path):
    record = bl.record_run(tmp_path / "l.jsonl", "gpt", "ok", source="t", gaps=[str(i) for i in range(20)])
    assert len(record["gaps"]) == 12 and record["gaps"][-1] == "9 more not listed"
    assert bl.record_run(tmp_path / "l.jsonl", "gpt", "ok", source="t", gaps=list("abcdefghijkl"))["gaps"][-1] == "l"


def test_analyze_skips_incomplete_and_malformed_candidates(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "NBA", tmp_path)
    monkeypatch.setattr(d, "nba_ready", lambda day: None)
    monkeypatch.setattr(d, "matchup_evidence", lambda *a: "")
    monkeypatch.setattr(d, "guard", lambda: None)
    monkeypatch.setattr(d, "ROOT", tmp_path)
    for g in ("_core_kb/11-llm-operating-guide.md", "shared/PROP-RESEARCH.md",
              "nba_reasoning_engine/NBA-OPERATING-GUIDE.md"):
        (tmp_path / g).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / g).write_text("guide")
    good = dict(player="Fictional Player", stat="pts", line=20.5, volume=30, volume_stat="min", volume_why="role")
    evidence = dict(availability=["fixture"], markets=["fixture"],
                    candidates=[None, dict(good, player="No Line", line=None),
                                dict(good, player="No Volume", volume=None), good])
    answers = iter([evidence, dict(entries=[], reviews=[], summary="fixture")])
    prompts = []
    def ask(prompt, *args, **kwargs):
        prompts.append(prompt)
        return next(answers)
    monkeypatch.setattr(d, "ask", ask)
    researched = []
    def run_tools(cmd, *a, **k):
        researched.append((cmd[cmd.index("--player") + 1], "--volume" in cmd))
        return "ok"
    monkeypatch.setattr(d.subprocess, "run", run_tools)
    monkeypatch.setattr(d.subprocess, "check_output", run_tools)
    monkeypatch.setattr(d, "publish", lambda *a, **k: None)
    d.analyze("nba", {KEY: GAME}, "initial", AT.date())
    # Game logs, then prop_research. No line: never reaches a tool. No volume: the script projects it.
    assert researched == [("No Volume", False)] * 2 + [("Fictional Player", False), ("Fictional Player", True)]
    board_prompt = prompts[-1]
    assert "lacks a numeric line): No Line points None" in board_prompt
    for values in (bl.FACTOR_KINDS, bl.FACTOR_POINTS, bl.FACTOR_WEIGHTS):
        assert ", ".join(values) in board_prompt
    assert "factors [{factor,kind,points,weight,n}]" in board_prompt
    assert "Projection value and method and evidence sources are mandatory" in board_prompt
    assert "Omit only optional unavailable fields" in board_prompt


def test_busy_prediction_tick_yields_quietly_but_busy_grading_fails(monkeypatch, tmp_path, caplog):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe")
    def busy(path, timeout=120):
        raise d.Busy(path)
    monkeypatch.setattr(d, "exclusive", busy)
    with caplog.at_level("INFO"):
        assert d.main() == 0
    assert not [r for r in caplog.records if r.levelname == "ERROR"]
    config = tmp_path / "config.json"
    monkeypatch.setattr(sys, "argv", ["daily.py", "grading", str(config)])
    assert d.main() == 2


def test_grading_priority_lock_is_live_and_released(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    assert not d.grading_requested()
    with d.worker_access("grading"):
        assert d.grading_requested()
    assert not d.grading_requested()  # persistent filename alone never blocks predictions


def test_grader_waits_for_transient_prediction_probe(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    from contextlib import ExitStack
    with ExitStack() as probe:
        probe.enter_context(d.exclusive(tmp_path / "grading-request.lock", timeout=0))
        sleeps = []
        def release_probe(seconds):
            sleeps.append(seconds)
            probe.close()
        monkeypatch.setattr(d.time, "sleep", release_probe)
        with d.worker_access("grading"):
            assert d.grading_requested()
        assert sleeps  # actually encountered contention before acquiring the priority lock
    assert not d.grading_requested()


def test_grader_priority_timeout_preserves_single_grader_exclusion(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "GRADING_PRIORITY_TIMEOUT", 0.1)
    with d.exclusive(tmp_path / "grading-request.lock", timeout=0):
        with pytest.raises(d.Busy) as rejected:
            with d.worker_access("grading"):
                pytest.fail("second grader entered")
        assert rejected.value.path == tmp_path / "grading-request.lock"
        assert not (tmp_path / "worker.lock").exists()


def test_grading_logs_wait_before_worker_lock_and_failure(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe")
    @contextmanager
    def locked(path, timeout=120):
        if path.name == "worker.lock":
            log = (tmp_path / "grading.log").read_text()
            assert "Grading started" in log and "Waiting for worker lock" in log
            assert timeout == d.GRADING_LOCK_TIMEOUT
            raise d.Busy(path)
        yield
    monkeypatch.setattr(d, "exclusive", locked)
    assert d.main(["grading", str(tmp_path / "config.json")]) == 2
    log = (tmp_path / "grading.log").read_text()
    assert "Grading blocked by lock" in log and "exit=2" in log
    assert "Worker lock acquired" not in log


def test_predictions_yield_between_batches_to_grading(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe", gpt="codex.exe")
    # A grading request arrives after the first batch starts, not before it.
    pending = iter([False, False, True])
    monkeypatch.setattr(d, "grading_requested", lambda: next(pending))
    calls = []
    monkeypatch.setattr(d, "analyze", lambda sport, games, stage, day, agent: calls.append(agent))
    assert d.main() == 0
    assert calls == ["claude"]
    assert not d.retry_state("nba", AT.date(), "gpt")[1]
    assert "yielding before next prediction batch" in (tmp_path / "predictions.log").read_text()


def test_dirty_production_is_a_one_line_skip_not_a_traceback(monkeypatch, tmp_path, caplog):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe")
    def busy():
        raise d.ProductionBusy("Production must be clean and on main")
    monkeypatch.setattr(d, "guard", busy)
    assert d.main() == 2
    assert not [r for r in caplog.records if r.exc_info]
    assert "next tick retries" in caplog.text


def test_grading_waits_quietly_for_the_nba_refresh(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, claude="claude.exe")
    monkeypatch.setattr(sys, "argv", ["daily.py", "grading", str(tmp_path / "config.json")])
    graded = []
    def grade(sport, day):
        graded.append(sport)
        if sport == "nba":
            raise d.NotReady("Stale NBA release or missing logs")
    monkeypatch.setattr(d, "grade", grade)
    monkeypatch.setattr(d, "prop_lab", lambda day: None)
    assert d.main() == 0 and graded == ["nba", "nfl"]
    log = (tmp_path / "grading.log").read_text()
    for marker in ("Grading started", "Waiting for worker lock", "Worker lock acquired",
                   "nba waiting for data", "Grading finished", "exit=0"):
        assert marker in log
    monkeypatch.setattr(d, "grade", lambda sport, day: (_ for _ in ()).throw(RuntimeError("real fault")))
    assert d.main() == 2


def test_desktop_update_repairs_only_enabled_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    root = tmp_path / "OpenAI/Codex/bin"
    new = root / "new/codex.exe"
    new.parent.mkdir(parents=True)
    new.touch()
    path = tmp_path / "config.json"
    old = dict(gpt=str(root / "old/codex.exe"), claude="", picks_url="preserve")
    path.write_text(json.dumps(old), encoding="utf-8-sig")
    monkeypatch.setattr(sys, "argv", ["daily.py", "repair", str(path)])
    monkeypatch.setattr(d, "ask", lambda *a: pytest.fail("no live call during repair"))
    assert d.main() == 0
    assert json.loads(path.read_text(encoding="utf8")) == dict(old, gpt=str(new))


@pytest.mark.parametrize("agent,exe", [("gpt", "codex.exe"), ("claude", "claude.exe")])
def test_executable_lookup_and_missing_custom_path(monkeypatch, tmp_path, agent, exe):
    installed = tmp_path / exe
    installed.touch()
    monkeypatch.setattr(d.shutil, "which", lambda name: str(installed))
    assert d.resolve_executable(agent, exe) == str(installed)
    with pytest.raises(FileNotFoundError, match=exe) as err:
        d.resolve_executable(agent, str(tmp_path / "missing" / exe))
    assert "config.json" in str(err.value) and "missing" in str(err.value)


def test_claude_first_object_and_timeout(monkeypatch):
    monkeypatch.setattr(d, "config", {"claude": "claude.exe"}, raising=False)
    monkeypatch.setattr(d, "runtime", Path.cwd(), raising=False)
    monkeypatch.setattr(d, "auth", lambda exe: None)
    obj = {"entries": [{"reason": 'braces }{ and "quotes"'}], "reviews": []}
    def invoke(args, **kwargs):
        assert kwargs["timeout"] == 600
        result = "preface\n" + json.dumps(obj) + '\n{"extra":1}\n'
        return subprocess.CompletedProcess(args, 0, json.dumps(dict(result=result)) + "\n{}", "")
    monkeypatch.setattr(d.subprocess, "run", invoke)
    assert d.ask("fixture") == obj
    with pytest.raises(ValueError, match="no complete JSON"):
        d.first_object('{"incomplete":')


def test_first_object_prefers_the_answer_over_stray_objects():
    answer = {"entries": [{"reason": "x"}], "reviews": [], "summary": "ok"}
    text = '{}\nNote {"a":1}\n```json\n' + json.dumps(answer) + '\n```\n{"extra":1}'
    assert d.first_object(text) == answer


def test_failed_try_waits_before_the_next(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path)
    start = AT.replace(hour=19, minute=0)
    games = {KEY: dict(GAME, start=start)}
    at = start - timedelta(hours=4)
    monkeypatch.setattr(d, "now", lambda: at)
    path, done = d.retry_state("nba", at.date(), "claude")
    quiet = lambda: set()
    assert d.due_games(games, "nba", "initial", "claude", path, done, quiet)
    done[KEY + "initial"] = {"tries": 1, "last": at.isoformat()}
    assert not d.due_games(games, "nba", "initial", "claude", path, done, quiet)
    monkeypatch.setattr(d, "now", lambda: at + d.RETRY_GAP)
    assert d.due_games(games, "nba", "initial", "claude", path, done, quiet)
    done[KEY + "initial"] = {"tries": 1}  # state written before this change never waits
    assert d.due_games(games, "nba", "initial", "claude", path, done, quiet)


def test_cooldown_starts_when_a_slow_attempt_fails(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    clock = [AT]
    monkeypatch.setattr(d, "now", lambda: clock[0])
    def slow_failure(*args):
        clock[0] += timedelta(minutes=20)  # longer than RETRY_GAP
        raise ValueError("model timed out")
    monkeypatch.setattr(d, "analyze", slow_failure)
    with pytest.raises(ValueError):
        d.scan("nba", AT.date())
    path, done = d.retry_state("nba", AT.date(), "claude")
    assert datetime.fromisoformat(done[KEY + "initial"]["last"]) == AT + timedelta(minutes=20)
    games = {KEY: GAME}
    assert not d.due_games(games, "nba", "initial", "claude", path, done, lambda: set())
    clock[0] += d.RETRY_GAP
    assert d.due_games(games, "nba", "initial", "claude", path, done, lambda: set())


@pytest.mark.parametrize("online", [True, False])
def test_wake_network_deadline(monkeypatch, online):
    elapsed, probes = [], []
    monkeypatch.setattr(d.time, "monotonic", lambda: sum(elapsed))
    monkeypatch.setattr(d.time, "sleep", elapsed.append)
    def probe(req, timeout):
        assert req.full_url.startswith("https://") and timeout <= 8
        probes.append(timeout)
        if online and len(probes) == 3:
            return BytesIO()
        raise OSError("temporary DNS failure")
    monkeypatch.setattr(d, "urlopen", probe)
    if online:
        d.wait_for_network()
        assert len(probes) == 3 and sum(elapsed) == 10
    else:
        with pytest.raises(d.NotReady, match="120 seconds"):
            d.wait_for_network()
        assert sum(elapsed) == 120


def test_offline_tick_never_spends_attempt(monkeypatch, tmp_path):
    prediction_worker(monkeypatch, tmp_path, gpt="codex.exe")
    def offline():
        raise d.NotReady("still offline")
    monkeypatch.setattr(d, "wait_for_network", offline)
    monkeypatch.setattr(d, "scoreboard", lambda *a: pytest.fail("offline"))
    assert d.main() == 0
    assert not d.retry_state("nba", AT.date(), "gpt")[1]


def official(**lists):
    """A parsed report for the fixture game: AAA and BBB lists of (player, status)."""
    rows = {team: None if listed is None else [dict(player=p, status=s, reason="Rest") for p, s in listed]
            for team, listed in lists.items()}
    return dict(url="https://example.invalid/r.pdf", edition=GAME["start"] - timedelta(minutes=60), games={KEY: rows})


def with_report(monkeypatch, tmp_path, report, *answers, prior=()):
    fake(monkeypatch, tmp_path)
    if prior:
        assert run(tmp_path, "add", write_board(tmp_path, list(prior))) == 0
    prompts, go = analyzer(monkeypatch, tmp_path, "nba", 40, *answers)
    monkeypatch.setattr(d, "nba_report", lambda day: report)
    monkeypatch.setattr(d.review_checks, "nba_names", lambda folder: {
        "AAA": {"Star", "Guard", "Wing"}, "BBB": {"Center", "Bench"}})
    return prompts, go


FACTS = dict(projection=dict(value=23, method="fixture"), sources=["fixture"])


def test_host_report_verifies_and_limits_picks(monkeypatch, tmp_path):
    away, home = KEY.split(":")[1].split("@")
    names = ("Star", "Guard", "Wing")
    prompts, go = with_report(
        monkeypatch, tmp_path, official(**{away: [("Guard", "Questionable"), ("Wing", "Out")], home: []}),
        dict(markets=["fixture"], candidates=[dict(player=p, stat="points", line=20.5) for p in names]),
        dict(entries=[prop(odds=None, player=p, **FACTS) for p in names], reviews=[]))
    go()
    saved = {e["selection"]["player"]: e for e in state(tmp_path).values()}
    assert set(saved) == {"Star", "Guard"}                    # the player listed out is not logged
    assert saved["Star"]["status"] == "watchlist"             # no blanket condition: the host read the report
    assert saved["Guard"]["status"] == "conditional"
    assert "Guard is questionable on the official" in saved["Guard"]["conditions"][0]
    assert any("Wing" in g and "out on the official" in g for g in bl.read_runs(tmp_path / "l.jsonl")[-1]["gaps"])
    assert "Do not fetch the PDF" in prompts[0] and '"status": "Questionable"' in prompts[0]
    assert "official_injury_report" in prompts[1]


def test_a_revision_for_a_player_listed_out_is_not_used(monkeypatch, tmp_path):
    board = dict(entries=[], reviews=[dict(id=None, action="revise", reason="line moved",
                                           replacement=prop(odds=None, player="Star", line=21.5, **FACTS))])
    _, go = with_report(monkeypatch, tmp_path, official(AAA=[("Star", "Out")], BBB=[]), dict(
        markets=["fixture"], candidates=[dict(player="Star", stat="points", line=21.5)]), board,
        prior=[prop(agent="claude", player="Star")])
    eid, = state(tmp_path)
    board["reviews"][0]["id"] = eid
    go()
    review, = state(tmp_path)[eid]["reviews"]
    assert review["action"] == "unconfirmed" and "out on the official" in review["reason"]


def test_a_traded_players_old_team_does_not_answer_for_his_new_one(monkeypatch, tmp_path):
    report = official(AAA=[("Mover", "Questionable")], BBB=[])
    other = KEY.replace("AAA@BBB", "CCC@DDD")
    report["games"][other] = dict(CCC=[], DDD=[])
    board = dict(entries=[], reviews=[dict(id=None, action="confirm", reason="fine")])
    _, go = with_report(monkeypatch, tmp_path, report, dict(markets=["fixture"], candidates=[]), board,
                        prior=[prop(agent="claude", player="Star", falsifier="Mover is ruled out")])
    monkeypatch.setattr(d.review_checks, "nba_names", lambda folder: dict(AAA={"Star", "Mover"}, CCC={"Mover"}))
    monkeypatch.setattr(d, "scoreboard", lambda *a: {KEY: GAME, other: GAME})
    eid, = state(tmp_path)
    board["reviews"][0]["id"] = eid
    d.analyze("nba", {KEY: GAME, other: GAME}, "final", AT.date())
    review, = state(tmp_path)[eid]["reviews"]
    assert review["action"] == "unconfirmed" and review["unchecked"] == ["Mover"]


def test_a_listed_name_that_may_be_the_player_makes_the_pick_conditional(monkeypatch, tmp_path):
    report = official(AAA=[("Star Longer", "Out")], BBB=[])
    report["games"][KEY]["AAA"][0]["not_on_roster"] = True
    _, go = with_report(monkeypatch, tmp_path, report, dict(
        markets=["fixture"], candidates=[dict(player="Star", stat="points", line=20.5)]),
        dict(entries=[prop(odds=None, player="Star", **FACTS)], reviews=[]))
    go()
    saved, = state(tmp_path).values()
    assert "lists Star Longer, who may be Star" in saved["conditions"][0] and saved["status"] == "conditional"


@pytest.mark.parametrize("why", ["not submitted", "old edition", "unread team", "game missing"])
def test_host_report_that_does_not_cover_the_game_keeps_the_condition(monkeypatch, tmp_path, why):
    away, home = KEY.split(":")[1].split("@")
    report = official(**{away: [], home: None if why == "not submitted" else []})
    if why == "old edition":
        report["edition"] -= timedelta(minutes=45)
    if why == "unread team":
        report["games"][KEY][home] = "odd text"
    if why == "game missing":
        report["games"] = {"2026-01-01:AAA@CCC": {}}
    _, go = with_report(monkeypatch, tmp_path, report, dict(
        markets=["fixture"], availability=["fixture"], report_verified=True,
        candidates=[dict(player="Star", stat="points", line=20.5)]),
        dict(entries=[prop(odds=None, player="Star", **FACTS)], reviews=[]))
    go()
    saved, = state(tmp_path).values()
    assert saved["conditions"] == [d.NBA_CONDITION]


@pytest.mark.parametrize("listed,said,action", [
    ([], None, "confirm"),                                                # unlisted by a team that submitted
    ([("Center", "Available")], None, "confirm"),
    ([("Center", "Questionable")], None, "unconfirmed"),
    ([("Center", "Questionable")], "plays", "confirm"),                   # sourced news after the report
    ([], "out", "unconfirmed"),                                           # a late scratch contradicts it
    ([("Center", "Questionable")], "unlisted", "unconfirmed"),            # the model cannot overrule the report
])
def test_host_report_answers_the_late_review(monkeypatch, tmp_path, listed, said, action):
    call = prop(agent="claude", player="Star", falsifier="Center is ruled out")
    rows = [] if said is None else [dict(player="Center", status=said, source="https://example.invalid/news",
                                         as_of=(GAME["start"] - timedelta(minutes=50)).isoformat())]
    away, home = KEY.split(":")[1].split("@")
    board = dict(entries=[], reviews=[dict(id=None, action="confirm", reason="fine")])
    _, go = with_report(monkeypatch, tmp_path, official(**{away: [], home: listed}),
                        dict(markets=["fixture"], candidates=[], player_status=rows), board, prior=[call])
    eid, = state(tmp_path)
    board["reviews"][0]["id"] = eid
    go()
    assert state(tmp_path)[eid]["reviews"][0]["action"] == action


@pytest.mark.parametrize("listed,named,said,left", [
    ([], ["Star"], None, None),                                           # the prop's own player, unlisted
    ([("Star", "Available")], "Star", None, None),
    ([("Wing", "Out")], ["Star", "Wing"], None, None),
    ([("Star", "Questionable")], ["Star"], None, ["Star"]),
    (None, ["Star"], None, ["Star"]),                                     # his team has not submitted
    ([], ["Star"], "out", ["Star"]),                                      # a late scratch contradicts the report
    ([], ["Star", "Star's minutes limit"], None, ["Star's minutes limit"]),
])
def test_the_report_settles_names_the_model_lists_as_unchecked(monkeypatch, tmp_path, listed, named, said, left):
    rows = [] if said is None else [dict(player="Star", status=said, source="https://example.invalid/news",
                                         as_of=(GAME["start"] - timedelta(minutes=50)).isoformat())]
    board = dict(entries=[], reviews=[dict(id=None, action="confirm", reason="fine", unchecked=named)])
    prompts, go = with_report(monkeypatch, tmp_path, official(AAA=listed, BBB=[]),
                              dict(markets=["fixture"], candidates=[], player_status=rows), board,
                              prior=[prop(agent="claude", player="Star")])
    eid, = state(tmp_path)
    board["reviews"][0]["id"] = eid
    go()
    review, = state(tmp_path)[eid]["reviews"]
    assert review.get("unchecked") == left and review["action"] == ("unconfirmed" if left else "confirm")
    assert "Prior calls would be cancelled" not in prompts[0]             # he is not looked up on the web
    if listed == []:
        assert '"player": "Star", "status": "plays"' in prompts[1]


def test_a_name_given_in_part_is_not_cleared_past_conflicting_news(monkeypatch, tmp_path):
    news = [dict(player="Nico Fable", status="out", source="https://example.invalid/news",
                 as_of=(GAME["start"] - timedelta(minutes=50)).isoformat())]
    board = dict(entries=[], reviews=[dict(id=None, action="confirm", reason="fine", unchecked=["Fable"])])
    _, go = with_report(monkeypatch, tmp_path, official(AAA=[("Nico Fable", "Available")], BBB=[]),
                        dict(markets=["fixture"], candidates=[], player_status=news), board,
                        prior=[prop(agent="claude", player="Nico Fable")])
    monkeypatch.setattr(d.review_checks, "nba_names", lambda folder: {"AAA": {"Nico Fable"}, "BBB": set()})
    eid, = state(tmp_path)
    board["reviews"][0]["id"] = eid
    go()
    review, = state(tmp_path)[eid]["reviews"]
    assert review["action"] == "unconfirmed" and review["unchecked"] == ["Fable"]


@pytest.mark.parametrize("failure", ["host", "model", "retry", "verified"])
def test_nba_injury_outage_logs_conditional(monkeypatch, tmp_path, failure):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "guard", lambda: None)
    monkeypatch.setattr(d, "nba_ready", lambda day: None)
    monkeypatch.setattr(d, "matchup_evidence", lambda *args: "")
    if failure == "host":
        monkeypatch.setattr(d, "nba_report", lambda day: None)
    entry = game_bet("total", "over", 200.5)
    entry.update(price=None, sources=["fixture"])
    responses = [dict(markets=["fixture"], availability=["fixture"], candidates=[],
                      report_verified=failure != "model"), dict(entries=[entry], reviews=[])]
    if failure == "retry":
        responses.insert(0, dict(retry="Official injury report PDF timed out"))
    monkeypatch.setattr(d, "ask", lambda *a: responses.pop(0))
    d.analyze("nba", {KEY: GAME}, "initial", AT.date())
    saved, = state(tmp_path).values()
    if failure == "verified":
        assert saved["status"] == "watchlist"
    else:
        assert saved["status"] == "conditional"
        assert d.NBA_CONDITION in saved["conditions"]


def analyzer(monkeypatch, tmp_path, sport, minutes, *responses):
    """Run the final review `minutes` before the start with these model answers; returns the prompts."""
    fake(monkeypatch, tmp_path)
    for name, value in dict(guard=lambda: None, nba_ready=lambda day: None, captures=lambda *a: tmp_path,
                            matchup_evidence=lambda *a: "", research=lambda *a: "fixture stats",
                            now=lambda: GAME["start"] - timedelta(minutes=minutes)).items():
        monkeypatch.setattr(d, name, value)
    prompts, answers = [], list(responses)
    monkeypatch.setattr(d, "ask", lambda prompt, agent: prompts.append(prompt) or answers.pop(0))
    stage = d.phase(GAME, d.now(), sport)
    return prompts, lambda: d.analyze(sport, {KEY: GAME}, stage, AT.date())


@pytest.mark.parametrize("sport", ["nba", "nfl"])
def test_no_markets_is_still_a_failed_run(monkeypatch, tmp_path, sport):
    _, go = analyzer(monkeypatch, tmp_path, sport, 40, dict(markets=[], availability=["fixture"], gaps=["prices"]))
    with pytest.raises(ValueError, match="Missing markets"):
        go()
    _, go = analyzer(monkeypatch, tmp_path, sport, 40, dict(markets=[], retry="No lines posted"))
    with pytest.raises(ValueError, match="No lines posted"):
        go()


@pytest.mark.parametrize("verified", [True, False])
@pytest.mark.parametrize("minutes", [200, 70])
def test_nfl_run_finishes_with_gaps(monkeypatch, tmp_path, minutes, verified):
    total = dict(game_bet("total", "over", 44.5), price=None, sources=["fixture"], sport="nfl")
    prompts, go = analyzer(monkeypatch, tmp_path, "nfl", minutes, dict(
        markets=["fixture"], availability=["fixture"], candidates=[], report_verified=verified,
        gaps=["Team totals not found"], retry="Refresh alternate ladders"), dict(entries=[total], reviews=[], summary="One call."))
    go()
    saved, = state(tmp_path).values()
    assert saved["status"] == ("watchlist" if verified else "conditional")
    assert (d.NFL_CONDITION in (saved.get("conditions") or [])) != verified
    assert "Refresh alternate ladders" in prompts[1]
    record, = bl.read_runs(tmp_path / "l.jsonl")
    assert record["status"] == "ok" and record["gaps"] == ["Team totals not found", "Refresh alternate ladders"]


def test_nfl_retry_about_inactives_leaves_picks_conditional(monkeypatch, tmp_path):
    total = dict(game_bet("total", "over", 44.5), price=None, sources=["fixture"], sport="nfl")
    _, go = analyzer(monkeypatch, tmp_path, "nfl", 70, dict(
        markets=["fixture"], availability=["fixture"], report_verified=True, retry="Recheck official inactives"),
        dict(entries=[total], reviews=[]))
    go()
    assert next(iter(state(tmp_path).values()))["conditions"] == [d.NFL_CONDITION]


def test_one_bad_entry_does_not_cost_the_run(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    mine = [prop(agent="claude", player=name) for name in ("Kept", "Revised")]
    assert run(tmp_path, "add", write_board(tmp_path, mine)) == 0
    kept, revised = state(tmp_path)
    facts = dict(projection=dict(value=23, method="fixture"), sources=["fixture"])
    good = prop(odds=None, player="Good", **facts)
    stale = dict(prop(odds=None, player="Stale", **facts),
                 price=dict(odds=-110, book="Fixture", seen_at=(AT - timedelta(hours=5)).isoformat()))
    bad = [prop(odds=None, player="Unresearched", **facts), stale, prop(odds=None, player="Kept", **facts), good,
           dict(market="total"), "text"]
    candidates = [dict(player=p, stat="points", line=20.5) for p in ("Good", "Stale", "Kept")]
    _, go = analyzer(monkeypatch, tmp_path, "nba", 40,
                     dict(markets=["fixture"], availability=["fixture"], report_verified=True, candidates=candidates),
                     dict(entries=[good, *bad], reviews=[
                         dict(id=kept, action="confirm", reason="fine"),
                         dict(id=revised, action="revise", reason="moved", replacement=prop(player="Revised", line=9.5, **facts))]))
    go()
    after = state(tmp_path)
    assert [e["selection"]["player"] for e in after.values()] == ["Kept", "Revised", "Good", "Stale"]
    assert after[kept]["reviews"][0]["action"] == "confirm"
    review = after[revised]["reviews"][0]
    assert review["action"] == "unconfirmed" and "replacement" not in review
    assert review["unchecked"] == ["the revision (Prop lacks matching research)"]
    gaps = bl.read_runs(tmp_path / "l.jsonl")[-1]["gaps"]
    assert len(gaps) == 6 and "Price dropped" in gaps[0] and "Stale" in gaps[0] and "Unresearched" in gaps[1]
    assert "already has a call" in gaps[2] and "already has a call" in gaps[3]


def test_missing_cli_at_launch_names_executable(monkeypatch, tmp_path):
    missing = str(tmp_path / "removed" / "codex.exe")
    monkeypatch.setattr(d, "config", {"gpt": missing}, raising=False)
    monkeypatch.setattr(d, "codex_auth", lambda exe: (_ for _ in ()).throw(FileNotFoundError()))
    with pytest.raises(FileNotFoundError, match="codex.exe") as err:
        d.ask("test", "gpt")
    assert missing in str(err.value)
