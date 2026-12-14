"""Validate the browser-captured PFR team defense table and derive one rate.

The capture is an Oct 2 live snapshot. Cleveland and Pittsburgh played Week 4
on Oct 1, so their four-game rows must never be used as Weeks 1-3 inputs.
"""

import csv
import json
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "pfr_defense_pressure_2026-10-02.csv"
TARGET = HERE / "pfr_defense_pressure_2026-10-02.json"
URL = "https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense"
DEFINITION_URL = "https://www.pro-football-reference.com/about/advanced_stats.htm"
EXPECTED_FOUR_GAME_TEAMS = {"Cleveland Browns", "Pittsburgh Steelers"}


def main() -> None:
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        raw = list(csv.DictReader(handle))
    assert len(raw) == 32, f"Expected 32 team rows, found {len(raw)}"
    assert len({row["team"] for row in raw}) == 32, "Duplicate team name"
    four_game_teams = {row["team"] for row in raw if int(row["games"]) == 4}
    assert four_game_teams == EXPECTED_FOUR_GAME_TEAMS, four_game_teams
    assert all(int(row["games"]) in (3, 4) for row in raw)

    teams = []
    for row in raw:
        games, sacks, pressures = (int(row[key]) for key in ("games", "sacks", "pressures"))
        assert pressures > 0 and 0 <= sacks <= pressures, row
        conversion = (
            float((Decimal(sacks) * 100 / Decimal(pressures)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            if games == 3
            else None
        )
        teams.append(
            {
                "team": row["team"],
                "G": games,
                "Sk": sacks,
                "Prss": pressures,
                "Prss_pct_published": float(row["pfr_pressure_rate_pct"]),
                "sample_window": "2026 regular season Weeks 1-3" if games == 3 else "2026 regular season Weeks 1-4 (Thursday game included)",
                "weeks_1_3_sack_conversion_pct": conversion,
            }
        )

    output = {
        "source_url": URL,
        "definition_url": DEFINITION_URL,
        "captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pressure_definition": "PFR/Sportradar QB pressures = hurries + knockdowns + sack plays; sack plays include sacks and assists.",
        "derived_rate_definition": "PFR Team Advanced Defense Sk / PFR Team Advanced Defense Prss x 100, rounded to 2 decimals; no mixing with another provider's pressure denominator.",
        "caveat": "Live PFR table already includes Oct 1 Week 4 CLE-PIT game. Its page banner saying through Week 3 is stale; G determines the usable window. Week 1-3 rates for CLE and PIT are unresolved, not derived from these G=4 rows.",
        "teams": teams,
    }
    TARGET.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET} with {sum(t['G'] == 3 for t in teams)} eligible Week 1-3 rates and {sum(t['G'] == 4 for t in teams)} gated rows")


if __name__ == "__main__":
    main()
