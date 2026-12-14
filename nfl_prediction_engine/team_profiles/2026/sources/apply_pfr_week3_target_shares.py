"""Fill only missing target shares using PFR player-target denominators."""

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


SOURCES = Path(__file__).resolve().parent
ROOT = SOURCES.parent
CAPTURE = json.loads((SOURCES / "pfr_2026_week3_target_shares_2026-10-02.json").read_text(encoding="utf-8"))
PROFILE_BY_TEAM = {
    "Carolina Panthers": "carolina-panthers.md",
    "Dallas Cowboys": "dallas-cowboys.md",
    "Los Angeles Rams": "los-angeles-rams.md",
    "New York Giants": "new-york-giants.md",
    "Tampa Bay Buccaneers": "tampa-bay-buccaneers.md",
}


def main() -> None:
    changed = 0
    for player, data in CAPTURE["players"].items():
        pct = float(
            (Decimal(data["player_targets"]) * 100 / Decimal(data["team_targets"]))
            .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        assert pct == data["target_share_pct"], player
        assert data["team_games"] == 3, player
        path = ROOT / PROFILE_BY_TEAM[data["team"]]
        lines = path.read_text(encoding="utf-8").splitlines()
        player_lines = [i for i, line in enumerate(lines) if line.startswith(f"| {player} |")]
        if player == "Darnell Mooney":
            assert not player_lines
            insert_before = next(i for i, line in enumerate(lines) if line.startswith("- **Trench & Injury Status"))
            # Insert immediately after the existing Giants weapon rows, before their blank separator.
            insert_at = insert_before - 1
            assert lines[insert_at] == ""
            lines.insert(
                insert_at,
                f"| {player} | WR | **{pct:.2f}%** (PFR) | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | "
                f"{data['player_targets']}/{data['team_targets']} team-player targets over Weeks 1–3; "
                f"{data['player_games']} games played; [PFR team page]({data['source_url']}) |",
            )
        else:
            assert len(player_lines) == 1, (path, player_lines)
            i = player_lines[0]
            cells = lines[i].split("|")
            assert len(cells) == 9 and "UNVERIFIED" in cells[3], (player, cells)
            cells[3] = f" **{pct:.2f}%** (PFR) "
            cells[7] = (
                cells[7].rstrip()
                + f"; {data['player_targets']}/{data['team_targets']} team-player targets; "
                + f"{data['player_games']} {'game' if data['player_games'] == 1 else 'games'} played; [PFR team page]({data['source_url']}) "
            )
            lines[i] = "|".join(cells)

        intro = [i for i, line in enumerate(lines) if line.startswith("- **Primary Weapons")]
        assert len(intro) == 1, path
        text = " PFR-marked target shares use player targets / summed team player targets across Weeks 1–3; player-game exposure is shown in each row."
        if text not in lines[intro[0]]:
            lines[intro[0]] += text
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        changed += 1

    assert changed == 7, changed
    nyg = (ROOT / PROFILE_BY_TEAM["New York Giants"]).read_text(encoding="utf-8")
    assert "| Wan'Dale Robinson |" not in nyg
    print("Filled six missing PFR target shares and added Darnell Mooney to NYG at 9.76%.")


if __name__ == "__main__":
    main()
