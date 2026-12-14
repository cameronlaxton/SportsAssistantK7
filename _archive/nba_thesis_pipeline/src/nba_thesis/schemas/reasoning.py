"""What the LLM stages return (ARCHITECTURE.md §4). Validation here is structural only; whether
cited facts exist and support a claim is checked by nba_thesis.claims and the red team."""

from __future__ import annotations

import re
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nba_thesis.schemas.common import FACT_ID, Availability, Confidence
from nba_thesis.schemas.packet import MarketKey

CLAIM_ID = r"^C\d+$"
EVIDENCE_ID = r"^(?:F\d+|K:[\w.-]+#[\w.-]+)$"  # a fact id or a K: KB reference (see common.KB_ID)
REF_ID = r"^(?:F\d+|C\d+)$"                    # a fact or a claim


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ClaimBasis(str, Enum):
    OBSERVATION = "observation"  # read directly off cited facts
    INFERENCE = "inference"      # reasoned from facts and/or other claims
    ASSUMPTION = "assumption"    # taken as given; must be visible in the brief


class Claim(_Model):
    id: str = Field(pattern=CLAIM_ID)
    stage: Literal[1, 2, 3]
    text: str = Field(min_length=1)
    basis: ClaimBasis
    subject: str = Field(min_length=1)  # team abbreviation, player name, or "game"
    cites: tuple[str, ...] = ()         # fact ids and K: references
    depends_on: tuple[str, ...] = ()    # claim ids

    @model_validator(mode="after")
    def _shape(self) -> Claim:
        bad =[c for c in self.cites if not re.match(EVIDENCE_ID, c)]
        if bad:
            raise ValueError(f"cites must be fact ids or K: references, got {bad}")
        bad = [d for d in self.depends_on if not re.match(CLAIM_ID, d)]
        if bad:
            raise ValueError(f"depends_on must be claim ids, got {bad}")
        if self.id in self.depends_on:
            raise ValueError("a claim cannot depend on itself")
        if self.basis is ClaimBasis.OBSERVATION and not any(c.startswith("F") for c in self.cites):
            raise ValueError("an observation must cite at least one fact")
        if self.basis is ClaimBasis.INFERENCE and not (self.cites or self.depends_on):
            raise ValueError("an inference must cite facts or depend on claims")
        return self


class Dependency(_Model):
    """Something an angle or dynamic needs to be true, typically a player playing."""

    ref: str = Field(pattern=REF_ID)
    team: str | None = None
    player: str | None = None
    critical: bool
    status: Availability
    minutes_restriction: str | None = None


class Branch(_Model):
    state: str = Field(min_length=1)  # e.g. "Tatum out"
    thesis_holds: bool
    why: str = Field(min_length=1)


class CoreDynamic(_Model):
    id: str = Field(pattern=r"^D\d+$")
    summary: str = Field(min_length=1)
    claims: tuple[str, ...] = Field(min_length=1)
    dependencies: tuple[Dependency, ...] = ()
    branches: tuple[Branch, ...] = ()


class PlayerPlot(_Model):
    id: str = Field(pattern=r"^P\d+$")
    team: str
    player: str
    claims: tuple[str, ...] = Field(min_length=1)


class StageOneOutput(_Model):
    claims: tuple[Claim, ...]
    dynamics: tuple[CoreDynamic, ...] = Field(max_length=3)


class StageTwoOutput(_Model):
    claims: tuple[Claim, ...]
    plots: tuple[PlayerPlot, ...]


class MarketGap(_Model):
    quote: str = Field(pattern=FACT_ID)
    omission: str = Field(pattern=CLAIM_ID)  # what this price fails to reflect
    evidence: tuple[str, ...] = ()
    counter_evidence: str = ""               # strongest reason the price may already reflect it


class Falsifier(_Model):
    """Structured so missing parts are mechanically visible; specificity is the red team's call."""

    actor: str = ""       # who would do it: coach, player, opponent unit
    action: str = ""      # what they would do
    observable: str = ""  # what you would see in the game or the next report
    reversal: str = ""    # why that breaks the mechanism

    @property
    def complete(self) -> bool:
        return all(s.strip() for s in (self.actor, self.action, self.observable, self.reversal))


class Angle(_Model):
    id: str = Field(pattern=r"^A\d+$")
    market_key: MarketKey
    market_fact: str = Field(pattern=FACT_ID)
    rests_on: tuple[str, ...] = Field(min_length=1)
    dependencies: tuple[Dependency, ...] = ()
    branches: tuple[Branch, ...] = ()
    thesis: str = Field(pattern=CLAIM_ID)
    market_gap: MarketGap | None = None
    falsifier: Falsifier | None = None
    confidence: Confidence
    exploratory: bool = False  # e.g. an SGP idea: recorded, never a BET in v1


class Revision(_Model):
    """Stage 3 may not edit blind-stage claims; it records how seeing the market changed a view."""

    claim: str = Field(pattern=CLAIM_ID)
    change: str = Field(min_length=1)
    why: str = Field(min_length=1)


class StageThreeOutput(_Model):
    claims: tuple[Claim, ...] = ()
    angles: tuple[Angle, ...] = ()
    revisions: tuple[Revision, ...] = ()


class RedTeamVerdict(_Model):
    angle_id: str = Field(pattern=r"^A\d+$")
    unsupported_premises: tuple[str, ...] = ()  # claim ids whose cited facts don't support them
    contrary_evidence: tuple[str, ...] = ()
    competing_explanation: str = Field(min_length=1)
    falsifier_specific: bool
    market_gap: Literal["supported", "unsupported"]
    verdict: Literal["uphold", "downgrade", "kill"]
    reason: str = Field(min_length=1)
    cites: tuple[str, ...] = ()


class StageFourOutput(_Model):
    verdicts: tuple[RedTeamVerdict, ...]
