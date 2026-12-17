"""Fictional release fixtures for scheduled matchup staging."""

import hashlib
import json
import sys
from contextlib import nullcontext
from datetime import date, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from matchup_evidence import matchup_evidence


def fixture_release(root, sport):
    if sport == "nba":
        base = Path("nba_reasoning_engine/team_profiles/2026-27")
        teams = {"IND": "indiana-pacers", "BOS": "boston-celtics",
                 "ATL": "atlanta-hawks"}
        (root / base / "MANIFEST.json").parent.mkdir(parents=True)
        (root / base / "MANIFEST.json").write_text(json.dumps({
            "inventory_id": "fictional-nba-release", "generated_at": "2026-12-15T00:00:00-05:00"}))
    else:
        base = Path("nfl_prediction_engine/team_profiles/2026")
        teams = {"IND": "indianapolis-colts", "LA": "los-angeles-rams",
                 "BUF": "buffalo-bills"}
        (root / base / "active-release.json").parent.mkdir(parents=True)
        (root / base / "active-release.json").write_text(json.dumps({
            "released_at": "2026-10-01T00:00:00Z", "evidence_sha256": "fictional-baseline"}))
    files = []
    if sport == "nba":
        hashed = ["nba_reasoning_engine/nba_qualitative_metrics.md", f"{base.as_posix()}/CHANGES.md",
                  f"{base.as_posix()}/schedule.md"]
        generated = [f"{base.as_posix()}/MANIFEST.md", "nba_reasoning_engine/data/nba/2026-27/state.json"]
    else:
        hashed = ["nfl_prediction_engine/team_profiles/INSTRUCTIONAL-GUIDE.md",
                  f"{base.as_posix()}/active-release.json"]
        generated = [f"{base.as_posix()}/CURRENT.md"]
    for relative in hashed + generated:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(f"Fictional season file {Path(relative).name}\n", encoding="utf8")
        if relative in hashed:
            files.append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    for code, slug in teams.items():
        for kind in ("identity", "data"):
            relative = base / (f"{slug}.md" if kind == "identity" and sport == "nba" else
                               f"current/{slug}.md" if kind == "identity" else f"data/{slug}.md")
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            content = f"# Fictional {code} {kind}\n"
            path.write_text(content, encoding="utf8")
            files.append({"path": relative.as_posix(), "modified_at": "2026-12-15T01:00:00-05:00",
                          "content_as_of": "2026-12-14", "statistical_window": "fictional 4 games",
                          "season": "2026-27" if sport == "nba" else "2026",
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "flags": []})
    (root / "MANIFEST.json").write_text(json.dumps({"inventory_id": "fictional-root",
        "generated_at": "2026-12-15T02:00:00-05:00", "files": files}))
    return teams


@pytest.mark.parametrize("sport,away,home,excluded", [
    ("nba", "IND", "BOS", "ATL"), ("nfl", "IND", "LA", "BUF")])
def test_stages_only_matchup_files_with_freshness(tmp_path, sport, away, home, excluded):
    fixture_release(tmp_path, sport)
    games = {"fixture": {"game": {"away": away, "home": home}}}
    result = matchup_evidence(tmp_path, sport, games, date(2026, 12, 16))
    assert result.count("FILE METADATA:") == 4 + (3 if sport == "nba" else 2)
    assert "SEASON FILES" in result
    assert ("Fictional season file schedule.md" if sport == "nba"
            else "Fictional season file INSTRUCTIONAL-GUIDE.md") in result
    assert "GENERATED FILE (not hash-listed)" in result
    assert f"Fictional {away} identity" in result
    assert f"Fictional {home} data" in result
    assert f"Fictional {excluded}" not in result
    assert '"content_as_of": "2026-12-14"' in result
    assert '"statistical_window": "fictional 4 games"' in result
    assert "fictional-root" in result
    assert ("fictional-nba-release" if sport == "nba" else "fictional-baseline") in result


def test_stale_file_fails_closed(tmp_path):
    fixture_release(tmp_path, "nba")
    path = tmp_path / "nba_reasoning_engine/team_profiles/2026-27/data/indiana-pacers.md"
    path.write_text("changed after inventory", encoding="utf8")
    games = {"fixture": {"game": {"away": "IND", "home": "BOS"}}}
    with pytest.raises(ValueError, match="Freshness hash mismatch"):
        matchup_evidence(tmp_path, "nba", games, date(2026, 12, 16))


def test_unknown_team_fails_closed(tmp_path):
    fixture_release(tmp_path, "nfl")
    games = {"fixture": {"game": {"away": "IND", "home": "ZZZ"}}}
    with pytest.raises(ValueError, match="Unknown nfl team abbreviations"):
        matchup_evidence(tmp_path, "nfl", games, date(2026, 12, 16))


def test_both_prediction_prompts_receive_matchup_evidence(tmp_path, monkeypatch):
    import zoneinfo
    monkeypatch.setattr(zoneinfo, "ZoneInfo", lambda name: timezone.utc)
    import daily

    fixture_release(tmp_path, "nba")
    for guide in ("_core_kb/11-llm-operating-guide.md", "shared/PROP-RESEARCH.md",
                  "nba_reasoning_engine/NBA-OPERATING-GUIDE.md"):
        path = tmp_path / guide
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Fictional guide", encoding="utf8")
    prompts = []

    def fake_ask(prompt, agent="claude"):
        prompts.append(prompt)
        return ({"availability": ["fixture"], "markets": ["fixture"], "candidates": []}
                if len(prompts) == 1 else {"entries": [], "reviews": []})

    monkeypatch.setattr(daily, "ROOT", tmp_path)
    monkeypatch.setattr(daily, "runtime", tmp_path, raising=False)
    monkeypatch.setattr(daily, "ledger", tmp_path / "ledger.jsonl", raising=False)
    monkeypatch.setattr(daily, "nba_ready", lambda day: None)
    monkeypatch.setattr(daily, "transaction", lambda ledger: nullcontext())
    monkeypatch.setattr(daily.bl, "read_events", lambda ledger: [])
    monkeypatch.setattr(daily.bl, "fold", lambda events: {})
    monkeypatch.setattr(daily, "ask", fake_ask)
    monkeypatch.setattr(daily, "guard", lambda: None)
    monkeypatch.setattr(daily, "publish", lambda *args: None)
    monkeypatch.setattr(daily, "audit", lambda *args: None)
    games = {"fixture": {"game": {"away": "IND", "home": "BOS"}}}
    daily.analyze("nba", games, "initial", date(2026, 12, 16))
    assert len(prompts) == 2
    assert all("Fictional IND identity" in prompt and "Fictional BOS data" in prompt
               and "fictional-root" in prompt for prompt in prompts)
