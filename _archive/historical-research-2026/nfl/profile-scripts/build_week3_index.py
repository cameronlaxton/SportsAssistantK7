"""Build the eight-division Week 3 index from audited active profiles."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT.parent / "README.md"
DATA = json.loads((ROOT / "sources/week3_metrics.json").read_text(encoding="utf-8-sig"))

PASSES = [
    ("NFC West", ["Los Angeles Rams", "San Francisco 49ers", "Seattle Seahawks", "Arizona Cardinals"]),
    ("NFC East", ["Dallas Cowboys", "New York Giants", "Philadelphia Eagles", "Washington Commanders"]),
    ("AFC West", ["Kansas City Chiefs", "Denver Broncos", "Los Angeles Chargers", "Las Vegas Raiders"]),
    ("AFC North", ["Cincinnati Bengals", "Baltimore Ravens", "Pittsburgh Steelers", "Cleveland Browns"]),
    ("AFC East", ["Buffalo Bills", "Miami Dolphins", "New York Jets", "New England Patriots"]),
    ("AFC South", ["Indianapolis Colts", "Houston Texans", "Jacksonville Jaguars", "Tennessee Titans"]),
    ("NFC North", ["Detroit Lions", "Green Bay Packers", "Chicago Bears", "Minnesota Vikings"]),
    ("NFC South", ["New Orleans Saints", "Tampa Bay Buccaneers", "Atlanta Falcons", "Carolina Panthers"]),
]


def slug(team: str) -> str:
    return team.lower().replace(" ", "-").replace("'", "")


def signed(value: str) -> str:
    return f"{float(value):+.2f}"


def main() -> None:
    lines = [
        "# NFL Persistent Team Profiles — Week 3 Reconciliation",
        "",
        "Updated October 2, 2026. The 32 active profiles use completed 2026 regular-season Weeks 1–3 as their statistical sample and list Week 4 matchups. The Week 4 Thursday result is outside this requested baseline. Each profile follows the [six-section instructional guide](INSTRUCTIONAL-GUIDE.md), scores its prior matchup hypotheses and falsifier, refreshes the cumulative team vectors, and records the next opponent. Prior active copies are preserved in [archive/week-3](2026/archive/week-3/).",
        "",
        "The ranks below are Python sorted from the [saved SumerSports offense](2026/sources/web-offense-2026-10-01.txt) and [defense](2026/sources/web-defense-2026-10-01.txt) captures. Lower defensive *allowed* EPA is better; displayed-value ties share ranks. [Week 3 game reviews](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF) and [Sharp's trench tables](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/) are distinct provider series and are not blended with Sumer cumulative EPA. [The Python audit](2026/sources/audit_week3_profiles.py) checks the 32 active profiles against those saved values.",
        "",
        "Three games remain noise dominated. Outcomes and turnover swings are separated from game and cumulative efficiency in each Section 0. NFL Week 4 practice statuses were captured October 1; Sunday final designations remain pending. Player route share and 20+ reception counts remain **UNVERIFIED** where current comparable data were unavailable, rather than filled from a stale leaderboard.",
        "",
    ]
    for number, (division, teams) in enumerate(PASSES, 1):
        lines.extend([f"## Pass {number}. {division}", "", "| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |", "|---|:---:|:---:|:---:|---|"])
        for team in teams:
            path = ROOT / f"{slug(team)}.md"
            text = path.read_text(encoding="utf-8")
            match = re.search(r"Record: ([0-9])[–-]([0-9])", text)
            assert match and "Weeks 1–3" in text and "Week 4" in text, team
            record = f"{match.group(1)}–{match.group(2)}"
            off, deff = DATA[team]["offense"], DATA[team]["defense"]
            lines.append(f"| {team} | {record} | {signed(off['epa_play'])} ({off['epa_play_rank']}) | {signed(deff['epa_play'])} ({deff['epa_play_rank']}) | [{slug(team)}](2026/{slug(team)}.md) |")
        lines.append("")
    lines.extend([
        "## Data gates",
        "",
        "- **Missing metrics:** Current individual route shares and 20+ catches, true neutral seconds/play, PROE, final Sunday inactives, opponent-adjusted rates and market comparison are marked UNVERIFIED where appropriate. Missing values are not treated as zero.",
        "- **Reconciliation:** Sumer cumulative EPA, Sharp pressure/scheme, and nflverse Week 3 game EPA remain separately labeled. Published personnel rows were screened for duplicate 12/13 artifacts and denominator problems; no repeated 12/13 scraping loop was found in the saved three-game capture.",
        "",
    ])
    assert len(re.findall(r"^\| [^|]+ \| [0-9]–[0-9] \|", "\n".join(lines), flags=re.M)) == 32
    INDEX.write_text("\n".join(lines), encoding="utf-8")
    print(f"Built {INDEX} with 8 division passes and 32 profiles")


if __name__ == "__main__":
    main()
