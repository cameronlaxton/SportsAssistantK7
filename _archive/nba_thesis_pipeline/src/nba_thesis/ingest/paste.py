"""Parse and check the per-game paste file (ARCHITECTURE.md §3).

The paste file is TOML so timestamps carry an explicit UTC offset: a datetime without one is
rejected rather than guessed. See config/paste_example.toml for the format.

Checks made here are about the input itself: shape, timezone, no as-of time in the future, team
codes that belong to the game, and market quotes that form a valid MarketKey. Staleness depends
on evaluation time and settings, so the packet stage applies it.
"""

from __future__ import annotations

import tomllib
from datetime import date, datetime, timedelta
from pathlib import Path

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError, model_validator

from nba_thesis.schemas.packet import InjuryEntry, MarketKey, MarketType, Side

CLOCK_SKEW = timedelta(minutes=5)


class PasteError(ValueError):
    """The paste file is malformed or internally inconsistent."""


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class PasteGame(_Model):
    date: date
    away: str = Field(pattern=r"^[A-Z]{3}$")
    home: str = Field(pattern=r"^[A-Z]{3}$")
    tipoff: AwareDatetime | None = None


class _Sourced(_Model):
    as_of: AwareDatetime                     # the source's own time, e.g. report issue time
    source: str = Field(min_length=1)        # attribution: "NBA official injury report 1:30 PM ET"
    url: str | None = None
    retrieved_at: AwareDatetime | None = None  # when you collected it; defaults to as_of


class PasteInjuryReport(_Sourced):
    teams: tuple[str, ...] = ()  # teams the report covers; empty means both teams in the game
    players: tuple[InjuryEntry, ...] = ()


class PasteLineup(_Model):
    team: str
    starters: tuple[str, ...] = Field(min_length=5, max_length=5)


class PasteLineups(_Sourced):
    teams: tuple[PasteLineup, ...] = Field(min_length=1)


class PasteLine(_Model):
    market: MarketType
    subject: str
    stat: str | None = None
    side: Side | None = None
    line: float | None = None
    price: int
    book: str | None = None              # overrides [market].book for this quote
    quote_time: AwareDatetime | None = None  # overrides [market].as_of for this quote


class PasteMarket(_Sourced):
    book: str = Field(min_length=1)
    lines: tuple[PasteLine, ...] = Field(min_length=1)


class PasteNote(_Sourced):
    text: str = Field(min_length=1)
    team: str | None = None
    player: str | None = None
    verified: bool = False  # true only if the source directly states this (KBA 10 §4)


class PasteInput(_Model):
    game: PasteGame
    injuries: PasteInjuryReport | None = None
    lineups: PasteLineups | None = None
    market: PasteMarket | None = None
    notes: tuple[PasteNote, ...] = ()

    @model_validator(mode="after")
    def _teams_belong_to_game(self) -> PasteInput:
        teams = {self.game.away, self.game.home}
        found = []
        if self.injuries:
            found += [*self.injuries.teams, *(p.team for p in self.injuries.players)]
        if self.lineups:
            found += [t.team for t in self.lineups.teams]
        found += [n.team for n in self.notes if n.team]
        if self.market:
            found += [l.subject for l in self.market.lines
                      if l.market in (MarketType.SPREAD, MarketType.MONEYLINE)]
        stray = sorted(set(found) - teams)
        if stray:
            raise ValueError(f"team codes {stray} are not in this game ({self.game.away} at {self.game.home})")
        return self

    @property
    def label(self) -> str:
        return f"{self.game.date.isoformat()} {self.game.away}@{self.game.home}"

    def market_keys(self) -> list[MarketKey]:
        """Each pasted quote as a validated MarketKey (raises PasteError on a malformed quote)."""
        if not self.market:
            return []
        keys = []
        for i, line in enumerate(self.market.lines, 1):
            try:
                keys.append(MarketKey(
                    game=self.label, market=line.market, subject=line.subject, stat=line.stat,
                    side=line.side, line=line.line, price=line.price,
                    book=line.book or self.market.book,
                    quote_time=line.quote_time or self.market.as_of))
            except ValidationError as err:
                raise PasteError(f"market line {i} ({line.subject} {line.market.value}): "
                                 f"{_first_message(err)}") from err
        return keys

    def timestamps(self) -> list[tuple[str, datetime]]:
        out: list[tuple[str, datetime]] = []
        for name in ("injuries", "lineups", "market"):
            block = getattr(self, name)
            if block:
                out.append((f"[{name}].as_of", block.as_of))
                if block.retrieved_at:
                    out.append((f"[{name}].retrieved_at", block.retrieved_at))
        if self.market:
            out += [(f"market line {i} quote_time", l.quote_time)
                    for i, l in enumerate(self.market.lines, 1) if l.quote_time]
        out += [(f"note {i} as_of", n.as_of) for i, n in enumerate(self.notes, 1)]
        return out


def _first_message(err: ValidationError) -> str:
    e = err.errors()[0]
    where = ".".join(str(p) for p in e["loc"])
    return f"{where}: {e['msg']}" if where else e["msg"]


def parse_paste(data: dict, now: datetime) -> PasteInput:
    try:
        paste = PasteInput.model_validate(data)
    except ValidationError as err:
        raise PasteError("; ".join(
            f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in err.errors())) from err
    future = [name for name, ts in paste.timestamps() if ts > now + CLOCK_SKEW]
    if future:
        raise PasteError(f"timestamps in the future (check the UTC offset): {', '.join(future)}")
    paste.market_keys()  # surface malformed quotes now, not at packet time
    return paste


def load_paste(path: Path, now: datetime) -> PasteInput:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as err:
        raise PasteError(f"{path.name}: not valid TOML ({err})") from err
    return parse_paste(data, now)
