"""
nba_prop_projection.py — price one NBA player prop from game logs, the KB's way.

Projection (KBA 05 §5, KBA 06 §1-2): minutes x per-minute rate x context, then a distribution
chosen by stat type, then a market comparison: devig both sides, compare, shrink toward the
market. The output is a lean with plain-language notes and flags, a reference point for the
analyst's narrative read (KBA 09 Track B), never a BET/PASS verdict on its own.

Game logs come from update_nba_data.py (data/nba/<season>/game_logs_*.json). Run the update first.

Usage
-----
    python nba_prop_projection.py "Sam Hauser" threes 2.5 --over -110 --under -110
    python nba_prop_projection.py "Pascal Siakam" points 23.5 --over -115 --under -105 \\
        --minutes 32 --minutes-why "coach said 30-32 in opener" --spread -6.5
    python nba_prop_projection.py "Jalen Brunson" pra 38.5 --over -110 --under -110 \\
        --context 1.04 --context-why "opponent bottom-5 pace and DRtg" --json

Stats: points, rebounds, assists, threes, pra. (Steals/blocks are not priced: KBA 06 calls them
effectively unpredictable at high hold.) Every non-default input needs a stated reason, which is
printed with the result.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ENGINE_ROOT.parent / "nfl_prediction_engine"))  # shared KBA 05 math

from scipy import stats as sps  # noqa: E402

import sim_toolkit as st  # noqa: E402

DATA_ROOT = ENGINE_ROOT / "data" / "nba"

# stat -> (game-log columns summed, distribution family per KBA 05 §5.1 / KBA 06 §2)
STATS = {
    "points": (("PTS",), "normal"),
    "rebounds": (("REB",), "negbin"),
    "assists": (("AST",), "negbin"),
    "threes": (("FG3M",), "negbin"),
    "pra": (("PTS", "REB", "AST"), "normal"),
}
# Fallback SDs when the log is too thin (KBA 05 §5.3, [approx] priors only).
PRIOR_SD = {
    "points": lambda m: 8.5 * (m / 25) ** 0.5,
    "rebounds": lambda m: 0.45 * m,
    "assists": lambda m: 0.50 * m,
    "threes": lambda m: max(1.3, min(1.6, 0.9 * m ** 0.5)),
    "pra": lambda m: 10.0 * (m / 35) ** 0.5,
}

RECENT_GAMES = 10
MIN_GAMES_FOR_SD = 12
PRIOR_GAMES_WEIGHT = 15     # [approx] games of last season's rate blended in while current is thin
MIN_MINUTES = 8.0           # games below this are cameos/injury exits, excluded from rates
# How much to trust this model against the market when blending (KBA 05 §7.1 suggests 0.15-0.35
# for an unvalidated model). The edge shown is after blending, i.e. w x the model/market gap.
SHRINK_W = 0.35
# Descriptive thresholds for the notes. They label the lean; they don't block anything.
MEANINGFUL_EDGE = 0.02      # below this, the lean is inside the noise of a projection like this
NOTABLE_GAP = 0.05          # model/market gap worth explaining
LARGE_GAP = 0.08            # gap big enough that the market likely knows something; go find it
BLOWOUT_SPREAD = 12.0       # KBA 06: star minutes at risk on spreads of 12+
STAR_MPG = 30.0


class ProjectionError(ValueError):
    pass


@dataclass
class Result:
    player: str
    team: str
    stat: str
    line: float
    side_prices: dict
    games_used: dict
    minutes: float
    minutes_basis: str
    rate_per_min: float
    rate_basis: str
    context: float
    context_why: str
    mean: float
    sd: float
    sd_basis: str
    dist: str
    p_model: dict
    p_market_fair: dict | None
    p_shrunk: dict | None
    shrink_w: float
    disagreement: float | None
    best_side: str | None
    edge: float | None
    ev_per_unit: float | None
    lean: str                                   # e.g. "over", "slight over", "none", "n/a"
    notes: list = field(default_factory=list)   # plain-language reading of the numbers
    warnings: list = field(default_factory=list)


# --------------------------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------------------------

def _minutes(v) -> float:
    if isinstance(v, str) and ":" in v:
        m, s = v.split(":", 1)
        return int(m) + int(s) / 60
    return float(v or 0)


def load_logs(season_dir: Path) -> dict[str, list[dict]]:
    """season label -> rows, from every game_logs_<season>.json the update left."""
    files = sorted(season_dir.glob("game_logs_*.json"))
    if not files:
        raise ProjectionError(f"no game logs under {season_dir}; run update_nba_data.py first")
    return {f.stem.removeprefix("game_logs_"): json.loads(f.read_text(encoding="utf-8")) for f in files}


def find_player(logs: dict[str, list[dict]], name: str) -> tuple[int, str]:
    names = {(r["PLAYER_ID"], r["PLAYER_NAME"]) for rows in logs.values() for r in rows}
    q = name.strip().lower()
    exact = [n for n in names if n[1].lower() == q]
    if len(exact) == 1:
        return exact[0]
    partial = sorted({n for n in names if q in n[1].lower()}, key=lambda n: n[1])
    if len(partial) == 1:
        return partial[0]
    hint = ", ".join(n[1] for n in partial[:8]) or "none"
    raise ProjectionError(f"player {name!r} not found uniquely in the game logs (matches: {hint})")


def player_games(logs: dict[str, list[dict]], pid: int, cols: tuple[str, ...]) -> dict[str, list[tuple[str, float, float]]]:
    """season -> [(date, minutes, stat)] sorted oldest first, cameos excluded."""
    out = {}
    for season, rows in logs.items():
        games = [(r["GAME_DATE"][:10], _minutes(r.get("MIN")), float(sum(r.get(c) or 0 for c in cols)), r.get("TEAM_ABBREVIATION"))
                 for r in rows if r["PLAYER_ID"] == pid]
        games = [g for g in sorted(games) if g[1] >= MIN_MINUTES]
        if games:
            out[season] = games
    return out


# --------------------------------------------------------------------------------------------
# Projection
# --------------------------------------------------------------------------------------------

def _probabilities(mean: float, sd: float, line: float, dist: str) -> tuple[float, float, float, str]:
    """(over, push, under, family used). Whole lines can push; integer outcomes throughout."""
    whole = float(line).is_integer()
    if dist == "negbin":
        if sd ** 2 <= mean:  # not overdispersed: KBA 05 says use Poisson
            over, push, under = st.prop_poisson_push(mean, line)
            return over, push, under, "poisson"
        if whole:
            over, push, under = st.prop_over_under_push(mean, line, dist="negbin", sd=sd)
        else:
            over = st.prop_over(mean, line, dist="negbin", sd=sd)
            push, under = 0.0, 1 - over
        return over, push, under, "negbin"
    # Normal on an integer-valued stat: continuity correction at the half points.
    if whole:
        over = float(sps.norm.sf(line + 0.5, mean, sd))
        under = float(sps.norm.cdf(line - 0.5, mean, sd))
        return over, 1 - over - under, under, "normal"
    over = float(sps.norm.sf(line, mean, sd))
    return over, 0.0, 1 - over, "normal"


def project(logs: dict[str, list[dict]], name: str, stat: str, line: float, over_price: int | None,
            under_price: int | None, minutes: float | None = None, minutes_why: str = "",
            context: float = 1.0, context_why: str = "", spread: float | None = None,
            shrink_w: float = SHRINK_W) -> Result:
    if stat not in STATS:
        raise ProjectionError(f"stat must be one of {sorted(STATS)}")
    if minutes is not None and not minutes_why:
        raise ProjectionError("--minutes needs --minutes-why (KBA 07: every input is sourced)")
    if context != 1.0 and not context_why:
        raise ProjectionError("--context needs --context-why")
    cols, dist = STATS[stat]
    pid, pname = find_player(logs, name)
    by_season = player_games(logs, pid, cols)
    if not by_season:
        raise ProjectionError(f"{pname} has no games of {MIN_MINUTES:.0f}+ minutes in the logs")
    seasons = sorted(by_season)
    current, prior = by_season[seasons[-1]], (by_season[seasons[-2]] if len(seasons) > 1 else [])
    warnings, notes = [], []
    team = current[-1][3]

    # Volume: minutes are the dominant term (KBA 05 §5.2).
    recent = current[-RECENT_GAMES:]
    season_mpg = statistics.fmean(g[1] for g in current)
    recent_mpg = statistics.fmean(g[1] for g in recent)
    if minutes is not None:
        proj_min, min_basis = minutes, f"operator: {minutes_why}"
    elif len(current) >= RECENT_GAMES:
        proj_min = 0.6 * recent_mpg + 0.4 * season_mpg
        min_basis = (f"0.6 x last {len(recent)} ({recent_mpg:.1f}) + 0.4 x season ({season_mpg:.1f}), "
                     f"{seasons[-1]}")
    else:
        proj_min, min_basis = season_mpg, f"{seasons[-1]} average over {len(current)} games"
        warnings.append(f"only {len(current)} games in {seasons[-1]}: minutes are a thin estimate; "
                        "set --minutes from current reporting if you have it")
    if minutes is None and abs(recent_mpg - season_mpg) >= 4:
        warnings.append(f"minutes trend: last {len(recent)} {recent_mpg:.1f} vs season {season_mpg:.1f}; "
                        "check whether the role changed")

    # Rate: per-minute, blended with last season while the current sample is thin (KBA 02).
    rate_cur = sum(g[2] for g in current) / sum(g[1] for g in current)
    if prior and len(current) < 2 * PRIOR_GAMES_WEIGHT:
        rate_prior = sum(g[2] for g in prior) / sum(g[1] for g in prior)
        n = len(current)
        rate = (n * rate_cur + PRIOR_GAMES_WEIGHT * rate_prior) / (n + PRIOR_GAMES_WEIGHT)
        rate_basis = (f"{seasons[-1]} {rate_cur:.3f}/min over {n} games blended with {seasons[-2]} "
                      f"{rate_prior:.3f}/min ({PRIOR_GAMES_WEIGHT}-game prior weight)")
    else:
        rate = rate_cur
        rate_basis = f"{seasons[-1]} {rate_cur:.3f}/min over {len(current)} games"
    if seasons[-1] < _season_now():
        warnings.append(f"all games are from {seasons[-1]}, not the current season: rates and minutes "
                        "describe last season's role")

    mean = proj_min * rate * context

    # Width: from this player's own log where possible (KBA 05 §5.3).
    window = current[-40:] if len(current) >= MIN_GAMES_FOR_SD else (prior + current)[-40:]
    similar = [g for g in window if abs(g[1] - proj_min) <= 0.25 * proj_min]
    if len(similar) >= MIN_GAMES_FOR_SD:
        emp_mean = statistics.fmean(g[2] for g in similar)
        sd = statistics.stdev(g[2] for g in similar) * ((mean / emp_mean) ** 0.5 if emp_mean else 1)
        sd_basis = f"game-log SD over {len(similar)} games within 25% of projected minutes, scaled to the mean"
    else:
        sd = PRIOR_SD[stat](mean)
        sd_basis = f"KBA 05 prior (only {len(similar)} comparable games in the log)"
        warnings.append("SD is a KB prior, not this player's log")
    sd = max(sd, 0.5)

    over, push, under, used = _probabilities(mean, sd, line, dist)
    p_model = {"over": over, "push": push, "under": under}

    if spread is not None and abs(spread) >= BLOWOUT_SPREAD and season_mpg >= STAR_MPG:
        warnings.append(f"spread {spread:+g}: blowout risk puts {pname}'s minutes at risk either way (KBA 06)")

    result = Result(
        player=pname, team=team, stat=stat, line=line,
        side_prices={"over": over_price, "under": under_price},
        games_used={s: len(by_season[s]) for s in seasons}, minutes=proj_min, minutes_basis=min_basis,
        rate_per_min=rate, rate_basis=rate_basis, context=context, context_why=context_why or "none",
        mean=mean, sd=sd, sd_basis=sd_basis, dist=used, p_model=p_model, p_market_fair=None,
        p_shrunk=None, shrink_w=shrink_w, disagreement=None, best_side=None, edge=None,
        ev_per_unit=None, lean="n/a", notes=notes, warnings=warnings)

    if over_price is None or under_price is None:
        notes.append("projection only: comparing to the market needs both sides' prices (to remove the vig)")
        return result

    # Market comparison, on the no-push scale.
    fair_over, fair_under = (float(p) for p in st.devig([over_price, under_price], method="power"))
    decided = over + under
    model_over = over / decided
    shrunk_over = st.shrink_to_market(model_over, fair_over, w=shrink_w)
    result.p_market_fair = {"over": fair_over, "under": fair_under}
    result.p_shrunk = {"over": shrunk_over, "under": 1 - shrunk_over}

    disagreement = abs(model_over - fair_over)
    result.disagreement = disagreement
    side ="over" if shrunk_over > fair_over else "under"
    edge = abs(shrunk_over - fair_over)
    p_side = shrunk_over if side == "over" else 1 - shrunk_over
    price = over_price if side == "over" else under_price
    result.best_side, result.edge = side, edge
    # EV per unit staked: a push returns the stake, so it is neither a win nor a loss.
    p_win, p_loss = p_side * decided, (1 - p_side) * decided
    result.ev_per_unit = p_win * (st.american_to_decimal(price) - 1) - p_loss

    if edge < MEANINGFUL_EDGE:
        result.lean = f"slight {side}" if edge >= MEANINGFUL_EDGE / 2 else "none"
        notes.append(f"the numbers barely separate from the market (edge {edge:.2%} after blending): "
                     "on its own this is a coin flip; any case has to come from the matchup story")
    else:
        result.lean = side
        notes.append(f"the numbers lean {side} at {price:+d} (edge {edge:.2%} after blending, "
                     f"EV {result.ev_per_unit:+.3f} per unit)")
    if disagreement > LARGE_GAP:
        notes.append(f"model and market are {disagreement:.1%} apart: the market may know something "
                     "(injury, role change, minutes news); worth finding out before trusting the lean")
    elif disagreement > NOTABLE_GAP:
        notes.append(f"a {disagreement:.1%} gap to the market: say what you think it's missing")
    return result


def _season_now(today: date | None = None) -> str:
    today = today or date.today()
    y = today.year if today.month >= 10 else today.year - 1
    return f"{y}-{(y + 1) % 100:02d}"


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------

def render(r: Result) -> str:
    pct = lambda d, k: f"{d[k]:.1%}" if d else "n/a"
    lines = [
        f"{r.player} ({r.team}) {r.stat} {r.line:g}: projection {r.mean:.2f} (sd {r.sd:.2f}, {r.dist})",
        f"  minutes  {r.minutes:.1f}  [{r.minutes_basis}]",
        f"  rate     {r.rate_per_min:.3f}/min  [{r.rate_basis}]",
        f"  context  x{r.context:g}  [{r.context_why}]",
        f"  width    [{r.sd_basis}]",
        f"  games    {r.games_used}",
        f"  model    over {pct(r.p_model, 'over')}  push {pct(r.p_model, 'push')}  under {pct(r.p_model, 'under')}",
        f"  market   fair over {pct(r.p_market_fair, 'over')}  under {pct(r.p_market_fair, 'under')}  "
        f"(prices over {r.side_prices['over']}, under {r.side_prices['under']})",
        f"  shrunk   over {pct(r.p_shrunk, 'over')} (w={r.shrink_w}; model/market gap "
        f"{'n/a' if r.disagreement is None else f'{r.disagreement:.1%}'})",
        f"LEAN: {r.lean}" + (f"  (edge {r.edge:.2%} after blending, EV {r.ev_per_unit:+.3f}/unit)"
                             if r.edge is not None else ""),
    ]
    lines += [f"  note: {x}" for x in r.notes] + [f"  heads-up: {w}" for w in r.warnings]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("player")
    ap.add_argument("stat", choices=sorted(STATS))
    ap.add_argument("line", type=float)
    ap.add_argument("--over", type=int, help="American price on the over")
    ap.add_argument("--under", type=int, help="American price on the under")
    ap.add_argument("--minutes", type=float, help="Projected minutes, if current reporting says so")
    ap.add_argument("--minutes-why", default="")
    ap.add_argument("--context", type=float, default=1.0, help="Multiplier for opponent/pace/teammates")
    ap.add_argument("--context-why", default="")
    ap.add_argument("--spread", type=float, help="The player's team spread, for the blowout check")
    ap.add_argument("--shrink-w", type=float, default=SHRINK_W,
                    help=f"Weight on the model when blending with the market (KBA 05 suggests 0.15-0.35; default {SHRINK_W})")
    ap.add_argument("--season", default=_season_now(), help="Season folder under data/nba/")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        logs = load_logs(DATA_ROOT / a.season)
        if not 0 < a.shrink_w <= 1:
            raise ProjectionError("--shrink-w must be between 0 and 1")
        r = project(logs, a.player, a.stat, a.line, a.over, a.under, a.minutes, a.minutes_why,
                    a.context, a.context_why, a.spread, a.shrink_w)
    except ProjectionError as err:
        raise SystemExit(f"error: {err}")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(asdict(r), indent=2) if a.json else render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
