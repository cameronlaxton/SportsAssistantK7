"""build_nfl_data.py: the generated NFL data layer, the counterpart of NBA's data/<team>.md.

Reads the newest nflverse captures that update_nfl_data.py saved (play-by-play and games.csv)
and writes, for ``team_profiles/<season>/``:

  data/<team-slug>.md   one team's numbers: record, efficiency and style metrics with league
                        ranks (season and last 4 games), quarterback, receiving and rushing
                        usage with last-4-game lines, and the next games. Generated; never
                        hand-edit. The written profile lives in <team-slug>.md.
  data/state.json       the values the next run compares against.
  data/CHANGES.md       what moved since the previous build, team by team, and which written
                        profiles should be reviewed.

Usage
-----
    python update_nfl_data.py && python build_nfl_data.py
    python build_nfl_data.py --season 2026 --pbp <file> --games <file>

Definitions (nflverse play-by-play, regular season only):
  plays          rows with pass == 1 or rush == 1 and a non-missing EPA (excludes kneels/spikes)
  EPA/dropback   qb_dropback == 1 (passes, sacks, scrambles)
  EPA/designed run   rush == 1 and qb_scramble == 0
  success        nflverse ``success`` (EPA > 0)
  PROE           mean of nflverse ``pass_oe`` (percentage points) where available
  explosive      pass gains of 20+ yards or rushes of 10+ yards, share of plays
  sack rate      sacks per dropback; giveaways = interceptions + fumbles lost, per game
  target share   targets / team targets; carry share = designed-run carries / team carries
Ranks: 1 = best for quality metrics (defense: lowest allowed), 1 = highest for style metrics;
ties share the competition rank and are marked T-.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import shutil
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAST_N = 4
RANK_MOVE = 6          # rank moves of this size or more are reported
SHARE_MOVE = 5.0       # target-share moves (percentage points) for players with 10%+ share
CARRY_MOVE = 10.0      # carry-share moves (percentage points) for players with 20%+ share

TEAMS = {
    "ARI": ("Arizona Cardinals", "arizona-cardinals"), "ATL": ("Atlanta Falcons", "atlanta-falcons"),
    "BAL": ("Baltimore Ravens", "baltimore-ravens"), "BUF": ("Buffalo Bills", "buffalo-bills"),
    "CAR": ("Carolina Panthers", "carolina-panthers"), "CHI": ("Chicago Bears", "chicago-bears"),
    "CIN": ("Cincinnati Bengals", "cincinnati-bengals"), "CLE": ("Cleveland Browns", "cleveland-browns"),
    "DAL": ("Dallas Cowboys", "dallas-cowboys"), "DEN": ("Denver Broncos", "denver-broncos"),
    "DET": ("Detroit Lions", "detroit-lions"), "GB": ("Green Bay Packers", "green-bay-packers"),
    "HOU": ("Houston Texans", "houston-texans"), "IND": ("Indianapolis Colts", "indianapolis-colts"),
    "JAX": ("Jacksonville Jaguars", "jacksonville-jaguars"), "KC": ("Kansas City Chiefs", "kansas-city-chiefs"),
    "LV": ("Las Vegas Raiders", "las-vegas-raiders"), "LAC": ("Los Angeles Chargers", "los-angeles-chargers"),
    "LA": ("Los Angeles Rams", "los-angeles-rams"), "MIA": ("Miami Dolphins", "miami-dolphins"),
    "MIN": ("Minnesota Vikings", "minnesota-vikings"), "NE": ("New England Patriots", "new-england-patriots"),
    "NO": ("New Orleans Saints", "new-orleans-saints"), "NYG": ("New York Giants", "new-york-giants"),
    "NYJ": ("New York Jets", "new-york-jets"), "PHI": ("Philadelphia Eagles", "philadelphia-eagles"),
    "PIT": ("Pittsburgh Steelers", "pittsburgh-steelers"), "SF": ("San Francisco 49ers", "san-francisco-49ers"),
    "SEA": ("Seattle Seahawks", "seattle-seahawks"), "TB": ("Tampa Bay Buccaneers", "tampa-bay-buccaneers"),
    "TEN": ("Tennessee Titans", "tennessee-titans"), "WAS": ("Washington Commanders", "washington-commanders"),
}

# key, label, side ("off" or "def"), kind ("quality"/"style"), higher_is_better, format
METRICS = [
    ("epa_play", "EPA/play", "off", "quality", True, "{:+.3f}"),
    ("epa_dropback", "EPA/dropback", "off", "quality", True, "{:+.3f}"),
    ("epa_run", "EPA/designed run", "off", "quality", True, "{:+.3f}"),
    ("success", "Success rate", "off", "quality", True, "{:.1%}"),
    ("explosive", "Explosive play rate", "off", "quality", True, "{:.1%}"),
    ("sack_rate", "Sack rate allowed", "off", "quality", False, "{:.1%}"),
    ("giveaways", "Giveaways per game", "off", "quality", False, "{:.2f}"),
    ("proe", "Pass rate over expected (pp)", "off", "style", True, "{:+.1f}"),
    ("plays_pg", "Offensive plays per game", "off", "style", True, "{:.1f}"),
    ("epa_play", "EPA/play allowed", "def", "quality", False, "{:+.3f}"),
    ("epa_dropback", "EPA/dropback allowed", "def", "quality", False, "{:+.3f}"),
    ("epa_run", "EPA/designed run allowed", "def", "quality", False, "{:+.3f}"),
    ("success", "Success rate allowed", "def", "quality", False, "{:.1%}"),
    ("explosive", "Explosive play rate allowed", "def", "quality", False, "{:.1%}"),
    ("sack_rate", "Sack rate (defense)", "def", "quality", True, "{:.1%}"),
    ("giveaways", "Takeaways per game", "def", "quality", True, "{:.2f}"),
]


def num(value: str) -> float | None:
    try:
        return float(value) if value not in ("", "NA", None) else None
    except ValueError:
        return None


def newest_capture(sources: Path, key: str, prefix: str) -> Path:
    found = []
    for meta in sources.glob(prefix + "*.metadata.json"):
        try:
            doc = json.loads(meta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        path = sources / doc.get("file", "")
        if doc.get("key") == key and path.exists():
            found.append((str(doc.get("retrieved_at", "")), path))
    if not found:
        raise SystemExit(f"no {key} capture in {sources}; run update_nfl_data.py first")
    return max(found)[1]


def read_rows(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle)


class Side:
    """Accumulates one team's offense or defense over a set of plays."""

    def __init__(self):
        self.n = self.epa = self.succ = self.expl = 0.0
        self.db = self.db_epa = self.sacks = 0.0
        self.run = self.run_epa = 0.0
        self.proe_sum = self.proe_n = 0.0
        self.give = 0.0
        self.games: set[str] = set()

    def add(self, row: dict, epa: float):
        self.games.add(row["game_id"])
        self.n += 1
        self.epa += epa
        self.succ += num(row["success"]) or 0
        yards = num(row["yards_gained"]) or 0
        if (row["pass"] == "1" and yards >= 20) or (row["rush"] == "1" and row["qb_scramble"] != "1" and yards >= 10):
            self.expl += 1
        if row["qb_dropback"] == "1":
            self.db += 1
            self.db_epa += epa
            self.sacks += num(row["sack"]) or 0
        if row["rush"] == "1" and row["qb_scramble"] != "1":
            self.run += 1
            self.run_epa += epa
        proe = num(row["pass_oe"])
        if proe is not None:
            self.proe_sum += proe
            self.proe_n += 1
        self.give += (num(row["interception"]) or 0) + (num(row["fumble_lost"]) or 0)

    def values(self) -> dict:
        g = len(self.games) or None
        div = lambda a, b: a / b if b else None  # noqa: E731
        return {"epa_play": div(self.epa, self.n), "epa_dropback": div(self.db_epa, self.db),
                "epa_run": div(self.run_epa, self.run), "success": div(self.succ, self.n),
                "explosive": div(self.expl, self.n), "sack_rate": div(self.sacks, self.db),
                "giveaways": div(self.give, g), "proe": div(self.proe_sum, self.proe_n),
                "plays_pg": div(self.n, g), "plays": int(self.n), "games": len(self.games)}


def rank_table(values: dict[str, float | None], higher_is_better: bool) -> dict[str, str]:
    present = {t: v for t, v in values.items() if v is not None}
    ordered = sorted(present.values(), reverse=higher_is_better)
    out = {}
    for team, v in present.items():
        r = ordered.index(v) + 1
        tied = sum(1 for x in ordered if x == v) > 1
        out[team] = f"{'T-' if tied else ''}{r}/{len(ordered)}"
    return out


def rank_int(rank: str | None) -> int | None:
    return int(rank.split("/")[0].replace("T-", "")) if rank else None


def build(season: int, pbp: Path, games_csv: Path) -> dict:
    plays = [r for r in read_rows(pbp) if r.get("season_type") == "REG"]
    games = [g for g in read_rows(games_csv) if g["season"] == str(season)]
    reg_games = [g for g in games if g["game_type"] == "REG"]

    # Each team's played games in order, for the last-N window.
    played = defaultdict(list)
    for g in sorted(reg_games, key=lambda g: (g["gameday"], g["game_id"])):
        if g["home_score"] not in ("", "NA"):
            for t in (g["home_team"], g["away_team"]):
                played[t].append(g["game_id"])
    last_ids = {t: set(ids[-LAST_N:]) for t, ids in played.items()}

    season_side = {t: {"off": Side(), "def": Side()} for t in TEAMS}
    last_side = {t: {"off": Side(), "def": Side()} for t in TEAMS}
    targets = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    carries = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    passers = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    names = {}
    for row in plays:
        epa = num(row["epa"])
        off, dfn = row["posteam"], row["defteam"]
        if epa is None or off not in TEAMS or dfn not in TEAMS:
            continue
        if row["pass"] != "1" and row["rush"] != "1":
            continue
        recent = row["game_id"] in last_ids.get(off, ())
        season_side[off]["off"].add(row, epa)
        season_side[dfn]["def"].add(row, epa)
        if recent:
            last_side[off]["off"].add(row, epa)
        if row["game_id"] in last_ids.get(dfn, ()):
            last_side[dfn]["def"].add(row, epa)
        window = ("all", "last") if recent else ("all",)
        if row["pass"] == "1" and row["receiver_player_id"]:
            pid = row["receiver_player_id"]
            names[pid] = row["receiver_player_name"]
            for w in window:
                d = targets[off][pid]
                d[w + "_tgt"] += 1
                d[w + "_rec"] += num(row["complete_pass"]) or 0
                d[w + "_yds"] += (num(row["receiving_yards"]) or 0) if row["complete_pass"] == "1" else 0
                d[w + "_td"] += num(row["pass_touchdown"]) or 0
                d[w + "_air"] += num(row["air_yards"]) or 0
            targets[off][pid]["games_" + row["game_id"]] = 1
        if row["rush"] == "1" and row["qb_scramble"] != "1" and row["rusher_player_id"]:
            pid = row["rusher_player_id"]
            names[pid] = row["rusher_player_name"]
            for w in window:
                d = carries[off][pid]
                d[w + "_car"] += 1
                d[w + "_yds"] += num(row["rushing_yards"]) or 0
                d[w + "_td"] += num(row["rush_touchdown"]) or 0
            carries[off][pid]["games_" + row["game_id"]] = 1
        if row["qb_dropback"] == "1" and row["passer_player_id"]:
            pid = row["passer_player_id"]
            names[pid] = row["passer_player_name"]
            for w in window:
                d = passers[off][pid]
                d[w + "_db"] += 1
                d[w + "_epa"] += epa
                d[w + "_yds"] += num(row["passing_yards"]) or 0
                d[w + "_td"] += num(row["pass_touchdown"]) or 0
                d[w + "_int"] += num(row["interception"]) or 0
            passers[off][pid]["games_" + row["game_id"]] = 1
            passers[off][pid]["last_game"] = max(passers[off][pid].get("last_game", 0), played[off].index(row["game_id"]) + 1 if row["game_id"] in played[off] else 0)

    teams = {}
    for window, sides in (("season", season_side), ("last", last_side)):
        vals = {t: {s: sides[t][s].values() for s in ("off", "def")} for t in TEAMS}
        ranks = {}
        for key, label, side, kind, hib, _ in METRICS:
            ranks[(key, side)] = rank_table({t: vals[t][side][key] for t in TEAMS}, hib)
        for t in TEAMS:
            entry = teams.setdefault(t, {})
            entry[window] = {f"{side}.{key}": {"value": vals[t][side][key], "rank": ranks[(key, side)].get(t)}
                             for key, _, side, _, _, _ in METRICS}
            entry[window + "_plays"] = vals[t]["off"]["plays"]

    for t in TEAMS:
        w = l = tie = pf = pa = 0
        for g in reg_games:
            if g["home_score"] in ("", "NA") or t not in (g["home_team"], g["away_team"]):
                continue
            mine, theirs = (int(g["home_score"]), int(g["away_score"])) if g["home_team"] == t else \
                (int(g["away_score"]), int(g["home_score"]))
            pf, pa = pf + mine, pa + theirs
            w, l, tie = w + (mine > theirs), l + (mine < theirs), tie + (mine == theirs)
        gp = w + l + tie
        teams[t]["record"] = f"{w}-{l}" + (f"-{tie}" if tie else "")
        teams[t]["games"] = gp
        teams[t]["ppg"] = (pf / gp, pa / gp) if gp else (None, None)
        team_tgt = sum(d.get("all_tgt", 0) for d in targets[t].values())
        last_tgt = sum(d.get("last_tgt", 0) for d in targets[t].values())
        team_car = sum(d.get("all_car", 0) for d in carries[t].values())
        last_car = sum(d.get("last_car", 0) for d in carries[t].values())
        team_air = sum(d.get("all_air", 0) for d in targets[t].values())
        gcount = lambda d: sum(1 for k in d if k.startswith("games_"))  # noqa: E731
        teams[t]["receivers"] = sorted(
            ({"id": pid, "name": names[pid], "games": gcount(d), "targets": d["all_tgt"],
              "share": d["all_tgt"] / team_tgt if team_tgt else None, "rec": d["all_rec"],
              "yds": d["all_yds"], "td": d["all_td"],
              "air_share": d["all_air"] / team_air if team_air else None,
              "last_tgt": d.get("last_tgt", 0), "last_share": d.get("last_tgt", 0) / last_tgt if last_tgt else None,
              "last_yds": d.get("last_yds", 0)}
             for pid, d in targets[t].items() if d["all_tgt"] >= 5),
            key=lambda r: -r["targets"])[:8]
        teams[t]["rushers"] = sorted(
            ({"id": pid, "name": names[pid], "games": gcount(d), "carries": d["all_car"],
              "share": d["all_car"] / team_car if team_car else None, "yds": d["all_yds"], "td": d["all_td"],
              "last_car": d.get("last_car", 0), "last_share": d.get("last_car", 0) / last_car if last_car else None,
              "last_yds": d.get("last_yds", 0)}
             for pid, d in carries[t].items() if d["all_car"] >= 5),
            key=lambda r: -r["carries"])[:5]
        teams[t]["passers"] = sorted(
            ({"id": pid, "name": names[pid], "games": gcount(d), "dropbacks": d["all_db"],
              "epa_db": d["all_epa"] / d["all_db"], "yds": d["all_yds"], "td": d["all_td"], "int": d["all_int"],
              "last_db": d.get("last_db", 0), "last_epa_db": (d.get("last_epa", 0) / d["last_db"]) if d.get("last_db") else None,
              "latest_game": d.get("last_game", 0)}
             for pid, d in passers[t].items() if d["all_db"] >= 10),
            key=lambda r: -r["dropbacks"])[:3]
        upcoming = [g for g in sorted(games, key=lambda g: (g["gameday"], g["gametime"]))
                    if g["home_score"] in ("", "NA") and t in (g["home_team"], g["away_team"])]
        teams[t]["next"] = [{"week": g["week"], "type": g["game_type"], "date": g["gameday"], "time": g["gametime"],
                             "opp": g["away_team"] if g["home_team"] == t else g["home_team"],
                             "home": g["home_team"] == t, "spread": g["spread_line"], "total": g["total_line"],
                             "rest": g["home_rest"] if g["home_team"] == t else g["away_rest"]}
                            for g in upcoming[:3]]
        teams[t]["latest_starter"] = max(teams[t]["passers"], key=lambda p: p["latest_game"])["name"] \
            if teams[t]["passers"] else None
    last_week = max((int(p["week"]) for p in plays), default=0)
    return {"season": season, "through_week": last_week, "teams": teams}


def fmt(value, pattern):
    return "—" if value is None else pattern.format(value)


def render_team(abbr: str, data: dict, meta: dict) -> str:
    name, slug = TEAMS[abbr]
    t = data["teams"][abbr]
    pf, pa = t["ppg"]
    out = [f"# {name} — data ({meta['season']})", "",
           f"_Generated by build_nfl_data.py from nflverse captures, built {meta['built_at']}. Do not edit; "
           f"the written profile is `../{slug}.md`._", "",
           f"**Stats window:** {meta['season']} regular season through Week {data['through_week']}, "
           f"{t['games']} games ({t['record']}). Points per game {fmt(pf, '{:.1f}')} for, {fmt(pa, '{:.1f}')} against.", "",
           f"**Sources:** play-by-play `{meta['pbp']}` (sha256 {meta['pbp_sha'][:12]}), schedule `{meta['games']}` "
           f"(sha256 {meta['games_sha'][:12]}); see their `.metadata.json` for URL and retrieval time.", "",
           "## Team metrics", "",
           f"Ranks: 1 = best for quality metrics (defense: lowest allowed), 1 = highest for style metrics. "
           f"Last {LAST_N} = the team's last {LAST_N} games played. Not opponent-adjusted.", "",
           f"| Metric | Season | Rank | Last {LAST_N} | Rank | Type |", "|---|---|---|---|---|---|"]
    for key, label, side, kind, _, pattern in METRICS:
        s, l = t["season"][f"{side}.{key}"], t["last"][f"{side}.{key}"]
        out.append(f"| {label} | {fmt(s['value'], pattern)} | {s['rank'] or '—'} | {fmt(l['value'], pattern)} | "
                   f"{l['rank'] or '—'} | {kind} |")
    out += ["", f"Plays counted: {t['season_plays']} season, {t['last_plays']} last {LAST_N}.", "",
            "## Quarterbacks", "", f"| Passer | Games | Dropbacks | EPA/dropback | Pass yds | TD | INT | Last {LAST_N} dropbacks | Last {LAST_N} EPA/dropback |",
            "|---|---|---|---|---|---|---|---|---|"]
    for p in t["passers"]:
        out.append(f"| {p['name']} | {p['games']} | {int(p['dropbacks'])} | {p['epa_db']:+.3f} | {int(p['yds'])} | "
                   f"{int(p['td'])} | {int(p['int'])} | {int(p['last_db'])} | {fmt(p['last_epa_db'], '{:+.3f}')} |")
    if t["latest_starter"]:
        out += ["", f"Most recent game's passer with the most recent appearance: {t['latest_starter']}. "
                    "This is not a confirmed starter; check injury reports."]
    out += ["", "## Receiving usage", "",
            f"| Player | Games | Targets | Target share | Air-yards share | Rec | Rec yds | TD | Last {LAST_N} targets | Last {LAST_N} share | Last {LAST_N} yds |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in t["receivers"]:
        out.append(f"| {r['name']} | {r['games']} | {int(r['targets'])} | {fmt(r['share'], '{:.1%}')} | "
                   f"{fmt(r['air_share'], '{:.1%}')} | {int(r['rec'])} | {int(r['yds'])} | {int(r['td'])} | "
                   f"{int(r['last_tgt'])} | {fmt(r['last_share'], '{:.1%}')} | {int(r['last_yds'])} |")
    out += ["", "## Rushing usage (designed runs)", "",
            f"| Player | Games | Carries | Carry share | Rush yds | TD | Last {LAST_N} carries | Last {LAST_N} share | Last {LAST_N} yds |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in t["rushers"]:
        out.append(f"| {r['name']} | {r['games']} | {int(r['carries'])} | {fmt(r['share'], '{:.1%}')} | {int(r['yds'])} | "
                   f"{int(r['td'])} | {int(r['last_car'])} | {fmt(r['last_share'], '{:.1%}')} | {int(r['last_yds'])} |")
    out += ["", "Play-by-play shows only players with a target or carry; a missing game is not a zero. "
                "Confirm availability with the official injury report.", "", "## Next games", ""]
    for g in t["next"]:
        where = "vs" if g["home"] else "at"
        line = f"- Week {g['week']} ({g['type']}), {g['date']} {g['time'] or ''} ET: {where} {g['opp']}"
        if g["rest"]:
            line += f" ({g['rest']} days rest)"
        out.append(line.replace("  ", " "))
    if not t["next"]:
        out.append("- None scheduled in the capture.")
    return "\n".join(out) + "\n"


def state_of(data: dict) -> dict:
    out = {}
    for abbr, t in data["teams"].items():
        out[abbr] = {"games": t["games"], "record": t["record"],
                     "ranks": {k: v["rank"] for k, v in t["season"].items()},
                     "target_share": {r["name"]: r["share"] for r in t["receivers"]},
                     "carry_share": {r["name"]: r["share"] for r in t["rushers"]},
                     "starter": t["latest_starter"]}
    return {"season": data["season"], "through_week": data["through_week"], "teams": out}


def changes(prev: dict | None, cur: dict, built_at: str) -> str:
    label = {f"{side}.{key}": lab for key, lab, side, _, _, _ in METRICS}
    lines, flagged, blocks = [], [], []
    for abbr in sorted(TEAMS):
        c = cur["teams"][abbr]
        p = (prev or {}).get("teams", {}).get(abbr)
        notes = []
        if p is None:
            notes.append("first build: no earlier data to compare")
        else:
            if p["games"] != c["games"]:
                notes.append(f"games played {p['games']} -> {c['games']} (record {c['record']})")
            moves = []
            for k, r in c["ranks"].items():
                a, b = rank_int(p["ranks"].get(k)), rank_int(r)
                if a and b and abs(a - b) >= RANK_MOVE:
                    moves.append(f"{label[k]} {a} -> {b}")
            if moves:
                notes.append("rank moves: " + "; ".join(moves))
            for nm, s in c["target_share"].items():
                old = p["target_share"].get(nm)
                if s and s >= 0.10 and (old is None or abs(s - old) * 100 >= SHARE_MOVE):
                    notes.append(f"{nm} target share {fmt(old, '{:.1%}')} -> {s:.1%}")
            for nm, s in c["carry_share"].items():
                old = p["carry_share"].get(nm)
                if s and s >= 0.20 and (old is None or abs(s - old) * 100 >= CARRY_MOVE):
                    notes.append(f"{nm} carry share {fmt(old, '{:.1%}')} -> {s:.1%}")
            if c["starter"] and p.get("starter") and c["starter"] != p["starter"]:
                notes.append(f"most recent passer changed: {p['starter']} -> {c['starter']}")
        review = any(not n.startswith("games played") for n in notes)
        if review:
            flagged.append(abbr)
        if notes:
            blocks.append(f"## {abbr} — {'review' if review else 'no review needed'}\n" +
                          "\n".join(f"- {n}" for n in notes))
    since = f"the build through Week {prev['through_week']}" if prev else "no earlier build"
    lines = [f"# NFL changes since {since}", "",
             f"_Generated by build_nfl_data.py, built {built_at}, data through Week {cur['through_week']}._", "",
             f"**Profile review suggested:** {', '.join(flagged) if flagged else 'none'}", "",
             f"Review means: re-read `data/<team>.md` and rewrite the parts of the written profile these changes "
             f"contradict (nfl_prediction_engine/NFL-OPERATING-GUIDE.md). Thresholds: rank moves of {RANK_MOVE}+, "
             f"target-share moves of {SHARE_MOVE:.0f}+ points (10%+ share), carry-share moves of {CARRY_MOVE:.0f}+ "
             f"points (20%+ share), or a new most-recent passer.", ""]
    return "\n".join(lines + ["\n\n".join(blocks)]) + "\n"


def sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--season", type=int, default=2026)
    parser.add_argument("--pbp", type=Path)
    parser.add_argument("--games", type=Path)
    parser.add_argument("--profiles", type=Path, help="Season folder (default team_profiles/<season>).")
    args = parser.parse_args(argv)
    folder = args.profiles or HERE / "team_profiles" / str(args.season)
    sources = folder / "sources"
    pbp = args.pbp or newest_capture(sources, "nflverse-pbp", f"nflverse-pbp-{args.season}-")
    games_csv = args.games or newest_capture(sources, "nflverse-games", "nflverse-games-")
    data = build(args.season, pbp, games_csv)
    built_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    meta = {"season": args.season, "built_at": built_at, "pbp": pbp.name, "games": games_csv.name,
            "pbp_sha": sha256(pbp), "games_sha": sha256(games_csv)}
    out = folder / "data"
    state_path = out / "state.json"
    prev = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else None
    cur = state_of(data)
    if prev and prev.get("through_week") == cur["through_week"] and prev.get("teams") == cur["teams"]:
        print(f"No new games since Week {cur['through_week']}; data layer unchanged.")
        return 0
    if out.exists() and prev:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copytree(out, folder / "archive" / f"data-{stamp}")
    out.mkdir(parents=True, exist_ok=True)
    for abbr, (_, slug) in TEAMS.items():
        (out / f"{slug}.md").write_text(render_team(abbr, data, meta), encoding="utf-8", newline="\n")
    (out / "CHANGES.md").write_text(changes(prev, cur, built_at), encoding="utf-8", newline="\n")
    state_path.write_text(json.dumps(cur, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(TEAMS)} team data files through Week {cur['through_week']} to {out}")
    print(f"Next: read {out / 'CHANGES.md'} and review the profiles it flags.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
