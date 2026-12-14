"""Apply PFR nominal alignments and same-window sack conversion to active profiles.

The live PFR defensive table includes Week 4 for Cleveland and Pittsburgh.
Those two rows are explicitly gated and cannot update a Weeks 1-3 rate.
"""

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCES = Path(__file__).resolve().parent
PRESSURE = json.loads((SOURCES / "pfr_defense_pressure_2026-10-02.json").read_text(encoding="utf-8"))
ALIGNMENT = json.loads((SOURCES / "pfr_2026_defensive_alignment_2026-10-02.json").read_text(encoding="utf-8"))
PRESSURE_BY_TEAM = {row["team"]: row for row in PRESSURE["teams"]}
ALIGNMENT_BY_TEAM = ALIGNMENT["teams"]
PRESSURE_URL = PRESSURE["source_url"]


def update_line(lines: list[str], label: str, transform) -> None:
    matches = [i for i, line in enumerate(lines) if line.startswith(f"- **{label}:**")]
    assert len(matches) == 1, (label, matches)
    i = matches[0]
    lines[i] = transform(lines[i])


def main() -> None:
    files = sorted(ROOT.glob("*.md"))
    assert len(files) == 32, len(files)
    assert len(PRESSURE_BY_TEAM) == len(ALIGNMENT_BY_TEAM) == 32
    changed_pressure = 0

    for path in files:
        original = path.read_text(encoding="utf-8")
        lines = original.splitlines()
        match = re.fullmatch(r"## (.+?) — Tactical & Metric Profile", lines[0])
        assert match, path
        team = match.group(1)
        pressure = PRESSURE_BY_TEAM[team]
        front = ALIGNMENT_BY_TEAM[team]

        def base_line(line: str) -> str:
            replacement = f"Nominal front **{front['alignment']}** (PFR season classification)"
            new, count = re.subn(r"(?i)nominal front (?:\*\*)?UNVERIFIED(?:\*\*)?", replacement, line)
            assert count == 1, (path, line)
            return new + f" [PFR team page]({front['url']})."

        update_line(lines, "Defensive Base & Tendencies", base_line)

        if pressure["G"] == 3:
            changed_pressure += 1
            assert pressure["weeks_1_3_sack_conversion_pct"] is not None

            def pressure_line(line: str) -> str:
                rate = pressure["weeks_1_3_sack_conversion_pct"]
                replacement = (
                    f"Sack conversion **{rate:.2f}%** "
                    f"(PFR: {pressure['Sk']} sacks / {pressure['Prss']} pressures; Weeks 1–3)"
                )
                new, count = re.subn(
                    r"(?i)sack conversion (?:\*\*)?UNVERIFIED(?:\*\*)?(?: \(Sharp three-game\))?",
                    replacement,
                    line,
                )
                assert count == 1, (path, line)
                return new + f" [PFR Team Advanced Defense]({PRESSURE_URL})."

            update_line(lines, "Pass Defense & Pressure", pressure_line)
        else:
            assert team in {"Cleveland Browns", "Pittsburgh Steelers"}
            assert pressure["G"] == 4 and pressure["weeks_1_3_sack_conversion_pct"] is None

        def sources_line(line: str) -> str:
            return line.rstrip() + f" [PFR nominal alignment]({front['url']}); [PFR team advanced defense]({PRESSURE_URL})."

        update_line(lines, "Canonical Sources", sources_line)

        def timestamps_line(line: str) -> str:
            return (
                line.rstrip()
                + " PFR nominal alignment checked Oct 2, 2026; team defensive table captured "
                + PRESSURE["captured_at_utc"]
                + " (rows gated by game count)."
            )

        update_line(lines, "Provider Data Timestamps", timestamps_line)

        def reliability_line(line: str) -> str:
            new = line.replace(
                "Route share, 20+ reception counts, PROE, nominal front, sack conversion and true situation-neutral seconds/play remain UNVERIFIED.",
                "Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED.",
            )
            note = (
                " PFR's 3-4/4-3 label is a nominal season classification, not front usage. "
                "PFR sack conversion is calculated only from PFR sacks and PFR pressures; "
                "Sharp pressure percentages retain a separate charting denominator."
            )
            if pressure["G"] != 3:
                note += (
                    " PFR's live Cleveland/Pittsburgh defense row already includes the Oct 1 Week 4 game; "
                    "Weeks 1–3 sack conversion remains UNVERIFIED."
                )
            return new.rstrip() + note

        update_line(lines, "Reliability & Extraction Flags", reliability_line)

        def uncertainty_line(line: str) -> str:
            new = line.replace(", nominal front", "")
            if pressure["G"] == 3:
                new = new.replace(", sack conversion", "").replace(" and sack conversion", "")
            return new

        update_line(lines, "Uncertainty & Gating Flags", uncertainty_line)

        updated = "\n".join(lines) + "\n"
        assert updated != original, path
        path.write_text(updated, encoding="utf-8")

    assert changed_pressure == 30, changed_pressure
    print("Updated nominal fronts for 32 teams and PFR sack conversion for 30; CLE/PIT gated.")


if __name__ == "__main__":
    main()
