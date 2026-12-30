"""Fictional report text in the official PDF's own order: one word per line once extracted."""
from datetime import datetime, timedelta
from email.message import Message
from io import BytesIO
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

import pytest

import nba_injury_report as n

AT = datetime(2026, 1, 10, 18, 7, 30, tzinfo=ZoneInfo("America/New_York"))
HEAD = "Injury Report: 01/10/26 06:00 PM Page 1 of 2 Game Date Game Time Matchup Team Player Name Current Status Reason "
TEXT = HEAD + """01/10/2026 07:00 (ET) NOP@DET New Orleans Pelicans Fable, Sam Out Injury/Illness - Illness
Story Jr., Al Questionable Injury/Illness - Right Knee Injury Management Detroit Pistons Two Words, Dan Out Rest
da Tale, Tom Probable Injury/Illness - Left Ankle Sprain 07:30 (ET) WAS@TOR Washington Wizards Myth, Ty Out G League
- Two- Way Injury Report: 01/10/26 06:00 PM Page 2 of 2 Legend, Bo Doubtful Personal Reasons Yarn, Cy Available -
Toronto Raptors NOT YET SUBMITTED 01/11/2026 09:00 (ET) NYK@PHX New York Knicks NOT YET SUBMITTED Phoenix Suns
NOT YET SUBMITTED"""
ROSTERS = {"DET": {"Dan Two Words", "Tom da Tale", "Idle Hand"}, "NOP": {"Sam Fable"}, "TOR": {"Late Filer"}}
DET, TOR, PHX = "2026-01-10:NOP@DET", "2026-01-10:WAS@TOR", "2026-01-11:NYK@PHX"


def flat(text=TEXT):
    return " ".join(text.split())


def report(**changes):
    stamp, games = n.parse(flat(), ROSTERS)
    return dict(dict(url="https://example.invalid/r.pdf", edition=stamp.replace(tzinfo=AT.tzinfo), games=games), **changes)


def test_parse_reads_teams_players_and_wrapped_pages():
    stamp, games = n.parse(flat(), ROSTERS)
    assert stamp == datetime(2026, 1, 10, 18, 0) and list(games) == [DET, TOR, PHX]
    assert [(r["player"], r["status"]) for r in games[DET]["NOP"]] == [("Sam Fable", "Out"), ("Al Story Jr.", "Questionable")]
    assert games[DET]["DET"] == [dict(player="Dan Two Words", status="Out", reason="Rest"),
                                 dict(player="Tom da Tale", status="Probable", reason="Injury/Illness - Left Ankle Sprain")]
    # Washington runs on to page 2 without its name being repeated.
    assert [r["player"] for r in games[TOR]["WAS"]] == ["Ty Myth", "Bo Legend", "Cy Yarn"]
    assert games[TOR]["TOR"] is None and games[PHX] == {"NYK": None, "PHX": None}


def test_a_row_that_cannot_be_split_never_makes_a_player_look_unlisted():
    _, games = n.parse(flat().replace("Two Words, Dan Out", "Mononym Out"), ROSTERS)
    assert isinstance(games[DET]["DET"], str) and "Mononym" in games[DET]["DET"]
    odd = report(games=games)
    assert not n.verified(odd, DET, AT) and n.player_status(odd, ["Idle Hand"], [DET], ROSTERS, AT) == []
    with pytest.raises(ValueError):
        n.parse("some other PDF")
    with pytest.raises(ValueError):
        n.parse(HEAD)


@pytest.mark.parametrize("listed,roster,status", [
    ("Cobbler Jr., Christopher", "Chris Cobbler Jr.", "out"),       # longer first name
    ("Lin, Marlow", "Lin Marlow", "out"),                           # family name first on the roster
    ("Cobbler, Sam", "Chris Cobbler", None),                        # a stranger with his surname: settles nothing
    ("Other, Sam", "Chris Cobbler", "plays"),
])
def test_names_spelled_differently_never_read_as_unlisted(listed, roster, status):
    text = flat().replace("Two Words, Dan", listed)
    rosters = dict(ROSTERS, DET={roster, "Tom da Tale"})
    games = n.parse(text, rosters)[1]
    found = n.player_status(report(games=games), [roster], [DET], rosters, AT)
    assert [r["status"] for r in found] == ([status] if status else [])
    assert (n.status_of(report(games=games), DET, roster) == "Out") == (status == "out")


def test_a_surname_cut_short_by_a_stale_roster_is_flagged():
    text = flat().replace("Detroit Pistons Two Words", "Detroit Pistons First, Al Out Rest Two Words")
    games = n.parse(text, dict(ROSTERS, DET={"Tom da Tale", "Idle Hand"}))[1]
    stale = report(games=games)
    assert n.verified(stale, DET, AT) and n.status_of(stale, DET, "Dan Two Words") is None
    assert n.lookalike(stale, DET, "Dan Two Words") == "Dan Words" and n.lookalike(stale, DET, "Idle Hand") is None


def test_a_name_given_in_part_still_finds_its_row():
    r = report()
    assert n.status_of(r, DET, "Fable") == "Out"
    assert n.status_of(r, DET, "Story") is None and n.lookalike(r, DET, "Story") == "Al Story Jr."     # not on the roster
    assert n.status_of(r, DET, "Idle Hand") is None and n.lookalike(r, DET, "Idle Hand") is None
    r["games"][DET]["DET"].append(dict(player="Bo Fable", status="Out", reason=""))
    assert n.status_of(r, DET, "Fable") is None and n.lookalike(r, DET, "Fable") == "Sam Fable"
    assert n.status_of(r, DET, "Bo Fable") == "Out"


def test_roster_name_needs_one_match():
    assert n.roster_name("Chris Twin", {"Christopher Twin", "Christian Twin"}) is None
    assert n.roster_name("Chris Twin", {"Chris Twin", "Christian Twin"}) == "Chris Twin"
    assert n.roster_name("Mononym", {"Mononym", "Other Name"}) == "Mononym" and n.roster_name("X Y", ()) is None


def test_dashes_do_not_stick_to_names():
    text = flat().replace("Yarn, Cy Available -", "Yarn, Cy Available - Knot- Bow, Eli Out Rest")
    listed = n.parse(text, dict(ROSTERS, WAS={"Eli Knot-Bow", "Cy Yarn"}))[1][TOR]["WAS"]
    assert listed[0]["reason"] == "G League - Two-Way" and listed[2]["reason"] == "" and listed[3]["player"] == "Eli Knot-Bow"


def test_verified_needs_both_teams_and_a_current_edition():
    r = report()
    assert n.verified(r, DET, AT) and not n.verified(r, TOR, AT) and not n.verified(r, "2026-01-10:AAA@BBB", AT)
    assert not n.verified(r, DET, AT + timedelta(minutes=60)) and not n.verified(None, DET, AT)
    assert not n.verified(report(games=None), DET, AT)


def test_player_status_settles_only_what_the_report_settles():
    names = ["Sam Fable", "Al Story", "Idle Hand", "Cy Yarn", "Late Filer", "Nobody Known"]
    found = {r["player"]: r["status"] for r in n.player_status(report(), names, [DET, TOR], ROSTERS, AT)}
    assert found == {"Sam Fable": "out", "Idle Hand": "plays", "Cy Yarn": "plays"}


def test_for_games_hands_on_only_this_batch():
    given = n.for_games(report(), [TOR, "2026-01-10:AAA@BBB"])
    assert set(given["games"]) == {TOR, "2026-01-10:AAA@BBB"}
    assert given["games"][TOR]["TOR"] == n.NOT_YET and given["games"]["2026-01-10:AAA@BBB"] == "not in the report"


def site(monkeypatch, answers):
    """Answer each request in turn: an HTTP code, an exception, or bytes."""
    asked, answers = [], list(answers)
    def urlopen(request, timeout):
        asked.append(request.full_url[-11:-4])
        answer = answers.pop(0)
        if isinstance(answer, int):
            raise HTTPError(request.full_url, answer, "no", Message(), BytesIO(b""))
        if isinstance(answer, Exception):
            raise answer
        return BytesIO(answer)
    monkeypatch.setattr(n, "urlopen", urlopen)
    return asked


PDF = b"%PDF-1.7 fixture %%EOF"


@pytest.mark.parametrize("answers,asked", [
    ([PDF], ["6_00PM"]),
    ([403, PDF], ["6_00PM", "5_45PM"]),                       # not posted yet: straight to the edition before
    ([404, PDF], ["6_00PM", "5_45PM"]),
    ([TimeoutError(), PDF], ["6_00PM", "6_00PM"]),            # one retry
    ([TimeoutError(), b"<html>", PDF], ["6_00PM", "6_00PM", "5_45PM"]),
])
def test_latest_finds_the_newest_edition_that_opens(monkeypatch, answers, asked):
    seen = site(monkeypatch, answers)
    monkeypatch.setattr(n, "read_pdf", lambda data: flat().replace("06:00 PM", asked[-1][0] + ":" + asked[-1][2:4] + " PM")
                        .replace("26 5:", "26 05:").replace("26 6:", "26 06:"))
    found = n.latest(AT, ROSTERS)
    assert [a[-6:] for a in seen] == asked and found["games"][TOR]["TOR"] is None
    assert found["edition"].strftime("%I_%M%p").endswith(asked[-1]) and asked[-1] in found["url"]


def test_latest_gives_up_quietly(monkeypatch):
    seen, said, waits = site(monkeypatch, [TimeoutError()] * 9), [], []
    assert n.latest(AT, wait=waits.append, log=said.append) is None
    assert len(seen) == len(said) == n.FAILURES and sum(waits) <= 10
    assert len(site(monkeypatch, [])) == 0
    seen = site(monkeypatch, [403] * 20)
    assert n.latest(AT) is None and len(seen) == n.EDITIONS
    seen = site(monkeypatch, [403] * 20)
    assert n.latest(AT.replace(hour=0, minute=20)) is None and len(seen) == 2      # never yesterday's report


@pytest.mark.parametrize("text", [ImportError("No module named 'pypdf'"), "changed layout", flat().replace("06:00 PM", "05:00 PM")])
def test_an_unreadable_pdf_leaves_the_link(monkeypatch, text):
    site(monkeypatch, [PDF])
    def read(data):
        if isinstance(text, Exception):
            raise text
        return text
    monkeypatch.setattr(n, "read_pdf", read)
    said = []
    found = n.latest(AT, log=said.append)
    assert found["games"] is None and found["url"].endswith("2026-01-10_06_00PM.pdf") and "not read" in said[0]


def test_read_pdf_joins_words_across_lines_and_pages():
    pytest.importorskip("pypdf")
    def page(words):
        return ("BT /F1 9 Tf 40 700 Td " + " ".join(f"({w}) Tj 0 -12 Td" for w in words) + " ET").encode()
    streams = [page(["Injury", "Report:"]), page(["Page", "2"])]
    objects = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R 4 0 R]/Count 2>>"]
    objects += [b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Contents %d 0 R/Resources<</Font<</F1 7 0 R>>>>>>" % c
                for c in (5, 6)]
    objects += [b"<</Length %d>>stream\n%s\nendstream" % (len(s), s) for s in streams]
    objects += [b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    data, offsets = b"%PDF-1.4\n", []
    for i, body in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj%s endobj\n" % (i, body)
    xref = len(data)
    data += b"xref\n0 8\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    data += b"trailer<</Size 8/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xref
    assert n.read_pdf(data) == "Injury Report: Page 2"
