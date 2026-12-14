"""Check the 32 active Week 3 profiles against the captured three-game tables."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "sources/week3_metrics.json").read_text(encoding="utf-8-sig"))
SCORES = (ROOT / "sources/web-scores-week3-2026-10-01.txt").read_text(encoding="utf-8")
RECORDS = {
    re.sub(r"^\d+at\s+", "", raw.strip()): record
    for raw, record in re.findall(r"([A-Za-z0-9.' -]+)\(([0-9]-[0-9]) · (?:Away|Home)\)", SCORES)
}
WEEK4_PAIRS = [
    ("Pittsburgh Steelers", "Cleveland Browns"),
    ("Indianapolis Colts", "Washington Commanders"),
    ("Tennessee Titans", "Baltimore Ravens"),
    ("New England Patriots", "Buffalo Bills"),
    ("New York Jets", "Chicago Bears"),
    ("Jacksonville Jaguars", "Cincinnati Bengals"),
    ("Dallas Cowboys", "Houston Texans"),
    ("Arizona Cardinals", "New York Giants"),
    ("Los Angeles Rams", "Philadelphia Eagles"),
    ("Green Bay Packers", "Tampa Bay Buccaneers"),
    ("Miami Dolphins", "Minnesota Vikings"),
    ("Kansas City Chiefs", "Las Vegas Raiders"),
    ("Los Angeles Chargers", "Seattle Seahawks"),
    ("Denver Broncos", "San Francisco 49ers"),
    ("Detroit Lions", "Carolina Panthers"),
    ("Atlanta Falcons", "New Orleans Saints"),
]
OPPONENTS = {team: opponent for first, second in WEEK4_PAIRS for team, opponent in ((first, second), (second, first))}


def signed(raw: str) -> str:
    return f"{float(raw):+.2f}"


def slug(team: str) -> str:
    return team.lower().replace(" ", "-").replace("'", "")


def line_for(text: str, label: str) -> str:
    match = re.search(rf"^- \*\*{re.escape(label)}(?: [^:]*?)?:\*\* (.+)$", text, flags=re.M)
    if not match:
        raise AssertionError(f"missing label: {label}")
    return match.group(1).replace("**", "")


def check_rates(line: str, expected: dict, fields: list[str]) -> None:
    segments = [item.strip() for item in line.split("|")]
    for field, segment in zip(fields, segments):
        value, rank = expected[field], expected[field + "_rank"]
        metric = signed(value) if field != "success" else value
        zero_equivalent = field != "success" and float(value) == 0 and bool(re.search(r"(?<!\d)[+-]?0\.00(?!\d)", segment))
        assert metric in segment or zero_equivalent, (field, metric, segment)
        assert rank in segment, (field, rank, segment)


def audit() -> list[str]:
    errors = []
    active = list(ROOT.glob("*.md"))
    assert len(DATA) == 32, len(DATA)
    assert len(active) == 32, len(active)
    assert len(RECORDS) == 32, len(RECORDS)
    assert len(OPPONENTS) == 32, len(OPPONENTS)
    for team, expected in DATA.items():
        path = ROOT / f"{slug(team)}.md"
        try:
            text = path.read_text(encoding="utf-8")
            assert text.startswith(f"## {team} — Tactical & Metric Profile"), team
            assert "Sample Window: 2026 Regular Season Weeks 1–3" in text.replace("**", ""), team
            record_match = re.search(r"Record: ([0-9])[–-]([0-9])", text)
            assert record_match and "-".join(record_match.groups()) == RECORDS[team], (team, RECORDS[team])
            next_line = line_for(text, "Next Opponent")
            assert "Week 4" in next_line and OPPONENTS[team] in next_line, team
            for section in range(6):
                assert len(re.findall(rf"^### {section}\. ", text, flags=re.M)) == 1, (team, section)
            for label in ("Provider Data Timestamps", "Reliability & Extraction Flags", "Previous Matchup Result", "Best Feature Hypothesis", "Worst Feature Hypothesis", "Falsifiers Triggered", "Passing Vector", "Cumulative Team Efficiency", "Cumulative Defensive Allowed", "Primary Weapons", "Primary Matchup Advantage", "Primary Matchup Risk", "Active Falsifiers"):
                line_for(text, label)
            assert re.search(r"\b(Confirmed|Falsified|Inconclusive)\b", line_for(text, "Best Feature Hypothesis"))
            assert re.search(r"\b(Confirmed|Falsified|Inconclusive)\b", line_for(text, "Worst Feature Hypothesis"))
            assert "Target Share" in text and "Route Share" in text and "YPRR" in text and "20+" in text
            check_rates(line_for(text, "Cumulative Team Efficiency"), expected["offense"], ["epa_play", "epa_pass", "epa_rush", "success"])
            check_rates(line_for(text, "Cumulative Defensive Allowed"), expected["defense"], ["epa_play", "epa_pass", "epa_rush", "success"])
            archive = ROOT / "archive/week-3" / path.name
            assert archive.is_file() and "Weeks 1–2" in archive.read_text(encoding="utf-8"), team
        except Exception as exc:
            errors.append(f"{team}: {exc}")
    return errors


if __name__ == "__main__":
    failures = audit()
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print("32/32 active profiles match Week 3 records, Week 4 opponents, six sections, required labels, saved EPA/success ranks, and Week 3 archives.")
