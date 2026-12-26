"""Fictional cross-agent boards. Never invoke the live scheduled task."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import bet_ledger as bl
import ledger_io
import settle_ledger
from test_bet_ledger import prop, game_bet, write_board, state, run


def test_historical_ids_and_records(tmp_path):
    path = tmp_path / "l.jsonl"
    old = bl.validate_single(prop())
    tagged = dict(old, agent="claude")
    prior = json.dumps(dict(event="suggest", entry=tagged, id=old["id"])).encode()
    path.write_bytes(prior)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent=a) for a in bl.AGENTS])) == 0
    assert path.read_bytes().startswith(prior + b"\n")
    assert len(state(tmp_path)) == 2
    assert old["id"] in state(tmp_path)
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="gpt", id="override")])) == 2
    assert run(tmp_path, "add", write_board(tmp_path, [prop(agent="other")])) == 2


def test_comparison_and_reporting(tmp_path):
    board = [prop(agent="claude"), prop(agent="gpt"), prop(agent="gpt", side="under", line=19),
             dict(game_bet("spread", "team", -3, "AAA"), agent="gpt"),
             dict(game_bet("spread", "team", 3, "BBB"), agent="claude"),
             dict(game_bet("spread", "team", 4, "BBB"), agent="claude")]
    assert run(tmp_path, "add", write_board(tmp_path, board)) == 0
    assert run(tmp_path, "settle", "--score", "2026-01-10:AAA@BBB=21-17", "--source", "fixture") == 0
    st = state(tmp_path)
    assert [p["relation"] for p in bl.comparisons(st)] == ["consensus", "opposing"]
    assert not bl.comparisons(st, "2026-01-11")
    summary = bl.summarize(st)
    assert summary["combined / single"]["entries"] == 6
    assert summary["agent / gpt / single"]["entries"] == 3
    assert summary["opposing / gpt"]["win"] == summary["opposing / claude"]["loss"] == 1
    assert summary["consensus / gpt"]["open"] == 1
    assert "Matched singles" in bl.render_markdown(summary, st)


def test_process_races_and_daily_replay(tmp_path, monkeypatch):
    path = tmp_path / "l.jsonl"
    def race(commands):
        processes = [subprocess.Popen([sys.executable, bl.__file__, "--ledger", str(path), *cmd],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) for cmd in commands]
        for p in processes:
            out, err = p.communicate(timeout=70)
            assert p.returncode == 0, (out, err)
    boards = [write_board(tmp_path, [dict(game_bet("moneyline", "team", None, "AAA"), agent=a)],
                          a + ".json") for a in bl.AGENTS]
    race([["add", b] for b in boards * 2])
    assert len(state(tmp_path)) == 2
    scores = {"2026-01-10:AAA@BBB": (10, 7)}
    monkeypatch.setattr(settle_ledger, "nfl_inputs",
                        lambda entries: (dict(generated_at="2026-01-11T12:00:00Z", players={}),
                                         scores, "fixture", []))
    args = ["--ledger", str(path), "--through", "2026-01-10"]
    assert settle_ledger.main(args) == 0
    first = path.read_bytes()
    assert settle_ledger.main(args) == 0
    race([["settle", "--score", "2026-01-10:AAA@BBB=10-7", "--source", "fixture"]] * 2)
    assert first == path.read_bytes()
    assert len(bl.read_events(path)) == 4
    assert bl.summarize(state(tmp_path))["combined / single"]["win"] == 2


def test_managed_git_and_retry(tmp_path, monkeypatch):
    # Use real index, branch and commits. Stand in for the network transport only.
    git = ledger_io.git
    git(tmp_path, "init", "-b", "main")
    git(tmp_path, "config", "user.name", "Fixture")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    path = tmp_path / "ledger.jsonl"
    path.touch()
    (tmp_path / "REPORT.md").touch()
    git(tmp_path, "add", "ledger.jsonl", "REPORT.md")
    git(tmp_path, "commit", "-m", "fixture")
    remote = [git(tmp_path, "rev-parse", "HEAD")]
    attempts = []
    def transport(root, *args):
        if args[0] == "fetch":
            (root / ".git" / "FETCH_HEAD").write_text(remote[0] + "\t\tfixture\n")
            return ""
        if args[0] == "push":
            attempts.append(args)
            if len(attempts) == 1:
                raise ledger_io.SyncError("offline")
            remote[0] = git(root, "rev-parse", "HEAD")
            return ""
        return git(root, *args)
    monkeypatch.setattr(ledger_io, "git", transport)
    (tmp_path / "extra").touch()
    git(tmp_path, "add", "extra")
    cmd = ["--ledger", str(path), "add"]
    assert bl.main(cmd + [write_board(tmp_path, [prop()])]) == 2
    args = cmd + [write_board(tmp_path, [prop(agent="gpt")])]
    assert bl.main(args) == 2
    assert bl.main(args) == bl.main(args) == 0
    assert len(attempts) == 2
    assert git(tmp_path, "diff", "--cached", "--name-only") == "extra"
    assert git(tmp_path, "ls-files", "runs.jsonl") == "runs.jsonl"          # run record committed
    assert not git(tmp_path, "status", "--porcelain", "--", "runs.jsonl")
    assert [r["agent"] for r in bl.read_runs(path)] == ["gpt"]
    assert len(bl.read_events(path)) == 1
    with ledger_io.transaction(path):
        (tmp_path / "context.jsonl").write_text("{}\n")
    assert git(tmp_path, "ls-files", "context.jsonl") == "context.jsonl"    # game context committed and pushed
    assert remote[0] == git(tmp_path, "rev-parse", "HEAD")
    assert "agent / gpt" in (tmp_path / "REPORT.md").read_text()
    with ledger_io.exclusive(tmp_path / ".git" / "ledger.lock"):
        with pytest.raises(ledger_io.SyncError):
            with ledger_io.exclusive(tmp_path / ".git" / "ledger.lock", timeout=0):
                pytest.fail("lock acquired twice")



def test_agent_projection_error_and_parlays(tmp_path):
    board = []
    for agent in bl.AGENTS:
        legs = [prop(agent=agent, projection=dict(value=22, method="fixture")),
                prop(agent=agent, player="Fictional Center", stat="rebounds", line=8)]
        board.extend(legs)
        board.append(dict(agent=agent, kind="parlay", legs=legs, stance="lean", reason="r",
                          counterargument="c", correlation_note="fictional"))
    args = ["add", write_board(tmp_path, board)]
    assert run(tmp_path, *args) == run(tmp_path, *args) == 0
    st = state(tmp_path)
    assert len(st) == 6
    for e in st.values():
        if e["kind"] == "parlay":
            assert all(st[leg]["agent"] == e["agent"] for leg in e["legs"])
    eid = next(iter(st))
    assert run(tmp_path, "settle", "--stat", f"{eid}=20.5", "--source", "fixture") == 0
    errors = bl.projection_errors(state(tmp_path))
    assert errors["claude / nba / points"]["mean_abs_error"] == 1.5
    assert errors["nba / points"]["projection_side_right"] is None


def test_replace_retries_reader_contention(tmp_path, monkeypatch):
    path = tmp_path / "ledger.jsonl"
    path.write_bytes(b"old")
    replace = ledger_io.os.replace
    delays = []

    def busy(src, dst):
        assert dst.read_bytes() == b"old"
        if len(delays) < 2:
            raise PermissionError("reader open")
        replace(src, dst)

    monkeypatch.setattr(ledger_io.time, "sleep", delays.append)
    monkeypatch.setattr(ledger_io.os, "replace", busy)
    ledger_io.replace_bytes(path, b"new")
    assert path.read_bytes() == b"new"
    assert list(tmp_path.iterdir()) == [path]


def test_managed_grading_failure_refreshes_report(tmp_path, monkeypatch):
    path = tmp_path / "ledger.jsonl"
    reports = []
    monkeypatch.setattr(settle_ledger, "transaction", lambda p: settle_ledger.nullcontext(True))
    monkeypatch.setattr(settle_ledger, "grade", lambda *args: 3)
    monkeypatch.setattr(bl, "update_report", reports.append)
    assert settle_ledger.main(["--ledger", str(path)]) == 3
    assert reports == [path]
