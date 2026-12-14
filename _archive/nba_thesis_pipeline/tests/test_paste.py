"""The per-game paste file: format, timezones, future times, team codes, market quotes."""

import copy

import pytest

from nba_thesis.ingest.paste import PasteError, load_paste, parse_paste
from nba_thesis.schemas.common import Availability
from nba_thesis.schemas.packet import MarketType

from conftest import EXAMPLE_PASTE


def test_example_file_parses(now):
    paste = load_paste(EXAMPLE_PASTE, now)
    assert paste.label == "2026-10-27 BOS@NYK"
    assert paste.injuries.players[0].status is Availability.QUESTIONABLE
    keys = paste.market_keys()
    assert [k.market for k in keys] == [MarketType.SPREAD, MarketType.TOTAL, MarketType.PLAYER_PROP]
    assert keys[2].book == "OtherBook" and keys[2].quote_time.hour == 15 and keys[2].quote_time.minute == 20
    assert keys[0].book == "ExampleBook" and keys[0].quote_time == paste.market.as_of


def test_timestamp_without_offset_is_rejected(paste_data, now):
    data = copy.deepcopy(paste_data)
    data["injuries"]["as_of"] = data["injuries"]["as_of"].replace(tzinfo=None)
    with pytest.raises(PasteError, match="injuries.as_of"):
        parse_paste(data, now)


def test_future_timestamp_is_rejected(paste_data, now):
    with pytest.raises(PasteError, match="future"):
        parse_paste(paste_data, now.replace(hour=12))  # before the 13:30 report and 15:05 quotes


def test_team_codes_must_belong_to_the_game(paste_data, now):
    data = copy.deepcopy(paste_data)
    data["injuries"]["players"][0]["team"] = "LAL"
    with pytest.raises(PasteError, match="LAL"):
        parse_paste(data, now)


def test_malformed_quote_names_the_line(paste_data, now):
    data = copy.deepcopy(paste_data)
    data["market"]["lines"][1]["subject"] = "BOS"  # a total must have subject "game"
    with pytest.raises(PasteError, match=r"market line 2 .*subject 'game'"):
        parse_paste(data, now)


def test_unknown_status_and_extra_keys_are_rejected(paste_data, now):
    data = copy.deepcopy(paste_data)
    data["injuries"]["players"][0]["status"] = "game-time decision"
    with pytest.raises(PasteError, match="status"):
        parse_paste(data, now)
    data = copy.deepcopy(paste_data)
    data["market"]["lines"][0]["odds"] = -110
    with pytest.raises(PasteError, match="odds"):
        parse_paste(data, now)
