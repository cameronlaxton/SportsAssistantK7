"""Stage the maintained matchup evidence for the restricted prediction model."""

import hashlib
import json
from datetime import date
from pathlib import Path


NBA_TEAMS = {
    "ATL": "atlanta-hawks", "BOS": "boston-celtics", "BKN": "brooklyn-nets",
    "CHA": "charlotte-hornets", "CHI": "chicago-bulls", "CLE": "cleveland-cavaliers",
    "DAL": "dallas-mavericks", "DEN": "denver-nuggets", "DET": "detroit-pistons",
    "GSW": "golden-state-warriors", "HOU": "houston-rockets", "IND": "indiana-pacers",
    "LAC": "los-angeles-clippers", "LAL": "los-angeles-lakers", "MEM": "memphis-grizzlies",
    "MIA": "miami-heat", "MIL": "milwaukee-bucks", "MIN": "minnesota-timberwolves",
    "NOP": "new-orleans-pelicans", "NYK": "new-york-knicks", "OKC": "oklahoma-city-thunder",
    "ORL": "orlando-magic", "PHI": "philadelphia-76ers", "PHX": "phoenix-suns",
    "POR": "portland-trail-blazers", "SAC": "sacramento-kings", "SAS": "san-antonio-spurs",
    "TOR": "toronto-raptors", "UTA": "utah-jazz", "WAS": "washington-wizards",
}

NFL_TEAMS = {
    "ARI": "arizona-cardinals", "ATL": "atlanta-falcons", "BAL": "baltimore-ravens",
    "BUF": "buffalo-bills", "CAR": "carolina-panthers", "CHI": "chicago-bears",
    "CIN": "cincinnati-bengals", "CLE": "cleveland-browns", "DAL": "dallas-cowboys",
    "DEN": "denver-broncos", "DET": "detroit-lions", "GB": "green-bay-packers",
    "HOU": "houston-texans", "IND": "indianapolis-colts", "JAX": "jacksonville-jaguars",
    "KC": "kansas-city-chiefs", "LV": "las-vegas-raiders", "LAC": "los-angeles-chargers",
    "LA": "los-angeles-rams", "MIA": "miami-dolphins", "MIN": "minnesota-vikings",
    "NE": "new-england-patriots", "NO": "new-orleans-saints", "NYG": "new-york-giants",
    "NYJ": "new-york-jets", "PHI": "philadelphia-eagles", "PIT": "pittsburgh-steelers",
    "SF": "san-francisco-49ers", "SEA": "seattle-seahawks", "TB": "tampa-bay-buccaneers",
    "TEN": "tennessee-titans", "WAS": "washington-commanders",
}


def _verified_file(root: Path, relative: str, inventory: dict) -> str:
    meta = inventory.get(relative)
    if not meta or not meta.get("sha256"):
        raise ValueError(f"Missing freshness record for {relative}")
    content = (root / relative).read_bytes()
    if hashlib.sha256(content).hexdigest() != meta["sha256"]:
        raise ValueError(f"Freshness hash mismatch for {relative}")
    fields = ("path", "modified_at", "content_as_of", "statistical_window",
              "season", "sha256", "flags", "provider_windows")
    metadata = {field: meta.get(field) for field in fields}
    return f"FILE METADATA: {json.dumps(metadata, ensure_ascii=False)}\n{content.decode('utf8')}"


def matchup_evidence(root: Path, sport: str, games: dict, day: date) -> str:
    """Return only the scheduled teams' files, with checked as-of metadata."""
    root = Path(root)
    manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf8"))
    inventory = {item["path"]: item for item in manifest["files"]}
    if sport == "nba":
        year = day.year - int(day.month < 10)
        season = f"{year}-{(year + 1) % 100:02}"
        base = f"nba_reasoning_engine/team_profiles/{season}"
        teams = NBA_TEAMS
        season_manifest = json.loads((root / base / "MANIFEST.json").read_text(encoding="utf8"))
        release = {"season_inventory_id": season_manifest["inventory_id"],
                   "season_inventory_generated_at": season_manifest["generated_at"]}
    elif sport == "nfl":
        season = str(day.year - int(day.month < 8))
        base = f"nfl_prediction_engine/team_profiles/{season}"
        teams = NFL_TEAMS
        active = json.loads((root / base / "active-release.json").read_text(encoding="utf8"))
        release = {"baseline_released_at": active["released_at"],
                   "baseline_evidence_sha256": active["evidence_sha256"]}
    else:
        raise ValueError(f"Unsupported sport {sport}")

    codes = {code for item in games.values() for code in
             (item["game"]["away"], item["game"]["home"])}
    unknown = codes - teams.keys()
    if unknown:
        raise ValueError(f"Unknown {sport} team abbreviations: {sorted(unknown)}")
    sections = ["Maintained matchup evidence. Profile dates, statistical windows, and file "
                "modification times are distinct. Check current injuries, roles, and markets "
                "from live sources before recommending anything.",
                f"ROOT INVENTORY: {json.dumps({'id': manifest['inventory_id'], 'generated_at': manifest['generated_at']})}",
                f"RELEASE: {json.dumps(release)}"]
    if sport == "nba":
        hashed = ("nba_reasoning_engine/nba_qualitative_metrics.md", f"{base}/CHANGES.md",
                  f"{base}/schedule.md")
        generated = (f"{base}/MANIFEST.md", f"nba_reasoning_engine/data/nba/{season}/state.json")
    else:
        hashed = ("nfl_prediction_engine/team_profiles/INSTRUCTIONAL-GUIDE.md",
                  f"{base}/active-release.json")
        generated = (f"{base}/CURRENT.md",)
    sections.append("SEASON FILES")
    for relative in hashed:
        sections.append(_verified_file(root, relative, inventory))
    for relative in generated:
        # Written by the inventory generator or the updater, so absent from the hash list.
        text = (root / relative).read_text(encoding="utf8")
        sections.append(f"GENERATED FILE (not hash-listed): {relative}\n{text}")
    for code in sorted(codes):
        slug = teams[code]
        sections.append(f"TEAM {code}: {slug}")
        for relative in ((f"{base}/{slug}.md", f"{base}/data/{slug}.md") if sport == "nba"
                         else (f"{base}/current/{slug}.md", f"{base}/data/{slug}.md")):
            sections.append(_verified_file(root, relative, inventory))
    return "\n\n".join(sections)
