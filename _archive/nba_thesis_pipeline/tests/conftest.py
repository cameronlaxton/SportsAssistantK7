"""Shared fixtures: the example paste file, a real BOS generator packet, and a small NYK one."""

import tomllib
from datetime import datetime
from pathlib import Path

import pytest

import nba_team_profile_generator as gen
from nba_thesis.config import load_settings

ENGINE = Path(__file__).resolve().parents[1]
EXAMPLE_PASTE = ENGINE / "config" / "paste_example.toml"
BOS_FIXTURE = Path(__file__).parent / "fixtures" / "bos_2026-27_preseason"
NOW = datetime.fromisoformat("2026-10-27T16:00:00-04:00")


@pytest.fixture
def now():
    return NOW


@pytest.fixture
def settings():
    return load_settings()


@pytest.fixture
def paste_data():
    return tomllib.loads(EXAMPLE_PASTE.read_text(encoding="utf-8"))


@pytest.fixture
def bos_packet():
    packet = gen.build_packet(gen.load_raw(BOS_FIXTURE))
    packet["source_run"] = "BOS_2026-27_20261006-120358"
    return packet


@pytest.fixture
def nyk_packet():
    return {
        "team": {"id": 2, "abbreviation": "NYK", "full_name": "New York Knicks"},
        "requested_season": "2026-27", "stats_season": "2025-26", "baseline_season": None,
        "history_season": "2025-26", "roster_season": "2026-27", "roster_available": True,
        "fallback_reason": "no 2026-27 regular-season games found for any team at 2026-10-27T10:00:00-04:00",
        "fetched_at": "2026-10-27T10:00:00-04:00", "source_run": "NYK_run",
        "record": {"gp": 82, "w": 50, "l": 32},
        "metrics": [{"key": "PACE", "label": "Pace (possessions/48)", "unit": "num", "kind": "style",
                     "value": 99.0, "rank": 5, "tied": False, "of": 30},
                    {"key": "EFG_PCT", "label": "eFG%", "unit": "pct", "kind": "quality",
                     "value": 0.541, "rank": 12, "tied": False, "of": 30}],
        "playtypes": {"offensive": [], "defensive": []},
        "players": [{"name": "Example Player", "team": "NYK", "gp": 70, "mpg": 34.0, "ppg": 25.0,
                     "fg3a": 7.0, "usg_pct": 0.3, "ts_pct": 0.6, "top_minutes": True,
                     "on_current_roster": True}],
        "roster": [{"name": "Example Player", "num": "11", "pos": "G", "height": "6-2", "age": 30.0,
                    "exp": "8", "with_team": True, "history": None}],
        "coaches": [{"name": "Example Coach", "role": "Head Coach"}],
    }
