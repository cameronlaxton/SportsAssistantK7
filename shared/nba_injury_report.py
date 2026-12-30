"""Read the official NBA injury report on the host, so no agent has to open the PDF itself.

The report is a new PDF every 15 minutes (Eastern). It is read in memory and never saved: only the
rows for the games asked about are handed on, with the edition's time and link."""
import re
from datetime import datetime, timedelta
from http.client import HTTPException
from io import BytesIO
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from settle_ledger import person

URL = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_{:%Y-%m-%d_%I_%M%p}.pdf"
EDITIONS = 8                      # look back two hours at most
FAILURES = 3                      # timeouts and other faults allowed on the way
CURRENT = timedelta(minutes=60)   # an older edition is still shown, but does not count as verified
NOT_YET = "NOT YET SUBMITTED"
TEAMS = {
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN", "Charlotte Hornets": "CHA",
    "Chicago Bulls": "CHI", "Cleveland Cavaliers": "CLE", "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET", "Golden State Warriors": "GSW", "Houston Rockets": "HOU", "Indiana Pacers": "IND",
    "LA Clippers": "LAC", "Los Angeles Clippers": "LAC", "Los Angeles Lakers": "LAL", "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA", "Milwaukee Bucks": "MIL", "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC", "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR", "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR", "Utah Jazz": "UTA", "Washington Wizards": "WAS"}
PAGE = re.compile(r"Injury Report: (\d\d/\d\d/\d\d) (\d\d:\d\d) ([AP]M) Page \d+ of \d+"
                  r"(?: Game Date Game Time Matchup Team Player Name Current Status Reason)?")
MARK = re.compile(r"(?P<date>\b\d\d/\d\d/\d{4}\b)|\b\d\d:\d\d \(ET\)|\b(?P<game>[A-Z]{3}@[A-Z]{3})\b|(?P<team>"
                  + "|".join(map(re.escape, TEAMS)) + ")")
ROW = re.compile(r"(?P<last>[^\s,]+(?: (?:Jr\.?|Sr\.?|II|III|IV|V))?), ?(?P<first>[^\s,]+(?: [^\s,]+){0,2}?) "
                 r"(?P<status>Out|Questionable|Doubtful|Probable|Available)(?= |$)")
STATUS = re.compile(r"\b(?:Out|Questionable|Doubtful|Probable|Available)\b")


def read_pdf(data: bytes) -> str:
    """The report's words in reading order. pypdf puts one word on a line, so lines mean nothing."""
    from pypdf import PdfReader     # imported here: without it the worker still runs, as before
    return " ".join(" ".join((page.extract_text() or "").split()) for page in PdfReader(BytesIO(data)).pages)


def words(name: str) -> list[str]:
    return [w for w in (person(part) for part in name.split()) if w not in ("", "jr", "sr", "ii", "iii", "iv", "v")]


def roster_name(name: str, roster) -> str | None:
    """The roster's spelling of a player the report names: the same name, the same words in another order
    ("Yang, Hansen"), or one player with that surname and a longer or shorter first name ("Christopher")."""
    mine = words(name)
    for same in (lambda p: person(p) == person(name), lambda p: sorted(words(p)) == sorted(mine),
                 lambda p: words(p)[1:] == mine[1:] != [] and (words(p)[0].startswith(mine[0])
                                                             or mine[0].startswith(words(p)[0]))):
        found = [p for p in roster if same(p)]
        if found:
            return found[0] if len({person(p) for p in found}) == 1 else None
    return None


def rows(text: str, roster) -> list[dict]:
    """[{player, status, reason}], plus not_on_roster when nobody there fits the name. The report runs a reason straight into the next "Last, First", so a
    surname of several words ("Jones Garcia") is recognised from the team's own roster. Raises when a
    row was missed, because a missed player would look unlisted."""
    known = {person(name) for name in roster}
    found = list(ROW.finditer(text))
    starts = []
    for m in found:
        start, last = m.start(), m["last"]
        before = text[starts[-1][1] if starts else 0:start].split()
        for extra in (2, 1):
            longer = " ".join([*before[-extra:], last])
            if len(before) >= extra and all(w[0].isalpha() for w in before[-extra:]) and person(f"{m['first']} {longer}") in known:
                start, last = start - len(longer) + len(last), longer
                break
        starts.append((start, m.end(), f"{m['first']} {last}", m["status"]))
    ends = [s[0] for s in starts[1:]] + [len(text)]
    listed = []
    for (_, after, name, status), end in zip(starts, ends):
        spelled = roster_name(name, roster)
        listed.append(dict(player=spelled or name, status=status, reason=text[after:end].strip(" -"),
                           **({} if spelled else {"not_on_roster": True})))
    if text[:starts[0][0] if starts else len(text)].strip() or any(STATUS.search(r["reason"]) for r in listed):
        raise ValueError(f"unread row in: {text[:200]}")
    return listed


def parse(text: str, rosters: dict | None = None) -> tuple[datetime, dict]:
    """(the edition's own Eastern time, {"date:AWAY@HOME": {team: rows}}). A team's rows are None when it
    has not submitted, and its plain text when a row could not be split."""
    head = PAGE.search(text)
    if not head:
        raise ValueError("not an injury report")
    stamp = datetime.strptime(" ".join(head.groups()), "%m/%d/%y %I:%M %p")
    text = re.sub(r"(?<=\w)- (?=\w)", "-", " ".join(PAGE.sub(" ", text).split()))     # "Two- Way", "Jackson- Davis"
    games, day, game, marks = {}, None, None, list(MARK.finditer(text))
    for m, after in zip(marks, [*marks[1:], None]):
        if m["date"]:
            day = datetime.strptime(m["date"], "%m/%d/%Y").date()
        elif m["game"]:
            game = games.setdefault(f"{day}:{m['game']}", {}) if day else None
        elif m["team"] and game is not None:
            body = text[m.end():after.start() if after else len(text)].strip()
            team = TEAMS[m["team"]]
            try:
                game[team] = None if body.startswith(NOT_YET) else rows(body, (rosters or {}).get(team, ()))
            except ValueError:
                game[team] = body
    if not games:
        raise ValueError("no games found in the injury report")
    return stamp, games


def latest(at: datetime, rosters: dict | None = None, *, wait=lambda seconds: None, log=lambda message: None) -> dict | None:
    """The newest edition that opens: {url, edition, games}. `games` is None when the PDF opened but
    could not be read here, which leaves the link for the model to try. None when nothing opened."""
    edition = at.replace(minute=at.minute // 15 * 15, second=0, microsecond=0)
    oldest, failures = edition - timedelta(minutes=15 * (EDITIONS - 1)), 0
    while edition >= oldest and edition.date() == at.date():
        url = URL.format(edition)
        try:
            with urlopen(Request(url, headers={"User-Agent": "K7-schedule/1"}), timeout=12) as response:
                data = response.read()
            if not (data.startswith(b"%PDF-") and b"%%EOF" in data[-1024:]):
                raise OSError("not a complete PDF")
        except (OSError, HTTPException) as err:
            if isinstance(err, HTTPError):
                err.close()
                if err.code in (403, 404):   # the site's answer for an edition not posted yet
                    edition -= timedelta(minutes=15)
                    continue
            failures += 1
            log(f"NBA injury report {edition:%I:%M %p}: {type(err).__name__} {err}")
            if failures >= FAILURES:
                return None
            wait(2 * failures)
            if failures > 1:                 # one retry, then an older edition beats none
                edition -= timedelta(minutes=15)
            continue
        report = dict(url=url, edition=edition, games=None)
        try:
            stamp, games = parse(read_pdf(data), rosters)
            if stamp != edition.replace(tzinfo=None):
                raise ValueError(f"the PDF says {stamp:%m/%d %I:%M %p}")
            report["games"] = games
        except Exception as err:             # pypdf raises many types on a bad file or a changed layout
            log(f"NBA injury report {edition:%I:%M %p} opened but was not read: {type(err).__name__} {err}")
        return report
    log("NBA injury report: no edition from the last two hours could be opened")
    return None


def for_games(report: dict, keys) -> dict:
    """What the agents are given: this batch's games only, as plain data."""
    return dict(source=report["url"], edition=report["edition"].isoformat(), games={
        k: {team: NOT_YET if listed is None else listed for team, listed in report["games"][k].items()}
        if k in report["games"] else "not in the report" for k in keys})


def verified(report: dict | None, key: str, at: datetime) -> bool:
    """True when a current edition holds both teams' submitted lists for this game."""
    if not report or not report["games"] or at - report["edition"] > CURRENT:
        return False
    lists = report["games"].get(key) or {}
    return all(isinstance(lists.get(team), list) for team in key.split(":")[1].split("@"))


def listed_rows(report: dict | None, key: str) -> list[dict]:
    lists = ((report or {}).get("games") or {}).get(key) or {}
    return [r for listed in lists.values() if isinstance(listed, list) for r in listed]


def status_of(report: dict | None, key: str, name: str) -> str | None:
    """The player's listed status in this game, or None when he is not listed. A name given in part
    ("Fable") counts when only one listed player has it."""
    listed = listed_rows(report, key)
    same = ([r for r in listed if person(r["player"]) == person(name)]
            or [r for r in listed if words(name) and set(words(name)) <= set(words(r["player"]))
                and not r.get("not_on_roster")])
    return same[0]["status"] if len(same) == 1 else None


def lookalike(report: dict | None, key: str, name: str) -> str | None:
    """A listed name that may be his, so the report does not settle his status: it fits nobody on its roster
    but shares a word with his (another spelling, or a surname cut short), or his name is given in part."""
    mine = set(words(name))
    return next((r["player"] for r in listed_rows(report, key) if mine and (
        r.get("not_on_roster") and mine & set(words(r["player"])) or mine <= set(words(r["player"])))), None)


def player_status(report: dict, names, keys, rosters: dict, at: datetime) -> list[dict]:
    """review_checks rows for the players the official report settles: out, available, or unlisted by
    a team that has submitted. Questionable, doubtful and probable settle nothing."""
    answers = []
    for name in names:
        for key in keys:
            listed = status_of(report, key, name)
            team = next((t for t in key.split(":")[1].split("@")
                         if person(name) in {person(p) for p in rosters.get(t, ())}), None)
            if listed == "Out":
                status = "out"
            elif listed == "Available" or (not listed and team and verified(report, key, at)
                                            and not lookalike(report, key, name)):
                status = "plays"
            else:
                continue
            answers.append(dict(player=name, status=status, source=report["url"], as_of=report["edition"].isoformat()))
    return answers
