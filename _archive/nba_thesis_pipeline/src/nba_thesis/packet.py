"""Assemble the closed-world packet for one game (ARCHITECTURE.md §2).

Inputs:
  * team_data   the profile generator's packet.json for each team (nba_api stats, roster, play types)
  * paste       the per-game paste file (injuries, lineups, market, notes)
  * profiles    optional saved profile Markdown per team (LLM-written, so always UNVERIFIED)

Every input becomes numbered facts with provenance. Staleness is applied against `evaluated_at`
using the settings' freshness limits. Market facts, and any free text that mentions the market,
are kept out of the blind stages; each exclusion is recorded as a warning.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from nba_thesis.config import Settings
from nba_thesis.ingest.paste import PasteInput
from nba_thesis.schemas.common import Fact, FactKind, Tier
from nba_thesis.schemas.packet import GameInfo, InjuryEntry, Packet

# A heuristic flag, not a guarantee (ARCHITECTURE.md §2): it routes text away from the blind
# stages. "line" alone is deliberately absent; it matches "front line" and "line of scrimmage".
MARKET_TERMS = re.compile(
    r"\b(?:spreads?|moneylines?|odds|o/u|over/under|favou?rites?|underdogs?|vig|juice|"
    r"betting lines?|line (?:move|moved|movement)|(?:game|point|team) totals?|sportsbooks?|"
    r"implied)\b|(?<![\w.])[+-]\d{3}\b",
    re.IGNORECASE,
)
PROFILE_SECTION = re.compile(r"^## (.+)$", re.MULTILINE)
PROFILE_FETCHED = re.compile(r"fetched (\d{4}-\d{2}-\d{2})")
PROFILE_RUN = re.compile(r"source run ([\w.-]+)")


def mentions_market(text: str) -> bool:
    return bool(MARKET_TERMS.search(text))


def _pct(v: Any) -> str:
    return "n/a" if v is None else f"{v * 100:.1f}%"


def _num(v: Any, digits: int = 1) -> str:
    return "n/a" if v is None else f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def _metric(v: Any, unit: str) -> str:
    return {"pct": _pct(v), "ratio": _num(v, 3)}.get(unit, _num(v))


class _FactList:
    def __init__(self, now: datetime) -> None:
        self.now = now
        self.items: list[Fact] = []
        self.warnings: list[str] = []

    def add(self, **fields: Any) -> Fact:
        text = fields["text"]
        if fields.get("blind_safe", True) and fields["kind"] is not FactKind.MARKET and mentions_market(text):
            fields["blind_safe"] = False
            self.warnings.append(f"F{len(self.items) + 1} kept out of the blind stages: mentions the market")
        fact = Fact(id=f"F{len(self.items) + 1}", **fields)
        self.items.append(fact)
        return fact

    def aware(self, value: str, what: str) -> datetime:
        """Parse an ISO time. Version-1 generator runs wrote local times without an offset; those
        are read as this machine's local time, with a warning."""
        ts = datetime.fromisoformat(value)
        if ts.tzinfo is None:
            self.warnings.append(f"{what}: timestamp had no UTC offset; read as local time")
            ts = ts.astimezone()
        return ts

    def stale(self, effective: datetime, limit: timedelta) -> bool:
        return self.now - effective > limit


def _team_stat_facts(facts: _FactList, abbr: str, gp: dict[str, Any]) -> None:
    retrieved = facts.aware(gp["fetched_at"], f"{abbr} generator run")
    stale = retrieved.astimezone(facts.now.tzinfo).date() < facts.now.date()
    if stale:
        facts.warnings.append(f"{abbr} stats were fetched {retrieved.date()}, before the evaluation "
                              "day; re-run the profile generator")
    run = gp.get("source_run", "unknown run")
    common = dict(team=abbr, retrieved_at=retrieved, stale=stale,
                  source=f"nba_api via profile generator ({run})",
                  source_ref=f"data/tmp/{run}/packet.json")
    season, record = gp["stats_season"], gp["record"]
    window = f"{season} regular season, {record['gp']} GP"

    if gp.get("fallback_reason"):
        facts.add(kind=FactKind.NOTE, tier=Tier.DERIVED, data_window=window,
                  text=f"{abbr} statistics are from {season}, not {gp['requested_season']}: "
                       f"{gp['fallback_reason']}", **common)
    facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED, data_window=window,
              text=f"{abbr} {season} regular-season record: {record['w']}-{record['l']} "
                   f"in {record['gp']} games", **common)

    for m in gp.get("metrics", []):
        if m["value"] is not None:
            rank = f"{'T-' if m['tied'] else ''}{m['rank']} of {m['of']}"
            facts.add(kind=FactKind.STAT, tier=Tier.DERIVED, data_window=window,
                      text=f"{abbr} {m['label']}: {_metric(m['value'], m['unit'])} "
                           f"(league rank {rank}, {m['kind']} metric, {season})", **common)
        base = m.get("baseline")
        if base and base["value"] is not None:
            facts.add(kind=FactKind.STAT, tier=Tier.DERIVED,
                      data_window=f"{gp['baseline_season']} regular season",
                      text=f"{abbr} {m['label']}, prior-season baseline: "
                           f"{_metric(base['value'], m['unit'])} (rank {base['rank']} of "
                           f"{base['of']}, {gp['baseline_season']})", **common)

    for grouping in ("offensive", "defensive"):
        for r in gp.get("playtypes", {}).get(grouping, []):
            facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED,
                      data_window=f"{season} regular season, {r['gp']} GP (Synergy)",
                      text=f"{abbr} {grouping} play type {r['play_type']}: {_pct(r['freq'])} of "
                           f"possessions, {_num(r['ppp'], 2)} points per possession, percentile "
                           f"{_num(r['percentile'], 2)} (higher is better for {abbr})", **common)

    for p in gp.get("players", []):
        roster = {True: "yes", False: "no", None: "unknown"}[p["on_current_roster"]]
        facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED, player=p["name"], data_window=
                  f"{season} regular season with {abbr}, {p['gp']} GP",
                  text=f"{p['name']} with {abbr} in {season}: {p['gp']} GP, {_num(p['mpg'])} MPG, "
                       f"{_num(p['ppg'])} PPG, {_num(p['fg3a'])} 3PA/g, USG {_pct(p['usg_pct'])}, "
                       f"TS {_pct(p['ts_pct'])}; on current roster: {roster}", **common)

    history = gp.get("history_season")
    for p in gp.get("roster", []):
        h = p.get("history")
        if h and (not p["with_team"] or season != history):
            facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED, player=p["name"],
                      **{**common, "team": h["team"]},
                      data_window=f"{history} regular season, all teams, {h['gp']} GP",
                      text=f"{p['name']} in {history} (all teams; source's last team {h['team']}): "
                           f"{h['gp']} GP, {_num(h['mpg'])} MPG, {_num(h['ppg'])} PPG, "
                           f"{_num(h['fg3a'])} 3PA/g, USG {_pct(h['usg_pct'])}, TS {_pct(h['ts_pct'])}")

    if gp.get("roster_available", True) and gp.get("roster"):
        names = ", ".join(p["name"] for p in gp["roster"])
        facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED, data_window=f"{gp['roster_season']} roster",
                  text=f"{abbr} {gp['roster_season']} roster: {names}", **common)
    else:
        facts.warnings.append(f"{abbr}: roster unavailable in the generator run; roster facts omitted")
    for c in gp.get("coaches", []):
        facts.add(kind=FactKind.STAT, tier=Tier.VERIFIED, text=f"{abbr} {c['role']}: {c['name']}",
                  **common)


def _profile_facts(facts: _FactList, abbr: str, path: Path, max_age: timedelta) -> None:
    text = path.read_text(encoding="utf-8")
    fetched = PROFILE_FETCHED.search(text)
    run = PROFILE_RUN.search(text)
    if fetched:
        made = datetime.fromisoformat(fetched.group(1)).replace(tzinfo=facts.now.tzinfo)
    else:
        made = datetime.fromtimestamp(path.stat().st_mtime).astimezone()
        facts.warnings.append(f"{abbr} profile has no 'fetched' date in its header; using file time")
    stale = facts.stale(made, max_age)
    source = f"profile {path.name}" + (f" (source run {run.group(1)})" if run else " (source run unknown)")
    sections = PROFILE_SECTION.split(text)[1:]
    for heading, body in zip(sections[::2], sections[1::2]):
        if body.strip():
            facts.add(kind=FactKind.PROFILE, tier=Tier.UNVERIFIED, team=abbr, source=source,
                      retrieved_at=made, stale=stale, source_ref=str(path),
                      text=f"{abbr} profile, {heading.strip()}: {body.strip()}")
    if stale:
        facts.warnings.append(f"{abbr} profile is older than {max_age.days} days")


def build_packet(paste: PasteInput, team_data: dict[str, dict[str, Any]], settings: Settings,
                 evaluated_at: datetime, profiles: dict[str, Path] | None = None) -> Packet:
    g = paste.game
    game = GameInfo(date=g.date, away=g.away, home=g.home, tipoff=g.tipoff)
    facts = _FactList(evaluated_at)
    injury_limit = timedelta(hours=settings.injury_report_max_age_hours)
    market_limit = timedelta(hours=settings.market_max_age_hours)

    for abbr in (g.away, g.home):
        if abbr not in team_data:
            raise ValueError(f"no generator packet for {abbr}")
        _team_stat_facts(facts, abbr, team_data[abbr])
        if profiles and abbr in profiles:
            _profile_facts(facts, abbr, profiles[abbr], timedelta(days=settings.profile_max_age_days))
        else:
            facts.warnings.append(f"{abbr}: no saved profile")

    injuries: dict[str, InjuryEntry] = {}
    report_fresh: dict[str, bool] = {}
    if paste.injuries:
        rep = paste.injuries
        common = dict(kind=FactKind.INJURY, tier=Tier.VERIFIED, source=rep.source,
                      source_ref=rep.url, effective_at=rep.as_of,
                      retrieved_at=rep.retrieved_at or rep.as_of,
                      stale=facts.stale(rep.as_of, injury_limit))
        for team in rep.teams or (g.away, g.home):
            listed = [p for p in rep.players if p.team == team]
            summary = "; ".join(f"{p.player} ({p.status.value})" for p in listed) or "no players listed"
            facts.add(team=team, text=f"{team} injury report as of {rep.as_of.isoformat()}: {summary}",
                      **common)
            report_fresh[team] = not common["stale"]
        for p in rep.players:
            extra = "".join(f"; {label}: {v}" for label, v in
                            (("minutes restriction", p.minutes_restriction), ("note", p.note)) if v)
            fact = facts.add(team=p.team, player=p.player, text=f"{p.team} {p.player}: {p.status.value}{extra}",
                             **common)
            injuries[fact.id] = p
        if common["stale"]:
            facts.warnings.append(f"injury report is older than {settings.injury_report_max_age_hours} hours")
    else:
        facts.warnings.append("no injury report pasted: every player's availability is unknown")

    starters: dict[str, tuple[str, ...]] = {}
    if paste.lineups:
        lu = paste.lineups
        stale = facts.stale(lu.as_of, injury_limit)
        for t in lu.teams:
            facts.add(kind=FactKind.LINEUP, tier=Tier.VERIFIED, team=t.team, source=lu.source,
                      source_ref=lu.url, effective_at=lu.as_of, retrieved_at=lu.retrieved_at or lu.as_of,
                      stale=stale, text=f"{t.team} confirmed starters: {', '.join(t.starters)}")
            if not stale:
                starters[t.team] = t.starters

    market = {}
    if paste.market:
        mk = paste.market
        for key in paste.market_keys():
            fact = facts.add(kind=FactKind.MARKET, tier=Tier.VERIFIED, blind_safe=False,
                             team=key.subject if key.subject in (g.away, g.home) else None,
                             player=key.subject if key.market.value == "player_prop" else None,
                             source=mk.source, source_ref=mk.url, effective_at=key.quote_time,
                             retrieved_at=mk.retrieved_at or mk.as_of,
                             stale=facts.stale(key.quote_time, market_limit),
                             text=f"{key.market.value}: {key.describe()}, quoted {key.quote_time.isoformat()}")
            market[fact.id] = key
        if any(facts.stale(k.quote_time, market_limit) for k in market.values()):
            facts.warnings.append(f"some market quotes are older than {settings.market_max_age_hours} hours")
    else:
        facts.warnings.append("no market pasted: stage 3 will have nothing to evaluate")

    for n in paste.notes:
        facts.add(kind=FactKind.NOTE, tier=Tier.VERIFIED if n.verified else Tier.UNVERIFIED,
                  team=n.team, player=n.player, source=n.source, source_ref=n.url,
                  effective_at=n.as_of, retrieved_at=n.retrieved_at or n.as_of,
                  stale=facts.stale(n.as_of, injury_limit), text=n.text)

    return Packet(game=game, evaluated_at=evaluated_at, facts=tuple(facts.items), market=market,
                  injuries=injuries, starters=starters, injury_report_fresh=report_fresh,
                  warnings=tuple(facts.warnings))
