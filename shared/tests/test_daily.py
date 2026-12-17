"""Fictional games and isolated ledgers. No network or Claude credentials."""
import argparse
import gzip
import json
import subprocess
from contextlib import nullcontext
from datetime import datetime, timedelta

import pytest
import daily as d
from test_bet_ledger import prop, game_bet, run, state, write_board

AT = datetime(2026, 1, 10, 16, 30, tzinfo=d.ET)
KEY = "2026-01-10:AAA@BBB"
GAME = dict(scheduled=True, start=AT.replace(hour=19, minute=30))


@pytest.mark.parametrize("sport,hour,lead,expected", [
    ("nba", 19, 150, "initial"), ("nba", 13, 180, "initial"),
    ("nba", 19, 45, "final"), ("nfl", 9, 240, "initial"),
    ("nfl", 9, 90, "final"), ("nfl", 20, 0, None),
    ("nba", 16, -10, None), ("nba", 19, 200, None)])
def test_windows(sport, hour, lead, expected):
    start = AT.replace(hour=hour, minute=0)
    assert d.phase(dict(GAME, start=start), start-timedelta(minutes=lead), sport) == expected


def test_dst():
    for stamp in ("2026-07-06T04:10:00Z", "2026-01-06T05:10:00Z"):
        assert d.settle.yesterday_eastern(datetime.fromisoformat(stamp)).endswith("-05")


def fake(monkeypatch, tmp_path):
    monkeypatch.setattr(d, "runtime", tmp_path, raising=False)
    monkeypatch.setattr(d, "ledger", tmp_path / "l.jsonl", raising=False)
    monkeypatch.setattr(d, "now", lambda: AT)
    monkeypatch.setattr(d, "scoreboard", lambda *args: {KEY: GAME})


def test_review_without_double_count(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    call = prop(odds=None, projection=dict(value=23, method="fixture"), sources=["fixture"])
    d.publish(dict(entries=[call], reviews=[]), {KEY: GAME}, "nba", "initial", AT.date())
    eid, = state(tmp_path)
    with pytest.raises(ValueError):
        d.publish(dict(entries=[prop(**{"projection": call["projection"], "sources": ["fixture"],
                                        "line": 21, "odds": None})], reviews=[]),
                  {KEY: GAME}, "nba", "initial", AT.date())
    monkeypatch.setattr(d, "now", lambda: GAME["start"]-timedelta(minutes=40))
    d.publish(dict(entries=[], reviews=[dict(action="withdraw", id=eid, reason="injury")]),
              {KEY: GAME}, "nba", "final", AT.date())
    record, = state(tmp_path).values()
    assert record["reviews"][0]["action"] == "withdraw"
    assert record["created_at"] == AT.isoformat() and record["status"] == "watchlist"
    assert record["selection"]["line"] == 20.5 and record["agent"] == "claude"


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
    def model(prompt):
        assert "secret-gpt" not in prompt
        assert "fictional matchup" in prompt
        requests.append(prompt)
        if len(requests) % 2:
            return dict(availability="fixture", markets=["fixture"], candidates=[candidate])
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


def test_grading_looks_up_game_date_and_nfl_capture_season(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    monkeypatch.setattr(d, "transaction", lambda ledger: nullcontext())
    monkeypatch.setattr(d.bl, "read_events", lambda ledger: [])
    monkeypatch.setattr(d.bl, "fold", lambda events: {})
    game = {"date": "2025-12-31", "away": "AAA", "home": "BBB"}
    entry = dict(game=game, slate_date="2026-08-01", market="player_prop")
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
