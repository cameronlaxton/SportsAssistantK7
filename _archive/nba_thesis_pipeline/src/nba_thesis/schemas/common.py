"""Types shared across stages: confidence, evidence tiers, and the packet's numbered facts."""

from __future__ import annotations

from enum import Enum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

FACT_ID = r"^F\d+$"
KB_ID = r"^K:[\w.-]+#[\w.-]+$"  # structural KB knowledge, e.g. K:07-reasoning-discipline-and-guardrails.md#A2


class Confidence(str, Enum):
    """Track B's only strength scale. Never converted into a probability (KBA 11, Track B rule 2)."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def rank(self) -> int:
        return list(Confidence).index(self)

    def downgraded(self) -> Confidence | None:
        """One level lower; None when already LOW (a downgrade from LOW leaves nothing to bet)."""
        return list(Confidence)[self.rank - 1] if self.rank else None


class Tier(str, Enum):
    VERIFIED = "verified"      # an attributable source directly supports the scoped claim
    DERIVED = "derived"        # computed by code from verified facts (ranks, rest days)
    UNVERIFIED = "unverified"  # LLM-written profile text, or anything marked unconfirmed


class FactKind(str, Enum):
    STAT = "stat"
    INJURY = "injury"
    LINEUP = "lineup"
    REST = "rest"
    MARKET = "market"
    PROFILE = "profile"
    NOTE = "note"


class Availability(str, Enum):
    """NBA injury-report designations, plus UNKNOWN when no current source covers the player."""

    AVAILABLE = "available"
    PROBABLE = "probable"
    QUESTIONABLE = "questionable"
    DOUBTFUL = "doubtful"
    OUT = "out"
    UNKNOWN = "unknown"

    @property
    def confirmed(self) -> bool:
        """Only AVAILABLE counts as confirmed for a critical dependency (KBA 11 universal 3)."""
        return self is Availability.AVAILABLE


class Fact(BaseModel):
    """One numbered item of evidence. LLM stages may cite nothing else (ARCHITECTURE.md §2)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(pattern=FACT_ID)
    kind: FactKind
    team: str | None = None
    player: str | None = None
    text: str = Field(min_length=1)
    source: str = Field(min_length=1)
    retrieved_at: AwareDatetime
    effective_at: AwareDatetime | None = None  # the source's own as-of time, if time-sensitive
    data_window: str | None = None             # season/date range and sample for statistics
    source_ref: str | None = None              # saved response or excerpt backing this fact
    tier: Tier
    stale: bool = False
    blind_safe: bool = True                    # may be shown to the market-blind stages 1-2
