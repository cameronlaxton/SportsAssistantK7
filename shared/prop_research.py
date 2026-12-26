"""Prop research for any sport: performance against the line, recently and in similar spots.

Shared by NFL and NBA (and any sport whose game logs use the same record format). Each
report compares a player's production with the current line across recent windows (last 5,
last 10, season, current role) and situational splits (same opponent, prime time / national
TV, venue, division, rest, spread band, quarterback, with/without a teammate ...) selected
from game-log context tags, plus an optional code-computed volume x rate projection
(minutes for NBA; targets, carries or pass attempts for NFL). The analyst's call and the
game-plan context sit beside the numbers.

Game logs come from the sport's builder, which all write the same JSON:
    nfl_prediction_engine/nfl_game_logs.py   nflverse play-by-play + schedule
    nba_reasoning_engine/nba_game_logs.py    nba_api logs written by update_nba_data.py

This file lives in shared/ with the guide PROP-RESEARCH.md. From a sport folder, run it as
../shared/prop_research.py.

Quick mode (one player, one stat, straight from a builder's output):
    python prop_research.py --logs game_logs.json --player "G.Kittle" --stat receiving_yards \\
        --line 52.5 --suggested --volume-stat targets
Full mode (a JSON board with the analyst's call, prices and context):
    python prop_research.py board.json --markdown board.md

No hit-rate, sample-size or price filter hides a candidate, and a historical hit count is
never turned into a forecast. Expected value is not computed unless a report explicitly sets
value_check (optional price math, only when the user asks). This module does not fetch data.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import sys
import unicodedata

try:
    from sports_sim import american_to_prob, prop_over_under_push
except ImportError:
    from sim_toolkit import american_to_prob, prop_over_under_push
from track_a_evaluator import (CriticalInput, DisagreementReview, Evidence, Quote,
                               evaluate, prop_model)

REPORT_VERSION = "2.0.0"
SITUATION_DETAIL_LIMIT = 12  # per-game lines shown per split in the readable report (JSON keeps all)
COUNT_STATS = {"receptions", "targets", "routes", "snaps", "team_pass_attempts", "team_dropbacks",
               "passing_attempts", "passing_completions", "passing_tds", "interceptions",
               "sacks_taken", "rushing_attempts", "rushing_tds", "receiving_tds", "scrambles",
               "anytime_tds"}
OPPORTUNITY_STATS = ("targets", "routes", "snaps", "team_pass_attempts", "team_dropbacks",
                     "passing_attempts", "rushing_attempts")
STANCES = ("strong", "solid", "lean", "watch", "pass",
           "recommend", "avoid")  # last two kept so earlier research files still load
BASE_WINDOWS = (("last_5", "Last 5"), ("last_10", "Last 10"), ("season", "Season"),
                ("current_role", "Current role"))


def _time(value, name):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    return value


def _number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be non-empty text")


def _tag_value(value):
    return value is None or isinstance(value, (str, bool)) or _number(value)


def _season(value, name="season"):
    """NFL seasons are years (2026); NBA seasons are labels ('2026-27')."""
    if isinstance(value, bool) or not (isinstance(value, int) or (isinstance(value, str) and value.strip())):
        raise ValueError(f"{name} must be an integer year or a season label")
    return value


@dataclass(frozen=True)
class GameLog:
    """One completed game for one player. None is missing; an observed zero is zero.

    role identifies a comparable usage regime, not just a position (e.g. 'starting TE
    with QB1'). Inactive games are retained in the audit but excluded from appearances.
    context holds situational tags for splits, e.g. opponent, venue, prime_time, division,
    team_spread, spread_role, qb, rest_days, roof, wind. A missing tag is untagged, not False.
    """
    game_id: str
    completed_at: datetime
    season: int
    role: str
    stats: dict
    evidence: Evidence
    participated: bool = True
    context: dict = field(default_factory=dict)

    def __post_init__(self):
        _text(self.game_id, "game_id")
        _text(self.role, "role")
        _time(self.completed_at, "completed_at")
        _season(self.season)
        if not isinstance(self.participated, bool) or not isinstance(self.evidence, Evidence):
            raise ValueError("game needs a boolean participated flag and Evidence")
        if not isinstance(self.stats, dict):
            raise ValueError("stats must be a mapping; omit an unknown stat or use null")
        for name, value in self.stats.items():
            _text(name, "stat name")
            if value is not None and not _number(value):
                raise ValueError(f"{name} must be a finite number or null")
            if value is not None and name in COUNT_STATS and (value < 0 or not float(value).is_integer()):
                raise ValueError(f"{name} must be a nonnegative whole count")
        if not isinstance(self.context, dict):
            raise ValueError("context must be a mapping of situational tags")
        for name, value in self.context.items():
            _text(name, "context tag")
            if not _tag_value(value):
                raise ValueError(f"context tag {name} must be text, a boolean, a finite number or null")
        if self.evidence.kind not in ("observed", "user_supplied", "derived"):
            raise ValueError("a game log must have attributable results, not an assumed outcome")


@dataclass(frozen=True)
class AnalystView:
    """The analyst's call. Numbers inform it; no tool verdict rewrites or suppresses it.

    stance: strong, solid, lean, watch or pass (recommend/avoid accepted from older files).
    context: game-plan, availability and script points that say whether this game should
    look like the supporting windows.
    """
    selection: str
    stance: str
    reason: str
    counterargument: str
    falsifier: str
    evidence: tuple = ()
    conditions: tuple = ()
    context: tuple = ()

    def __post_init__(self):
        if self.stance not in STANCES:
            raise ValueError(f"analyst stance must be one of {STANCES}")
        for name in ("selection", "reason", "counterargument", "falsifier"):
            _text(getattr(self, name), name)
        if not all(isinstance(e, Evidence) for e in self.evidence):
            raise ValueError("analyst evidence must contain Evidence records")
        for item in (*self.conditions, *self.context):
            _text(item, "condition or context note")


@dataclass(frozen=True)
class Forecast:
    """Optional forward projection built from opportunity, rate and matchup evidence.

    Never populate mean or dispersion by treating a historical hit rate as a probability.
    A baseline is an assumption-backed model, not a validated accuracy claim.
    """
    mean: float
    distribution: str
    method: str
    evidence: tuple
    sd: float | None = None
    model_status: str = "baseline"

    def __post_init__(self):
        _text(self.method, "forecast method")
        if not self.evidence or not all(isinstance(e, Evidence) for e in self.evidence):
            raise ValueError("forecast needs Evidence records")
        if self.model_status not in ("baseline", "validated", "uncalibrated_heuristic"):
            raise ValueError("invalid model status")
        if not _number(self.mean) or (self.sd is not None and not _number(self.sd)):
            raise ValueError("forecast moments must be finite numbers")
        self.settlement(0.5)

    def settlement(self, line):
        return prop_over_under_push(self.mean, line, self.distribution, self.sd, settlement="integer")


@dataclass(frozen=True)
class PropOffer:
    """One quoted over/under. One-sided alternate prices remain useful research inputs."""
    game_id: str
    side: str
    line: float
    odds: float
    book: str
    evidence: Evidence
    other_side_odds: float | None = None

    def __post_init__(self):
        for name in ("game_id", "book"):
            _text(getattr(self, name), name)
        if self.side not in ("over", "under") or not _number(self.line):
            raise ValueError("offer needs over/under and a finite line")
        american_to_prob(self.odds)
        if self.other_side_odds is not None:
            american_to_prob(self.other_side_odds)
        if not isinstance(self.evidence, Evidence):
            raise ValueError("offer needs Evidence")


@dataclass(frozen=True)
class VolumeProjection:
    """Code-computed projection from the logs: projected volume x production per unit x context.

    volume_stat is the opportunity behind the stat: minutes (NBA), targets, rushing_attempts
    or passing_attempts (NFL). Projected volume is 0.6 x last-10 average + 0.4 x season
    average unless `volume` is set from current reporting (with `volume_why`). The rate is
    the season's production per unit of volume (all supplied games if the season has fewer
    than five). `context` scales the result for opponent, pace or teammate effects, with a
    reason. It is a reference point beside the windows, not a probability or a verdict.
    """
    volume_stat: str
    volume: float | None = None
    volume_why: str = ""
    context: float = 1.0
    context_why: str = ""

    def __post_init__(self):
        _text(self.volume_stat, "volume_stat")
        if self.volume is not None and (not _number(self.volume) or self.volume < 0 or not self.volume_why.strip()):
            raise ValueError("a projected volume must be a nonnegative number with volume_why")
        if not _number(self.context) or not 0 < self.context <= 3:
            raise ValueError("context must be a multiplier between 0 and 3")
        if self.context != 1 and not self.context_why.strip():
            raise ValueError("a context multiplier needs context_why")


def _project(spec, rows, season_rows, stat):
    def known(rs):
        return [(r.stats.get(stat), r.stats.get(spec.volume_stat)) for r in rs
                if r.stats.get(stat) is not None and r.stats.get(spec.volume_stat) is not None]

    base_rows, base_label = (season_rows, "season") if len(known(season_rows)) >= 5 else (rows, "all supplied games")
    base = known(base_rows)
    total_volume = sum(v for _, v in base)
    if not base or total_volume <= 0:
        return dict(volume_stat=spec.volume_stat, error=f"no games with both {stat} and {spec.volume_stat}")
    rate = sum(s for s, _ in base) / total_volume
    recent = [r.stats.get(spec.volume_stat) for r in rows[:10] if r.stats.get(spec.volume_stat) is not None]
    base_avg = total_volume / len(base)
    recent_avg = sum(recent) / len(recent) if recent else base_avg
    warnings = []
    if spec.volume is not None:
        volume, basis = spec.volume, f"set from reporting: {spec.volume_why}"
    else:
        volume = 0.6 * recent_avg + 0.4 * base_avg
        basis = (f"0.6 x last {len(recent)} ({recent_avg:.2f}) + 0.4 x {base_label} "
                 f"({base_avg:.2f} over {len(base)} games)")
        if base_avg > 0 and abs(recent_avg - base_avg) / base_avg >= 0.15:
            warnings.append(f"{spec.volume_stat} trend: last {len(recent)} average {recent_avg:.2f} vs "
                            f"{base_label} {base_avg:.2f}; check whether the role changed")
    if base_label != "season":
        warnings.append("fewer than five season games with both values: the rate uses every supplied game")
    return dict(volume_stat=spec.volume_stat, projected_volume=volume, volume_basis=basis,
                rate=rate, rate_basis=f"{base_label}: {stat} per {spec.volume_stat} over {len(base)} games",
                context=spec.context, context_why=spec.context_why or "none",
                mean=volume * rate * spec.context, warnings=warnings, error=None)


@dataclass(frozen=True)
class ReferenceLine:
    """A line to compare against without a price: a book line seen without odds, or a
    named third-party projection. It is a comparison target, not an executable quote."""
    label: str
    line: float
    source: str = ""

    def __post_init__(self):
        _text(self.label, "reference line label")
        if not _number(self.line):
            raise ValueError("reference line must be a finite number")


# --------------------------------------------------------------------------------------
# Situations: which games resemble the upcoming one
# --------------------------------------------------------------------------------------

_FRIENDLY = {
    ("venue", "home"): "Home games", ("venue", "away"): "Away games",
    ("venue", "neutral"): "Neutral-site games",
    ("prime_time", True): "Prime time", ("prime_time", False): "Not prime time",
    ("division", True): "Division games", ("division", False): "Non-division games",
    ("spread_role", "favorite"): "As favorite", ("spread_role", "underdog"): "As underdog",
    ("spread_role", "pick"): "Pick'em games",
    ("national_tv", True): "National TV", ("national_tv", False): "Not national TV",
    ("back_to_back", True): "Back-to-back", ("back_to_back", False): "Not back-to-back",
}


def _default_label(tag, value):
    if (tag, value) in _FRIENDLY:
        return _FRIENDLY[(tag, value)]
    if tag.startswith("with:") and isinstance(value, bool):
        return f"{'With' if value else 'Without'} {tag[5:]}"
    if tag == "opponent":
        return f"vs {value}"
    if tag == "qb":
        return f"With QB {value}"
    if tag in ("rest", "slot", "spread_band"):
        return f"{tag.replace('_', ' ').capitalize()}: {value}"
    return f"{tag} = {_fmt(value)}"


def _fmt(value):
    return f"{value:g}" if _number(value) else str(value)


def _situation(tag, spec, label=None):
    """Normalize one split: equality, membership ('in') or an inclusive numeric range."""
    _text(tag, "situation tag")
    if isinstance(spec, dict):
        label = spec.get("label", label)
        keys = set(spec) - {"label"}
        if keys == {"equals"}:
            spec = spec["equals"]
        elif keys == {"in"}:
            spec = list(spec["in"])
        elif keys and keys <= {"min", "max"}:
            lo, hi = spec.get("min"), spec.get("max")
            if not all(v is None or _number(v) for v in (lo, hi)) or (lo is None and hi is None):
                raise ValueError(f"situation {tag}: min/max must be numbers")
            default = (f"{tag} {_fmt(lo)} to {_fmt(hi)}" if lo is not None and hi is not None else
                       f"{tag} at least {_fmt(lo)}" if lo is not None else f"{tag} at most {_fmt(hi)}")
            return dict(tag=tag, kind="range", min=lo, max=hi, label=label or default)
        else:
            raise ValueError(f"situation {tag}: use a value, a list, {{'in': [...]}}, "
                             "{'equals': v} or {'min': a, 'max': b}")
    if isinstance(spec, (list, tuple)):
        spec = list(spec)
        if not spec or not all(_tag_value(v) and v is not None for v in spec):
            raise ValueError(f"situation {tag}: list values must be text, booleans or numbers")
        default = (f"vs {', '.join(map(_fmt, spec))}" if tag == "opponent"
                   else f"{tag} in {', '.join(map(_fmt, spec))}")
        return dict(tag=tag, kind="in", values=spec, label=label or default)
    if spec is None or not _tag_value(spec):
        raise ValueError(f"situation {tag}: value must be text, a boolean or a number")
    return dict(tag=tag, kind="equals", value=spec, label=label or _default_label(tag, spec))


def _situations(spec):
    if spec is None:
        return []
    if isinstance(spec, dict):
        items = [_situation(tag, value) for tag, value in spec.items()]
    elif isinstance(spec, (list, tuple)):
        items = []
        for entry in spec:
            if not isinstance(entry, dict) or "tag" not in entry:
                raise ValueError("each situation in a list needs a 'tag'")
            rest = {k: v for k, v in entry.items() if k != "tag"}
            items.append(_situation(entry["tag"], rest))
    else:
        raise ValueError("situations must be a mapping of tag to value, or a list of splits")
    labels = [s["label"] for s in items]
    if len(set(labels)) != len(labels):
        raise ValueError("situation labels must be unique; give each split a 'label'")
    return items


def _same(value, target):
    """Equality that keeps booleans apart from numbers (True must not match 1)."""
    if isinstance(value, bool) or isinstance(target, bool):
        return isinstance(value, bool) and isinstance(target, bool) and value == target
    return value == target


def _matches(situation, tags):
    value = tags.get(situation["tag"])
    if value is None:
        return None  # untagged: neither in nor out
    kind = situation["kind"]
    if kind == "equals":
        return _same(value, situation["value"])
    if kind == "in":
        return any(_same(value, v) for v in situation["values"])
    if not _number(value):
        return False
    lo, hi = situation["min"], situation["max"]
    return (lo is None or value >= lo) and (hi is None or value <= hi)


# --------------------------------------------------------------------------------------
# Summaries
# --------------------------------------------------------------------------------------

def _summary(rows, stat):
    values = [r.stats.get(stat) for r in rows]
    observed = [v for v in values if v is not None]
    ordered = sorted(observed)

    def quantile(q):
        return ordered[math.floor((len(ordered) - 1) * q)] if ordered else None

    return dict(games=len(rows), observed=len(observed), missing=len(rows) - len(observed),
                values=values, game_ids=[r.game_id for r in rows],
                seasons=sorted({r.season for r in rows}),
                mean=sum(observed) / len(observed) if observed else None,
                median=(ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2]) / 2 if ordered else None,
                historical_p20=quantile(0.2), historical_p80=quantile(0.8),
                minimum=min(observed) if observed else None,
                maximum=max(observed) if observed else None, zeros=sum(v == 0 for v in observed))


def _hits(rows, stat, threshold):
    values = [r.stats.get(stat) for r in rows]
    known = [v for v in values if v is not None]
    hits = sum(v >= threshold for v in known)
    return dict(hits=hits, observed=len(known), missing=len(rows) - len(known),
                historical_hit_rate=hits / len(known) if known else None)


def _historical_settlement(rows, stat, offer):
    known = [r.stats[stat] for r in rows if r.stats.get(stat) is not None]
    wins = sum((v > offer.line if offer.side == "over" else v < offer.line) for v in known)
    pushes = sum(v == offer.line for v in known)
    return dict(wins=wins, pushes=pushes, losses=len(known) - wins - pushes,
                observed=len(known), missing=len(rows) - len(known))


def _vs_line(rows, stat, line):
    """Over/push/under at the exact line and the distance of the average and median from it."""
    s = _summary(rows, stat)
    known = [v for v in s["values"] if v is not None]
    over = sum(v > line for v in known)
    push = sum(v == line for v in known)
    return dict(games=s["games"], observed=s["observed"], missing=s["missing"],
                over=over, push=push, under=len(known) - over - push,
                mean=s["mean"], median=s["median"], minimum=s["minimum"], maximum=s["maximum"],
                mean_minus_line=None if s["mean"] is None else s["mean"] - line,
                median_minus_line=None if s["median"] is None else s["median"] - line)


def _lenses(by_window):
    """Count windows whose median / average sit above, at or below the line."""
    compared = [w for w in by_window.values() if w["observed"]]

    def side(key):
        return dict(above=sum(w[key] > 0 for w in compared), at=sum(w[key] == 0 for w in compared),
                    below=sum(w[key] < 0 for w in compared))

    return dict(windows_compared=len(compared), median=side("median_minus_line"),
                mean=side("mean_minus_line"))


def _evidence_dict(record):
    return {**asdict(record), "evidence": [e.to_dict() for e in record.evidence]}


def research_prop(player, stat, games, *, season, current_role, as_of, thresholds=(),
                  situations=None, reference_lines=(), analyst_view=None, forecast=None,
                  projection=None, offers=(), critical_inputs=(), value_check=False,
                  disagreement_review=None, market_gap_explanation=None, shrink_weight=0.25):
    """Compare production with the line across recent and situational windows.

    Every threshold, situation and offer is returned, even with sparse data. Windows are
    selected BEFORE missing observations are removed: last five appearances with one
    missing result cannot quietly become the last five known results. Recent and
    situational windows may span seasons; season and current_role use the requested season.
    value_check=True adds the optional evaluator (EV) for offers with a forecast and both
    sides' prices; by default no EV, devig or model verdict is computed.
    """
    for value, name in ((player, "player"), (stat, "stat"), (current_role, "current_role")):
        _text(value, name)
    _time(as_of, "as_of")
    _season(season)
    if analyst_view is not None and not isinstance(analyst_view, AnalystView):
        raise ValueError("analyst_view must be an AnalystView")
    if forecast is not None and not isinstance(forecast, Forecast):
        raise ValueError("forecast must be a Forecast")
    if projection is not None and not isinstance(projection, VolumeProjection):
        raise ValueError("projection must be a VolumeProjection")
    if not isinstance(value_check, bool):
        raise ValueError("value_check must be true or false")
    thresholds = list(thresholds)
    if not all(_number(t) and float(t).is_integer() for t in thresholds):
        raise ValueError("at-least thresholds must be whole numbers")
    if len(set(thresholds)) != len(thresholds):
        raise ValueError("thresholds must be unique")
    reference_lines = tuple(reference_lines)
    if not all(isinstance(r, ReferenceLine) for r in reference_lines):
        raise ValueError("reference_lines must contain ReferenceLine records")
    critical_inputs = tuple(critical_inputs)
    splits = _situations(situations)
    rows, excluded, seen = [], [], set()
    for game in games:
        if not isinstance(game, GameLog):
            raise ValueError("games must contain GameLog records")
        if game.game_id in seen:
            raise ValueError(f"duplicate game_id: {game.game_id}")
        seen.add(game.game_id)
        reason = ("game not completed before cutoff" if game.completed_at >= as_of else
                  "result evidence unavailable at cutoff" if game.evidence.as_of > as_of else
                  "inactive / did not participate" if not game.participated else None)
        if reason:
            excluded.append(dict(game_id=game.game_id, reason=reason))
        else:
            rows.append(game)
    rows.sort(key=lambda r: (r.completed_at, r.game_id), reverse=True)
    season_rows = [r for r in rows if r.season == season]
    windows = {"last_5": rows[:5], "last_10": rows[:10], "season": season_rows,
               "current_role": [r for r in season_rows if r.role == current_role]}
    labels = dict(BASE_WINDOWS)
    situation_records = []
    for split in splits:
        key = f"situation:{split['label']}"
        matched = [_matches(split, r.context) for r in rows]
        windows[key] = [r for r, m in zip(rows, matched) if m]
        labels[key] = split["label"]
        situation_records.append(dict(key=key, **split, untagged=sum(m is None for m in matched),
                                      games=[dict(game_id=r.game_id, date=r.completed_at.date().isoformat(),
                                                  season=r.season, role=r.role,
                                                  opponent=r.context.get("opponent"),
                                                  value=r.stats.get(stat)) for r in windows[key]]))

    notes = ["Historical counts and percentiles describe this sample; they are not forecast probabilities or guaranteed minimums.",
             "Candidates are retained regardless of sample size, stance or price."]
    if len(windows["current_role"]) < 5:
        notes.append("Fewer than five comparable-role appearances: discuss the small sample and use sourced longer-term context.")
    if any(r.stats.get(stat) is None for r in rows):
        notes.append("Some results are missing; counts use observed results and disclose the missing count.")
    if any(r.evidence.kind == "derived" for r in rows):
        notes.append("Derived game results require the upstream source and transformation in their evidence notes.")
    if any(e["reason"] == "result evidence unavailable at cutoff" for e in excluded):
        notes.append("Some results were recorded after the analysis cutoff (their evidence as-of is later) and are "
                     "left out to avoid lookahead; use a later cutoff (--as-of) if those results were known, or an earlier capture.")
    if situation_records:
        notes.append("Situational windows span every supplied season; check the seasons, roles and opponents in the per-game detail. Small splits support or temper the read; they do not decide it alone.")
        if any(s["untagged"] for s in situation_records):
            notes.append("Some games lack a situational tag and are excluded from that split (untagged is not the same as not matching).")
    if analyst_view:
        if any(e.as_of > as_of for e in analyst_view.evidence):
            raise ValueError("analyst evidence is after the analysis cutoff")
        if analyst_view.stance in ("strong", "solid", "recommend") and not analyst_view.evidence:
            notes.append("The call has no attached evidence references; verify its factual basis before acting.")
    if forecast and any(e.as_of > as_of for e in forecast.evidence):
        raise ValueError("forecast evidence is after the analysis cutoff")

    priced = []
    for offer in offers:
        if not isinstance(offer, PropOffer):
            raise ValueError("offers must contain PropOffer records")
        if offer.evidence.as_of > as_of + timedelta(minutes=5):
            raise ValueError("offer evidence is after the analysis cutoff")
        item = dict(side=offer.side, line=offer.line, odds=offer.odds, book=offer.book,
                    game_id=offer.game_id, evidence=offer.evidence.to_dict(),
                    other_side_odds=offer.other_side_odds, break_even=american_to_prob(offer.odds),
                    historical={k: _historical_settlement(v, stat, offer) for k, v in windows.items()},
                    forecast_settlement=None, model_evaluation=None, unresolved=[])
        if forecast:
            over, push, under = forecast.settlement(offer.line)
            item["forecast_settlement"] = dict(p_win=over if offer.side == "over" else under,
                                                p_push=push, p_loss=under if offer.side == "over" else over)
        if value_check:
            if not forecast:
                item["unresolved"].append("Value check requested but no independent forecast supplied; historical hits are not substituted for a model.")
            if offer.other_side_odds is None:
                item["unresolved"].append("Value check requested but the opposite price at the same book and line is unavailable; no clean two-way devig.")
            if forecast and offer.other_side_odds is not None:
                quote = Quote(offer.game_id, "player_prop", f"{player} {stat} {offer.side} {offer.line:g}",
                              offer.line, offer.odds, offer.other_side_odds, offer.book, offer.evidence)
                model = prop_model((over, push, under), side=offer.side, line=offer.line,
                                   model=f"{forecast.distribution}_prop_v1", inputs=forecast.evidence,
                                   method=forecast.method, model_status=forecast.model_status)
                result = evaluate(quote, model, critical_inputs=critical_inputs, now=as_of,
                                  shrink_weight=shrink_weight, disagreement_review=disagreement_review,
                                  market_gap_explanation=market_gap_explanation)
                item["model_evaluation"] = result.to_record()
        priced.append(item)

    line_labels = {}
    for item in priced:
        line_labels.setdefault(item["line"], []).append(
            f"{item['side']} {item['odds']:+g}" + (f" / {'under' if item['side'] == 'over' else 'over'} "
                                                   f"{item['other_side_odds']:+g}" if item["other_side_odds"] is not None else "")
            + f", {item['book']}")
    for ref in reference_lines:
        line_labels.setdefault(ref.line, []).append(ref.label + (f" ({ref.source})" if ref.source else ""))
    projected = _project(projection, rows, season_rows, stat) if projection else None
    line_comparison = []
    for line in sorted(line_labels):
        by_window = {k: _vs_line(v, stat, line) for k, v in windows.items()}
        line_comparison.append(dict(line=line, labels=line_labels[line], windows=by_window,
                                    lenses=_lenses(by_window),
                                    projection_minus_line=projected["mean"] - line
                                    if projected and not projected["error"] else None))
    if not line_comparison:
        notes.append("No line supplied: windows cannot be compared with a line yet; ideas stay on the watchlist until the line is checked.")
    elif not priced:
        notes.append("Only reference lines were supplied: compare freely, but a pick needs the actual line and price at a book.")

    report = dict(report_version=REPORT_VERSION, player=player, stat=stat, season=season,
                  current_role=current_role, as_of=as_of.isoformat(), value_check=value_check,
                  analyst_view=_evidence_dict(analyst_view) if analyst_view else None,
                  forecast=_evidence_dict(forecast) if forecast else None,
                  projection=projected,
                  window_labels=labels,
                  windows={k: _summary(v, stat) for k, v in windows.items()},
                  situations=situation_records,
                  line_comparison=line_comparison,
                  reference_lines=[asdict(r) for r in reference_lines],
                  thresholds=[dict(at_least=t, windows={k: _hits(v, stat, t) for k, v in windows.items()})
                              for t in sorted(thresholds)],
                  opportunity={s: {k: _summary(v, s) for k, v in windows.items()}
                               for s in OPPORTUNITY_STATS if s != stat and any(s in r.stats for r in rows)},
                  offers=priced,
                  critical_inputs=[dict(name=c.name, status=c.status, detail=c.detail,
                                        evidence=c.evidence.to_dict() if c.evidence else None)
                                   for c in critical_inputs],
                  excluded=excluded,
                  sources=[dict(game_id=r.game_id, completed_at=r.completed_at.isoformat(),
                                season=r.season, role=r.role, context=r.context,
                                evidence=r.evidence.to_dict()) for r in rows],
                  notes=notes)
    return report


# --------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------

def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _num(value, signed=False):
    if value is None:
        return "—"
    text = f"{value:+.1f}" if signed else f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _window_row(label, w):
    games = f"{w['observed']}" + (f" ({w['missing']} missing)" if w["missing"] else "")
    rng = "—" if w["minimum"] is None else f"{_num(w['minimum'])}–{_num(w['maximum'])}"
    return (f"| {_cell(label)} | {games} | {_num(w['mean'])} | {_num(w['median'])} | {rng} | "
            f"{w['over']} / {w['push']} / {w['under']} | {_num(w['mean_minus_line'], True)} |")


def render_report(report):
    """Readable report: the call, the line comparison, splits, context. EV only on request."""
    labels = report["window_labels"]
    lines = [f"## {_cell(report['player'])}: {_cell(report['stat'])}", "",
             f"As of {report['as_of']}; comparable role: {_cell(report['current_role'])}.", ""]
    if report["excluded"]:
        counts = {}
        for item in report["excluded"]:
            counts[item["reason"]] = counts.get(item["reason"], 0) + 1
        lines += ["Left out of every window: " + "; ".join(f"{n} {reason}" for reason, n in counts.items()) + ".", ""]
    view = report["analyst_view"]
    if view:
        lines += [f"**Call: {view['stance'].upper()} — {_cell(view['selection'])}**", "", view["reason"]]
        if view.get("context"):
            lines += ["", "Context and game plan:"] + [f"- {c}" for c in view["context"]]
        lines += ["", f"Counterargument: {view['counterargument']}",
                  f"What changes the view: {view['falsifier']}"]
        lines += [f"Condition: {c}" for c in view["conditions"]]
        lines += [f"Source: {e['ref']} (as of {e['as_of']})" for e in view["evidence"]]
    else:
        lines += ["**Call: open.** Build the view from the windows below and the game plan."]

    for comparison in report["line_comparison"]:
        lines += ["", f"### Against {comparison['line']:g} ({'; '.join(map(_cell, comparison['labels']))})", "",
                  "| Window | Games | Avg | Median | Range | Over / Push / Under | Avg vs line |",
                  "|---|---|---|---|---|---|---|"]
        lines += [_window_row(labels[key], w) for key, w in comparison["windows"].items()]
        lens = comparison["lenses"]
        n = lens["windows_compared"]
        lines += ["", f"Median above the line in {lens['median']['above']} of {n} windows "
                      f"(below in {lens['median']['below']}, at the line in {lens['median']['at']}); "
                      f"average above in {lens['mean']['above']} of {n}. Windows overlap, so this "
                      "summarizes the evidence rather than adding independent votes."]
        if comparison.get("projection_minus_line") is not None:
            lines.append(f"Projection {report['projection']['mean']:.1f} is "
                         f"{comparison['projection_minus_line']:+.1f} against this line.")

    if report["situations"]:
        lines += ["", "Situational games, newest first:"]
        for s in report["situations"]:
            shown = s["games"][:SITUATION_DETAIL_LIMIT]
            detail = "; ".join(
                f"{g['date']}" + (f" vs {g['opponent']}" if g["opponent"] and s["tag"] != "opponent" else "")
                + f": {'missing' if g['value'] is None else _num(g['value'])} ({g['season']}, {_cell(g['role'])})"
                for g in shown) or "no matching games"
            if len(s["games"]) > len(shown):
                detail += f"; and {len(s['games']) - len(shown)} earlier (all listed in the JSON record)"
            lines.append(f"- {_cell(s['label'])} ({len(s['games'])} games"
                         + (f"; {s['untagged']} untagged" if s["untagged"] else "") + f"): {detail}")

    if report["thresholds"]:
        keys = list(labels)
        lines += ["", "At-least counts (hits / observed appearances):", "",
                  "| At least | " + " | ".join(_cell(labels[k]) for k in keys) + " |",
                  "|---|" + "---|" * len(keys)]
        for threshold in report["thresholds"]:
            cells = []
            for name in keys:
                w = threshold["windows"][name]
                cells.append(f"{w['hits']}/{w['observed']}" + (f"; {w['missing']} missing" if w["missing"] else ""))
            lines.append(f"| {threshold['at_least']:g}+ | " + " | ".join(cells) + " |")

    recent = report["windows"]["last_10"]
    role = report["windows"]["current_role"]
    lines += ["", f"Recent results, newest first: {recent['values']} (seasons {recent['seasons']}).",
              f"Current-role median: {role['median']}; historical 20th / 80th percentiles: "
              f"{role['historical_p20']} / {role['historical_p80']}; "
              f"zero results: {role['zeros']}/{role['observed']}."]
    if report["opportunity"]:
        lines += ["", "Opportunity, newest first:"]
        lines += [f"- {name}: {windows['last_5']['values']} (last five appearances)"
                  for name, windows in report["opportunity"].items()]
    if report["critical_inputs"]:
        lines += ["", "Key inputs:"]
        lines += [f"- {_cell(c['name'])}: {c['status']}" + (f" — {c['detail']}" if c["detail"] else "")
                  + (f" ({c['evidence']['ref']}, as of {c['evidence']['as_of']})" if c["evidence"] else "")
                  for c in report["critical_inputs"]]
    p = report.get("projection")
    if p:
        if p["error"]:
            lines += ["", f"Volume x rate projection unavailable: {p['error']}."]
        else:
            lines += ["", f"Volume x rate projection: {p['mean']:.1f} = {p['projected_volume']:.2f} "
                          f"{p['volume_stat']} x {p['rate']:.3f} per unit x context {p['context']:g}",
                      f"- volume: {p['volume_basis']}", f"- rate: {p['rate_basis']}",
                      f"- context: {p['context_why']}"]
            lines += [f"- heads-up: {w}" for w in p["warnings"]]
    if report["forecast"]:
        f = report["forecast"]
        lines += ["", f"Projection: mean {f['mean']:g} ({f['distribution']}, status {f['model_status']}). {f['method']}"]
        lines += [f"- vs {c['line']:g}: {f['mean'] - c['line']:+.1f}" for c in report["line_comparison"]]

    if report["offers"]:
        lines += ["", "Prices:"]
    for offer in report["offers"]:
        other = (f" / other side {offer['other_side_odds']:+g}" if offer["other_side_odds"] is not None else "")
        lines.append(f"- {offer['side']} {offer['line']:g} at {offer['odds']:+g}{other}, {_cell(offer['book'])} "
                     f"(seen {offer['evidence']['as_of']}; {offer['evidence']['kind']}: {offer['evidence']['ref']})")
        if not report["value_check"]:
            continue
        settlement = offer["forecast_settlement"]
        if settlement:
            lines.append(f"  Forecast at this line: win {settlement['p_win']:.1%} / "
                         f"push {settlement['p_push']:.1%} / loss {settlement['p_loss']:.1%}.")
        evaluation = offer["model_evaluation"]
        if evaluation:
            n = evaluation["numbers"]
            lines.append(f"  Model value (requested price math): {evaluation['status']}.")
            if n:
                lines.append(f"  Adjusted win probability among settled bets: {n['p_shrunk_given_settled']:.1%}; "
                             f"edge {n['edge']:+.1%}; EV {n['ev_per_unit']:+.4f} per unit.")
            review = evaluation["context"].get("disagreement_review")
            if review:
                lines.append(f"  Large-gap review: {review['explanation']}")
            lines += [f"  - {reason}" for key in ("errors", "diagnostic_reasons", "pass_reasons")
                      for reason in evaluation[key]]
        lines += [f"  - {reason}" for reason in offer["unresolved"]]
    lines += ["", *[f"- {note}" for note in report["notes"]], ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------------------
# JSON interface
# --------------------------------------------------------------------------------------

def _evidence(data):
    return Evidence(**{**data, "as_of": datetime.fromisoformat(data["as_of"])})


def _with_evidence(data):
    return {**data, "evidence": tuple(_evidence(e) for e in data.get("evidence", []))}


def _view(data):
    data = _with_evidence(data)
    return AnalystView(**{**data, "conditions": tuple(data.get("conditions", ())),
                          "context": tuple(data.get("context", ()))})


def report_from_dict(data):
    games = [GameLog(**{**g, "completed_at": datetime.fromisoformat(g["completed_at"]),
                       "evidence": _evidence(g["evidence"])}) for g in data["games"]]
    offers = [PropOffer(**{**o, "evidence": _evidence(o["evidence"])}) for o in data.get("offers", [])]
    critical = [CriticalInput(**{**c, "evidence": _evidence(c["evidence"]) if c.get("evidence") else None})
                for c in data.get("critical_inputs", [])]
    return research_prop(data["player"], data["stat"], games, season=data["season"],
                         current_role=data["current_role"], as_of=datetime.fromisoformat(data["as_of"]),
                         thresholds=data.get("thresholds", []), offers=offers, critical_inputs=critical,
                         situations=data.get("situations"),
                         reference_lines=[ReferenceLine(**r) for r in data.get("reference_lines", [])],
                         analyst_view=_view(data["analyst_view"]) if data.get("analyst_view") else None,
                         forecast=Forecast(**_with_evidence(data["forecast"])) if data.get("forecast") else None,
                         projection=VolumeProjection(**data["projection"]) if data.get("projection") else None,
                         value_check=data.get("value_check", False),
                         disagreement_review=DisagreementReview(**_with_evidence(data["disagreement_review"]))
                         if data.get("disagreement_review") else None,
                         market_gap_explanation=data.get("market_gap_explanation"),
                         shrink_weight=data.get("shrink_weight", 0.25))


def _parse_tag_value(text):
    """CLI situation values: true/false, numbers, 'a,b,c' lists, 'lo..hi' ranges, else text."""
    if ".." in text:
        lo, hi = text.split("..", 1)
        return {"min": float(lo) if lo else None, "max": float(hi) if hi else None}
    if "," in text:
        return [_parse_tag_value(part) for part in text.split(",") if part]
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    try:
        number = float(text)
        return int(number) if number.is_integer() and "." not in text else number
    except ValueError:
        return text


def _find_player(players, query):
    if query in players:
        return query
    def plain(name):      # nba_api writes "Jokić", most other sources "Jokic"
        return "".join(ch for ch in unicodedata.normalize("NFKD", name.lower()) if not unicodedata.combining(ch))
    matches = ([k for k in players if plain(k) == plain(query)]
               or [k for k in players if plain(query) in plain(k)])
    if len(matches) != 1:
        raise SystemExit(f"error: player {query!r} matches {matches or 'nothing'} in the logs file")
    return matches[0]


def quick_spec(logs, args):
    """Build a report spec from a game-log builder's output and the quick-mode arguments."""
    key = _find_player(logs["players"], args.player)
    entry = logs["players"][key]
    if not entry["games"]:
        raise SystemExit(f"error: no games for {key}: {entry.get('warnings')}")
    latest = max(entry["games"], key=lambda g: g["completed_at"])
    situations = {}
    if args.suggested:
        if not entry.get("upcoming"):
            raise SystemExit("error: --suggested needs logs built with the next game (--next / --next-date)")
        situations.update(entry["upcoming"]["situations"])
    for item in args.situation or []:
        tag, sep, value = item.partition("=")
        if not sep or not tag:
            raise SystemExit(f"error: --situation expects TAG=VALUE, got {item!r}")
        situations[tag] = _parse_tag_value(value)
    spec = dict(player=key, stat=args.stat, games=entry["games"],
                season=args.season or latest["season"],
                current_role=args.current_role or latest["role"],
                as_of=args.as_of or datetime.now().astimezone().isoformat(),
                thresholds=args.threshold or [], situations=situations or None,
                reference_lines=[dict(label=args.line_label, line=line) for line in args.line or []])
    if args.volume_stat:
        spec["projection"] = dict(volume_stat=args.volume_stat, volume=args.volume,
                                  volume_why=args.volume_why, context=args.context,
                                  context_why=args.context_why)
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path, nargs="?", help="Full mode: JSON report specification or {reports: [...]} board")
    parser.add_argument("--output", type=Path, help="Save reproducible JSON research records")
    parser.add_argument("--markdown", type=Path, help="Save readable research reports")
    quick = parser.add_argument_group("quick mode (instead of an input file)")
    quick.add_argument("--logs", type=Path, help="Output of nfl_game_logs.py or nba_game_logs.py")
    quick.add_argument("--player", help="Player key in the logs file (unique substring accepted)")
    quick.add_argument("--stat", help="Stat name in the game records, e.g. receptions, points, pra")
    quick.add_argument("--line", type=float, action="append", help="Line to compare against; repeat for alternates")
    quick.add_argument("--line-label", default="line checked by the analyst", help="Label for --line values")
    quick.add_argument("--situation", action="append", metavar="TAG=VALUE",
                       help="Split, e.g. opponent=DAL, prime_time=true, opponent=BAL,PIT, team_spread=-7..-3")
    quick.add_argument("--suggested", action="store_true", help="Use the builder's suggested situations for the next game")
    quick.add_argument("--current-role", help="Comparable role (default: the latest game's role)")
    quick.add_argument("--season", help="Season for the season/current-role windows (default: latest game's)")
    quick.add_argument("--threshold", type=int, action="append", help="At-least count to tabulate; repeatable")
    quick.add_argument("--volume-stat", help="Volume for the projection: minutes, targets, rushing_attempts ...")
    quick.add_argument("--volume", type=float, help="Projected volume from current reporting (needs --volume-why)")
    quick.add_argument("--volume-why", default="")
    quick.add_argument("--context", type=float, default=1.0, help="Projection multiplier (needs --context-why)")
    quick.add_argument("--context-why", default="")
    quick.add_argument("--as-of", help="Analysis cutoff, ISO time with offset (default: now)")
    args = parser.parse_args(argv)
    if (args.input is None) == (args.logs is None):
        parser.error("give either a JSON input file (full mode) or --logs (quick mode)")
    if args.logs and not (args.player and args.stat):
        parser.error("quick mode needs --player and --stat")
    source = args.input or args.logs
    paths = [p.resolve() for p in (source, args.output, args.markdown) if p is not None]
    if len(paths) != len(set(paths)):
        parser.error("input, JSON output and Markdown output must use distinct paths")
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    if args.logs:
        season = args.season
        if season is not None and season.isdigit():
            args.season = int(season)
        data = quick_spec(data, args)
    reports = [report_from_dict(item) for item in (data["reports"] if "reports" in data else [data])]
    rendered = "\n".join(render_report(r) for r in reports)
    if args.output:
        args.output.write_text(json.dumps(dict(report_version=REPORT_VERSION, reports=reports), indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(rendered, encoding="utf-8")
    if not args.markdown:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
        print(rendered)


if __name__ == "__main__":
    main()
