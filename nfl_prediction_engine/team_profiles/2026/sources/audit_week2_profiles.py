"""Check all active Week 2 profiles against the saved provider tables."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reconcile_week2", HERE / "reconcile_week2.py")
assert spec and spec.loader
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


def main() -> None:
    offense = source.rows("offense")
    defense = source.rows("defense")
    quarterback = {row["name"]: row for row in source.rows("qb")}
    receivers = {(row["name"], "WR"): row["cells"] for row in source.rows("wr")}
    receivers.update({(row["name"], "TE"): row["cells"] for row in source.rows("te")})
    assert len(offense) == len(defense) == 32
    off_by_team = {row["name"]: row["cells"] for row in offense}
    def_by_team = {row["name"]: row["cells"] for row in defense}
    assert set(off_by_team) == set(def_by_team) == set(source.TEAMS)
    checked = 0
    weapon_checks = 0
    errors = []
    for team, slug in source.TEAMS.items():
        path = HERE.parent / f"{slug}.md"
        content = path.read_text(encoding="utf-8")
        off = off_by_team[team]
        de = def_by_team[team]
        expected = [
            f"EPA/play **{source.signed(off[2])} ({source.rank(offense, 2, source.number(off[2]), True)})**",
            f"EPA/pass **{source.signed(off[5])} ({source.rank(offense, 5, source.number(off[5]), True)})**",
            f"EPA/rush **{source.signed(off[6])} ({source.rank(offense, 6, source.number(off[6]), True)})**",
            f"Provider success **{off[4]}**",
            f"EPA/play **{source.signed(de[2])} ({source.rank(defense, 2, source.number(de[2]), False)})**",
            f"EPA/pass allowed **{source.signed(de[5])} ({source.rank(defense, 5, source.number(de[5]), False)})**",
            f"EPA/rush allowed **{source.signed(de[6])} ({source.rank(defense, 6, source.number(de[6]), False)})**",
            f"Provider success allowed **{de[4]}**",
        ]
        lines = content.splitlines()
        oline = next(line for line in lines if line.startswith("- **Cumulative Team Efficiency:**"))
        dline = next(line for line in lines if line.startswith("- **Cumulative Defensive Allowed:**"))
        for item in expected[:4]:
            if item not in oline:
                errors.append((slug, "offense", item))
        for item in expected[4:]:
            if item not in dline:
                errors.append((slug, "defense", item))
        qline = next(line for line in lines if line.startswith("- **Passing Vector:**"))
        for qb_name in source.QBS[team]:
            qb = quarterback[qb_name]["cells"]
            for item in (qb_name, f"EPA/play **{source.signed(qb[5])}** ({qb[3]} QB plays)",
                         f"completion **{qb[11]}**", f"aDOT **{qb[10]}**",
                         f"time to throw **{qb[13]} s**", f"scramble rate **{qb[8]}**"):
                if item not in qline:
                    errors.append((slug, "quarterback", item))
        for section in range(6):
            if len(re.findall(rf"(?m)^### {section}\.", content)) != 1:
                errors.append((slug, "schema", str(section)))
        if "Weeks 1–2" not in content or "Week 3" not in content:
            errors.append((slug, "window/fixture", "missing"))
        if content.count("- **Trench & Injury Status (") != 1:
            errors.append((slug, "injury", "missing or duplicate"))
        if "NFL Week 3 injury report" not in content:
            errors.append((slug, "injury", "source missing"))
        for player, pos, share, _, yprr in re.findall(
            r"(?m)^\| ([^|]+) \| (WR|TE) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|",
            content,
        ):
            key = (player.strip(), pos)
            if key not in receivers:
                # The Arizona audit adds Marvin Harrison Jr. from an official
                # team report; he is absent from the saved Sumer leaderboard.
                if key != ("Marvin Harrison Jr.", "WR"):
                    errors.append((slug, "weapon", f"not in source: {key}"))
                continue
            cells = receivers[key]
            if "UNVERIFIED" not in share and share.strip() != cells[6]:
                errors.append((slug, "target share", f"{player}: {share} != {cells[6]}"))
            if yprr.strip() != cells[13]:
                errors.append((slug, "YPRR", f"{player}: {yprr} != {cells[13]}"))
            weapon_checks += 1
        checked += 1
    if errors:
        for error in errors:
            print("FAIL", *error)
        raise SystemExit(1)
    print(f"PASS: {checked} profiles, 256 team rates/ranks, QB vectors, {weapon_checks} WR/TE usage rows, six-section schema, and injury references.")


if __name__ == "__main__":
    main()
