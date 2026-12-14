"""Source-grounded extraction checks for every active Week 5 profile.

Fields are checked by their intended meaning against the Markdown and the reconciled
evidence, not by the converter's own conventions.
"""

from pathlib import Path
import json
import math
import re
import shutil
import sys

import pytest
from pydantic import ValidationError

import convert_profile
from convert_profile import (CONVERTER_VERSION, StaleProfileError, convert, default_inputs,
                             extract_personnel, extract_quarterback, extract_weapons_from_table,
                             load_profile_json, parse_bullet, parse_snapshot, reconcile)
from schema_validator import (PRICING_KEYS, Metric, PricingReadinessError, SnapshotMeta, TeamProfile,
                              WeaponUsage, pricing_inputs, validate_profile)

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = sorted(p for p in (ROOT / "team_profiles/2026").glob("*.md") if re.fullmatch(r"[a-z0-9-]+", p.stem))
EVIDENCE = json.loads((ROOT / "team_profiles/2026/sources/week5-refresh-evidence.json").read_text(encoding="utf-8"))
# Profiles republished by a scoped supplement (active-release.json "supplements") have a newer
# window and their own evidence file; the Week 5 snapshot assertions apply to the rest.
_RELEASE = json.loads((ROOT / "team_profiles/2026/active-release.json").read_text(encoding="utf-8"))
SUPPLEMENTED = {Path(f).stem: s for s in _RELEASE.get("supplements", []) for f in s["files"] if f.endswith(".md")}
ACTIVE_W5 = [p for p in ACTIVE if p.stem not in SUPPLEMENTED]
ACTIVE_SUPPLEMENT = [p for p in ACTIVE if p.stem in SUPPLEMENTED]
_ALLOWED_SUPPLEMENT_WARNINGS = ("value qualified as unverified/estimated", "no canonical key for this context",
                                "no Sumer QB evidence row for this passer")


def test_default_inputs_only_active_profiles():
    assert len(ACTIVE) == 32
    assert default_inputs() == ACTIVE


@pytest.mark.parametrize("path", ACTIVE_W5, ids=lambda p: p.stem)
def test_all_active_profiles_against_markdown(path):
    source = path.read_text(encoding="utf-8")
    profile = convert(path)
    assert profile.season == 2026
    assert len(profile.sections) == 6
    assert profile.personnel_groupings
    line = next(l for l in source.splitlines() if "**Personnel Groupings" in l)
    expected = {pkg: float(rate) for pkg, rate in re.findall(r"(\d{2}): \*\*([\d.]+)%\*\*", line)}
    assert {p.package: p.rate_pct for p in profile.personnel_groupings} == expected
    assert profile.personnel_play_denominator == int(re.search(r"(\d+) charted plays", line)[1])
    qb = profile.quarterback
    assert qb and qb.name and qb.qb_plays > 0
    passing = next(l for l in source.splitlines() if "**Passing Vector:**" in l)
    assert passing.split("**Passing Vector:** ", 1)[1].startswith(qb.name + ":")
    expected_epa = float(re.search(r"\*\*([-+\d.]+) EPA/QB play\*\*", passing)[1])
    assert qb.epa_per_play == expected_epa
    assert qb.adot == float(re.search(r"aDOT ([\d.]+) yd", passing)[1])
    assert qb.time_to_throw_seconds == float(re.search(r"TTT ([\d.]+) s", passing)[1])
    assert qb.completion_pct == float(re.search(r"completion ([\d.]+)%", passing)[1])
    assert qb.scramble_rate_pct == float(re.search(r"scramble ([\d.]+)%", passing)[1])
    assert "UNVERIFIED" in qb.availability
    rows = [l for l in source.splitlines() if l.startswith("| ") and not l.startswith("| Player")]
    assert len(rows) == len(profile.weapons)
    for row, w in zip(rows, profile.weapons):
        cells = [c.strip() for c in row.strip("|").split("|")]
        assert w.player == cells[0] and w.position == cells[1]
        assert w.route_share_pct is None and "route_share_pct" in w.unverified_fields  # share, not count
        routes = re.findall(r"(\d+) provider routes", cells[6])
        assert w.route_count == (int(routes[0]) if len(routes) == 1 else None)
        assert w.status_note == cells[6] and w.flags == [p.strip() for p in cells[6].split(";")]
        assert w.target_share_pct == (float(cells[2].rstrip("%")) if cells[2] != "UNVERIFIED" else None)
        assert w.explosive_receptions == (int(cells[5]) if cells[5] != "UNVERIFIED" else None)
        assert w.raw_row["Status / Role Note"] == cells[6]
    fixture = next(l for l in source.splitlines() if "**Next Opponent:**" in l)
    is_bye = path.stem in ("carolina-panthers", "kansas-city-chiefs")
    assert profile.snapshot.is_bye is is_bye
    assert profile.snapshot.bye_week == (5 if is_bye else None)
    assert profile.snapshot.week == (6 if is_bye else 5)
    assert profile.snapshot.opponent in fixture
    assert profile.snapshot.venue and profile.snapshot.venue in fixture
    assert profile.snapshot.is_home == ("vs." in fixture)
    assert profile.snapshot.neutral_site == ("neutral site" in fixture)
    assert validate_profile(profile.model_dump(mode="json")) == profile


def test_backup_metrics_and_unavailable_provider_row():
    qb = convert(ROOT / "team_profiles/2026/baltimore-ravens.md").quarterback
    assert qb.depth_chart == ["Lamar Jackson", "Tyler Huntley"]
    assert qb.backups[0].name == "Tyler Huntley"
    assert qb.backups[0].epa_per_play == 0.04
    assert qb.backups[0].qb_plays == 13
    assert qb.backups[0].completion_pct == 88.89
    assert qb.backups[0].adot == 0.44
    assert qb.backups[0].time_to_throw_seconds == 2.56
    assert qb.backups[0].scramble_rate_pct == 18.18
    qb = convert(ROOT / "team_profiles/2026/los-angeles-chargers.md").quarterback
    assert qb.backups[0].name == "T.Harris"
    assert qb.backups[0].epa_per_play is None
    assert qb.backups[0].qb_plays is None
    assert "may be a non-QB passing play" in qb.backups[0].note


def test_personnel_colons_legacy_and_unverified():
    sections = [(1, "Identity & Scheme Baselines",
                 "- **Personnel Groupings (Sample: 239 charted plays):** 11: **46.03%** | 12: **30.54%** | 13: **UNVERIFIED**")]
    groups, denominator = extract_personnel(sections)
    assert [(p.package, p.rate_pct) for p in groups] == [("11", 46.03), ("12", 30.54)]
    assert denominator == 239
    groups, _ = extract_personnel([(1, "Identity", "- Offensive scheme: 11 personnel 60% | 12 personnel **20%**")])
    assert [p.rate_pct for p in groups] == [60, 20]


def test_old_passing_vector_format():
    qb = extract_quarterback([(2, "Offensive Profile",
        "- **Passing Vector:** C.J. Stroud: EPA/QB play **-0.02** (137 QB plays), completion **60.00%**, aDOT **9.21 yd**, time to throw **2.85 s**, scramble **3.70%**.")])
    assert qb.name == "C.J. Stroud"
    assert qb.epa_per_play == -0.02
    assert qb.qb_plays == 137
    assert qb.adot == 9.21
    assert qb.time_to_throw_seconds == 2.85


def test_bye_without_future_fixture_keeps_opponent_unknown():
    meta, season = parse_snapshot("- **Next Opponent:** Week 5 (BYE)", 2026)
    assert season == 2026 and meta.is_bye and meta.bye_week == 5
    assert meta.week is None and meta.opponent is None and meta.is_home is None


@pytest.mark.parametrize("path", ACTIVE_W5, ids=lambda p: p.stem)
def test_typed_metrics_against_markdown_and_evidence(path):
    source = path.read_text(encoding="utf-8").replace("−", "-")
    profile = convert(path)
    e = EVIDENCE[path.stem]
    keys = [m.key for m in profile.metrics if m.key]
    assert len(keys) == len(set(keys))
    assert all(not m.warnings for m in profile.metrics)
    for side, prefix, suffix in (("offense", "off", ""), ("defense", "def", "_allowed")):
        for field in ("epa_play", "epa_pass", "epa_rush"):
            m = profile.metric(f"{prefix}_{field}{suffix}")
            assert m.value == float(e[side][field]["value"]) and m.rank == e[side][field]["rank"]
            assert m.status == "source_supported" and m.window == "Weeks 1–4" and m.provider == "Sumer"
            assert m.unit is None and m.kind == "epa"
            assert any(r.endswith(f"#{side}/{field}") for r in m.source_refs)
            assert any("sumersports.com" in r for r in m.source_refs)
    front = profile.metric("defensive_front")
    assert front.kind == "category" and front.value is None
    assert f"Nominal front **{front.category}**" in source
    assert profile.metric("off_pressure_allowed").window == "Weeks 1–3"
    assert profile.metric("off_pressure_allowed").provider == "Sharp"
    proe = profile.metric("proe_pct_points")
    assert proe.sample_size == e["proe_n"] and abs(proe.value - e["proe"]) < 0.005
    assert all(m.rank is None or re.fullmatch(r"(T-)?\d+/32", m.rank) for m in profile.metrics)
    assert all(not (m.unit or "").startswith("-") for m in profile.metrics)
    assert profile.snapshot.updated_at and profile.snapshot.sample_window == "2026 Regular Season Weeks 1–4"
    assert profile.snapshot.evidence_file == "sources/week5-refresh-evidence.json"
    assert profile.source_sha256 and profile.converter_version == CONVERTER_VERSION
    assert pricing_inputs(profile)["metrics"].keys() == set(PRICING_KEYS)


@pytest.mark.parametrize("path", ACTIVE, ids=lambda p: p.stem)
def test_published_json_is_bound_to_current_markdown(path):
    loaded = load_profile_json(path)
    assert loaded == convert(path)


def test_qualified_numeric_estimate_is_an_assumption_not_verified():
    b = parse_bullet("**EPA:** **0.33** (UNVERIFIED estimate)", "Offense")
    m = b.metrics[0]
    assert m.value == 0.33 and m.status == "assumed" and m.qualifier == "(UNVERIFIED estimate)"
    assert b.unverified and b.unverified[0].qualifier == "(UNVERIFIED estimate)"
    assert parse_bullet("**Rate:** **12.0%** (derived from charted plays)", "Offense").metrics[0].status == "derived"
    assert parse_bullet("**Rate:** **12.0%**", "Offense").metrics[0].status == "parsed"


def test_links_are_preserved_per_bullet():
    b = parse_bullet("**Cumulative Team Efficiency:** EPA/play **-0.09 (T-21/32)**; Weeks 1–4. "
                     "[Sumer offense](https://sumersports.com/teams/offensive/).", "Offensive Profile", 2)
    assert b.sources[0].target == "https://sumersports.com/teams/offensive/"
    m = b.metrics[0]
    assert m.key == "off_epa_play" and m.rank == "T-21/32" and m.value == -0.09
    assert m.source_refs == ["https://sumersports.com/teams/offensive/"] and m.provider == "Sumer"
    assert "Sumer offense" in b.text and "[" in b.raw


def test_grammar_rejects_bundled_tokens_instead_of_guessing():
    m = parse_bullet("**Pressure:** **37.0% (no-blitz 29.6%)**", "Offense").metrics[0]
    assert m.kind == "text" and m.value is None and m.warnings
    m = parse_bullet("**Front:** Nominal front **3-4**", "Identity", 1).metrics[0]
    assert m.kind == "category" and m.category == "3-4" and m.value is None and m.unit is None


def test_context_does_not_split_on_decimals_or_previous_values():
    b = parse_bullet("**Cumulative Defensive Allowed:** EPA/play **+0.02 (T-24/32)** | EPA/pass allowed "
                     "**+0.02 (T-21/32)**; Weeks 1–4.", "Defensive Profile", 3)
    assert [m.context for m in b.metrics] == ["EPA/play", "EPA/pass allowed"]
    b = parse_bullet("**Scheme Rates:** Sharp historical motion **63.6%** and play action **20.3%** remain "
                     "Weeks 1–3.", "Identity", 1)
    assert [m.key for m in b.metrics] == ["motion_rate", "play_action_rate"]


def test_route_share_is_never_read_as_a_route_count():
    w = extract_weapons_from_table(["| Player | Route Share | YPRR | Status / Role Note |", "|---|---|---|---|",
                                    "| Example | 80% | 1.5 | 100 provider routes; OUT |"])[0]
    assert w.route_share_pct == 80 and w.route_count == 100
    assert w.route_count_basis == "provider routes (status note)" and w.flags == ["100 provider routes", "OUT"]


@pytest.mark.parametrize("header,count_column", [
    ("| Player | Target share | Air-yard share | YPRR | Sample routes for YPRR |", "Sample routes for YPRR"),
    ("| Player | Target share | Routes | YPRR | Notes |", "Routes"),
])
def test_legacy_route_count_headers(header, count_column):
    w = extract_weapons_from_table([header, "|---|---|---|---|---|", "| Tee Higgins | 17.65% | 31 | 1.90 | 59 |"])[0]
    assert w.route_count is not None and w.route_count_basis == count_column and w.route_share_pct is None


def test_unknown_columns_and_unparsed_cells_are_flagged():
    w = extract_weapons_from_table(["| Player | Target share | Mystery |", "|---|---|---|",
                                    "| A | about 20% | x |"])[0]
    assert w.target_share_pct is None and any("unparsed" in x for x in w.warnings)
    assert any("Mystery" in x for x in w.warnings) and w.raw_row["Mystery"] == "x"


def test_reconcile_mismatch_stays_parsed():
    m = Metric(context="EPA/play", raw="-0.10", key="off_epa_play", value=-0.10)
    reconcile([m], {"offense": {"epa_play": {"value": "-0.09", "rank": "T-21/32"}}}, "evidence.json")
    assert m.status == "parsed" and m.warnings and "does not match" in m.warnings[0]


@pytest.mark.parametrize("bad", [
    dict(context="EPA", raw="NaN", value=float("nan")),
    dict(context="rank", raw="33/32", kind="rank", rank="33/32"),
    dict(context="rank", raw="0/32", kind="rank", rank="0/32"),
    dict(context="x", raw="UNVERIFIED", kind="unverified", value=1.0),
    dict(context="x", raw="140%", kind="percentage", value=140.0),
    dict(context="x", raw="4-3", kind="category", value=4.0, category="4-3"),
])
def test_schema_rejects_impossible_metrics(bad):
    with pytest.raises(ValidationError):
        Metric(**bad)


def test_schema_rejects_impossible_weapons():
    for bad in (dict(target_share_pct=120), dict(route_count=-1), dict(yprr=float("inf"))):
        with pytest.raises(ValidationError):
            WeaponUsage(player="X", **bad)


def test_extraction_record_is_permissive_but_pricing_gate_is_not():
    empty = TeamProfile(team="Example", season=2026, snapshot=SnapshotMeta())
    with pytest.raises(PricingReadinessError) as info:
        pricing_inputs(empty)
    assert any("sections 0-5" in p for p in info.value.problems)
    colts = convert(ROOT / "team_profiles/2026/indianapolis-colts.md")
    downgraded = colts.model_copy(deep=True)
    downgraded.metric("off_epa_play").status = "parsed"
    with pytest.raises(PricingReadinessError):
        pricing_inputs(downgraded)


def test_stale_json_is_refused_and_failed_conversion_moves_old_json_aside(tmp_path, monkeypatch):
    md = tmp_path / "2026" / "indianapolis-colts.md"
    md.parent.mkdir()
    shutil.copy(ROOT / "team_profiles/2026/indianapolis-colts.md", md)
    monkeypatch.setattr(sys, "argv", ["convert_profile.py", str(md)])
    assert convert_profile.main() == 0
    assert load_profile_json(md).source_sha256
    md.write_text(md.read_text(encoding="utf-8").replace("Weeks 1–4 (Record", "Weeks 1–4  (Record"), encoding="utf-8")
    with pytest.raises(StaleProfileError):
        load_profile_json(md)
    broken = tmp_path / "undated" / "x.md"  # no season in the header or the folder name
    broken.parent.mkdir()
    broken.write_text("## Broken\n", encoding="utf-8")
    (broken.parent / "x.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["convert_profile.py", str(broken)])
    assert convert_profile.main() == 1
    assert not (broken.parent / "x.json").exists() and (broken.parent / "x.json.stale").exists()


def test_legacy_quarterback_profile():
    qb = extract_quarterback([(4, "Key Personnel & Star Baselines",
        "- **Quarterback Profile:** Daniel Jones first, Riley Leonard second; **-0.21 QB EPA/play**; **151 QB plays**; **63.64% completion**; **3.45% scramble rate**.")])
    assert qb.name == "Daniel Jones"
    assert qb.depth_chart == ["Daniel Jones", "Riley Leonard"]
    assert qb.epa_per_play == -0.21


@pytest.mark.parametrize("path", ACTIVE_SUPPLEMENT, ids=lambda p: p.stem)
def test_supplement_profiles_against_markdown_and_evidence(path):
    """Scoped refreshes keep the six-section contract, bind to their own evidence and stay pricing-ready."""
    source = path.read_text(encoding="utf-8")
    profile = convert(path)
    evidence_file = profile.snapshot.evidence_file
    assert evidence_file and evidence_file != "sources/week5-refresh-evidence.json"
    e = json.loads((ROOT / "team_profiles/2026" / evidence_file).read_text(encoding="utf-8"))[path.stem]
    assert profile.season == 2026 and len(profile.sections) == 6
    line = next(l for l in source.splitlines() if "**Personnel Groupings" in l)
    expected = {pkg: float(rate) for pkg, rate in re.findall(r"(\d{2}): \*\*([\d.]+)%\*\*", line)}
    assert {p.package: p.rate_pct for p in profile.personnel_groupings} == expected
    qb = profile.quarterback
    passing = next(l for l in source.splitlines() if "**Passing Vector:**" in l)
    assert qb and passing.split("**Passing Vector:** ", 1)[1].startswith(qb.name + ":")
    assert qb.epa_per_play == float(re.search(r"\*\*([-+\d.]+) EPA/QB play\*\*", passing)[1])
    assert qb.completion_pct == float(re.search(r"completion ([\d.]+)%", passing)[1])
    assert "UNVERIFIED" in qb.availability
    rows = [l for l in source.splitlines() if l.startswith("| ") and not l.startswith("| Player")]
    assert len(rows) == len(profile.weapons)
    for row, w in zip(rows, profile.weapons):
        cells = [c.strip() for c in row.strip("|").split("|")]
        assert w.player == cells[0] and w.target_share_pct == float(cells[2].rstrip("%"))
        assert w.route_share_pct is None and w.explosive_receptions == int(cells[5])
    fixture = next(l for l in source.splitlines() if "**Next Opponent:**" in l)
    assert profile.snapshot.week == 6 and profile.snapshot.sample_window == "2026 Regular Season Weeks 1–5"
    assert profile.snapshot.opponent in fixture and profile.snapshot.is_home == ("vs." in fixture)
    for m in profile.metrics:
        assert all(w.startswith(_ALLOWED_SUPPLEMENT_WARNINGS) for w in m.warnings), (m.key, m.warnings)
    for side, prefix, suffix in (("offense", "off", ""), ("defense", "def", "_allowed")):
        for field in ("epa_play", "epa_pass", "epa_rush"):
            m = profile.metric(f"{prefix}_{field}{suffix}")
            assert m.value == float(e[side][field]["value"]) and m.rank == e[side][field]["rank"]
            assert m.status == "source_supported" and m.provider == "Sumer"
    assert pricing_inputs(profile)["metrics"].keys() == set(PRICING_KEYS)
