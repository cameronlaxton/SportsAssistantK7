"""Reproduce 2026 Weeks 1–3 team rates and rounded-value ranks from captures.

The week-only Sumer estimate is (three-game total EPA minus two-game total EPA)
divided by the difference in charted offensive plays. It is a diagnostic, not a
replacement for provider game-level EPA. Sharp's Week 3 box remains separate.
"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("week2", HERE / "reconcile_week2.py")
assert spec and spec.loader
week2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(week2)


def sumer_rows(name: str, date: str) -> list[dict]:
    original = week2.lines
    week2.lines = lambda key: (HERE / f"web-{key}-{date}.txt").read_text(encoding="utf-8").splitlines()
    try:
        return week2.rows(name)
    finally:
        week2.lines = original


def sharp_rows(name: str) -> dict[str, list[str]]:
    result = {}
    for line in (HERE / f"web-sharp-{name}-2026-10-01.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^L\d+: (.+?)  \| (.+)$", line)
        if match and match.group(1) in week2.TEAMS:
            result[match.group(1)] = [part.strip() for part in match.group(2).split("|")]
    return result


def sharp_pace_rows() -> dict[str, list[str]]:
    by_code = {code: team for team, code in week2.CODE.items()}
    by_code.update({"ARI": "Arizona Cardinals", "BAL": "Baltimore Ravens", "CLE": "Cleveland Browns", "HOU": "Houston Texans", "LAR": "Los Angeles Rams"})
    result = {}
    for line in (HERE / "web-sharp-pace-2026-10-01.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^L\d+: \d+  \| ([A-Z]{2,3})  \| (.+)$", line)
        if match and match.group(1) in by_code:
            result[by_code[match.group(1)]] = [part.strip() for part in match.group(2).split("|")]
    return result


def table(date: str, name: str) -> dict[str, list[str]]:
    return {row["name"]: row["cells"] for row in sumer_rows(name, date)}


def rank(rows: dict[str, list[str]], key: int, team: str, reverse: bool) -> str:
    value = week2.number(rows[team][key])
    values = [week2.number(item[key]) for item in rows.values()]
    ahead = sum(other > value if reverse else other < value for other in values)
    ties = sum(other == value for other in values)
    return f"{'T-' if ties > 1 else ''}{ahead + 1}/32"


def build() -> dict[str, dict]:
    off2, off3 = table("2026-09-23", "offense"), table("2026-10-01", "offense")
    def3 = table("2026-10-01", "defense")
    pers2, pers3 = sumer_rows("personnel", "2026-09-23"), sumer_rows("personnel", "2026-10-01")
    p2, p3 = {}, {}
    for row in pers2:
        p2.setdefault(row["name"], int(row["cells"][3]))
    for row in pers3:
        p3.setdefault(row["name"], int(row["cells"][3]))
    groups = {team: {} for team in week2.TEAMS}
    for row in pers3:
        cells = row["cells"]
        if cells[2] in {"11", "12", "13"}:
            groups[row["name"]][cells[2]] = cells[5]
    line = sharp_rows("offensive-line")
    dline = sharp_rows("defensive-line")
    offense_tendencies = sharp_rows("offensive-tendencies")
    defense_tendencies = sharp_rows("defensive-tendencies")
    coverage = sharp_rows("coverage")
    pace = sharp_pace_rows()
    box = sharp_rows("week3-box")
    result = {}
    for team in week2.TEAMS:
        o, d = off3[team], def3[team]
        assert abs(week2.number(o[3]) / p3[team] - week2.number(o[2])) <= 0.011, f"offense sample mismatch: {team}"
        result[team] = {
            "offense": {"epa_play": o[2], "epa_play_rank": rank(off3, 2, team, True), "epa_pass": o[5], "epa_pass_rank": rank(off3, 5, team, True), "epa_rush": o[6], "epa_rush_rank": rank(off3, 6, team, True), "success": o[4], "success_rank": rank(off3, 4, team, True)},
            "defense": {"epa_play": d[2], "epa_play_rank": rank(def3, 2, team, False), "epa_pass": d[5], "epa_pass_rank": rank(def3, 5, team, False), "epa_rush": d[6], "epa_rush_rank": rank(def3, 6, team, False), "success": d[4], "success_rank": rank(def3, 4, team, False)},
            "personnel_plays": p3[team], "personnel": groups[team],
            "week3_epa_play_increment": round((week2.number(o[3]) - week2.number(off2[team][3])) / (p3[team] - p2[team]), 3),
            "sharp_offensive_line": line.get(team), "sharp_defensive_line": dline.get(team),
            "sharp_offensive_tendencies": offense_tendencies.get(team),
            "sharp_defensive_tendencies": defense_tendencies.get(team),
            "sharp_coverage": coverage.get(team), "sharp_pace": pace.get(team),
            "sharp_week3_box": box.get(team),
        }
    assert len(result) == 32 and all(len(v) == 32 for v in (off2, off3, def3))
    return result


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
