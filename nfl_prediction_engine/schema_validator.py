"""
schema_validator.py — pydantic model for the NFL team-profile JSON.

This is the canonical shape that `convert_profile.py` emits and validates against.
It mirrors the six-section markdown standard (sections 0–5) documented in
`team_profiles/README.md`:

    0. Weekly Matchup & Falsifier Audit
    1. Identity & Scheme Baselines
    2. Offensive Profile (Efficiency & Vectors)
    3. Defensive Profile (Efficiency & Funnels)
    4. Key Personnel & Star Baselines
    5. Matchup Matrix & Betting Indicators

Two levels of strictness:

* `TeamProfile` is the permissive EXTRACTION record. It keeps everything the
  converter found, including warnings and raw text, and only rejects values that
  are impossible (NaN, a rank of 33/32, a negative route count).
* `pricing_inputs()` is the PRICING gate. It demands a complete, current,
  source-supported profile and returns typed inputs with their provenance, or
  raises `PricingReadinessError` listing what is missing.

Typography is not verification. Bold text in the Markdown marks a value; it does
not establish that the value matches its source. A metric's `status` says what is
actually known about it:

    parsed            extracted from the Markdown; not checked against a source
    source_supported  matched to the reconciled machine-readable evidence record
    derived           the profile itself labels the value as derived/computed
    assumed           a numeric estimate or assumption, kept explicitly typed
    unverified        the profile marks the field UNVERIFIED; no value is carried

`UNVERIFIED` never means zero — it means "not retrieved".

Requires: pydantic v2 (``pip install "pydantic>=2"``).
"""

from __future__ import annotations

import json
import math
import re
import sys
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# Kinds a bold token can resolve to.
METRIC_KINDS = (
    "percentage",  # e.g. 75.47%
    "rank",        # e.g. 27/32 on its own
    "epa",         # e.g. -0.26 EPA/play
    "count",       # e.g. 34 QB plays, 19 carries
    "number",      # any other numeric value
    "category",    # a label that looks numeric but is not a quantity, e.g. a 4-3 front
    "unverified",  # the UNVERIFIED marker (value is None)
    "text",        # a bold token that did not parse cleanly; see warnings
)
METRIC_STATUSES = ("parsed", "source_supported", "derived", "assumed", "unverified")

_RANK_RE = re.compile(r"^(T-)?(\d+)/(\d+)$")


def _check_rank(v: Optional[str]) -> Optional[str]:
    if v is None:
        return v
    m = _RANK_RE.match(v)
    if not m or not 1 <= int(m.group(2)) <= int(m.group(3)):
        raise ValueError(f"rank must look like 'N/M' or 'T-N/M' with 1 <= N <= M, got {v!r}")
    return v


def _finite_or_none(v: Optional[float], name: str) -> Optional[float]:
    if v is not None and not math.isfinite(v):
        raise ValueError(f"{name} must be finite, got {v!r}")
    return v


class SourceLink(BaseModel):
    """A Markdown link preserved from the profile: label and target (URL or local path)."""

    model_config = ConfigDict(extra="forbid")

    label: str
    target: str


class Metric(BaseModel):
    """A single bolded value pulled from a profile bullet.

    ``context`` is the clause immediately preceding the value in the source, and
    ``key`` its canonical metric name (``off_epa_pass``, ``blitz_rate`` ...) when the
    section/label/context grammar recognises it. ``raw`` preserves the original bold
    token verbatim; ``qualifier`` the parenthetical that followed it.
    """

    model_config = ConfigDict(extra="forbid")

    context: str
    raw: str
    key: Optional[str] = None
    value: Optional[float] = None
    unit: Optional[str] = None
    kind: str = "number"
    rank: Optional[str] = None
    category: Optional[str] = None
    status: str = "parsed"
    qualifier: Optional[str] = None
    window: Optional[str] = None
    provider: Optional[str] = None
    sample_size: Optional[int] = None
    sample_unit: Optional[str] = None
    source_refs: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)

    @field_validator("kind")
    @classmethod
    def _known_kind(cls, v: str) -> str:
        if v not in METRIC_KINDS:
            raise ValueError(f"kind must be one of {METRIC_KINDS}, got {v!r}")
        return v

    @field_validator("status")
    @classmethod
    def _known_status(cls, v: str) -> str:
        if v not in METRIC_STATUSES:
            raise ValueError(f"status must be one of {METRIC_STATUSES}, got {v!r}")
        return v

    @field_validator("rank")
    @classmethod
    def _rank_shape(cls, v: Optional[str]) -> Optional[str]:
        return _check_rank(v)

    @field_validator("value")
    @classmethod
    def _finite_value(cls, v: Optional[float]) -> Optional[float]:
        return _finite_or_none(v, "value")

    @field_validator("sample_size")
    @classmethod
    def _sample(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("sample_size must be nonnegative")
        return v

    @model_validator(mode="after")
    def _consistency(self) -> "Metric":
        if self.kind == "unverified" or self.status == "unverified":
            if self.value is not None:
                raise ValueError("an unverified metric must not carry a numeric value")
            self.kind, self.status = "unverified", "unverified"
        if self.kind == "rank" and self.rank is None:
            raise ValueError("kind='rank' requires a rank string")
        if self.kind == "rank":
            self.value = None
        if self.kind == "category" and (self.category is None or self.value is not None):
            raise ValueError("kind='category' carries a category label and no numeric value")
        if self.kind == "percentage" and self.value is not None and not -100 <= self.value <= 100:
            raise ValueError(f"percentage out of range: {self.value}")
        return self


class UnverifiedTag(BaseModel):
    """A field the source explicitly marked UNVERIFIED (not retrieved / unresolved)."""

    model_config = ConfigDict(extra="forbid")

    section: str
    field: str
    qualifier: Optional[str] = None  # e.g. "for pricing", "estimate"
    raw: str


class PersonnelGrouping(BaseModel):
    """An offensive personnel package usage rate, e.g. 11 personnel at 75.47%."""

    model_config = ConfigDict(extra="forbid")

    package: str  # "11", "12", "13", "12*", ...
    rate_pct: float

    @field_validator("rate_pct")
    @classmethod
    def _sane_rate(cls, v: float) -> float:
        if not math.isfinite(v) or not -0.001 <= v <= 100.001:
            raise ValueError(f"personnel rate must be a percentage in [0, 100], got {v}")
        return v


class WeaponUsage(BaseModel):
    """A pass-catcher / back usage row from the section-4 table (or inline list).

    Route share (a percentage of team dropbacks) and route count (a number of routes)
    are different quantities and never share a field. ``route_count_basis`` names
    where a count came from (a table column or a provider-route note).
    """

    model_config = ConfigDict(extra="forbid")

    player: str
    position: Optional[str] = None
    target_share_pct: Optional[float] = None
    air_yard_share_pct: Optional[float] = None
    route_share_pct: Optional[float] = None
    route_count: Optional[int] = None
    route_count_basis: Optional[str] = None
    yprr: Optional[float] = None
    explosive_receptions: Optional[int] = None
    receiving_yards: Optional[float] = None
    status_note: Optional[str] = None
    flags: List[str] = Field(default_factory=list)
    unverified_fields: List[str] = Field(default_factory=list)
    cell_notes: Dict[str, str] = Field(default_factory=dict)
    raw_row: Dict[str, str] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _bounds(self) -> "WeaponUsage":
        for name in ("target_share_pct", "route_share_pct"):
            v = _finite_or_none(getattr(self, name), name)
            if v is not None and not 0 <= v <= 100:
                raise ValueError(f"{name} must be in [0, 100], got {v}")
        v = _finite_or_none(self.air_yard_share_pct, "air_yard_share_pct")
        if v is not None and not -100 <= v <= 100:
            raise ValueError(f"air_yard_share_pct out of range: {v}")
        _finite_or_none(self.yprr, "yprr")
        _finite_or_none(self.receiving_yards, "receiving_yards")
        for name in ("route_count", "explosive_receptions"):
            if getattr(self, name) is not None and getattr(self, name) < 0:
                raise ValueError(f"{name} must be nonnegative")
        return self


class QBPassingMetrics(BaseModel):
    """Historical passer metrics; listing order does not confirm the next starter."""

    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = None
    epa_per_play: Optional[float] = None
    qb_plays: Optional[int] = None
    scramble_rate_pct: Optional[float] = None
    completion_pct: Optional[float] = None
    adot: Optional[float] = None
    time_to_throw_seconds: Optional[float] = None
    note: Optional[str] = None

    @model_validator(mode="after")
    def _bounds(self) -> "QBPassingMetrics":
        for name in ("epa_per_play", "adot"):
            _finite_or_none(getattr(self, name), name)
        for name in ("scramble_rate_pct", "completion_pct"):
            v = _finite_or_none(getattr(self, name), name)
            if v is not None and not 0 <= v <= 100:
                raise ValueError(f"{name} must be in [0, 100], got {v}")
        if self.qb_plays is not None and self.qb_plays < 0:
            raise ValueError("qb_plays must be nonnegative")
        ttt = _finite_or_none(self.time_to_throw_seconds, "time_to_throw_seconds")
        if ttt is not None and ttt <= 0:
            raise ValueError("time_to_throw_seconds must be positive")
        return self


class QBProfile(QBPassingMetrics):
    """Leading historical passer, additional passing rows and availability prose."""

    depth_chart: List[str] = Field(default_factory=list)
    backups: List[QBPassingMetrics] = Field(default_factory=list)
    availability: Optional[str] = None


class Bullet(BaseModel):
    """One ``- **Label:** body`` bullet, with its extracted metrics and links."""

    model_config = ConfigDict(extra="forbid")

    label: str
    text: str
    raw: str = ""
    sources: List[SourceLink] = Field(default_factory=list)
    metrics: List[Metric] = Field(default_factory=list)
    unverified: List[UnverifiedTag] = Field(default_factory=list)


class ProfileSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    number: Optional[int] = None
    title: str
    bullets: List[Bullet] = Field(default_factory=list)


class SnapshotMeta(BaseModel):
    """Provenance from the header of the profile — when, over what window, against whom."""

    model_config = ConfigDict(extra="forbid")

    snapshot_line: Optional[str] = None
    updated_at: Optional[str] = None          # ISO-8601 UTC, from "Updated YYYY-MM-DD HH:MM UTC"
    sample_window: Optional[str] = None       # e.g. "2026 Regular Season Weeks 1–4"
    measurement_line: Optional[str] = None
    provider_timestamps_line: Optional[str] = None
    week: Optional[int] = None
    opponent: Optional[str] = None
    sample: Optional[str] = None
    next_opponent_line: Optional[str] = None
    venue: Optional[str] = None
    is_home: Optional[bool] = None
    neutral_site: bool = False
    is_bye: bool = False
    bye_week: Optional[int] = None
    header_sources: List[SourceLink] = Field(default_factory=list)
    evidence_file: Optional[str] = None       # machine-readable evidence the profile links to


class TeamProfile(BaseModel):
    """Full extraction record for one team (permissive; see pricing_inputs())."""

    model_config = ConfigDict(extra="forbid")

    team: str
    season: int
    source_file: Optional[str] = None
    source_sha256: Optional[str] = None       # hash of the Markdown this JSON was built from
    converter_version: Optional[str] = None
    snapshot: SnapshotMeta

    personnel_groupings: List[PersonnelGrouping] = Field(default_factory=list)
    personnel_play_denominator: Optional[int] = None
    weapons: List[WeaponUsage] = Field(default_factory=list)
    quarterback: Optional[QBProfile] = None

    sections: List[ProfileSection] = Field(default_factory=list)
    metrics: List[Metric] = Field(default_factory=list)
    unverified: List[UnverifiedTag] = Field(default_factory=list)
    counts: Dict[str, int] = Field(default_factory=dict)

    @field_validator("season")
    @classmethod
    def _plausible_season(cls, v: int) -> int:
        if not 1990 <= v <= 2100:
            raise ValueError(f"season out of range: {v}")
        return v

    def metric(self, key: str) -> Optional[Metric]:
        """The unique metric with this canonical key, or None (raises if ambiguous)."""
        found = [m for m in self.metrics if m.key == key]
        if len(found) > 1:
            raise ValueError(f"{self.team}: {len(found)} metrics share key {key!r}")
        return found[0] if found else None


def validate_profile(data: dict) -> TeamProfile:
    """Validate a plain dict against the schema, returning the model instance.

    Raises ``pydantic.ValidationError`` if the data does not conform.
    """
    return TeamProfile.model_validate(data)


# --------------------------------------------------------------------------- #
# Pricing gate
# --------------------------------------------------------------------------- #

class PricingReadinessError(ValueError):
    """The profile is a valid extraction but not usable as a pricing input."""

    def __init__(self, team: str, problems: List[str]):
        self.problems = problems
        super().__init__(f"{team} is not pricing-ready: " + "; ".join(problems))


# The EPA inputs nfl_projection() consumes, plus the context a projection must carry.
PRICING_KEYS = ("off_epa_play", "def_epa_play_allowed", "off_epa_pass", "off_epa_rush",
                "def_epa_pass_allowed", "def_epa_rush_allowed")


def pricing_inputs(profile: TeamProfile, keys=PRICING_KEYS) -> dict:
    """Return typed projection inputs with provenance, or raise PricingReadinessError.

    Requires: all six sections, a source hash, an update time and sample window,
    an upcoming (non-bye) fixture with venue information, and every requested metric
    present exactly once, source_supported, finite and with a known window. Critical
    availability (starting QB, final actives) is NOT certified here: it changes after
    the profile is written and must be confirmed separately for the evaluator.
    """
    problems: List[str] = []
    numbers = sorted(s.number for s in profile.sections if s.number is not None)
    if numbers != [0, 1, 2, 3, 4, 5]:
        problems.append(f"sections 0-5 required, found {numbers}")
    if not profile.source_sha256:
        problems.append("no source hash binding the JSON to its Markdown")
    snap = profile.snapshot
    if not snap.updated_at:
        problems.append("profile update time not parsed")
    if not snap.sample_window:
        problems.append("sample window not parsed")
    if snap.is_bye and snap.week is None:
        problems.append("bye week without a next fixture")
    if snap.week is None or not snap.opponent or snap.is_home is None or not snap.venue:
        problems.append("upcoming fixture (week, opponent, home/away, venue) incomplete")
    metrics = {}
    for key in keys:
        try:
            m = profile.metric(key)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        if m is None:
            problems.append(f"{key} missing")
        elif m.status != "source_supported":
            problems.append(f"{key} is {m.status}, not source_supported")
        elif m.value is None or not m.window:
            problems.append(f"{key} lacks a value or sample window")
        else:
            metrics[key] = m
    if problems:
        raise PricingReadinessError(profile.team, problems)
    return {"team": profile.team, "season": profile.season, "updated_at": snap.updated_at,
            "sample_window": snap.sample_window, "source_file": profile.source_file,
            "source_sha256": profile.source_sha256, "week": snap.week, "opponent": snap.opponent,
            "is_home": snap.is_home, "neutral_site": snap.neutral_site, "venue": snap.venue,
            "metrics": metrics,
            "quarterback_availability": profile.quarterback.availability if profile.quarterback else None}


if __name__ == "__main__":
    # Usage: python schema_validator.py profile.json [more.json ...]
    # Validates already-emitted JSON files against the model.
    paths = sys.argv[1:]
    if not paths:
        print("usage: python schema_validator.py <profile.json> [...]")
        raise SystemExit(2)
    failures = 0
    for p in paths:
        try:
            with open(p, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            model = validate_profile(data)
            print(f"OK    {p}  ({model.team}, {model.season}, "
                  f"{len(model.metrics)} metrics, {len(model.unverified)} UNVERIFIED)")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failures += 1
            print(f"FAIL  {p}\n      {type(exc).__name__}: {exc}")
    raise SystemExit(1 if failures else 0)
