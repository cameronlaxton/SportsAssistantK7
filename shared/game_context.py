"""game_context.py: what each game was actually like, saved beside the ledger.

Pregame `factors` say what a pick expected. This file says what happened: weather, final margin,
overtime, team volume, pace, and whether the player got his usual minutes. Every game with a graded
pick gets a row, wins as well as losses, so a pattern is never built from misses alone.

    python shared/game_context.py update [--nfl-pbp FILE]      # daily grading does this by itself
    python shared/game_context.py show --tag rain              # past games like tonight's, with results
    python shared/game_context.py note --file notes.jsonl      # causes a recap confirmed, each with a URL

`context.jsonl` sits next to `ledger.jsonl` in the private ledger repository and is append-only. A
line holds either `facts` (from play-by-play or box scores; the latest line for a game wins) or a
`note` (`{"sport": "nfl", "game": "2026-12-24:HOU@PHI", "note": "...", "source": "https://...",
"entry": "<id>"}`; entry is optional, and so is sport unless both leagues had that matchup that day). Only facts are stored. Tags are worked out from them on reading, so a cutoff can
change without rewriting history. A game the data does not have yet gets no row and is tried again.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import bet_ledger as bl
from ledger_io import SyncError, replace_bytes, transaction

RAIN = re.compile(r"\b(rain|rainy|showers?|drizzle|misting|thunderstorms?)\b", re.I)
SNOW = re.compile(r"\b(snow|snowy|flurries|sleet)\b", re.I)
MAYBE = re.compile(r"\b(chance|possible|threat|no)\b", re.I)      # "chance of rain" is not rain
TAG_TEXT = {
    "indoors": "dome or closed roof", "rain": "rain", "snow": "snow", "dry": "outdoors, sky reported, no rain or snow",
    "wind_15": "wind 15+ mph at kickoff", "cold": "32 F or colder",
    "blowout": "decided by 17+ (NFL) or 20+ (NBA)", "close": "decided by 8 or less (NFL) or 5 or less (NBA)",
    "overtime": "overtime", "fast": "4+ possessions above the season average",
    "slow": "4+ possessions below the season average", "back_to_back": "the picked team also played the day before",
    "low_minutes": "the player got under 70% of his usual minutes this season",
}


# ---------------------------------------------------------------- file

def context_path(ledger) -> Path:
    return Path(ledger).with_name("context.jsonl")


def key_of(entry: dict) -> tuple[str, str]:
    """(sport, game key). Both leagues can have CLE@DEN on one day, so the sport is part of the key."""
    return entry["sport"], bl.game_key(entry)


def read(ledger) -> dict[tuple, dict]:
    """{(sport, game key): {"facts", "source", "notes": [...]}}"""
    path, games = context_path(ledger), {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            game = games.setdefault((row["sport"], row["game"]), dict(facts=None, source=None, notes=[]))
            if "facts" in row:
                game.update(facts=row["facts"], source=row["source"])
            else:
                game["notes"].append(row)
    return games


def append(ledger, rows: list[dict]) -> None:
    if not rows:
        return
    path = context_path(ledger)
    prior = path.read_bytes() if path.exists() else b""
    if prior and not prior.endswith(b"\n"):
        prior += b"\n"
    replace_bytes(path, prior + b"".join(json.dumps(r, sort_keys=True).encode() + b"\n" for r in rows))


# ---------------------------------------------------------------- which games

def graded(state: dict, sport: str | None = None) -> list[dict]:
    """Singles that count: graded and not void."""
    return [e for e in state.values() if e["kind"] == "single" and (sport is None or e["sport"] == sport)
            and not e.get("voided") and (e.get("settlement") or {}).get("result") in ("win", "loss", "push")]


def missing(state: dict, games: dict, sport: str) -> dict[str, set]:
    """{game key: NBA players picked} for graded games with no facts, or whose facts lack a picked player."""
    need = defaultdict(set)
    for e in graded(state, sport):
        need[bl.game_key(e)].update(
            [e["selection"]["player"]] if sport == "nba" and e["market"] == "player_prop" else [])
    return {k: players for k, players in need.items() if not (games.get((sport, k)) or {}).get("facts")
            or players - set(games[sport, k]["facts"].get("players", {}))}


# ---------------------------------------------------------------- NFL facts

def _seconds(clock: str) -> int:
    m, _, s = clock.partition(":")
    return int(m) * 60 + int(s) if s.isdigit() and m.isdigit() else 0


def _weather(text: str, roof: str) -> dict:
    if roof in ("dome", "closed"):          # the feed reports outdoor weather even for these
        return dict(roof=roof)
    temp, wind = re.search(r"Temp:\s*(-?\d+)", text), re.search(r"Wind:[^,]*?(\d+)\s*mph", text)
    return dict(roof=roof or None, sky=re.split(r"\s*Temp:", text)[0].strip(" ,") or None,
                temp_f=int(temp[1]) if temp else None, wind_mph=int(wind[1]) if wind else None)


def nfl_facts(need: dict, pbp_files) -> dict[str, dict]:
    """Facts per finished game from nflverse play-by-play."""
    out, plays = {}, defaultdict(list)
    cols = ("game_date away_team home_team away_score home_score roof weather qtr desc posteam play_type "
            "two_point_attempt sack rush_attempt complete_pass incomplete_pass interception fixed_drive "
            "drive_time_of_possession").split()
    for path in pbp_files:
        with (gzip.open if Path(path).suffix == ".gz" else open)(path, "rt", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            at = {c: header.index(c) for c in cols}
            for row in reader:
                key = f"{row[at['game_date']]}:{row[at['away_team']]}@{row[at['home_team']]}"
                if key in need:
                    plays[key].append({c: row[i] for c, i in at.items()})
    for key, rows in plays.items():
        if not any(r["desc"].strip() == "END GAME" for r in rows):
            continue
        away, home = key.split(":")[1].split("@")
        teams, drives = {away: Counter(), home: Counter()}, {}
        for r in rows:
            team = teams.get(r["posteam"])
            if team is None:
                continue
            drive = (r["posteam"], r["fixed_drive"])        # the closing row of a game or half has no clock
            drives[drive] = max(drives.get(drive, 0), _seconds(r["drive_time_of_possession"]))
            if r["two_point_attempt"] in ("1", "1.0") or r["play_type"] not in ("pass", "run", "qb_kneel", "qb_spike"):
                continue
            hit = lambda *names: any(r[n] in ("1", "1.0") for n in names)
            team["pass_attempts"] += hit("complete_pass", "incomplete_pass", "interception")
            team["sacks_taken"] += hit("sack")
            team["rushes"] += hit("rush_attempt")
        for (team, _), secs in drives.items():
            teams[team]["possession_s"] += secs
        out[key] = dict(
            score=[int(float(rows[0]["away_score"])), int(float(rows[0]["home_score"]))],
            overtime=any(float(r["qtr"] or 0) > 4 for r in rows),
            weather=_weather(rows[0]["weather"], rows[0]["roof"]),
            teams={t: {k: c[k] for k in ("pass_attempts", "sacks_taken", "rushes", "possession_s")}
                   for t, c in teams.items()})
    return out


# ---------------------------------------------------------------- NBA facts

def _minutes(value) -> float:
    text = str(value or 0)
    if ":" in text:
        m, s = text.split(":")[:2]
        return float(m) + float(s) / 60
    return float(text)


def _possessions(rows) -> float:
    """Per team, per 48 minutes (box-score estimate)."""
    total = sum(r["FGA"] + 0.44 * r["FTA"] - r["OREB"] + r["TOV"] for r in rows) / 2
    return total * 48 / _length(rows)


def _length(rows) -> int:
    """48, or 53, 58... with overtime. ESPN rounds minutes, so snap to the nearest period."""
    return 48 + 5 * max(0, round((sum(_minutes(r["MIN"]) for r in rows) / 10 - 48) / 5))


def _adds_up(box, away, home) -> bool:
    """Plus/minus totals five times the margin, so a box score that lost points gives itself away.
    ESPN rows carry the final score and need no check."""
    if any(r.get("TEAM_SCORE") is not None or r.get("PLUS_MINUS") is None for r in box):
        return True
    def total(team, field):
        return sum(r[field] for r in box if r["TEAM_ABBREVIATION"] == team)
    margin = total(home, "PTS") - total(away, "PTS")
    return total(home, "PLUS_MINUS") == 5 * margin and total(away, "PLUS_MINUS") == -5 * margin


def nba_facts(need: dict, rows: list[dict]) -> dict[str, dict]:
    """Facts per game from one season's player game logs (update_nba_data.py or ESPN rows)."""
    from settle_ledger import person
    by_game, played, appearances = defaultdict(list), defaultdict(set), defaultdict(list)
    for r in rows:
        by_game[str(r["GAME_ID"])].append(r)
        played[r["TEAM_ABBREVIATION"]].add(r["GAME_DATE"][:10])
        if r.get("MIN") is not None and r.get("FGA") is not None:
            appearances[person(r["PLAYER_NAME"])].append(r)
    out, pace = {}, {}
    for box in by_game.values():
        day = box[0]["GAME_DATE"][:10]
        home = {r["TEAM_ABBREVIATION"] for r in box if " vs. " in r["MATCHUP"]}
        away = {r["TEAM_ABBREVIATION"] for r in box if " @ " in r["MATCHUP"]}
        if len(home) != 1 or len(away) != 1:
            continue
        (home,), (away,) = home, away
        key = f"{day}:{away}@{home}"
        if any(r.get(k) is None for r in box for k in ("MIN", "PTS", "FGA", "FTA", "OREB", "TOV")):
            continue        # ESPN can leave a counter blank: this game waits, the others are saved
        pace[key] = _possessions(box)
        if key not in need or not _adds_up(box, away, home):
            continue
        score = []
        for team in (away, home):
            mine = [r for r in box if r["TEAM_ABBREVIATION"] == team]
            score.append(int(mine[0]["TEAM_SCORE"] if mine[0].get("TEAM_SCORE") is not None
                             else sum(r["PTS"] for r in mine)))
        eve = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        players = {}
        for name in sorted(need[key]):
            now = next((r for r in box if person(r["PLAYER_NAME"]) == person(name)), None)
            before = sorted((r for r in appearances[person(name)] if r["GAME_DATE"][:10] < day),
                            key=lambda r: r["GAME_DATE"])[-10:]
            players[name] = now and dict(
                team=now["TEAM_ABBREVIATION"], min=round(_minutes(now["MIN"]), 1), fga=now["FGA"],
                usual_games=len(before),
                usual_min=round(statistics.mean(_minutes(r["MIN"]) for r in before), 1) if before else None,
                usual_fga=round(statistics.mean(r["FGA"] for r in before), 1) if before else None)
        out[key] = dict(score=score, overtime=_length(box) > 48, players=players,
                        back_to_back=[t for t in (away, home) if eve in played[t]])
    for key, facts in out.items():
        prior = [p for k, p in pace.items() if k[:10] < key[:10]]
        facts.update(possessions=round(pace[key], 1),
                     season_possessions=round(statistics.mean(prior), 1) if prior else None)
    return out


# ---------------------------------------------------------------- update

def update(ledger, sport: str, *, state=None, nfl_pbp=(), fetcher=None) -> tuple[int, list[str]]:
    """Append facts for graded games that lack them. Returns (rows added, game keys still waiting).
    Call inside the ledger transaction."""
    need = missing(state or bl.fold(bl.read_events(ledger)), read(ledger), sport)
    if not need:
        return 0, []
    sources = {}
    if sport == "nfl":
        facts = nfl_facts(need, nfl_pbp)
        source = "nflverse play-by-play"
    else:
        import settle_ledger as settle
        sys.path.insert(0, str(settle.NBA_ENGINE))
        import nba_game_logs as ngl
        facts, source = {}, "NBA player game logs"
        for season in sorted({ngl.season_now(date.fromisoformat(k[:10])) for k in need}):
            start = int(season[:4]) + 1     # the next season's folder keeps this season's logs too
            for folder in (season, f"{start}-{(start + 1) % 100:02}"):
                try:
                    rows = ngl.load_logs(ngl.DATA_ROOT / folder).get(season)
                except SystemExit:          # never downloaded here
                    continue
                left = {k: v for k, v in need.items() if k not in facts}
                facts.update(nba_facts(left, rows or []))
        for season in sorted({ngl.season_now(date.fromisoformat(k[:10])) for k in need if k not in facts}):
            try:        # not in our logs, or a box score that does not add up: ask ESPN
                import fetch_espn_game_logs as espn
                rows = espn.fetch_logs(season, fetcher or espn.download)[0]
            except (SystemExit, OSError) as err:
                print(f"note: ESPN box scores unavailable for {season}: {err}", file=sys.stderr)
                continue
            found = nba_facts({k: v for k, v in need.items() if k not in facts}, rows)
            facts.update(found)
            sources.update(dict.fromkeys(found, "ESPN player box scores"))
    append(ledger, [dict(game=k, sport=sport, at=bl._now(), source=sources.get(k, source), facts=facts[k])
                    for k in sorted(facts)])
    return len(facts), sorted(set(need) - set(facts))


# ---------------------------------------------------------------- tags and results

def game_tags(sport: str, facts: dict) -> set[str]:
    margin, tags = abs(facts["score"][0] - facts["score"][1]), set()
    if margin >= (17 if sport == "nfl" else 20):
        tags.add("blowout")
    if margin <= (8 if sport == "nfl" else 5):
        tags.add("close")
    if facts["overtime"]:
        tags.add("overtime")
    if sport == "nfl":
        w = facts["weather"]
        if w["roof"] in ("dome", "closed"):
            return tags | {"indoors"}
        sky = w["sky"] or ""
        wet = {t for t, words in (("rain", RAIN), ("snow", SNOW)) if words.search(sky) and not MAYBE.search(sky)}
        tags |= wet
        if sky and not wet and not RAIN.search(sky) and not SNOW.search(sky):
            tags.add("dry")
        if (w["wind_mph"] or 0) >= 15:
            tags.add("wind_15")
        if w["temp_f"] is not None and w["temp_f"] <= 32:
            tags.add("cold")
    elif facts["season_possessions"] is not None:
        gap = facts["possessions"] - facts["season_possessions"]
        tags |= {"fast"} if gap >= 4 else {"slow"} if gap <= -4 else set()
    return tags


def pick_tags(entry: dict, facts: dict) -> set[str]:
    """The game's tags plus the ones that depend on who was picked."""
    tags, sel = game_tags(entry["sport"], facts), entry["selection"]
    player = (facts.get("players") or {}).get(sel.get("player")) or {}
    if (player.get("team") or sel.get("team")) in facts.get("back_to_back", []):
        tags.add("back_to_back")
    if player.get("usual_games", 0) >= 5 and player["min"] < 0.7 * player["usual_min"]:
        tags.add("low_minutes")
    return tags


def record(state: dict, games: dict) -> dict[tuple, dict]:
    """{(sport, tag): {"games": set, "over": Counter, "under": Counter, "team": Counter}}; tag "all" is every game."""
    out = defaultdict(lambda: dict(games=set(), over=Counter(), under=Counter(), team=Counter()))
    for e in graded(state):
        key = key_of(e)
        facts = (games.get(key) or {}).get("facts")
        if facts:
            side = e["selection"]["side"] if e["selection"].get("side") in ("over", "under") else "team"
            for tag in pick_tags(e, facts) | {"all"}:
                row = out[e["sport"], tag]
                row["games"].add(key)
                row[side][e["settlement"]["result"]] += 1
    return out


def render(state: dict, games: dict) -> str:
    """REPORT.md section."""
    rows = record(state, games)
    if not rows:
        return ""
    wl = lambda c: f"{c['win']}-{c['loss']}" if c["win"] + c["loss"] else ""
    lines = ["", "## Results by what the game was like", "",
             "From box scores and play-by-play after the game, both agents, voids excluded. Overs and unders are apart "
             "because rain or a blowout can sink one and help the other. Picks from one game share its conditions, so "
             "read the games column as the sample size. A handful of games is a note, not a pattern.", "",
             "| Sport | Condition | Games | Overs | Unders | Spread / ML |", "|---|---|---:|---|---|---|"]
    order = ["all", *TAG_TEXT]
    for sport, tag in sorted(rows, key=lambda k: (k[0], order.index(k[1]))):
        r = rows[sport, tag]
        lines.append(f"| {sport.upper()} | {TAG_TEXT.get(tag, 'all games with context')} | {len(r['games'])} | "
                     f"{wl(r['over'])} | {wl(r['under'])} | {wl(r['team'])} |")
    return "\n".join(lines) + "\n"


def describe_game(sport: str, key: str, f: dict) -> str:
    away, home = key.split(":")[1].split("@")
    parts = [f"{away} {f['score'][0]}, {home} {f['score'][1]}" + (" (OT)" if f["overtime"] else "")]
    if sport == "nfl":
        w = f["weather"]
        parts.append(w["roof"] if w["roof"] in ("dome", "closed") else ", ".join(
            x for x in (w["sky"] or "sky not reported", w["temp_f"] is not None and f"{w['temp_f']} F",
                        w["wind_mph"] is not None and f"wind {w['wind_mph']} mph") if x))
        parts += [f"{t} {v['pass_attempts']} passes, {v['rushes']} rushes, {v['sacks_taken']} sacks taken, "
                  f"{v['possession_s'] // 60}:{v['possession_s'] % 60:02} possession" for t, v in f["teams"].items()]
    else:
        parts.append(f"{f['possessions']} possessions" + (
            f" (season average {f['season_possessions']})" if f["season_possessions"] is not None else ""))
        if f["back_to_back"]:
            parts.append(f"back-to-back: {', '.join(f['back_to_back'])}")
    return f"{key}  " + "; ".join(parts)


# ---------------------------------------------------------------- commands

def show(state, games, *, sport=None, tag=None, before=None) -> str:
    """Games before `before` (default today, US Eastern), so today's calls stay unread before a pick."""
    before = before or datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    lines, picks = [], defaultdict(list)
    for e in graded(state, sport):
        key = key_of(e)
        if key[1][:10] < before and (games.get(key) or {}).get("facts"):
            tags = pick_tags(e, games[key]["facts"])
            if tag is None or tag in tags:
                picks[key].append((e, tags))
    for key in sorted(picks, key=lambda k: (k[1], k[0])):
        lines.append(describe_game(*key, games[key]["facts"]))
        for e, tags in picks[key]:
            s, p = e["settlement"], (games[key]["facts"].get("players") or {}).get(e["selection"].get("player"))
            extra = f"; {p['min']:g} min, usually {p['usual_min']:g}" if p and p["usual_min"] is not None else ""
            lines.append(f"  {s['result']:4}  {bl.describe(e, state)}, actual {s.get('actual')}"
                         f"{extra} [{', '.join(sorted(tags))}] {e['id']}")
        lines += [f"  note: {n['note']} ({n['source']})" for n in games[key]["notes"]]
    return "\n".join(lines) or "No graded games match."


def add_notes(ledger, notes: list[dict]) -> int:
    state, games = bl.fold(bl.read_events(ledger)), read(ledger)
    keys, rows = {key_of(e) for e in state.values() if e["kind"] == "single"}, []
    seen = {(*k, n["note"]) for k, g in games.items() for n in g["notes"]}
    for n in notes:
        sports = [s for s, g in keys if g == n.get("game") and n.get("sport") in (None, s)]
        if not sports:
            raise bl.LedgerError(f"note: no ledger pick on game {n.get('game')!r} (expects DATE:AWAY@HOME)")
        if len(sports) > 1:
            raise bl.LedgerError(f"note: both leagues had {n['game']}; add \"sport\"")
        if not str(n.get("note") or "").strip() or not str(n.get("source") or "").startswith("https://"):
            raise bl.LedgerError(f"note on {n['game']} needs text and an https source")
        if n.get("entry") and (n["entry"] not in state or key_of(state[n["entry"]]) != (sports[0], n["game"])):
            raise bl.LedgerError(f"note: entry {n['entry']!r} is not a pick on {n['game']}")
        if (sports[0], n["game"], n["note"]) not in seen:
            seen.add((sports[0], n["game"], n["note"]))
            rows.append(dict({k: n[k] for k in ("game", "note", "source", "entry") if n.get(k)},
                             sport=sports[0], at=bl._now()))
    append(ledger, rows)
    return len(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", help="Ledger file (default $BET_LEDGER)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("update", help="Save facts for graded games that lack them")
    u.add_argument("--nfl-pbp", action="append", type=Path, help="nflverse play-by-play CSV; default the newest capture")
    s = sub.add_parser("show", help="Past games and pick results")
    s.add_argument("--tag", choices=TAG_TEXT)
    s.add_argument("--sport", choices=bl.SPORTS)
    s.add_argument("--before", help="Only games before this date (default today, US Eastern)")
    n = sub.add_parser("note", help="Save causes confirmed by a public source")
    n.add_argument("--file", required=True, type=Path, help="JSON Lines: game, note, source, optional entry")
    args = ap.parse_args(argv)
    try:
        path = bl.ledger_path(args.ledger).resolve()
        if args.cmd == "show":
            print(show(bl.fold(bl.read_events(path)), read(path), sport=args.sport, tag=args.tag, before=args.before))
            return 0
        with transaction(path):
            if args.cmd == "note":
                notes = [json.loads(x) for x in args.file.read_text(encoding="utf-8").splitlines() if x.strip()]
                print(f"{add_notes(path, notes)} notes added")
            else:
                import settle_ledger as settle
                state = bl.fold(bl.read_events(path))
                seasons = {settle._nfl_season(k[:10]) for k in missing(state, read(path), "nfl")}
                pbp = args.nfl_pbp or [p for y in sorted(seasons) if (p := settle._latest(f"nflverse-pbp-{y}-*.csv*"))]
                for sport in bl.SPORTS:
                    added, waiting = update(path, sport, state=state, nfl_pbp=pbp)
                    print(f"{sport}: {added} games saved" + (f"; no data yet for {', '.join(waiting)}" if waiting else ""))
            bl.update_report(path)
        return 0
    except (bl.LedgerError, SyncError, OSError, json.JSONDecodeError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
