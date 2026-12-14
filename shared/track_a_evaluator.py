"""
track_a_evaluator.py — optional price math (EV / model verdict), only when the user asks.

Shared by both sports (game markets are NFL-modeled; player props work for any sport through
prop_research.py's value_check). The "Track A" name is a legacy label from when the NFL
workflow was model-first; the default workflow is now performance against the line
(shared/PROP-RESEARCH.md), and this module never ranks or vetoes those picks.

The math helpers in `sports_sim` / `sim_toolkit.py` compute numbers; they do not decide
that a wager has demonstrated model value. `evaluate()` is the only path from those
numbers to a model-qualified BET. Analyst recommendations are a separate judgment;
a model PASS never prevents researching or discussing a candidate. BET requires:

  * a game/market identity and an actual quote (book, line, both sides' prices, when and
    where it was seen) — an assumed or estimated price is diagnostic only;
  * evidence references with effective times for the model inputs;
  * every critical input (starting QB, key availability) confirmed by dated evidence;
  * a typed settlement distribution (win / push / loss) at the quoted line, from a model
    whose status permits staking;
  * for game markets, an INDEPENDENT projection that passes the market anchor and a
    priced distribution whose mean and SD match it, built from opponent-adjusted ratings
    that start from a named team-strength prior (otherwise diagnostic only);
  * the KBA 09 Track A edge rules: shrink at w in [0.15, 0.35], post-shrink edge of at
    least 2 points over the devigged market AND positive push-aware EV at the offered
    price, evidence-backed review of large disagreements, and no decision flip across
    stated scenarios.

Outcomes are kept apart: BET, PASS (an analytic verdict with reasons), DIAGNOSTIC
(numbers computed but ineligible for staking) and ERROR (invalid or inconsistent input;
never a verdict). Quantified value claims go through this function. Qualitative analyst
recommendations must not be presented as model-qualified BETs or proven positive EV.

Uses the NFL engine's `sports_sim` package when it is importable, otherwise the standalone
`sim_toolkit.py` beside it in shared/ (the two are checked against each other in tests).
Requires numpy and scipy only.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional

from scipy import stats

try:
    from sports_sim import (EMPIRICAL_SD, american_to_prob, devig, ev_with_push,
                            kelly_with_push, market_anchor_check, overround, shrink_to_market)
except ImportError:  # chat sandbox with only the standalone file
    from sim_toolkit import (EMPIRICAL_SD, american_to_prob, devig, ev_with_push,  # type: ignore
                             kelly_with_push, market_anchor_check, overround, shrink_to_market)

__all__ = [
    "EVALUATOR_VERSION", "Policy", "Evidence", "Quote", "Settlement", "Scenario",
    "ModelResult", "GameProjection", "MarketLines", "CriticalInput", "DisagreementReview", "Evaluation",
    "evaluate", "spread_model", "total_model", "prop_model", "LOG_COLUMNS",
]

EVALUATOR_VERSION = "1.2.0"
_PROB_TOL = 1e-12

EVIDENCE_KINDS = ("observed", "user_supplied", "derived", "assumption")
MARKETS = ("spread", "total", "moneyline", "player_prop", "parlay")
GAME_MARKETS = ("spread", "total", "moneyline")
MODEL_STATUSES = ("baseline", "validated", "uncalibrated_heuristic")
STAKEABLE_STATUSES = ("baseline", "validated")


def _finite(v) -> bool:
    if isinstance(v, bool):
        return False
    try:
        return math.isfinite(float(v))
    except (TypeError, ValueError):
        return False


def _aware(dt, name):
    if not isinstance(dt, datetime) or dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    return dt


# --------------------------------------------------------------------------- #
# Policy: KBA 09 Track A numbers. Callers may tighten them, never loosen them.
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Policy:
    min_edge: float = 0.02                 # post-shrink edge over the devigged market
    shrink_low: float = 0.15               # allowed model weight w
    shrink_high: float = 0.35
    investigate_gap: float = 0.05          # name what the market is missing
    review_gap: float = 0.08               # structured review, not a maximum permitted edge
    margin_tol: float = 2.0                # anchor: projected margin vs market
    total_tol: float = 3.0                 # anchor: projected total vs market
    moment_tol: float = 0.25               # priced mean vs anchored projection (points)
    sd_rel_tol: float = 0.15               # priced SD vs empirical table (relative)
    max_quote_age: timedelta = timedelta(minutes=60)
    max_status_age: timedelta = timedelta(hours=24)

    def __post_init__(self):
        loosened = [name for name, ok in (
            ("min_edge", self.min_edge >= 0.02),
            ("shrink_low", self.shrink_low >= 0.15),
            ("shrink_high", self.shrink_high <= 0.35 and self.shrink_low <= self.shrink_high),
            ("investigate_gap", 0 < self.investigate_gap <= 0.05),
            ("review_gap", self.investigate_gap <= self.review_gap <= 0.08),
            ("margin_tol", 0 < self.margin_tol <= 2.0),
            ("total_tol", 0 < self.total_tol <= 3.0),
            ("moment_tol", 0 < self.moment_tol <= 0.25),
            ("sd_rel_tol", 0 < self.sd_rel_tol <= 0.15),
            ("max_quote_age", timedelta(0) < self.max_quote_age <= timedelta(hours=24)),
            ("max_status_age", timedelta(0) < self.max_status_age <= timedelta(hours=72)),
        ) if not ok]
        if loosened:
            raise ValueError(f"Track A policy may only be tightened; invalid: {loosened}")


# --------------------------------------------------------------------------- #
# Typed inputs
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Evidence:
    """Where a fact or number came from and when it was true.

    kind: 'observed' (a captured source), 'user_supplied' (a paste in chat),
    'derived' (computed from other evidence), 'assumption' (a labeled prior or estimate).
    """
    ref: str
    kind: str
    as_of: datetime
    note: str = ""

    def __post_init__(self):
        if not isinstance(self.ref, str) or not self.ref.strip():
            raise ValueError("evidence ref must be a non-empty string")
        if self.kind not in EVIDENCE_KINDS:
            raise ValueError(f"evidence kind must be one of {EVIDENCE_KINDS}")
        _aware(self.as_of, "evidence as_of")

    def to_dict(self):
        return {"ref": self.ref, "kind": self.kind, "as_of": self.as_of.isoformat(), "note": self.note}


@dataclass(frozen=True)
class Quote:
    """One executable price and the opposite side at the SAME book and line.

    line is the selection's own line: +3.5 for the dog, -3.5 for the favorite, 44.5 for a
    total or prop, None for a moneyline.
    """
    game_id: str
    market: str
    selection: str
    line: Optional[float]
    odds: float
    other_side_odds: float
    book: str
    evidence: Evidence

    def __post_init__(self):
        for name in ("game_id", "selection", "book"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"quote {name} must be a non-empty string")
        if self.market not in MARKETS:
            raise ValueError(f"market must be one of {MARKETS}")
        if self.market == "moneyline":
            if self.line is not None:
                raise ValueError("a moneyline quote has no line")
        elif not _finite(self.line):
            raise ValueError(f"a {self.market} quote needs a finite line")
        american_to_prob(self.odds)
        american_to_prob(self.other_side_odds)
        if not isinstance(self.evidence, Evidence):
            raise ValueError("quote evidence must be an Evidence record")


@dataclass(frozen=True)
class Settlement:
    """Probabilities of win, push (stake refunded) and loss for the quoted selection."""
    p_win: float
    p_push: float
    p_loss: float

    def __post_init__(self):
        probs = (self.p_win, self.p_push, self.p_loss)
        if not all(_finite(p) and 0 <= p <= 1 for p in probs):
            raise ValueError(f"settlement probabilities must be finite in [0, 1], got {probs}")
        if abs(sum(probs) - 1) > 1e-9:
            raise ValueError(f"settlement probabilities must sum to 1, got {sum(probs)}")

    @property
    def settled(self):
        return self.p_win + self.p_loss

    @property
    def p_win_given_settled(self):
        if self.settled == 0:
            raise ValueError("settlement has no probability of a decided bet")
        return self.p_win / self.settled


@dataclass(frozen=True)
class Scenario:
    """A plausible state of a critical uncertainty, priced separately (KBA 07 A5)."""
    label: str
    settlement: Settlement

    def __post_init__(self):
        if not self.label or not isinstance(self.settlement, Settlement):
            raise ValueError("a scenario needs a label and a Settlement")


@dataclass(frozen=True)
class ModelResult:
    """The priced distribution for the quoted selection at the quoted line.

    priced_mean / priced_sd are the moments of the distribution actually priced (home
    margin for spreads and moneylines, game total for totals); they are required for
    game markets so the anchor and variance checks apply to what was priced.
    """
    settlement: Settlement
    model: str
    model_status: str
    method: str
    line: Optional[float]
    inputs: tuple
    priced_mean: Optional[float] = None
    priced_sd: Optional[float] = None
    integer_settled: bool = True
    scenarios: tuple = ()

    def __post_init__(self):
        if not isinstance(self.settlement, Settlement):
            raise ValueError("model settlement must be a Settlement")
        if self.model_status not in MODEL_STATUSES:
            raise ValueError(f"model_status must be one of {MODEL_STATUSES}")
        if not self.model or not self.method:
            raise ValueError("model id and method description are required")
        if not self.inputs or not all(isinstance(e, Evidence) for e in self.inputs):
            raise ValueError("model inputs must be a non-empty tuple of Evidence records")
        for name in ("priced_mean", "priced_sd"):
            v = getattr(self, name)
            if v is not None and not _finite(v):
                raise ValueError(f"{name} must be finite")
        if self.priced_sd is not None and self.priced_sd <= 0:
            raise ValueError("priced_sd must be positive")
        if not all(isinstance(s, Scenario) for s in self.scenarios):
            raise ValueError("scenarios must be Scenario records")


@dataclass(frozen=True)
class GameProjection:
    """The independent (pre-market) projection and the assumptions behind it."""
    home: str
    away: str
    margin: float
    total: float
    venue: str                        # 'home' (home team's stadium) or 'neutral'
    hfa: float
    sample_window: str
    opponent_adjusted: bool
    priors: tuple = ()                # (name, value, Evidence) for every named prior
    strength_prior: str = ""          # the team-strength prior the ratings shrink toward (KBA 02)

    def __post_init__(self):
        if not (_finite(self.margin) and _finite(self.total) and _finite(self.hfa)) or self.total <= 0:
            raise ValueError("projection margin/total/hfa must be finite and total positive")
        if self.venue not in ("home", "neutral"):
            raise ValueError("venue must be 'home' or 'neutral'")
        if self.venue == "neutral" and self.hfa != 0:
            raise ValueError("a neutral-site projection must use hfa=0")
        if not self.sample_window:
            raise ValueError("sample_window is required (e.g. '2026 Weeks 1-4')")
        for prior in self.priors:
            if len(prior) != 3 or not isinstance(prior[2], Evidence):
                raise ValueError("priors must be (name, value, Evidence) triples")


@dataclass(frozen=True)
class MarketLines:
    """Current market spread (home) and total used for the anchor, with provenance."""
    spread_home: float
    total: float
    evidence: Evidence

    def __post_init__(self):
        if not (_finite(self.spread_home) and _finite(self.total)):
            raise ValueError("market lines must be finite")
        if not isinstance(self.evidence, Evidence):
            raise ValueError("market lines need an Evidence record")


@dataclass(frozen=True)
class CriticalInput:
    """A fact that could flip the decision (starting QB, a key lineman, weather)."""
    name: str
    status: str                       # 'confirmed', 'unconfirmed' or 'unknown'
    detail: str = ""
    evidence: Optional[Evidence] = None

    def __post_init__(self):
        if self.status not in ("confirmed", "unconfirmed", "unknown"):
            raise ValueError("critical input status must be confirmed, unconfirmed or unknown")
        if self.status == "confirmed" and (
                self.evidence is None or self.evidence.kind not in ("observed", "user_supplied")):
            raise ValueError(f"confirmed critical input {self.name!r} needs observed or user-supplied evidence")


@dataclass(frozen=True)
class DisagreementReview:
    """Explain a large gap after checking the quote, inputs and distribution.

    This records the analyst's investigation; it is not an approval workflow or proof
    of calibration. It never replaces freshness, settlement, anchor or EV checks.
    """
    explanation: str
    quote_check: str
    input_check: str
    distribution_check: str
    evidence: tuple

    def __post_init__(self):
        for name in ("explanation", "quote_check", "input_check", "distribution_check"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"disagreement review {name} must explain the finding")
        if not self.evidence or not all(isinstance(e, Evidence) for e in self.evidence):
            raise ValueError("disagreement review needs Evidence records")
        if not any(e.kind in ("observed", "user_supplied") for e in self.evidence):
            raise ValueError("disagreement review needs at least one observed or user-supplied source")


# --------------------------------------------------------------------------- #
# Model adapters for the library's outputs
# --------------------------------------------------------------------------- #

def spread_model(result: dict, *, side: str, line: float, inputs, method: str, scenarios=()) -> ModelResult:
    """Wrap nfl_spread_cover_prob() output for the quoted side ('home' or 'away').

    line is the selection's own line. The result must have been computed at the matching
    home spread: line for the home side, -line for the away side.
    """
    expected = line if side == "home" else -line if side == "away" else None
    if expected is None:
        raise ValueError("side must be 'home' or 'away'")
    if result.get("spread_home") != expected:
        raise ValueError(f"result priced spread_home={result.get('spread_home')}, quote needs {expected}")
    if side == "home":
        s = Settlement(result["p_cover"], result["p_push"], result["p_loss"])
    else:
        s = Settlement(result["p_loss"], result["p_push"], result["p_cover"])
    return ModelResult(settlement=s, model=result["model"], model_status=result["model_status"],
                       method=method, line=line, inputs=tuple(inputs), priced_mean=result["mean"],
                       priced_sd=result["sd"], scenarios=tuple(scenarios))


def total_model(proj_total: float, *, line: float, side: str, inputs, method: str,
                total_sd: float = None, scenarios=()) -> ModelResult:
    """Continuous normal game total (KBA 05 §2). No push mass: whole-number totals PASS."""
    sd =EMPIRICAL_SD["NFL"]["total_sd"] if total_sd is None else total_sd
    if side not in ("over", "under"):
        raise ValueError("side must be 'over' or 'under'")
    if not (_finite(proj_total) and _finite(line) and _finite(sd) and sd > 0):
        raise ValueError("total, line and SD must be finite; SD positive")
    over = float(stats.norm.sf(line, proj_total, sd))
    s = Settlement(over, 0.0, 1 - over) if side == "over" else Settlement(1 - over, 0.0, over)
    return ModelResult(settlement=s, model="normal_continuous_v1", model_status="baseline",
                       method=method, line=line, inputs=tuple(inputs), priced_mean=proj_total,
                       priced_sd=sd, scenarios=tuple(scenarios))


def prop_model(over_push_under, *, side: str, line: float, model: str, inputs, method: str,
               model_status: str = "baseline", scenarios=()) -> ModelResult:
    """Wrap prop_over_under_push() output (over, push, under) for the quoted side."""
    over, push, under = over_push_under
    if side not in ("over", "under"):
        raise ValueError("side must be 'over' or 'under'")
    s = Settlement(over, push, under) if side == "over" else Settlement(under, push, over)
    return ModelResult(settlement=s, model=model, model_status=model_status, method=method,
                       line=line, inputs=tuple(inputs), scenarios=tuple(scenarios))


# --------------------------------------------------------------------------- #
# Evaluation
# --------------------------------------------------------------------------- #

LOG_COLUMNS = (
    "evaluated_at", "status", "game_id", "market", "selection", "line", "book", "odds",
    "other_side_odds", "quote_time", "probability_basis", "p_model_win", "p_model_push",
    "p_model_loss", "p_fair", "p_shrunk", "shrink_weight", "edge", "ev_per_unit", "model",
    "model_status", "reasons", "stake_units", "closing_line", "closing_odds",
    "closing_other_side_odds", "result",
)


@dataclass
class Check:
    name: str
    passed: Optional[bool]
    detail: str


@dataclass
class Evaluation:
    status: str
    pass_reasons: list
    diagnostic_reasons: list
    errors: list
    checks: list
    numbers: dict
    scenarios: list
    context: dict
    evaluated_at: datetime
    evaluator_version: str = EVALUATOR_VERSION

    @property
    def actionable(self) -> bool:
        return self.status == "BET"

    def to_record(self) -> dict:
        """JSON-serializable record for the bet log and later calibration/CLV work."""
        return {"evaluator_version": self.evaluator_version,
                "evaluated_at": self.evaluated_at.isoformat(), "status": self.status,
                "actionable": self.actionable, "pass_reasons": self.pass_reasons,
                "diagnostic_reasons": self.diagnostic_reasons, "errors": self.errors,
                "checks": [asdict(c) for c in self.checks], "numbers": self.numbers,
                "scenarios": self.scenarios, "context": self.context}

    def to_json(self) -> str:
        return json.dumps(self.to_record(), indent=2)

    def log_row(self) -> dict:
        """One flat row (LOG_COLUMNS). Closing prices and result are filled in after the game."""
        q, n, m = self.context.get("quote") or {}, self.numbers, self.context.get("model") or {}
        model_s = n.get("model_settlement") or {}
        row = {
            "evaluated_at": self.evaluated_at.isoformat(), "status": self.status,
            "game_id": q.get("game_id"), "market": q.get("market"), "selection": q.get("selection"),
            "line": q.get("line"), "book": q.get("book"), "odds": q.get("odds"),
            "other_side_odds": q.get("other_side_odds"), "quote_time": (q.get("evidence") or {}).get("as_of"),
            "probability_basis": "win/push/loss; edge on P(win | settled) vs two-way devigged market",
            "p_model_win": model_s.get("p_win"), "p_model_push": model_s.get("p_push"),
            "p_model_loss": model_s.get("p_loss"), "p_fair": n.get("p_fair"),
            "p_shrunk": n.get("p_shrunk_given_settled"), "shrink_weight": n.get("shrink_weight"),
            "edge": n.get("edge"), "ev_per_unit": n.get("ev_per_unit"), "model": m.get("model"),
            "model_status": m.get("model_status"),
            "reasons": "; ".join(self.errors + self.diagnostic_reasons + self.pass_reasons),
        }
        return {c: row.get(c) for c in LOG_COLUMNS}

    def to_brief(self) -> str:
        """Inputs -> Method -> Anchor check -> Numbers -> Verdict (KBA 11 Track A format)."""
        q, n, ctx = self.context.get("quote") or {}, self.numbers, self.context
        lines = [f"## Track A evaluation: {q.get('selection', '?')} — {self.status}", ""]
        lines.append("**Inputs**")
        if q:
            ev = q["evidence"]
            lines.append(f"- Quote: {q['book']} {q['selection']} at {q['odds']:+g} "
                         f"(other side {q['other_side_odds']:+g}); seen {ev['as_of']} "
                         f"[{ev['kind']}: {ev['ref']}]")
        proj = ctx.get("projection")
        if proj:
            lines.append(f"- Independent projection: {proj['home']} {proj['margin']:+.2f} vs {proj['away']}, "
                         f"total {proj['total']:.2f}; venue {proj['venue']}, HFA {proj['hfa']}; window "
                         f"{proj['sample_window']}; opponent-adjusted: {'yes' if proj['opponent_adjusted'] else 'NO'}")
            lines.append(f"  - team-strength prior: {(proj['strength_prior'] or '').strip() or 'NONE'}")
            for name, value, ev in proj["priors"]:
                lines.append(f"  - prior {name} = {value} [{ev['kind']}: {ev['ref']}, {ev['as_of']}]")
        for ev in (ctx.get("model") or {}).get("inputs", []):
            lines.append(f"- Evidence: {ev['ref']} ({ev['kind']}, as of {ev['as_of']})"
                         + (f" — {ev['note']}" if ev["note"] else ""))
        for ci in ctx.get("critical_inputs", []):
            ev = ci.get("evidence")
            src = f" [{ev['kind']}: {ev['ref']}, {ev['as_of']}]" if ev else ""
            lines.append(f"- Critical: {ci['name']} — {ci['status'].upper()}"
                         + (f" ({ci['detail']})" if ci["detail"] else "") + src)
        m = ctx.get("model") or {}
        lines += ["", "**Method**",
                  f"- {m.get('model', '?')} ({m.get('model_status', '?')}): {m.get('method', '')}"]
        if m.get("priced_mean") is not None:
            lines.append(f"- Priced distribution: mean {m['priced_mean']:.3f}, SD {m['priced_sd']:.3f}")
        review = ctx.get("disagreement_review")
        if review:
            lines.append(f"- Disagreement review: {review['explanation']}")
            for name in ("quote_check", "input_check", "distribution_check"):
                lines.append(f"  - {name.replace('_', ' ')}: {review[name]}")
            for source in review["evidence"]:
                lines.append(f"  - Review evidence: {source['ref']} ({source['kind']}, as of {source['as_of']})")
        lines += ["", "**Anchor check**"]
        anchor = [c for c in self.checks if c.name in ("anchor", "priced_mean", "variance")]
        lines += [f"- {c.name}: {'pass' if c.passed else 'FAIL' if c.passed is False else 'n/a'} — {c.detail}"
                  for c in anchor] or ["- not applicable (player prop: no game anchor)"]
        lines += ["", "**Numbers**"]
        if "p_fair" in n:
            s = n["model_settlement"]
            lines += [
                f"- Model: win {s['p_win']:.4f} / push {s['p_push']:.4f} / loss {s['p_loss']:.4f}; "
                f"P(win | settled) {n['p_model_given_settled']:.4f}",
                f"- Market (power devig, two-way, no push): {n['p_fair']:.4f}; overround {n['overround']:.2%}",
                f"- Shrunk at w={n['shrink_weight']}: {n['p_shrunk_given_settled']:.4f}",
                f"- Edge vs fair market: {n['edge']:+.4f}; margin above break-even "
                f"({n['break_even']:.4f}): {n['margin_above_break_even']:+.4f}",
                f"- EV per unit at the offered price (push refunds): {n['ev_per_unit']:+.4f}",
            ]
            if n.get("break_even_american_odds") is not None:
                lines.append(f"- Positive EV needs a price better than {n['break_even_american_odds']:+.2f} "
                             "at this line under this adjusted estimate; re-evaluate any new quote.")
        for sc in self.scenarios:
            lines.append(f"- Scenario '{sc['label']}': edge {sc['edge']:+.4f}, EV {sc['ev_per_unit']:+.4f}, "
                         f"{'qualifies' if sc['qualifies'] else 'does not qualify'}")
        lines += ["", f"**Verdict: {self.status}**"]
        for label, reasons in (("Error", self.errors), ("Diagnostic only", self.diagnostic_reasons),
                               ("PASS reason", self.pass_reasons)):
            lines += [f"- {label}: {r}" for r in reasons]
        lines.append("- This is the model-value verdict; report the analyst's view separately. "
                     "PASS does not discard the research candidate.")
        if self.status == "BET":
            lines.append(f"- Quarter-Kelly reference {n['kelly_reference']:.2%} of bankroll (cap 2%). KBA 08: "
                         "stake flat units unless your calibration is validated. Recheck the price and "
                         "status before placing; log the bet with both sides' prices.")
        return "\n".join(lines)


def _decision(settlement: Settlement, p_fair: float, w: float, odds: float, policy: Policy):
    q_model = settlement.p_win_given_settled
    q_shrunk = shrink_to_market(q_model, p_fair, w)
    shrunk = Settlement(q_shrunk * settlement.settled, settlement.p_push, (1 - q_shrunk) * settlement.settled)
    edge = q_shrunk - p_fair
    ev = ev_with_push(shrunk.p_win, shrunk.p_push, shrunk.p_loss, odds)
    return q_model, q_shrunk, shrunk, edge, ev, (edge + _PROB_TOL >= policy.min_edge and ev > 0)


def evaluate(quote: Quote, model: ModelResult, *, critical_inputs=(), projection: GameProjection = None,
             market_lines: MarketLines = None, shrink_weight: float = 0.25,
             market_gap_explanation: str = None, mode: str = "actionable",
             policy: Policy = None, now: datetime = None,
             disagreement_review: DisagreementReview = None) -> Evaluation:
    """Run every Track A gate and return BET, PASS, DIAGNOSTIC or ERROR with reasons.

    mode='diagnostic' computes the same numbers but can never return BET.
    """
    now = now or datetime.now(timezone.utc)
    policy = policy or Policy()
    errors, diagnostic, passes, checks, scenarios = [], [], [], [], []
    numbers, context = {}, {"critical_inputs": []}

    def finish(status=None):
        if status is None:
            status = "ERROR" if errors else "DIAGNOSTIC" if diagnostic else "PASS" if passes else "BET"
        return Evaluation(status=status, pass_reasons=passes, diagnostic_reasons=diagnostic,
                          errors=errors, checks=checks, numbers=numbers, scenarios=scenarios,
                          context=context, evaluated_at=now)

    try:
        _aware(now, "now")
        if not isinstance(policy, Policy):
            raise ValueError("policy must be a Policy")
        if not isinstance(quote, Quote) or not isinstance(model, ModelResult):
            raise ValueError("quote must be a Quote and model a ModelResult")
        critical_inputs = tuple(critical_inputs)
        if not all(isinstance(c, CriticalInput) for c in critical_inputs):
            raise ValueError("critical_inputs must be CriticalInput records")
        if disagreement_review is not None:
            if not isinstance(disagreement_review, DisagreementReview):
                raise ValueError("disagreement_review must be a DisagreementReview record")
            context["disagreement_review"] = {
                **asdict(disagreement_review),
                "evidence": [e.to_dict() for e in disagreement_review.evidence],
            }
            if any(e.as_of > now + timedelta(minutes=5) for e in disagreement_review.evidence):
                raise ValueError("disagreement review evidence is dated in the future")
        context["quote"] = {**asdict(quote), "evidence": quote.evidence.to_dict()}
        context["model"] = {k: v for k, v in asdict(model).items() if k not in ("settlement", "inputs", "scenarios")}
        context["model"]["inputs"] = [e.to_dict() for e in model.inputs]
        context["critical_inputs"] = [{**asdict(c), "evidence": c.evidence.to_dict() if c.evidence else None}
                                      for c in critical_inputs]
        if projection is not None:
            context["projection"] = {**asdict(projection),
                                     "priors": [(nm, v, ev.to_dict()) for nm, v, ev in projection.priors]}
        if market_lines is not None:
            context["market_lines"] = {**asdict(market_lines), "evidence": market_lines.evidence.to_dict()}

        if mode not in ("actionable", "diagnostic"):
            raise ValueError("mode must be 'actionable' or 'diagnostic'")
        if not (_finite(shrink_weight) and policy.shrink_low <= shrink_weight <= policy.shrink_high):
            raise ValueError(f"shrink weight {shrink_weight} is outside the policy range "
                             f"[{policy.shrink_low}, {policy.shrink_high}]")
        if model.line != quote.line:
            raise ValueError(f"model priced line {model.line} but the quote is {quote.line}")
        for label, ev in [("quote", quote.evidence)] + [(f"input {e.ref}", e) for e in model.inputs]:
            if ev.as_of > now + timedelta(minutes=5):
                raise ValueError(f"{label} evidence is dated in the future ({ev.as_of.isoformat()})")
        game_market = quote.market in GAME_MARKETS
        if game_market and (projection is None or market_lines is None):
            raise ValueError("game markets need the independent projection and the market lines for the anchor")
        if game_market and (model.priced_mean is None or model.priced_sd is None):
            raise ValueError("game markets need the priced distribution's mean and SD")

        # Prices: the quoted selection against the opposite side at the same book and line.
        p_fair = float(devig([quote.odds, quote.other_side_odds])[0])
        settlement = model.settlement
        q_model, q_shrunk, shrunk, edge, ev, qualifies = _decision(settlement, p_fair, shrink_weight,
                                                                   quote.odds, policy)
        break_even = american_to_prob(quote.odds)
        numbers.update(
            model_settlement=asdict(settlement), p_model_given_settled=q_model, p_fair=p_fair,
            overround=overround([quote.odds, quote.other_side_odds]), shrink_weight=shrink_weight,
            p_shrunk_given_settled=q_shrunk, shrunk_settlement=asdict(shrunk), edge=edge,
            break_even=break_even, margin_above_break_even=q_shrunk - break_even, ev_per_unit=ev,
            disagreement=q_model - p_fair,
            break_even_decimal_odds=(1 / q_shrunk if q_shrunk > 0 else None),
            break_even_american_odds=(
                (-100 * q_shrunk / (1 - q_shrunk) if q_shrunk >= 0.5 else
                 100 * (1 - q_shrunk) / q_shrunk) if 0 < q_shrunk < 1 else None),
            kelly_reference=kelly_with_push(shrunk.p_win, shrunk.p_push, shrunk.p_loss, quote.odds),
        )
    except (ValueError, TypeError, ZeroDivisionError) as exc:
        errors.append(str(exc))
        return finish("ERROR")

    # ---- Eligibility: computed, but never stakeable ---------------------------------
    if mode == "diagnostic":
        diagnostic.append("diagnostic run requested")
    if quote.evidence.kind in ("assumption", "derived"):
        diagnostic.append(f"price is {quote.evidence.kind}, not an actual quote ({quote.evidence.ref})")
    if model.model_status not in STAKEABLE_STATUSES:
        diagnostic.append(f"model {model.model} is {model.model_status}; not eligible for staking "
                          "until evaluated on held-out games")
    if quote.market == "parlay":
        diagnostic.append("parlays/SGPs are research only until a joint model is validated (singles first)")
    if market_lines is not None and market_lines.evidence.kind in ("assumption", "derived"):
        diagnostic.append("anchor market lines are not an actual quote")

    # ---- Freshness and critical facts ------------------------------------------------
    age = now - quote.evidence.as_of
    fresh = age <= policy.max_quote_age
    checks.append(Check("quote_age", fresh, f"{age} old (limit {policy.max_quote_age})"))
    if not fresh:
        passes.append(f"quote is {age} old; recheck the price")
    critical_ok = bool(critical_inputs)
    if not critical_inputs:
        passes.append("no critical inputs declared (at least the starting QBs and key availability)")
    for ci in critical_inputs:
        if ci.status != "confirmed":
            critical_ok = False
            passes.append(f"critical input {ci.status}: {ci.name}" + (f" ({ci.detail})" if ci.detail else ""))
        elif now - ci.evidence.as_of > policy.max_status_age:
            critical_ok = False
            passes.append(f"critical input evidence is stale: {ci.name} as of {ci.evidence.as_of.isoformat()}")
    checks.append(Check("critical_inputs", critical_ok,
                        f"{sum(c.status == 'confirmed' for c in critical_inputs)}/{len(critical_inputs)} confirmed"))
    assumed = [e.ref for e in model.inputs if e.kind == "assumption"]
    if assumed:
        checks.append(Check("labeled_assumptions", None, "model uses labeled priors: " + "; ".join(assumed)))

    # ---- Settlement on whole-number lines --------------------------------------------
    whole = quote.line is not None and float(quote.line).is_integer()
    if whole and model.integer_settled and settlement.p_push == 0:
        passes.append(f"whole-number line {quote.line:g} can push but the model has no push mass")
        checks.append(Check("push_modeled", False, "continuous model on a whole-number line"))
    elif whole:
        checks.append(Check("push_modeled", True, f"push probability {settlement.p_push:.4f}"))

    # ---- Anchor on the INDEPENDENT projection and on what was priced -----------------
    if game_market:
        anchor = market_anchor_check(projection.margin, projection.total, market_lines.spread_home,
                                     market_lines.total, policy.margin_tol, policy.total_tol)
        checks.append(Check("anchor", anchor["passed"],
                            f"margin {anchor['margin_diff']:+.2f}, total {anchor['total_diff']:+.2f}"
                            + (f"; {'; '.join(anchor['flags'])}" if anchor["flags"] else "")))
        if not anchor["passed"]:
            passes.append("independent projection fails the market anchor (" + "; ".join(anchor["flags"])
                          + "): fix the inputs and re-project; blending toward the market does not resolve it")
        target = projection.total if quote.market == "total" else projection.margin
        reference_sd = EMPIRICAL_SD["NFL"]["total_sd" if quote.market == "total" else "margin_sd"]
        moved = model.priced_mean - target
        checks.append(Check("priced_mean", abs(moved) <= policy.moment_tol,
                            f"priced mean {model.priced_mean:.3f} vs projection {target:.3f}"))
        if abs(moved) > policy.moment_tol:
            passes.append(f"priced distribution is centred {moved:+.2f} from the anchored projection")
        rel = model.priced_sd / reference_sd - 1
        checks.append(Check("variance", abs(rel) <= policy.sd_rel_tol,
                            f"priced SD {model.priced_sd:.3f} vs empirical {reference_sd} ({rel:+.1%})"))
        if abs(rel) > policy.sd_rel_tol:
            passes.append(f"priced SD {model.priced_sd:.2f} is {rel:+.0%} from the empirical {reference_sd}")
        has_prior = projection.opponent_adjusted and bool((projection.strength_prior or "").strip())
        checks.append(Check("strength_prior", has_prior,
                            projection.strength_prior if has_prior else
                            "no team-strength prior and/or opponent adjustment"))
        if not has_prior:
            diagnostic.append("projection lacks opponent adjustment or a team-strength prior: early-season EPA "
                              "shrunk toward league average compresses spreads toward pick'em "
                              "(use sports_sim.team_ratings / team_profiles/2026/ratings)")

    # ---- Disagreement and edge (KBA 09 Track A) --------------------------------------
    gap = abs(numbers["disagreement"])
    if gap > policy.review_gap + _PROB_TOL:
        reviewed = disagreement_review is not None
        checks.append(Check("disagreement_review", reviewed,
                            f"gap {gap:.1%}; " + ("quote, inputs and distribution reviewed with evidence" if reviewed
                            else "investigate quote, inputs and distribution; candidate remains available for research")))
        if not reviewed:
            passes.append(f"model/market disagreement {gap:.1%} exceeds {policy.review_gap:.0%}: "
                          "model-qualified BET needs an evidence-backed DisagreementReview")
    elif gap > policy.investigate_gap + _PROB_TOL and not (
            (market_gap_explanation or "").strip() or disagreement_review is not None):
        passes.append(f"model/market disagreement {gap:.1%} exceeds {policy.investigate_gap:.0%}: "
                      "name what the market is missing")
    if edge + _PROB_TOL < policy.min_edge:
        passes.append(f"post-shrink edge {edge:+.2%} is below {policy.min_edge:.0%}")
    if ev <= 0:
        passes.append(f"EV at the offered price is {ev:+.4f} per unit (not positive)")
    checks.append(Check("edge_and_ev", qualifies, f"edge {edge:+.4f}, EV {ev:+.4f}"))
    if market_gap_explanation:
        context["market_gap_explanation"] = market_gap_explanation

    # ---- Scenarios: the decision must not flip ---------------------------------------
    for sc in model.scenarios:
        try:
            _, s_shrunk, _, s_edge, s_ev, s_ok = _decision(sc.settlement, p_fair, shrink_weight, quote.odds, policy)
        except ValueError as exc:
            errors.append(f"scenario {sc.label!r}: {exc}")
            continue
        scenarios.append({"label": sc.label, "settlement": asdict(sc.settlement), "p_shrunk_given_settled": s_shrunk,
                          "edge": s_edge, "ev_per_unit": s_ev, "qualifies": s_ok})
        if s_ok != qualifies:
            passes.append(f"decision flips under scenario '{sc.label}'")
    if model.scenarios:
        checks.append(Check("scenarios", not any(s["qualifies"] != qualifies for s in scenarios),
                            f"{len(scenarios)} scenario(s) priced"))
    return finish()
