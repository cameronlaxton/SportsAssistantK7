"""
nfl_team_data.py — generated NFL team data pages from free nflverse captures.

NFL counterpart of the generated ``data/<team>.md`` pages that update_nba_data.py writes. For
each of the 32 teams it writes ``team_profiles/<season>/data/<team-slug>.md`` with:

  results vs the closing spread and total (ATS and over/under records, game by game),
  offensive and defensive efficiency with league ranks, for the season and the last 4 games,
  PROE, neutral tempo, sack, explosive and turnover rates,
  QB, rushing and receiving usage (target and air-yard share, season and last 4 games),
  FTN charting rates where charted (motion, play action, four-man rush), with games covered,
  and the next scheduled game with its line.

plus ``data/INDEX.md`` (one row per team). Pages are generated: never hand-edit them. The
written six-section profiles (``<team-slug>.md``) stay as published; their provider fields
(Sumer, Sharp, injury reports, depth charts) are not refreshed here. Missing is never zero:
a metric with no qualifying plays is shown as "—" and its sample is shown beside it.

Usage
-----
    python nfl_team_data.py --pbp team_profiles/2026/sources/nflverse-pbp-2026-<date>.csv.gz \\
        --games team_profiles/2026/sources/nflverse-games-<date>.csv \\
        [--ftn team_profiles/2026/sources/ftn-charting-<date>.csv] [--season 2026]

update_nfl_data.py runs this automatically after a successful capture.

Definitions (unchanged from team_profiles/2026/sources/WEEK5-VERIFICATION.md where they overlap)
-------------------------------------------------------------------------------------------------
- Plays: nflverse rows with pass == 1 or rush == 1 and an EPA value; deleted plays, two-point
  tries, kneels and spikes excluded. Dropbacks = pass == 1 (attempts, sacks, scrambles).
  Designed runs = rush == 1 (scrambles are dropbacks).
- Success: nflverse ``success`` (EPA > 0). Explosive: dropback gaining 20+ yards or designed run
  gaining 10+ yards. Turnovers: interceptions plus lost fumbles on those plays.
- PROE: mean of nflfastR ``pass_oe`` on plays with a model value (all situations, points).
- Neutral tempo: game-clock seconds between immediately adjacent live pass/run rows, same
  offense/drive/quarter, quarters 1–3, score differential within 8, more than 120 s left in the
  half, neither row a timeout/spike/kneel/two-point play, gap of 1–60 s.
- Target share: player targets / team targets on statistical pass plays with a receiver.
- ATS: nflverse ``spread_line`` is the home team's expected margin; a team covers when its
  margin beats its line, pushes on equality. Lines are the schedule's closing lines.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from nfl_game_logs import set_rest_from_dates

ENGINE_ROOT = Path(__file__).resolve().parent
PROFILES_ROOT = ENGINE_ROOT / "team_profiles"
LAST_N = 4
MIN_DROPBACKS_QB = 10

TEAMS = {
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


def team_name(slug: str) -> str:
    return " ".join(w if w[0].isdigit() else w.capitalize() for w in slug.split("-"))


# --------------------------------------------------------------------------------------
# Reading
# --------------------------------------------------------------------------------------

def _open_csv(path: Path):
    path = Path(path)
    raw = path.read_bytes()
    text = gzip.decompress(raw) if path.suffix == ".gz" else raw
    return csv.DictReader(io.StringIO(text.decode("utf-8-sig")))


def _f(value):
    if value in (None, "", "NA", "nan"):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _i(value) -> int:
    v = _f(value)
    return int(v) if v is not None else 0


def source_record(path: Path) -> dict:
    path = Path(path)
    meta = path.with_name(path.name + ".metadata.json")
    retrieved = None
    if meta.exists():
        retrieved = json.loads(meta.read_text(encoding="utf-8")).get("retrieved_at")
    return dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                retrieved_at=retrieved or "UNVERIFIED (no metadata file)")


def load_games(path: Path, season: int) -> list[dict]:
    out = []
    for row in _open_csv(path):
        if str(row.get("season")) != str(season) or row.get("game_type") != "REG":
            continue
        out.append(row)
    set_rest_from_dates(out)
    return sorted(out, key=lambda r: (r["gameday"], r.get("gametime") or "", r["game_id"]))


def load_plays(path: Path, final_ids: set) -> list[dict]:
    keep = []
    for r in _open_csv(path):
        if r.get("game_id") not in final_ids or r.get("season_type") != "REG":
            continue
        keep.append(r)
    return keep


def load_ftn(path: Path | None) -> dict:
    if not path:
        return {}
    return {(r["nflverse_game_id"], str(_i(r["nflverse_play_id"]))): r for r in _open_csv(path)}


# --------------------------------------------------------------------------------------
# Aggregation
# --------------------------------------------------------------------------------------

def is_stat_play(r) -> bool:
    if _i(r.get("play_deleted")) or _i(r.get("two_point_attempt")):
        return False
    if _i(r.get("qb_kneel")) or _i(r.get("qb_spike")):
        return False
    return (_i(r.get("pass")) == 1 or _i(r.get("rush")) == 1) and _f(r.get("epa")) is not None


class Unit:
    """Accumulates one side of the ball (offense, or a defense's allowed plays)."""

    def __init__(self):
        self.plays = self.dropbacks = self.runs = 0
        self.epa = self.epa_db = self.epa_run = 0.0
        self.success = self.sacks = self.explosive = self.turnovers = 0
        self.pass_oe = []
        self.games = set()

    def add(self, r):
        epa = _f(r["epa"])
        self.plays += 1
        self.epa += epa
        self.success += _i(r.get("success"))
        self.turnovers += bool(_i(r.get("interception")) or _i(r.get("fumble_lost")))  # one per play
        yards = _f(r.get("yards_gained")) or 0
        if _i(r.get("pass")) == 1:
            self.dropbacks += 1
            self.epa_db += epa
            self.sacks += _i(r.get("sack"))
            self.explosive += yards >= 20
        else:
            self.runs += 1
            self.epa_run += epa
            self.explosive += yards >= 10
        oe = _f(r.get("pass_oe"))
        if oe is not None:
            self.pass_oe.append(oe)
        self.games.add(r["game_id"])

    def metrics(self) -> dict:
        def div(a, b):
            return a / b if b else None
        return {
            "epa_play": div(self.epa, self.plays), "epa_dropback": div(self.epa_db, self.dropbacks),
            "epa_run": div(self.epa_run, self.runs), "success": div(self.success, self.plays),
            "sack_rate": div(self.sacks, self.dropbacks), "explosive": div(self.explosive, self.plays),
            "turnovers_g": div(self.turnovers, len(self.games)),
            "proe": div(sum(self.pass_oe), len(self.pass_oe)),
            "plays_g": div(self.plays, len(self.games)), "dropbacks_g": div(self.dropbacks, len(self.games)),
            "n_plays": self.plays, "n_dropbacks": self.dropbacks, "n_runs": self.runs, "n_proe": len(self.pass_oe),
            "games": len(self.games),
        }


def tempo_intervals(plays_by_game: dict) -> dict:
    """team -> list of neutral game-clock intervals (seconds)."""
    out = defaultdict(list)
    for rows in plays_by_game.values():
        prev = None
        for r in rows:
            ok = (_i(r.get("pass")) == 1 or _i(r.get("rush")) == 1) and r.get("posteam")
            ok = ok and not (_i(r.get("timeout")) or _i(r.get("qb_spike")) or _i(r.get("qb_kneel"))
                             or _i(r.get("two_point_attempt")) or _i(r.get("play_deleted")))
            ok = ok and _i(r.get("qtr")) in (1, 2, 3)
            sd, half = _f(r.get("score_differential")), _f(r.get("half_seconds_remaining"))
            ok = ok and sd is not None and abs(sd) <= 8 and half is not None and half > 120
            if not ok:
                prev = None
                continue
            if prev and prev["posteam"] == r["posteam"] and prev["drive"] == r["drive"] and prev["qtr"] == r["qtr"]:
                gap = (_f(prev["game_seconds_remaining"]) or 0) - (_f(r["game_seconds_remaining"]) or 0)
                if 0 < gap <= 60:
                    out[r["posteam"]].append(gap)
            prev = r
    return out


def game_results(games: list[dict]) -> dict:
    """team -> chronological list of completed games from the team's side."""
    out = defaultdict(list)
    for g in games:
        if _f(g.get("result")) is None:
            continue
        home_margin = _f(g["result"])
        spread, total_line = _f(g.get("spread_line")), _f(g.get("total_line"))
        total = _f(g.get("total"))
        for side, opp, sign in (("home", "away", 1), ("away", "home", -1)):
            team = g[f"{side}_team"]
            margin = sign * home_margin
            line = sign * spread if spread is not None else None  # team's expected margin
            ats = None if line is None else ("W" if margin > line else "P" if margin == line else "L")
            ou = None if total_line is None or total is None else (
                "O" if total > total_line else "P" if total == total_line else "U")
            pts, opp_pts = _i(g[f"{side}_score"]), _i(g[f"{opp}_score"])
            out[team].append(dict(game_id=g["game_id"], week=_i(g["week"]), gameday=g["gameday"],
                                  opponent=g[f"{opp}_team"],
                                  venue="neutral" if g.get("location") == "Neutral" else side,
                                  pts=pts, opp_pts=opp_pts, margin=margin,
                                  result="W" if margin > 0 else "L" if margin < 0 else "T",
                                  team_line=line, ats=ats, total=total, total_line=total_line, ou=ou,
                                  qb=g.get(f"{side}_qb_name") or None))
    return out


def next_games(games: list[dict]) -> dict:
    out = {}
    for g in games:
        if _f(g.get("result")) is not None:
            continue
        spread, total_line = _f(g.get("spread_line")), _f(g.get("total_line"))
        for side, opp, sign in (("home", "away", 1), ("away", "home", -1)):
            team = g[f"{side}_team"]
            if team in out:
                continue
            out[team] = dict(game_id=g["game_id"], week=_i(g["week"]), gameday=g["gameday"],
                             gametime=g.get("gametime") or None, weekday=g.get("weekday"),
                             opponent=g[f"{opp}_team"],
                             venue="neutral" if g.get("location") == "Neutral" else side,
                             team_line=None if spread is None else sign * spread, total_line=total_line,
                             rest=_f(g.get(f"{side}_rest")), opp_rest=_f(g.get(f"{opp}_rest")),
                             roof=g.get("roof") or None, stadium=g.get("stadium") or None,
                             div_game=_i(g.get("div_game")) == 1)
    return out


def usage(plays: list[dict], team: str, game_ids: set) -> dict:
    qbs = defaultdict(lambda: dict(name=None, dropbacks=0, epa=0.0, cpoe=[], att=0, comp=0, yds=0.0,
                                   td=0, ints=0, sacks=0, air=[], games=set()))
    rush = defaultdict(lambda: dict(name=None, carries=0, yds=0.0, epa=0.0, success=0, td=0, games=set()))
    rec = defaultdict(lambda: dict(name=None, targets=0, air=0.0, rec=0, yds=0.0, td=0, explosive=0, games=set()))
    team_targets = team_air = team_carries = 0
    for r in plays:
        if r["posteam"] != team or r["game_id"] not in game_ids:
            continue
        spiker = r.get("passer_player_id") or r.get("passer_id")  # nflverse leaves passer_id empty on spikes
        if (_i(r.get("qb_spike")) and _i(r.get("pass_attempt")) and spiker
                and not (_i(r.get("play_deleted")) or _i(r.get("two_point_attempt")))):
            qbs[spiker]["att"] += 1  # spikes are statistical attempts, not dropbacks
            continue
        if not is_stat_play(r):
            continue
        if _i(r.get("pass")) == 1 and r.get("passer_id"):
            q = qbs[r["passer_id"]]
            q["name"] = r.get("passer") or q["name"]
            q["dropbacks"] += 1
            q["epa"] += _f(r["epa"])
            q["games"].add(r["game_id"])
            q["sacks"] += _i(r.get("sack"))
            if _i(r.get("pass_attempt")) and not _i(r.get("sack")):
                q["att"] += 1
                q["comp"] += _i(r.get("complete_pass"))
                q["yds"] += _f(r.get("passing_yards")) or 0
                q["td"] += _i(r.get("pass_touchdown"))
                q["ints"] += _i(r.get("interception"))
                if _f(r.get("cpoe")) is not None:
                    q["cpoe"].append(_f(r["cpoe"]))
                if _f(r.get("air_yards")) is not None:
                    q["air"].append(_f(r["air_yards"]))
        if _i(r.get("rush")) == 1 and r.get("rusher_player_id"):
            x = rush[r["rusher_player_id"]]
            x["name"] = r.get("rusher_player_name") or x["name"]
            x["carries"] += 1
            x["yds"] += _f(r.get("rushing_yards")) or 0
            x["epa"] += _f(r["epa"])
            x["success"] += _i(r.get("success"))
            x["td"] += _i(r.get("rush_touchdown"))
            x["games"].add(r["game_id"])
            team_carries += 1
        if _i(r.get("pass_attempt")) and not _i(r.get("sack")) and r.get("receiver_player_id"):
            t = rec[r["receiver_player_id"]]
            t["name"] = r.get("receiver_player_name") or t["name"]
            air = _f(r.get("air_yards")) or 0
            t["targets"] += 1
            t["air"] += air
            t["games"].add(r["game_id"])
            team_targets += 1
            team_air += air
            if _i(r.get("complete_pass")):
                yds = _f(r.get("receiving_yards")) or 0
                t["rec"] += 1
                t["yds"] += yds
                t["td"] += _i(r.get("pass_touchdown"))
                t["explosive"] += yds >= 20
    return dict(qbs=qbs, rush=rush, rec=rec, team_targets=team_targets, team_air=team_air,
                team_carries=team_carries)


def ftn_rates(plays: list[dict], ftn: dict, team: str, game_ids: set) -> dict:
    off = dict(charted=0, motion=0, pa=0, db=0, games=set())
    de = dict(db=0, four=0, blitz=0, games=set())
    for r in plays:
        if r["game_id"] not in game_ids or not is_stat_play(r):
            continue
        f = ftn.get((r["game_id"], str(_i(r["play_id"]))))
        if f is None:
            continue
        if r["posteam"] == team:
            off["charted"] += 1
            off["motion"] += _i(f.get("is_motion")) == 1 or str(f.get("is_motion")).upper() == "TRUE"
            off["games"].add(r["game_id"])
            if _i(r.get("pass")) == 1:
                off["db"] += 1
                off["pa"] += _i(f.get("is_play_action")) == 1 or str(f.get("is_play_action")).upper() == "TRUE"
        elif r["defteam"] == team and _i(r.get("pass")) == 1:
            rushers = _f(f.get("n_pass_rushers"))
            if not rushers:
                continue
            de["db"] += 1
            de["four"] += rushers == 4
            de["blitz"] += (_f(f.get("n_blitzers")) or 0) > 0
            de["games"].add(r["game_id"])
    return dict(off=off, de=de)


# --------------------------------------------------------------------------------------
# Ranks and formatting
# --------------------------------------------------------------------------------------

def ranks(values: dict, higher_first: bool) -> dict:
    """Competition ranks on displayed (rounded) values; ties shown as T-n."""
    present = {k: v for k, v in values.items() if v is not None}
    ordered = sorted(present.values(), reverse=higher_first)
    out = {}
    for k, v in present.items():
        pos = ordered.index(v) + 1
        out[k] = f"T-{pos}" if ordered.count(v) > 1 else str(pos)
    return out


def fmt_epa(v):
    return "—" if v is None else f"{v:+.3f}"


def fmt_pct(v, digits=1):
    return "—" if v is None else f"{100 * v:.{digits}f}%"


def fmt_num(v, digits=1):
    return "—" if v is None else f"{v:.{digits}f}"


def fmt_line(v):
    if v is None:
        return "—"
    if v == 0:
        return "pick'em"
    return f"favored by {v:g}" if v > 0 else f"underdog by {-v:g}"


def record(rows, key, labels):
    counts = {lab: sum(1 for r in rows if r[key] == lab) for lab in labels}
    missing = sum(1 for r in rows if r[key] is None)
    shown = [lab for lab in labels if counts[lab] or lab in labels[:2]]
    text = "-".join(str(counts[lab]) for lab in shown)
    return text + (f" ({missing} without a line)" if missing else "")


METRICS = [  # key, label, type, higher is better for offense
    ("epa_play", "EPA/play", "quality", True),
    ("epa_dropback", "EPA/dropback", "quality", True),
    ("epa_run", "EPA/designed run", "quality", True),
    ("success", "Success rate", "quality", True),
    ("explosive", "Explosive play rate", "quality", True),
    ("sack_rate", "Sack rate (per dropback)", "quality", False),
    ("turnovers_g", "Turnovers per game", "quality", False),
    ("proe", "PROE (pass rate over expected, pts)", "style", True),
    ("plays_g", "Plays per game", "style", True),
]

ROUND = {"epa_play": 3, "epa_dropback": 3, "epa_run": 3, "success": 3, "explosive": 3, "sack_rate": 3,
         "turnovers_g": 2, "proe": 1, "plays_g": 1, "tempo": 1}


def show(key, v):
    if key.startswith("epa"):
        return fmt_epa(v)
    if key in ("success", "explosive", "sack_rate"):
        return fmt_pct(v)
    if key == "proe":
        return "—" if v is None else f"{v:+.1f}"
    if key == "tempo":
        return "—" if v is None else f"{v:.1f} s"
    return fmt_num(v, 2 if key == "turnovers_g" else 1)


# --------------------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------------------

def build(pbp_path: Path, games_path: Path, season: int, ftn_path: Path | None = None,
          generated_at: datetime | None = None) -> dict:
    games = load_games(games_path, season)
    final_ids = {g["game_id"] for g in games if _f(g.get("result")) is not None}
    plays = load_plays(pbp_path, final_ids)
    pbp_ids = {r["game_id"] for r in plays}
    missing_pbp = sorted(final_ids - pbp_ids)
    results = game_results([g for g in games if g["game_id"] in pbp_ids])
    passers = defaultdict(lambda: defaultdict(int))
    for r in plays:
        if is_stat_play(r) and _i(r.get("pass")) == 1 and r.get("passer"):
            passers[(r["game_id"], r["posteam"])][r["passer"]] += 1
    for team, rows in results.items():
        for row in rows:
            by = passers.get((row["game_id"], team), {})
            row["pbp_passers"] = ", ".join(f"{n} {c}" for n, c in sorted(by.items(), key=lambda kv: -kv[1]))
    upcoming = next_games(games)
    ftn = load_ftn(ftn_path)

    plays_by_game = defaultdict(list)
    for r in plays:
        plays_by_game[r["game_id"]].append(r)
    for rows in plays_by_game.values():
        rows.sort(key=lambda r: _f(r.get("order_sequence")) or _f(r.get("play_id")) or 0)

    windows = {}
    for team in TEAMS:
        ids = [g["game_id"] for g in results.get(team, [])]
        windows[team] = {"season": set(ids), "last": set(ids[-LAST_N:])}

    stats = {}
    for label in ("season", "last"):
        off = {t: Unit() for t in TEAMS}
        de = {t: Unit() for t in TEAMS}
        for r in plays:
            if not is_stat_play(r):
                continue
            o, d = r.get("posteam"), r.get("defteam")
            if o in off and r["game_id"] in windows[o][label]:
                off[o].add(r)
            if d in de and r["game_id"] in windows[d][label]:
                de[d].add(r)
        tempo_rows = {gid: rows for gid, rows in plays_by_game.items()}
        intervals = tempo_intervals(tempo_rows)
        stats[label] = {}
        for t in TEAMS:
            om, dm = off[t].metrics(), de[t].metrics()
            ivals = [v for v in intervals.get(t, [])]
            if label == "last":
                last_ids = windows[t]["last"]
                ivals = []
                for gid in last_ids:
                    ivals += tempo_intervals({gid: plays_by_game[gid]}).get(t, [])
            om["tempo"] = sum(ivals) / len(ivals) if ivals else None
            om["n_tempo"] = len(ivals)
            stats[label][t] = dict(off=om, de=dm)

    rank_table = {}
    for label in ("season", "last"):
        rank_table[label] = {}
        for key, _, kind, higher in METRICS + [("tempo", "Neutral tempo", "style", False)]:
            for side in ("off", "de"):
                vals = {t: (None if stats[label][t][side].get(key) is None
                            else round(stats[label][t][side][key], ROUND[key])) for t in TEAMS}
                if side == "off":
                    better_high = higher
                else:
                    better_high = (not higher) if kind == "quality" else higher
                rank_table[label][(side, key)] = ranks(vals, better_high)

    teams = {}
    for t in TEAMS:
        ids = windows[t]["season"]
        teams[t] = dict(results=results.get(t, []), next=upcoming.get(t), stats={k: stats[k][t] for k in stats},
                        usage=dict(season=usage(plays, t, ids), last=usage(plays, t, windows[t]["last"])),
                        ftn=ftn_rates(plays, ftn, t, ids) if ftn else None)
    sources = [source_record(pbp_path), source_record(games_path)] + ([source_record(ftn_path)] if ftn_path else [])
    completed_weeks = sorted({_i(g["week"]) for g in games if g["game_id"] in pbp_ids})
    return dict(season=season, generated_at=(generated_at or datetime.now(timezone.utc)).isoformat(),
                sources=sources, teams=teams, ranks=rank_table, missing_pbp=missing_pbp,
                completed_weeks=completed_weeks)


# --------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------

def _window_text(rows):
    if not rows:
        return "no completed games"
    weeks = [r["week"] for r in rows]
    w, l, t = (sum(1 for r in rows if r["result"] == x) for x in "WLT")
    rec = f"{w}-{l}" + (f"-{t}" if t else "")
    return f"Weeks {min(weeks)}–{max(weeks)}, {len(rows)} games ({rec})"


def fetched(data: dict) -> str:
    """Latest capture retrieval time, to the second (the freshness inventory reads it)."""
    times = []
    for s in data["sources"]:
        try:
            times.append(datetime.fromisoformat(s["retrieved_at"]))
        except ValueError:
            continue
    return max(times).isoformat(timespec="seconds") if times else "UNVERIFIED"


def render_team(code: str, data: dict) -> str:
    slug = TEAMS[code]
    team = data["teams"][code]
    rows = team["results"]
    last_rows = rows[-LAST_N:]
    src = "; ".join(f"`{s['file']}` (retrieved {s['retrieved_at']}, sha256 {s['sha256'][:12]})" for s in data["sources"])
    out = [f"# {team_name(slug)} — data ({data['season']})", "",
           f"_Generated by nfl_team_data.py at {data['generated_at']} from nflverse captures fetched {fetched(data)}; files {src}. "
           f"Do not edit; the written profile is `../{slug}.md` (its provider, injury and depth-chart fields keep their own dates)._", "",
           f"**Stats window:** {data['season']} regular season {_window_text(rows)}. Last-{LAST_N} window: {_window_text(last_rows)}.", ""]
    if data["missing_pbp"]:
        out += [f"**Data gap:** final games missing from play-by-play and excluded: {', '.join(data['missing_pbp'])}.", ""]

    nxt = team["next"]
    out += ["## Next game", ""]
    if nxt:
        venue = {"home": "vs.", "away": "at", "neutral": "vs. (neutral site)"}[nxt["venue"]]
        rest = "—" if nxt["rest"] is None else f"{nxt['rest']:g} days"
        opp_rest = "—" if nxt["opp_rest"] is None else f"{nxt['opp_rest']:g} days"
        out += [f"First game without a final score in the schedule capture fetched {fetched(data)} "
                f"(it may have started or finished since).", "",
                f"Week {nxt['week']}: {venue} {nxt['opponent']}, {nxt['weekday']} {nxt['gameday']} "
                f"{nxt['gametime'] or 'time TBD'} ET; {nxt['stadium'] or 'stadium UNVERIFIED'} ({nxt['roof'] or 'roof UNVERIFIED'}). "
                f"Schedule line: {fmt_line(nxt['team_line'])}, total {fmt_num(nxt['total_line'])}. "
                f"Rest {rest} vs. {opp_rest}{'; division game' if nxt['div_game'] else ''}. "
                f"Lines are the schedule file's snapshot at capture time, not a live price.", ""]
    else:
        out += ["No unplayed regular-season game in the schedule capture.", ""]

    out += ["## Results against the line", "",
            f"Season: straight up {record(rows, 'result', 'WLT')}, against the spread {record(rows, 'ats', 'WLP')}, "
            f"over/under {record(rows, 'ou', 'OUP')} ({len(rows)} games). "
            f"Last {len(last_rows)}: ATS {record(last_rows, 'ats', 'WLP')}, O/U {record(last_rows, 'ou', 'OUP')}. "
            "Past cover counts describe the past; they are not probabilities.", "",
            "| Wk | Date | Opp | Score | Result | Team line | ATS | Total / line | O/U | Starting QB (schedule) | Dropbacks by passer (pbp) |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        opp = ("vs " if r["venue"] == "home" else "at " if r["venue"] == "away" else "n ") + r["opponent"]
        line = "—" if r["team_line"] is None else f"{r['team_line']:+g}"
        out.append(f"| {r['week']} | {r['gameday']} | {opp} | {r['pts']}-{r['opp_pts']} | {r['result']} | {line} | "
                   f"{r['ats'] or '—'} | {fmt_num(r['total'], 0)} / {fmt_num(r['total_line'])} | {r['ou'] or '—'} | {r['qb'] or '—'} | {r.get('pbp_passers') or '—'} |")
    out += ["", "Team line = expected margin (positive = favored). The schedule column is nflverse's listed starter; "
                "the last column counts each passer's dropbacks in that game from play-by-play, so in-game changes show there.", ""]

    def metric_table(side, title, note):
        lines = [f"## {title}", "", note, "",
                 f"| Metric | Season | Rank | Last {LAST_N} | Rank | Type |", "|---|---|---|---|---|---|"]
        for key, label, kind, _ in METRICS + [("tempo", "Neutral tempo (s between snaps)", "style", False)]:
            if side == "de" and key == "tempo":
                continue
            s_val = team["stats"]["season"][side].get(key)
            l_val = team["stats"]["last"][side].get(key)
            s_rank = data["ranks"]["season"][(side, key)].get(code, "—")
            l_rank = data["ranks"]["last"][(side, key)].get(code, "—")
            lines.append(f"| {label} | {show(key, s_val)} | {s_rank}/32 | {show(key, l_val)} | {l_rank}/32 | {kind} |")
        s, l = team["stats"]["season"][side], team["stats"]["last"][side]
        lines += ["", f"Samples: season {s['n_plays']} plays ({s['n_dropbacks']} dropbacks, {s['n_runs']} designed runs, "
                      f"{s['games']} games); last {LAST_N} {l['n_plays']} plays ({l['games']} games)."
                  + (f" Neutral tempo intervals: season {s.get('n_tempo', 0)}, last {LAST_N} {l.get('n_tempo', 0)}." if side == "off" else ""), ""]
        return lines

    out += metric_table("off", "Offense", "Rank 1 = best for quality metrics; 1 = highest for style metrics "
                        "(PROE, plays per game); 1 = fastest for tempo. Unadjusted for opponent.")
    out += metric_table("de", "Defense (allowed)", "Offense-signed values allowed; rank 1 = best defense "
                        "(lowest EPA allowed, highest sack and turnover rates). Style ranks: 1 = highest allowed.")

    ftn = team["ftn"]
    out += ["## Charting (FTN via nflverse)", ""]
    if ftn:
        o, d = ftn["off"], ftn["de"]
        n_games = len(rows)
        out += [f"Offense: motion {fmt_pct(o['motion'] / o['charted'] if o['charted'] else None)} of {o['charted']} charted plays; "
                f"play action {fmt_pct(o['pa'] / o['db'] if o['db'] else None)} of {o['db']} charted dropbacks "
                f"({len(o['games'])}/{n_games} games charted).",
                f"Defense: four-man rush {fmt_pct(d['four'] / d['db'] if d['db'] else None)}, any blitzer "
                f"{fmt_pct(d['blitz'] / d['db'] if d['db'] else None)} of {d['db']} charted dropbacks faced "
                f"({len(d['games'])}/{n_games} games charted). Charting lags play-by-play; uncharted games are excluded, not zero.", ""]
    else:
        out += ["FTN charting not supplied for this run (UNVERIFIED).", ""]

    def qb_rows(u):
        lines = []
        for pid, q in sorted(u["qbs"].items(), key=lambda kv: -kv[1]["dropbacks"]):
            if q["dropbacks"] < MIN_DROPBACKS_QB:
                continue
            cmp_pct = q["comp"] / q["att"] if q["att"] else None
            cpoe = sum(q["cpoe"]) / len(q["cpoe"]) if q["cpoe"] else None
            adot = sum(q["air"]) / len(q["air"]) if q["air"] else None
            lines.append(f"| {q['name']} | {len(q['games'])} | {q['dropbacks']} | {fmt_epa(q['epa'] / q['dropbacks'])} | "
                         f"{q['comp']}/{q['att']} ({fmt_pct(cmp_pct)}) | {'—' if cpoe is None else f'{cpoe:+.1f}'} | "
                         f"{fmt_num(adot)} | {q['yds']:.0f} | {q['td']} | {q['ints']} | {q['sacks']} |")
        return lines

    su, lu = team["usage"]["season"], team["usage"]["last"]
    out += ["## Quarterbacks (play-by-play)", "",
            f"Passers with {MIN_DROPBACKS_QB}+ dropbacks this season. Dropbacks include sacks and scrambles.", "",
            "| QB | Games | Dropbacks | EPA/dropback | Comp/Att | CPOE | aDOT | Pass yd | TD | INT | Sacks |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    out += qb_rows(su) or ["| — | | | | | | | | | | |"]

    out += ["", "## Rushing (designed runs)", "",
            f"| Player | Games | Carries | Carry share | Last {LAST_N} share | Yards | YPC | EPA/carry | Success | TD |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for pid, x in sorted(su["rush"].items(), key=lambda kv: -kv[1]["carries"])[:5]:
        last = lu["rush"].get(pid)
        last_share = (last["carries"] / lu["team_carries"]) if (last and lu["team_carries"]) else (0 if lu["team_carries"] else None)
        out.append(f"| {x['name']} | {len(x['games'])} | {x['carries']} | {fmt_pct(x['carries'] / su['team_carries'])} | "
                   f"{fmt_pct(last_share)} | {x['yds']:.0f} | {fmt_num(x['yds'] / x['carries'])} | "
                   f"{fmt_epa(x['epa'] / x['carries'])} | {fmt_pct(x['success'] / x['carries'])} | {x['td']} |")
    out += ["", f"Credited carries (designed runs with a rusher ID; the share denominator): season {su['team_carries']}, "
                f"last {LAST_N} {lu['team_carries']}. Designed runs without a rusher ID are excluded here but counted in the offense table. "
                "A last-4 share of 0.0% means no carries in those team games (injury, inactive or role change: check).", ""]

    out += ["## Receiving", "",
            f"| Player | Games | Targets | Target share | Last {LAST_N} share | Air-yard share | Rec | Yards | Y/Tgt | 20+ rec | TD |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for pid, x in sorted(su["rec"].items(), key=lambda kv: -kv[1]["targets"])[:8]:
        last = lu["rec"].get(pid)
        last_share = (last["targets"] / lu["team_targets"]) if (last and lu["team_targets"]) else (0 if lu["team_targets"] else None)
        out.append(f"| {x['name']} | {len(x['games'])} | {x['targets']} | {fmt_pct(x['targets'] / su['team_targets'])} | "
                   f"{fmt_pct(last_share)} | {fmt_pct(x['air'] / su['team_air'] if su['team_air'] else None)} | "
                   f"{x['rec']} | {x['yds']:.0f} | {fmt_num(x['yds'] / x['targets'])} | {x['explosive']} | {x['td']} |")
    out += ["", f"Team targets: season {su['team_targets']}, last {LAST_N} {lu['team_targets']}. Games = games with a target. "
                "Route share and YPRR need a routes source and are UNVERIFIED.", ""]

    out += ["## Not in this page (check before any pick)", "",
            "- Injury designations, practice participation and inactives: official team/NFL injury reports.",
            "- Depth chart, personnel groupings, route participation, coverage shells and pressure rates: not in free nflverse data.",
            "- Live prices: the schedule line above is a snapshot, not a market quote.", ""]
    return "\n".join(out)


def render_index(data: dict) -> str:
    src = ", ".join(f"`{s['file']}`" for s in data["sources"])
    weeks = data["completed_weeks"]
    out = [f"# NFL team data index ({data['season']})", "",
           f"_Generated by nfl_team_data.py at {data['generated_at']} from nflverse captures fetched {fetched(data)}; files {src}. Do not edit._", "",
           f"**Stats window:** {data['season']} regular season through Week {max(weeks) if weeks else '—'} "
           "(games with a final score and play-by-play; per-team windows on each page).", "",
           "| Team | Record | ATS | O/U | Off EPA/play (rank) | Def EPA/play allowed (rank) | Next game | Line | Total | Page | Written profile |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for code, slug in sorted(TEAMS.items(), key=lambda kv: kv[1]):
        t = data["teams"][code]
        rows = t["results"]
        so, sd = t["stats"]["season"]["off"], t["stats"]["season"]["de"]
        ro = data["ranks"]["season"][("off", "epa_play")].get(code, "—")
        rd = data["ranks"]["season"][("de", "epa_play")].get(code, "—")
        nxt = t["next"]
        nxt_text = "—" if not nxt else f"W{nxt['week']} {'vs' if nxt['venue'] == 'home' else 'at' if nxt['venue'] == 'away' else 'n'} {nxt['opponent']} ({nxt['gameday']})"
        out.append(f"| {team_name(slug)} | {record(rows, 'result', 'WLT')} | {record(rows, 'ats', 'WLP')} | "
                   f"{record(rows, 'ou', 'OUP')} | {fmt_epa(so['epa_play'])} ({ro}) | {fmt_epa(sd['epa_play'])} ({rd}) | "
                   f"{nxt_text} | {fmt_line(nxt['team_line']) if nxt else '—'} | {fmt_num(nxt['total_line']) if nxt else '—'} | "
                   f"[data]({slug}.md) | [profile](../{slug}.md) |")
    out += ["", "ATS and O/U use the schedule file's closing lines; records describe the past, not probabilities.", ""]
    return "\n".join(out)


def write_pages(data: dict, season_dir: Path) -> list[Path]:
    out_dir = Path(season_dir) / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for code, slug in TEAMS.items():
        path = out_dir / f"{slug}.md"
        path.write_bytes(render_team(code, data).encode("utf-8"))  # LF on every OS: hash-bound
        written.append(path)
    index = out_dir / "INDEX.md"
    index.write_bytes(render_index(data).encode("utf-8"))
    written.append(index)
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pbp", required=True, type=Path)
    ap.add_argument("--games", required=True, type=Path)
    ap.add_argument("--ftn", type=Path)
    ap.add_argument("--season", type=int, default=2026)
    args = ap.parse_args(argv)
    data = build(args.pbp, args.games, args.season, args.ftn)
    written = write_pages(data, PROFILES_ROOT / str(args.season))
    print(f"Wrote {len(written)} pages to {written[0].parent}; completed weeks {data['completed_weeks'][:1]}–{data['completed_weeks'][-1:]}"
          + (f"; final games missing from play-by-play: {data['missing_pbp']}" if data["missing_pbp"] else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
