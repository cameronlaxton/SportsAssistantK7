"""Combine audited Pro Football Reference Week 1–2 receiving evidence.

The part files are browser DOM captures from the 2026 game box-score pages.
Only completed regular-season receptions of at least 20 yards appear in the
explosive-play file. Player rows carry the box-score/PBP reconciliation totals.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE = "https://www.pro-football-reference.com/boxscores/"
TEAM_CODES = dict(zip(
    "arizona-cardinals atlanta-falcons baltimore-ravens buffalo-bills carolina-panthers chicago-bears cincinnati-bengals cleveland-browns dallas-cowboys denver-broncos detroit-lions green-bay-packers houston-texans indianapolis-colts jacksonville-jaguars kansas-city-chiefs las-vegas-raiders los-angeles-chargers los-angeles-rams miami-dolphins minnesota-vikings new-england-patriots new-orleans-saints new-york-giants new-york-jets philadelphia-eagles pittsburgh-steelers san-francisco-49ers seattle-seahawks tampa-bay-buccaneers tennessee-titans washington-commanders".split(),
    "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GNB HOU IND JAX KAN LVR LAC LAR MIA MIN NWE NOR NYG NYJ PHI PIT SFO SEA TAM TEN WAS".split(),
))


def read_parts(stem: str) -> tuple[list[str], list[dict[str, str]]]:
    fields: list[str] | None = None
    rows: list[dict[str, str]] = []
    for part in range(1, 5):
        path = ROOT / f"{stem}-part{part}.tsv"
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if fields is None:
                fields = list(reader.fieldnames or [])
            assert reader.fieldnames == fields, path
            rows.extend(reader)
    assert fields is not None
    return fields, rows


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def normalized_name(value: str) -> str:
    value = re.sub(r"[^a-z0-9]", "", value.lower())
    return re.sub(r"(jr|iii|ii|iv)$", "", value)


def profile_coverage(players: list[dict[str, str]]) -> list[dict[str, str]]:
    index: dict[tuple[str, str], list[dict[str, str]]] = {}
    for player in players:
        index.setdefault((player["team"], normalized_name(player["player"])), []).append(player)
    coverage = []
    for profile in sorted(ROOT.parent.glob("*.md")):
        code = TEAM_CODES.get(profile.stem)
        if not code:
            continue
        in_table = False
        for line in profile.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("| Player | Pos | Target Share"):
                in_table = True
                continue
            if not in_table:
                continue
            if not line.startswith("|"):
                in_table = False
                continue
            if line.startswith("|---"):
                continue
            name = line.split("|")[1].strip()
            hits = index.get((code, normalized_name(name)), [])
            assert len(hits) <= 1, (code, name, hits)
            hit = hits[0] if hits else None
            coverage.append({
                "team": code,
                "profile_player": name,
                "matched_pfr_name": hit["player"] if hit else "",
                "player_id": hit["player_id"] if hit else "",
                "receptions_20plus_week1_2": hit["receptions_20plus"] if hit else "",
                "match_status": hit["status"] if hit else "NO_WEEK1_2_BOX_RECEPTION_OR_NAME_MATCH",
            })
    return coverage


def main() -> None:
    p_fields, players = read_parts("pfr-week1-2-player-map")
    e_fields, explosive = read_parts("pfr-week1-2-explosives")
    assert len(players) == 287, len(players)
    assert len(explosive) == 179, len(explosive)
    assert len({(r["team"], r["player_id"]) for r in players}) == len(players)
    assert sum(int(r["receptions_20plus"]) for r in players) == len(explosive)

    by_id = {(r["team"], r["player_id"]): r for r in players}
    by_player_id: dict[str, list[dict[str, str]]] = {}
    for r in players:
        by_player_id.setdefault(r["player_id"], []).append(r)
    for row in explosive:
        assert int(row["yards"]) >= 20
        assert row["player_id"] in by_player_id, row
        assert any(
            row["game_id"] in candidate["game_ids"].split(";")
            for candidate in by_player_id[row["player_id"]]
        ), row

    exceptions = [r for r in players if r["status"] != "BOX_PBP_MATCH"]
    assert len(exceptions) == 1 and exceptions[0]["player"] == "Khalil Shakir"
    assert exceptions[0]["receptions_20plus"] == "0"

    game_ids = sorted(
        {game_id for r in players for game_id in r["game_ids"].split(";")}
    )
    assert len(game_ids) == 32
    games = [
        {
            "week": "1" if game_id.startswith(("20260909", "20260910", "20260913", "20260914")) else "2",
            "game_id": game_id,
            "source_url": f"{BASE}{game_id}.htm",
        }
        for game_id in game_ids
    ]
    assert sum(g["week"] == "1" for g in games) == 16
    assert sum(g["week"] == "2" for g in games) == 16

    write_tsv(ROOT / "pfr-week1-2-player-map.tsv", p_fields, players)
    write_tsv(ROOT / "pfr-week1-2-explosive-plays.tsv", e_fields, explosive)
    write_tsv(ROOT / "pfr-week1-2-game-sources.tsv", ["week", "game_id", "source_url"], games)
    coverage = profile_coverage(players)
    write_tsv(
        ROOT / "pfr-week1-2-profile-coverage.tsv",
        ["team", "profile_player", "matched_pfr_name", "player_id", "receptions_20plus_week1_2", "match_status"],
        coverage,
    )
    print(f"32 games, {len(players)} players, {len(explosive)} receptions of 20+ yards")
    print(f"{sum(row['player_id'] != '' for row in coverage)}/{len(coverage)} active weapon rows match")
    print("Exception: Khalil Shakir Week 1 PFR PBP 4/40 vs PFR box 4/50; NFL longest 19 -> zero 20+ catches")


if __name__ == "__main__":
    main()
