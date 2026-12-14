"""Track B's KB boundary (nba_thesis.kb), against the real _core_kb and synthetic edge cases."""

from dataclasses import replace

import pytest

from nba_thesis.config import load_settings
from nba_thesis.kb import (KnowledgeBaseError, TrackIsolationError, extract_track_b_rules,
                           load_shared_kb)


@pytest.fixture
def settings():
    return load_settings()


def test_real_kb_loads_track_b_and_universal_only(settings):
    kb = load_shared_kb(settings)
    assert "=== TRACK B" in kb.track_b_rules and "=== UNIVERSAL" in kb.track_b_rules
    assert "TRACK A" not in kb.track_b_rules and "SANDBOX MANDATORY" not in kb.track_b_rules
    assert {d.name for d in kb.documents} == set(settings.kb_files)
    assert len(kb.fingerprint) == 12


@pytest.mark.parametrize("alias", ["./08-staking-and-bankroll.md",
                                   "../nfl_prediction_engine/05-simulation-and-calibration-toolkit.md",
                                   "sub/../08-staking-and-bankroll.md"])
def test_path_aliases_cannot_bypass_track_isolation(settings, alias):
    with pytest.raises(TrackIsolationError):
        load_shared_kb(replace(settings, kb_files=(*settings.kb_files, alias)))


def test_track_a_file_by_name_is_refused(settings):
    with pytest.raises(TrackIsolationError):
        load_shared_kb(replace(settings, kb_files=(*settings.kb_files, "08-staking-and-bankroll.md")))


def test_guardrails_file_is_required(settings):
    with pytest.raises(KnowledgeBaseError, match="07-reasoning"):
        load_shared_kb(replace(settings, kb_files=()))


def test_universal_block_is_required():
    guide = "```\n=== TRACK A: X ===\n1. a\n=== TRACK B: Y ===\n1. b\n```\n"
    with pytest.raises(KnowledgeBaseError, match="UNIVERSAL"):
        extract_track_b_rules(guide)


def test_blocks_outside_the_fence_do_not_count():
    guide = "=== TRACK B: Y ===\n1. b\n=== UNIVERSAL: Z ===\n1. u\n```\nno headers here\n```\n"
    with pytest.raises(KnowledgeBaseError, match="no fenced"):
        extract_track_b_rules(guide)


def test_extraction_keeps_order_and_drops_track_a():
    guide = ("intro\n```\npreamble\n=== TRACK A: X ===\n1. a\n=== TRACK B: Y ===\n1. b\n"
             "=== UNIVERSAL RULES ===\n1. u\n```\nafter\n")
    assert extract_track_b_rules(guide) == "=== TRACK B: Y ===\n1. b\n\n=== UNIVERSAL RULES ===\n1. u"
