"""Research-first NFL prop reports from attributable game logs and optional forecasts.

Historical production, analyst judgment and model value stay separate. No hit-rate,
sample-size or model-verdict filter hides candidates. This module does not fetch data
or turn a historical hit rate into a forecast. Run with --help for the JSON interface.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import json
import math
from pathlib import Path

try:
    from sports_sim import american_to_prob, prop_over_under_push
except ImportError:
    from sim_toolkit import american_to_prob, prop_over_under_push
from track_a_evaluator import (CriticalInput, DisagreementReview, Evidence, Quote,
                               evaluate, prop_model)

REPORT_VERSION = "1.0.0"
COUNT_STATS = {"receptions", "targets", "routes", "snaps", "team_pass_attempts",
               "passing_attempts", "passing_completions", "passing_tds",
               "rushing_attempts", "rushing_tds", "receiving_tds"}
OPPORTUNITY_STATS = ("targets", "routes", "snaps", "team_pass_attempts",
                     "passing_attempts", "rushing_attempts")


def _time(value, name):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    return value


def _number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be non-empty text")


@dataclass(frozen=True)
class GameLog:
    """One completed game for one player. None is missing; an observed zero is zero.

    role identifies a comparable usage regime, not just a position (e.g. 'starting TE
    with QB1'). Inactive games are retained in the audit but excluded from appearances.
    """
    game_id: str
    completed_at: datetime
    season: int
    role: str
    stats: dict
    evidence: Evidence
    participated: bool = True

    def __post_init__(self):
        _text(self.game_id, "game_id")
        _text(self.role, "role")
        _time(self.completed_at, "completed_at")
        if isinstance(self.season, bool) or not isinstance(self.season, int):
            raise ValueError("season must be an integer")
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
        if self.evidence.kind not in ("observed", "user_supplied", "derived"):
            raise ValueError("a game log must have attributable results, not an assumed outcome")


@dataclass(frozen=True)
class AnalystView:
    """The analyst owns this view. A model PASS cannot rewrite or suppress it."""
    selection: str
    stance: str                     # recommend, lean, watch, avoid
    reason: str
    counterargument: str
    falsifier: str
    evidence: tuple = ()
    conditions: tuple = ()

    def __post_init__(self):
        if self.stance not in ("recommend", "lean", "watch", "avoid"):
            raise ValueError("analyst stance must be recommend, lean, watch or avoid")
        for name in ("selection", "reason", "counterargument", "falsifier"):
            _text(getattr(self, name), name)
        if not all(isinstance(e, Evidence) for e in self.evidence):
            raise ValueError("analyst evidence must contain Evidence records")
        for condition in self.conditions:
            _text(condition, "condition")


@dataclass(frozen=True)
class Forecast:
    """Independent forward estimate, built from opportunity, rate and matchup evidence.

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
                minimum=min(observed) if observed else None, zeros=sum(v == 0 for v in observed))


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


def _evidence_dict(record):
    return {**asdict(record), "evidence": [e.to_dict() for e in record.evidence]}


def research_prop(player, stat, games, *, season, current_role, as_of, thresholds,
                  analyst_view=None, forecast=None, offers=(), critical_inputs=(),
                  disagreement_review=None, market_gap_explanation=None, shrink_weight=0.25):
    """Return every threshold and offer, even with no forecast, sparse data or model PASS.

    Windows are selected BEFORE missing observations are removed: last five appearances
    with one missing result cannot quietly become the last five known results. Recent
    windows may span seasons; current_role is restricted to the requested season.
    """
    for value, name in ((player, "player"), (stat, "stat"), (current_role, "current_role")):
        _text(value, name)
    _time(as_of, "as_of")
    if isinstance(season, bool) or not isinstance(season, int):
        raise ValueError("season must be an integer")
    if analyst_view is not None and not isinstance(analyst_view, AnalystView):
        raise ValueError("analyst_view must be an AnalystView")
    if forecast is not None and not isinstance(forecast, Forecast):
        raise ValueError("forecast must be a Forecast")
    thresholds = list(thresholds)
    if not all(_number(t) and float(t).is_integer() for t in thresholds):
        raise ValueError("NFL at-least thresholds must be whole numbers")
    if len(set(thresholds)) != len(thresholds):
        raise ValueError("thresholds must be unique")
    critical_inputs = tuple(critical_inputs)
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
    notes = ["Historical counts and percentiles describe this sample; they are not forecast probabilities or guaranteed minimums.",
             "Candidates are retained regardless of sample size, analyst stance or model verdict."]
    if len(windows["current_role"]) < 5:
        notes.append("Fewer than five comparable-role appearances: discuss the small sample and use sourced longer-term context.")
    if any(r.stats.get(stat) is None for r in rows):
        notes.append("Some results are missing; hit-rate denominators use observed results and disclose the missing count.")
    if any(r.evidence.kind == "derived" for r in rows):
        notes.append("Derived game results require the upstream source and transformation in their evidence notes.")
    if analyst_view:
        if any(e.as_of > as_of for e in analyst_view.evidence):
            raise ValueError("analyst evidence is after the analysis cutoff")
        if analyst_view.stance == "recommend" and not analyst_view.evidence:
            notes.append("Analyst recommendation has no attached evidence references; verify its factual basis before acting.")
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
        else:
            item["unresolved"].append("No independent forecast supplied; historical hits are not substituted for a model.")
        if offer.other_side_odds is None:
            item["unresolved"].append("Opposite price at the same book and line unavailable; no clean two-way devig or model-value verdict.")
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
    if not priced:
        notes.append("No quote supplied: analyst selections are watchlist or conditional ideas until an actual line and price are checked.")
    report = dict(report_version=REPORT_VERSION, player=player, stat=stat, season=season,
                  current_role=current_role, as_of=as_of.isoformat(),
                  analyst_view=_evidence_dict(analyst_view) if analyst_view else None,
                  forecast=_evidence_dict(forecast) if forecast else None,
                  windows={k: _summary(v, stat) for k, v in windows.items()},
                  thresholds=[dict(at_least=t, windows={k: _hits(v, stat, t) for k, v in windows.items()})
                              for t in sorted(thresholds)],
                  opportunity={s: {k: _summary(v, s) for k, v in windows.items()}
                               for s in OPPORTUNITY_STATS if s != stat and any(s in r.stats for r in rows)},
                  offers=priced, excluded=excluded,
                  sources=[dict(game_id=r.game_id, completed_at=r.completed_at.isoformat(),
                                season=r.season, role=r.role, evidence=r.evidence.to_dict()) for r in rows],
                  notes=notes)
    return report


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def render_report(report):
    """Human-readable report. Never hide an analyst view behind a model verdict."""
    lines = [f"## {_cell(report['player'])}: {_cell(report['stat'])}", "",
             f"As of {report['as_of']}; comparable role: {_cell(report['current_role'])}.", ""]
    view = report["analyst_view"]
    if view:
        lines += [f"**Analyst view: {view['stance'].upper()} — {_cell(view['selection'])}**", "",
                  view["reason"], "", f"Counterargument: {view['counterargument']}",
                  f"What changes the view: {view['falsifier']}"]
        lines += [f"Condition: {c}" for c in view["conditions"]]
        lines += [f"Source: {e['ref']} (as of {e['as_of']})" for e in view["evidence"]]
    else:
        lines += ["**Analyst view: open for review.** No model verdict decides the analyst's opinion."]
    lines += ["", "Historical threshold support (hits / observed appearances; missing results shown):", "",
              "| At least | Last 5 | Last 10 | Season | Current role |",
              "|---|---|---|---|---|"]
    for threshold in report["thresholds"]:
        cells = []
        for name in ("last_5", "last_10", "season", "current_role"):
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
    if report["forecast"]:
        f = report["forecast"]
        lines += ["", f"Independent projection: mean {f['mean']:g}; {f['distribution']}; SD {f['sd']}; "
                  f"status {f['model_status']}. {f['method']}"]
    for offer in report["offers"]:
        lines += ["", f"**Price: {offer['side']} {offer['line']:g} at {offer['odds']:+g}, {_cell(offer['book'])}**",
                  f"Seen {offer['evidence']['as_of']} ({offer['evidence']['kind']}: {offer['evidence']['ref']})."]
        lines.append(f"Price break-even among settled bets: {offer['break_even']:.1%}.")
        h = offer["historical"]["current_role"]
        lines.append(f"Current-role history at this exact line: {h['wins']} wins / {h['pushes']} pushes / {h['losses']} losses; {h['missing']} missing.")
        settlement = offer["forecast_settlement"]
        if settlement:
            lines.append(f"Independent forecast at this line: win {settlement['p_win']:.1%} / "
                         f"push {settlement['p_push']:.1%} / loss {settlement['p_loss']:.1%}.")
        evaluation = offer["model_evaluation"]
        if evaluation:
            n = evaluation["numbers"]
            lines.append(f"Model value: {evaluation['status']} (separate from analyst view).")
            if n:
                lines.append(f"Adjusted win probability among settled bets: {n['p_shrunk_given_settled']:.1%}; "
                             f"edge {n['edge']:+.1%}; EV {n['ev_per_unit']:+.4f} per unit.")
                if n.get("break_even_american_odds") is not None:
                    lines.append(f"Price reference for this adjusted estimate: better than {n['break_even_american_odds']:+.2f} at this line; re-evaluate any new quote.")
            review = evaluation["context"].get("disagreement_review")
            if review:
                lines.append(f"Large-gap review: {review['explanation']}")
                lines += [f"- {key.replace('_', ' ')}: {review[key]}"
                          for key in ("quote_check", "input_check", "distribution_check")]
            lines += [f"- {reason}" for key in ("errors", "diagnostic_reasons", "pass_reasons")
                      for reason in evaluation[key]]
        else:
            lines.append("Model value: not evaluated; candidate retained.")
        lines += [f"- {reason}" for reason in offer["unresolved"]]
    lines += ["", *[f"- {note}" for note in report["notes"]], ""]
    return "\n".join(lines)


def _evidence(data):
    return Evidence(**{**data, "as_of": datetime.fromisoformat(data["as_of"])})


def _with_evidence(data):
    return {**data, "evidence": tuple(_evidence(e) for e in data.get("evidence", []))}


def report_from_dict(data):
    games = [GameLog(**{**g, "completed_at": datetime.fromisoformat(g["completed_at"]),
                       "evidence": _evidence(g["evidence"])}) for g in data["games"]]
    offers = [PropOffer(**{**o, "evidence": _evidence(o["evidence"])}) for o in data.get("offers", [])]
    critical = [CriticalInput(**{**c, "evidence": _evidence(c["evidence"]) if c.get("evidence") else None})
                for c in data.get("critical_inputs", [])]
    return research_prop(data["player"], data["stat"], games, season=data["season"],
                         current_role=data["current_role"], as_of=datetime.fromisoformat(data["as_of"]),
                         thresholds=data["thresholds"], offers=offers, critical_inputs=critical,
                         analyst_view=AnalystView(**_with_evidence(data["analyst_view"])) if data.get("analyst_view") else None,
                         forecast=Forecast(**_with_evidence(data["forecast"])) if data.get("forecast") else None,
                         disagreement_review=DisagreementReview(**_with_evidence(data["disagreement_review"]))
                         if data.get("disagreement_review") else None,
                         market_gap_explanation=data.get("market_gap_explanation"),
                         shrink_weight=data.get("shrink_weight", 0.25))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON report specification or {reports: [...]} board")
    parser.add_argument("--output", type=Path, help="Save reproducible JSON research records")
    parser.add_argument("--markdown", type=Path, help="Save readable research reports")
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.input, args.output, args.markdown) if p is not None]
    if len(paths) != len(set(paths)):
        parser.error("input, JSON output and Markdown output must use distinct paths")
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    reports = [report_from_dict(item) for item in (data["reports"] if "reports" in data else [data])]
    rendered = "\n".join(render_report(r) for r in reports)
    if args.output:
        args.output.write_text(json.dumps(dict(report_version=REPORT_VERSION, reports=reports), indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(rendered, encoding="utf-8")
    if not args.markdown:
        print(rendered)


if __name__ == "__main__":
    main()
