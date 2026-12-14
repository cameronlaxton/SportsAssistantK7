"""The closed-world packet: one game's numbered facts plus the structured views code needs."""

from __future__ import annotations

import hashlib
from datetime import date
from enum import Enum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

from nba_thesis.schemas.common import Availability, Fact, FactKind


class MarketType(str, Enum):
    SPREAD = "spread"
    TOTAL = "total"
    MONEYLINE = "moneyline"
    PLAYER_PROP = "player_prop"


class Side(str, Enum):
    OVER = "over"
    UNDER = "under"


class MarketKey(BaseModel):
    """Exactly one quoted selection. An angle's key must equal its market fact's key field for
    field, so a line cannot be re-typed or prices mixed across books (ARCHITECTURE.md §4)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    game: str
    market: MarketType
    subject: str = Field(min_length=1)  # team abbreviation, "game" for totals, or player name
    stat: str | None = None             # player props only: points, threes, rebounds, ...
    side: Side | None = None            # totals and props
    line: float | None = None
    price: int                          # American odds
    book: str = Field(min_length=1)
    quote_time: AwareDatetime

    @field_validator("price")
    @classmethod
    def _american(cls, v: int) -> int:
        if -100 < v < 100:
            raise ValueError("American odds are <= -100 or >= +100")
        return v

    @model_validator(mode="after")
    def _shape(self) -> MarketKey:
        m = self.market
        problems = []
        if m is MarketType.SPREAD and (self.line is None or self.side or self.stat):
            problems.append("a spread needs a line and no side/stat")
        if m is MarketType.MONEYLINE and (self.line is not None or self.side or self.stat):
            problems.append("a moneyline has no line, side or stat")
        if m is MarketType.TOTAL and (self.line is None or not self.side or self.stat
                                      or self.subject != "game"):
            problems.append("a total needs subject 'game', a side and a line")
        if m is MarketType.PLAYER_PROP and (self.line is None or not self.side or not self.stat):
            problems.append("a player prop needs a stat, a side and a line")
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def describe(self) -> str:
        parts = [self.subject]
        if self.stat:
            parts.append(self.stat)
        if self.side:
            parts.append(self.side.value)
        if self.line is not None:
            parts.append(f"{self.line:+g}" if self.market is MarketType.SPREAD else f"{self.line:g}")
        if self.market is MarketType.MONEYLINE:
            parts.append("moneyline")
        return f"{' '.join(parts)} at {self.price:+d} ({self.book})"


class GameInfo(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    date: date
    away: str = Field(pattern=r"^[A-Z]{3}$")
    home: str = Field(pattern=r"^[A-Z]{3}$")
    tipoff: AwareDatetime | None = None

    @property
    def label(self) -> str:
        return f"{self.date.isoformat()} {self.away}@{self.home}"

    @property
    def season(self) -> str:
        start = self.date.year if self.date.month >= 8 else self.date.year - 1
        return f"{start}-{(start + 1) % 100:02d}"


class InjuryEntry(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    team: str
    player: str = Field(min_length=1)
    status: Availability
    minutes_restriction: str | None = None
    note: str | None = None


class Packet(BaseModel):
    """Everything the reasoning stages may use for one game, frozen at evaluated_at."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    game: GameInfo
    evaluated_at: AwareDatetime
    facts: tuple[Fact, ...]
    market: dict[str, MarketKey] = {}            # market fact id -> its quoted selection
    injuries: dict[str, InjuryEntry] = {}        # injury fact id -> structured entry
    starters: dict[str, tuple[str, ...]] = {}    # team -> confirmed starters, if pasted
    injury_report_fresh: dict[str, bool] = {}    # team -> a non-stale report covers this team
    warnings: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _ids(self) -> Packet:
        ids = [f.id for f in self.facts]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate fact ids")
        for name, view in (("market", self.market), ("injuries", self.injuries)):
            unknown = set(view) - set(ids)
            if unknown:
                raise ValueError(f"{name} references unknown facts {sorted(unknown)}")
        for fid in self.market:
            if self.fact(fid).kind is not FactKind.MARKET:
                raise ValueError(f"{fid} is in the market view but is not a market fact")
        return self

    def fact(self, fact_id: str) -> Fact:
        for f in self.facts:
            if f.id == fact_id:
                return f
        raise KeyError(fact_id)

    @property
    def fact_ids(self) -> frozenset[str]:
        return frozenset(f.id for f in self.facts)

    def blind_facts(self) -> tuple[Fact, ...]:
        """What stages 1-2 may see: no market facts, and nothing flagged for market terms."""
        return tuple(f for f in self.facts if f.blind_safe and f.kind is not FactKind.MARKET)

    def availability(self, team: str, player: str) -> Availability:
        """A player's status: confirmed starter or listed 'available' -> AVAILABLE; listed with a
        designation -> that designation; absent from a fresh report for the team -> AVAILABLE
        (the NBA report lists only players with a designation); otherwise UNKNOWN."""
        if player in self.starters.get(team, ()):
            return Availability.AVAILABLE
        listed = [e for e in self.injuries.values() if e.team == team and e.player == player]
        if listed:
            return listed[0].status
        return Availability.AVAILABLE if self.injury_report_fresh.get(team) else Availability.UNKNOWN

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.model_dump_json().encode()).hexdigest()[:16]
