"""Which players a logged pick hangs on, and whether a scheduled review really checked them.

A review used to be able to confirm a pick while the news that would cancel it had never been
looked up. The host now works out the names (from the pick's `requires`, conditions and
falsifier), asks for each one's status, and downgrades a confirmation that lacks one. It never
withdraws or voids anything: an unconfirmed pick is still graded as logged."""
import csv
import gzip
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path

from settle_ledger import person

SUFFIXES = {"Jr", "Sr", "II", "III", "IV", "V"}
PBP_NAMES = ("passer_player_name", "rusher_player_name", "receiver_player_name")


def _plain(text) -> str:
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()


def _surname(name) -> str:
    words = _plain(name).replace(".", " ").split()
    while len(words) > 1 and words[-1] in SUFFIXES:
        words.pop()
    return words[-1] if words else ""


def _pattern(name):
    # Case matters ("Green" the player, "green" the color); "Walker" is not in "Alexander-Walker".
    return re.compile(rf"(?<![\w-]){re.escape(_plain(name))}(?![\w-])")


def nba_names(folder: Path) -> dict:
    """{team: names}: the newest saved roster, plus anyone who has played for the team this season."""
    teams = {}
    for pattern, column in (("raw/*/all_players.json", "DISPLAY_FIRST_LAST"), ("game_logs_*.json", "PLAYER_NAME")):
        for path in sorted(Path(folder).glob(pattern))[-1:]:
            for r in json.loads(path.read_text(encoding="utf-8")):
                if r.get(column) and r.get("TEAM_ABBREVIATION"):
                    teams.setdefault(r["TEAM_ABBREVIATION"], set()).add(r[column])
    return teams


def nfl_names(pbp: Path) -> dict:
    """{team: passers, runners and receivers} in the season's play-by-play ("J.Daniels")."""
    teams = {}
    if Path(pbp).is_file():
        with gzip.open(pbp, "rt", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                for column in PBP_NAMES:
                    if row.get(column) and row.get("posteam"):
                        teams.setdefault(row["posteam"], set()).add(row[column])
    return teams


def needed(entry: dict, teams: dict) -> list[dict]:
    """[{players: [any one of], status: plays | out | None}] that the pick's own terms hang on.

    A prop's own player is left out: if he sits, the prop is void anyway."""
    names = teams.get(entry["game"]["away"], set()) | teams.get(entry["game"]["home"], set())
    selection = entry.get("selection") or {}
    own = selection.get("player") if entry.get("market") == "player_prop" else None
    needs = []
    for r in entry.get("requires") or []:
        players = r["player"] if isinstance(r["player"], list) else [r["player"]]
        others = [p for p in players if not own or person(p) != person(own)]
        # "Any one of them plays" is settled by the prop's own player; "any one is out" is not.
        if others and (len(others) == len(players) or r["status"] == "out"):
            needs.append(dict(players=others, status=r["status"]))
    conditions = entry.get("conditions") or []
    text = _plain(" ; ".join([conditions] if isinstance(conditions, str) else map(str, conditions))
                  + " ; " + str(entry.get("falsifier") or ""))
    known = [p for r in entry.get("requires") or []
             for p in (r["player"] if isinstance(r["player"], list) else [r["player"]])] + ([own] if own else [])
    found = []
    for name in known:                       # already handled, so take the full name out of the text
        text = _pattern(name).sub(" ", text)
    for name in sorted(names, key=lambda n: (-len(n), n)):
        if _pattern(name).search(text):
            found.append(name)
            text = _pattern(name).sub(" ", text)
    done = {_surname(n) for n in known + found}
    by_surname = {}
    for name in names:
        by_surname.setdefault(_surname(name), []).append(name)
    for surname, people in sorted(by_surname.items()):
        if len(surname) > 1 and surname not in done and _pattern(surname).search(text):
            # Two players share it: the reviewer reads the pick to tell which. The teams keep one
            # game's "Jones" apart from another's in the same batch.
            found.append(people[0] if len(people) == 1
                         else f"{surname} ({entry['game']['away']}/{entry['game']['home']})")
    return needs + [dict(players=[n], status=None) for n in sorted(found)]


def _status(row, official: bool, at: datetime) -> str | None:
    """'plays' or 'out' when the row is a sourced answer from the review's own Eastern day."""
    if not isinstance(row, dict) or not re.match(r"https?://", str(row.get("source") or "")):
        return None
    try:
        seen = datetime.fromisoformat(str(row.get("as_of")))
    except ValueError:
        return None
    if not seen.tzinfo or seen > at or seen.astimezone(at.tzinfo).date() != at.date():
        return None
    status = row.get("status")
    if status == "unlisted":                 # absence means something only on the official report
        return "plays" if official else None
    return status if status in ("plays", "out") else None


def unchecked(needs: list[dict], rows, *, official: bool, at: datetime) -> list[str]:
    """What a review could not check, one phrase per need; empty when every need was answered."""
    found = {}
    for row in rows if isinstance(rows, list) else []:
        if status := _status(row, official, at):
            found.setdefault(person(row.get("player")), set()).add(status)
    gaps = []
    for need in needs:
        who = " or ".join(need["players"])
        statuses = [found.get(person(p), set()) for p in need["players"]]
        if need["status"]:
            if {need["status"]} in statuses:
                continue
            clear = all(len(s) == 1 for s in statuses)
            gaps.append(f"{who} (reported {'out' if need['status'] == 'plays' else 'playing'})" if clear else who)
        elif len(statuses[0]) != 1:          # nothing found, or sources disagree
            gaps.append(who)
    return gaps


def downgrade(review: dict, gaps: list[str], *, confirmed: bool = False) -> None:
    """Mark a confirmed or revised pick whose cancelling news was not checked. Edits in place.
    `confirmed` treats a revision that could not be used as a confirmation of the original."""
    if confirmed:
        review["action"] = "confirm"
    said = review.pop("unchecked", None) or []
    said = [said] if isinstance(said, str) else [str(x) for x in said] if isinstance(said, list) else []
    have = {person(g) for g in gaps}
    gaps = [*gaps, *(x for x in said if person(x) not in have)]
    if not gaps or review.get("action") not in ("confirm", "revise", "unconfirmed"):
        return
    review["unchecked"] = gaps
    if review["action"] != "revise":
        review["action"] = "unconfirmed"
    review["reason"] = f"Could not check: {'; '.join(gaps)}. {review.get('reason') or ''}".strip()
