"""Packet assembly: numbering, provenance, staleness, availability, and market blinding."""

from datetime import timedelta

import pytest

from nba_thesis.ingest.paste import load_paste
from nba_thesis.packet import build_packet, mentions_market
from nba_thesis.schemas.common import Availability, FactKind, Tier

from conftest import EXAMPLE_PASTE


@pytest.fixture
def build(bos_packet, nyk_packet, settings, now):
    def _build(at=now, profiles=None):
        paste = load_paste(EXAMPLE_PASTE, at)
        return build_packet(paste, {"BOS": bos_packet, "NYK": nyk_packet}, settings, at, profiles)
    return _build


def texts(packet, **filters):
    return [f.text for f in packet.facts if all(getattr(f, k) == v for k, v in filters.items())]


def test_facts_are_numbered_and_market_is_withheld(build):
    packet = build()
    assert [f.id for f in packet.facts] == [f"F{i}" for i in range(1, len(packet.facts) + 1)]
    market_ids = {f.id for f in packet.facts if f.kind is FactKind.MARKET}
    assert set(packet.market) == market_ids and len(market_ids) == 3
    assert market_ids.isdisjoint(f.id for f in packet.blind_facts())
    assert all(f.stale is False for f in packet.facts if f.kind is FactKind.MARKET)


def test_real_bos_stats_become_facts(build):
    packet = build()
    tatum = texts(packet, kind=FactKind.STAT, player="Jayson Tatum")
    assert any("16 GP" in t and "21.8 PPG" in t for t in tatum)
    assert any("statistics are from 2025-26" in t for t in texts(packet, team="BOS", kind=FactKind.NOTE))
    george = [f for f in packet.facts if f.player == "Paul George"]
    assert george and george[0].team == "PHI" and "all teams" in george[0].data_window
    assert any(t.startswith("BOS 2026-27 roster:") for t in texts(packet, team="BOS"))
    # The fixture run was fetched on 2026-10-06, so its stats are stale on 2026-10-27.
    assert all(f.stale for f in packet.facts if f.team == "BOS" and f.kind is FactKind.STAT)


def test_availability_follows_a_fresh_report(build):
    packet = build()
    assert packet.availability("BOS", "Jayson Tatum") is Availability.QUESTIONABLE
    assert packet.availability("NYK", "Example Player") is Availability.OUT
    assert packet.availability("BOS", "Derrick White") is Availability.AVAILABLE  # not listed
    tatum = next(e for e in packet.injuries.values() if e.player == "Jayson Tatum")
    assert tatum.minutes_restriction == "about 28 minutes"


def test_stale_report_makes_unlisted_players_unknown(build, now, settings):
    late = now + timedelta(hours=settings.injury_report_max_age_hours, minutes=1)
    packet = build(at=late)
    assert packet.availability("BOS", "Derrick White") is Availability.UNKNOWN
    assert any("injury report is older" in w for w in packet.warnings)
    assert all(f.stale for f in packet.facts if f.kind is FactKind.INJURY)


def test_profiles_are_unverified_and_market_text_is_blinded(build, tmp_path):
    profile = tmp_path / "boston-celtics.md"
    profile.write_text(
        "# Boston Celtics — Tactical Identity (2026-27)\n"
        "_Data: 2025-26 regular season; nba_api baseline stats fetched 2026-10-26; source run BOS_x._\n\n"
        "## Offensive Philosophy\nSlowest pace in the league.\n\n"
        "## Defensive Scheme\nThe spread moved two points after the trade.\n\n"
        "## Key Rotation\nWhite and Pritchard.\n\n## Exploitable Weaknesses\nFree-throw rate.\n",
        encoding="utf-8")
    packet = build(profiles={"BOS": profile})
    prof = [f for f in packet.facts if f.kind is FactKind.PROFILE]
    assert len(prof) == 4 and all(f.tier is Tier.UNVERIFIED for f in prof)
    assert "source run BOS_x" in prof[0].source
    scheme = next(f for f in prof if "Defensive Scheme" in f.text)
    assert not scheme.blind_safe and scheme not in packet.blind_facts()
    assert any(f"{scheme.id} kept out of the blind stages" in w for w in packet.warnings)
    assert not any(f.stale for f in prof)
    assert any("NYK: no saved profile" in w for w in packet.warnings)


def test_notes_carry_their_tier(build):
    note = next(f for f in build().facts if f.kind is FactKind.NOTE and f.team == "BOS"
                and "lineup" in f.text)
    assert note.tier is Tier.UNVERIFIED and note.blind_safe


def test_digest_is_stable(build):
    assert build().digest == build().digest


@pytest.mark.parametrize("text, flagged", [
    ("The spread moved two points", True),
    ("priced at -110 on both sides", True),
    ("BOS are 3-point underdogs", True),
    ("the game total dropped", True),
    ("starting lineup unchanged", False),
    ("a big front line", False),
    ("plus-minus of +7.7", False),
    ("ranked 30th in pace", False),
])
def test_market_term_flag(text, flagged):
    assert mentions_market(text) is flagged
