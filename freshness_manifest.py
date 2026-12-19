"""Publish freshness inventories without fetching data or changing source profiles.

Run from any directory: python freshness_manifest.py
Only explicit active knowledge/profile scopes are inspected; archives and raw captures
are excluded. mtime, content dates and statistical windows are separate observations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("America/Indianapolis")
UNKNOWN = "UNVERIFIED — not stated"
OUTPUTS = {"MANIFEST.md", "MANIFEST.json", "CURRENT.md"}


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".freshness-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
            out.write(text)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def clean(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def match(pattern: str, text: str) -> str | None:
    found = re.search(pattern, text, re.I | re.M)
    return found.group(1).strip(" *_.,") if found else None


def inspect_file(path: Path, base: Path) -> dict:
    before = path.stat()
    payload = path.read_bytes()
    after = path.stat()
    if (before.st_mtime_ns, before.st_size) != (after.st_mtime_ns, after.st_size):
        raise RuntimeError(f"File changed during inspection: {path}")
    text = payload.decode("utf-8-sig")
    row = dict(path=Path(os.path.relpath(path, base)).as_posix(),
               modified_at=datetime.fromtimestamp(after.st_mtime, LOCAL).isoformat(),
               mtime_ns=after.st_mtime_ns, size_bytes=after.st_size,
               sha256=hashlib.sha256(payload).hexdigest(),
               season=UNKNOWN, content_as_of=UNKNOWN, statistical_window=UNKNOWN,
               flags=[], week=None, provider_windows=None)
    doc = json.loads(text) if path.suffix == ".json" else None
    if isinstance(doc, dict):
        snap = doc.get("snapshot", {})
        row["season"] = str(doc.get("season") or doc.get("requested_season") or UNKNOWN)
        row["content_as_of"] = snap.get("updated_at") or doc.get("fetched_at") or doc.get("released_at") or UNKNOWN
        row["statistical_window"] = snap.get("sample_window") or doc.get("statistical_window") or UNKNOWN
        row["week"] = snap.get("week")
        row["provider_windows"] = snap.get("provider_timestamps_line")
        if snap:
            row["fixture"] = snap.get("next_opponent_line")
            row["bye_week"] = snap.get("bye_week")
            source = path.with_suffix(".md")
            if source.exists() and doc.get("source_sha256") != hashlib.sha256(source.read_bytes()).hexdigest():
                row["flags"].append("JSON/source Markdown hash mismatch; regenerate JSON")
        if doc.get("stats_season"):
            row["statistical_window"] = f"{doc['stats_season']} regular season; per-team windows in data profiles"
        if doc.get("fallback_reason"):
            row["flags"].append(str(doc["fallback_reason"]))
    elif isinstance(doc, list):
        times = sorted(str(x["retrieved_at"]) for x in doc if isinstance(x, dict) and x.get("retrieved_at"))
        if times:
            row["content_as_of"] = f"{times[0]} through {times[-1]} (source retrieval range)"
            row["statistical_window"] = "Mixed source windows; inspect cited reports/profiles"
    else:
        header = "\n".join(text.splitlines()[:16])
        row["season"] = match(r"(?:data|Identity)\s*\((\d{4}-\d{2})\)", header) or match(r"Sample Window:\s*(\d{4})", header) or UNKNOWN
        row["content_as_of"] = match(r"^(?![ \t]*[-*+] )[^\n]*?\bfetched\s+(\d[0-9T:+-]*)", header) or match(r"Snapshot:\*\*\s*(.*?)(?:\. Sample Window:|$)", header) or UNKNOWN
        row["statistical_window"] = match(r"\*\*Stats window:\*\*\s*(.+)", header) or match(r"stats window\s+(.+?)(?:\. Last reviewed|$)", header) or match(r"Sample Window:\s*(.+?)(?:\s*\(Record:|$)", header) or UNKNOWN
        review = match(r"Last reviewed\s+([0-9-]+)", header)
        if review:
            row["content_as_of"] += f"; identity reviewed {review}"
        form = match(r"^## Regular-season form through ([0-9-]+)", header)
        if form:
            row["content_as_of"] += f"; team results through {form}"
            window = match(r"^\*\*(\d{4}-\d{2} regular season, [^*]+)\*\*", header)
            if window:
                if row["statistical_window"].startswith(window.split(",")[0]):
                    # Identity already reviewed on this season's data: the results line is a companion.
                    row["statistical_window"] += f". Results line: {window}"
                else:
                    row["statistical_window"] = window + ". Historical: " + row["statistical_window"]
        schedule = match(r"^# NBA schedule, (.+)$", header)
        if schedule:
            row["statistical_window"] = f"Schedule horizon: {schedule} (not a stats window)"
        if path.name == "CHANGES.md":
            row["statistical_window"] = match(r"^# (Changes since .+)$", header) or UNKNOWN
    if row["statistical_window"] == UNKNOWN and path.suffix == ".py":
        row["statistical_window"] = "N/A — code; runtime inputs determine window"
    if row["season"] == UNKNOWN:
        if "team_profiles" in path.parts:
            i = path.parts.index("team_profiles") + 1
            if i < len(path.parts) and re.fullmatch(r"\d{4}(?:-\d{2})?", path.parts[i]):
                row["season"] = f"{path.parts[i]} (folder scope only; not proof of data season)"
        elif path.suffix in {".md", ".py"}:
            row["season"] = "N/A — reference/code"
    if row["statistical_window"] == UNKNOWN and "_core_kb" in path.parts:
        row["statistical_window"] = "N/A — reusable guidance; verify dated examples separately"
    return row


def records(paths, base: Path) -> list[dict]:
    rows = [inspect_file(p, base) for p in sorted(set(paths)) if p.is_file() and p.name not in OUTPUTS]
    # Detect writers changing an already-inspected file before publication.
    for row in rows:
        stat = (base / row["path"]).stat()
        if (stat.st_mtime_ns, stat.st_size) != (row["mtime_ns"], row["size_bytes"]):
            raise RuntimeError(f"Inputs changed; rerun manifest: {row['path']}")
    return rows


def publish_manifest(directory: Path, rows: list[dict], scope: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    inventory_id = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    document = dict(schema_version=1, generated_at=now, inventory_id=inventory_id,
                    timezone="America/Indianapolis", scope=scope, files=rows)
    lines = ["# File freshness manifest", "", f"Generated at: {now}",
             f"Inventory ID: `{inventory_id}`", "", f"Scope: {scope}", "",
             "Modification time is a filesystem observation, not a data freshness verdict. Generation does not refresh source data.",
             "A recent edit with an older statistical window is normal. Check suitability for the requested game and source-specific windows.",
             "UNVERIFIED means metadata was not stated in a recognized field; inspect the source. Do not infer it from a filename.",
             "Hashes and full metadata are in MANIFEST.json. Recheck the files actually used before final recommendations; this inventory is not a transactional snapshot.", "",
             "| File | Modified (America/Indianapolis) | Season | Content as-of/review | Statistical window | Flags |",
             "|---|---|---|---|---|---|"]
    for row in rows:
        lines.append("| " + " | ".join(clean(row[k]) for k in ("path", "modified_at", "season", "content_as_of", "statistical_window")) + " | " + clean("; ".join(row["flags"]) or "—") + " |")
    atomic_write(directory / "MANIFEST.json", json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    atomic_write(directory / "MANIFEST.md", "\n".join(lines) + "\n")


def write_nba_manifest(season_dir: Path, state_path: Path) -> None:
    paths = [*season_dir.glob("*.md"), *(season_dir / "data").glob("*.md")]
    if state_path.is_file():
        paths.append(state_path)
    rows = records(paths, season_dir)
    publish_manifest(season_dir, rows, "NBA written identities, generated team data, schedule, changes and updater state; archives/raw responses excluded. state.json remains the updater comparison record.")


def write_nfl_current(season_dir: Path) -> None:
    rows = records([*season_dir.glob("*.md"), *season_dir.glob("*.json")], season_dir)
    profiles = [r for r in rows if r["path"].endswith(".json") and r["week"] is not None]
    release_path = season_dir / "active-release.json"
    release = json.loads(release_path.read_text(encoding="utf-8")) if release_path.exists() else {}
    expected = {x["file"]: x["sha256"] for x in release.get("files", [])}
    lines = ["# Current NFL profile coverage", "",
             f"Inventory generated at: {datetime.now(timezone.utc).isoformat()}",
             f"Published release as-of: {release.get('released_at', UNKNOWN)}", "",
             "Week below is the next fixture week, not the statistical cutoff. Bye teams may have a later fixture week.",
             "Each row keeps the profile's own as-of time and window. A new release/mtime does not refresh older provider or injury reports.",
             "See the root MANIFEST.md / MANIFEST.json for file modification times and hashes.", "",
             "| Profile | Season | Next week | Bye week | Profile as-of | Main statistical window | Integrity |",
             "|---|---|---|---|---|---|---|"]
    indexed = {r["path"]: r for r in rows}
    for row in profiles:
        flags = list(row["flags"])
        for name in (row["path"], str(Path(row["path"]).with_suffix(".md"))):
            actual = indexed.get(name, {})
            digest = expected.get(f"{season_dir.name}/{name}")
            if not digest:
                flags.append(f"{name}: absent from release")
            elif digest != actual.get("sha256"):
                flags.append(f"{name}: release hash mismatch")
        values = [row["path"].removesuffix(".json"), row["season"], row["week"], row.get("bye_week") or "—", row["content_as_of"], row["statistical_window"], "; ".join(flags) or "Markdown/JSON match published release"]
        lines.append("| " + " | ".join(clean(v) for v in values) + " |")
    missing = [r["path"] for r in rows if r["path"].endswith(".md") and Path(r["path"]).with_suffix(".json").as_posix() not in {x["path"] for x in profiles}]
    if missing:
        lines += ["", "Profiles without recognized JSON metadata: " + ", ".join(missing) + ". Inspect directly; no week inferred."]
    current = sorted((season_dir / "current").glob("*.md"))
    lines += ["", "## Current-season profiles", "",
              "Written weekly from the generated data/<team>.md (NFL-OPERATING-GUIDE.md §2); the release profiles above stay as the October baseline.", ""]
    if current:
        lines += ["| Profile | Data line |", "|---|---|"]
        for path in current:
            head = path.read_text(encoding="utf-8").splitlines()[:4]
            data_line = next((l.strip("_ ") for l in head if l.startswith("_Data:")), "UNVERIFIED: no _Data line")
            lines.append(f"| [{path.stem}](current/{path.name}) | {clean(data_line)} |")
    else:
        lines.append("- None yet.")
    lines += ["", "## Provider windows stated in profiles", ""]
    grouped = {}
    for row in profiles:
        grouped.setdefault(row["provider_windows"] or UNKNOWN, []).append(row["path"].removesuffix(".json"))
    for note, names in grouped.items():
        lines += [f"- {', '.join(names)}: {note}"]
    lines += ["", "## Source manifests", ""]
    bound = False
    for path in sorted((season_dir / "sources").glob("*manifest*.json")):
        is_bound = hashlib.sha256(path.read_bytes()).hexdigest() == release.get("source_manifest_sha256")
        bound = bound or is_bound
        label = "matches active-release.json source_manifest_sha256" if is_bound else "not bound as this release's source manifest; historical/supporting capture"
        lines.append(f"- [{path.name}](sources/{path.name}) — {label}.")
    if not bound:
        lines.append("- UNVERIFIED: no source manifest matches the published release binding.")
    atomic_write(season_dir / "CURRENT.md", "\n".join(lines) + "\n")


def active_files(root: Path):
    """Explicit depth-bounded scopes; never recursively enumerate the repository."""
    yield from root.glob("*.md")
    yield from root.glob("*.py")
    yield from (root / "_core_kb").glob("*.md")
    for pattern in ("*.md", "*.py"):
        yield from (root / "shared").glob(pattern)
    for engine_name in ("nfl_prediction_engine", "nba_reasoning_engine"):
        engine = root / engine_name
        for pattern in ("*.md", "*.py"):
            yield from engine.glob(pattern)
        yield from (engine / "sports_sim").glob("*.py")
        yield from (engine / "team_profiles").glob("*.md")
        for season in sorted((engine / "team_profiles").glob("*")):
            if not season.is_dir() or not re.fullmatch(r"\d{4}(?:-\d{2})?", season.name):
                continue
            for pattern in ("*.md", "*.json", "data/*.md", "current/*.md", "ratings/*.json", "ratings/*.md",
                            "sources/*manifest*.json", "sources/*VERIFICATION.md"):
                yield from season.glob(pattern)
            if engine_name == "nba_reasoning_engine":
                state = engine / "data" / "nba" / season.name / "state.json"
                if state.is_file():
                    yield state


def refresh_repository(root: Path) -> None:
    for season in sorted((root / "nfl_prediction_engine/team_profiles").glob("*")):
        if season.is_dir() and re.fullmatch(r"\d{4}", season.name):
            write_nfl_current(season)
    for season in sorted((root / "nba_reasoning_engine/team_profiles").glob("*")):
        if season.is_dir() and re.fullmatch(r"\d{4}-\d{2}", season.name):
            write_nba_manifest(season, root / "nba_reasoning_engine/data/nba" / season.name / "state.json")
    publish_manifest(root, records(active_files(root), root), "Active KB, engine guides and code, season profiles/JSON, NBA data/schedule/changes/state and source manifests/verification notes. Excludes archives, raw captures/logs, temporary files, tests and generated inventories themselves.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    refresh_repository(args.root.resolve())
    print("Published MANIFEST.md/json, NFL CURRENT.md and NBA season manifests; source data unchanged.")
