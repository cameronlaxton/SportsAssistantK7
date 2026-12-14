"""Fit, validate and build the NFL team-strength ratings (sports_sim.team_ratings).

    python team_ratings_build.py fit             # fit on 2024 -> 2025, test on 2026
    python team_ratings_build.py build --week 5  # 2026 ratings before week 5 + week 5 projections

fit
    1. 2024 end-of-season opponent-adjusted ratings, regressed by rho, are the 2025 prior.
    2. A grid over rho_off, rho_def, lam_off, lam_def is scored walk-forward on 2025: before
       each week, ratings from the prior plus every earlier 2025 play predict each offense's
       EPA/play in that week's games (play-level squared error). No market data is used.
    3. With the chosen settings, 2025 walk-forward rating differences are regressed on game
       results to get points per EPA, home field and the total mapping.
    4. Held-out test on 2026 (prior = 2025 ratings, regressed): walk-forward projections are
       compared with nflverse closing lines and results, next to the current method
       (raw EPA, nfl_projection defaults: shrink toward league average).
build
    The 2026 prior plus every 2026 play before the target week gives the current ratings; the
    target week's games are projected and compared with the nflverse line. A 2026 capture
    missing any completed game before that week is refused (the Oct 3 capture had only one
    week 4 game) unless --allow-missing is given, which is recorded in the output.

Inputs are resolved through capture manifests and verified by bytes and SHA-256:
    sources/ratings-source-manifest.json  nflverse-pbp-2024, nflverse-pbp-2025, nflverse-games,
                                          and nflverse-pbp-2026 when captured there
    sources/week5-source-manifest.json    nflverse-pbp (2026) otherwise
Outputs: team_profiles/2026/ratings/.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import itertools
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "team_profiles" / "2026" / "sources"
OUT = ROOT / "team_profiles" / "2026" / "ratings"
sys.path[:0] = [str(ROOT), str(SOURCES)]

from capture_lib import CaptureError, atomic_write_text, load_json, resolve_capture  # noqa: E402
from sports_sim import (fit_ratings, nfl_projection, nfl_rating_projection,  # noqa: E402
                        normal_equations, regress_ratings, solve_ratings)

MODEL_ID = "nfl_team_ratings_v1"
RATINGS_MANIFEST = SOURCES / "ratings-source-manifest.json"
WEEK5_MANIFEST = SOURCES / "week5-source-manifest.json"
FINAL_LAM = 100.0                       # end-of-season fit used to seed the next prior (plays)
LAM_GRID = (150, 300, 600, 1200, 2400, 4800)
RHO_GRID = tuple(round(x, 1) for x in np.arange(0.0, 1.01, 0.1))
ANCHOR_MARGIN, ANCHOR_TOTAL = 2.0, 3.0  # Policy.margin_tol / total_tol
PLAY_FILTER = ("regular season; pass or rush plays with EPA; QB kneels and spikes excluded; "
               "every play weighted equally")


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #

@dataclass
class Plays:
    week: np.ndarray
    game_id: list
    offense: list
    defense: list
    home_sign: np.ndarray
    epa: np.ndarray

    def subset(self, mask) -> "Plays":
        idx = np.flatnonzero(mask)
        return Plays(self.week[idx], [self.game_id[i] for i in idx], [self.offense[i] for i in idx],
                     [self.defense[i] for i in idx], self.home_sign[idx], self.epa[idx])


def load_plays(path: Path) -> Plays:
    opener = gzip.open if path.suffix == ".gz" else open
    week, gid, off, dfn, sign, epa = [], [], [], [], [], []
    csv.field_size_limit(10 ** 8)
    with opener(path, "rt", newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        c = {name: header.index(name) for name in ("season_type", "week", "game_id", "home_team", "posteam",
                                                   "defteam", "pass", "rush", "epa", "qb_kneel", "qb_spike")}
        for row in reader:
            if row[c["season_type"]] != "REG" or not row[c["posteam"]]:
                continue
            if row[c["pass"]] != "1" and row[c["rush"]] != "1":
                continue
            if row[c["qb_kneel"]] == "1" or row[c["qb_spike"]] == "1" or row[c["epa"]] in ("", "NA"):
                continue
            week.append(int(row[c["week"]]))
            gid.append(row[c["game_id"]])
            off.append(row[c["posteam"]])
            dfn.append(row[c["defteam"]])
            sign.append(1.0 if row[c["posteam"]] == row[c["home_team"]] else -1.0)
            epa.append(float(row[c["epa"]]))
    return Plays(np.array(week), gid, off, dfn, np.array(sign), np.array(epa))


def _num(value):
    return None if value in ("", "NA") else float(value)


def load_games(path: Path) -> list:
    games = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["game_type"] != "REG":
                continue
            games.append(dict(game_id=r["game_id"], season=int(r["season"]), week=int(r["week"]),
                              gameday=r["gameday"], home=r["home_team"], away=r["away_team"],
                              neutral=r["location"] == "Neutral", result=_num(r["result"]),
                              total=_num(r["total"]), spread_line=_num(r["spread_line"]),
                              total_line=_num(r["total_line"]),
                              home_qb=(r["home_qb_id"], r["home_qb_name"]),
                              away_qb=(r["away_qb_id"], r["away_qb_name"])))
    return games


def manifest_entry(manifest_path: Path, key: str) -> dict:
    entries = {e["key"]: e for e in load_json(manifest_path)}
    entry = entries[key]
    return dict(key=key, manifest=manifest_path.name, file=entry["file"], sha256=entry["sha256"],
                retrieved_at=entry["retrieved_at"])


def resolve(key: str) -> tuple[Path, dict]:
    """Verified capture path and its provenance record."""
    manifest = load_json(RATINGS_MANIFEST)
    if key == "nflverse-pbp-2026" and key not in {e["key"] for e in manifest}:
        path = resolve_capture(load_json(WEEK5_MANIFEST), "nflverse-pbp", SOURCES)
        return path, manifest_entry(WEEK5_MANIFEST, "nflverse-pbp")
    return resolve_capture(manifest, key, SOURCES), manifest_entry(RATINGS_MANIFEST, key)


def teams_of(games, season) -> tuple:
    return tuple(sorted({g[s] for g in games if g["season"] == season for s in ("home", "away")}))


# --------------------------------------------------------------------------- #
# Ratings over a season
# --------------------------------------------------------------------------- #

def season_final(teams, plays: Plays):
    """End-of-season opponent-adjusted ratings (league-average prior, light ridge)."""
    return fit_ratings(teams, plays.offense, plays.defense, plays.home_sign, plays.epa,
                       lam_off=FINAL_LAM, lam_def=FINAL_LAM)


def prior_from(final, rho_off, rho_def) -> dict:
    return dict(off=regress_ratings(final.off, rho_off), def_=regress_ratings(final.def_, rho_def),
                intercept=final.intercept, home_edge=final.home_edge)


class WalkForward:
    """Cumulative normal equations by week, so ratings 'before week w' are cheap to solve."""

    def __init__(self, teams, plays: Plays, max_week: int):
        self.teams = teams
        p = 2 + 2 * len(teams)
        self.cum = {1: (np.zeros((p, p)), np.zeros(p))}
        xtx, xty = np.zeros((p, p)), np.zeros(p)
        for w in range(1, max_week + 1):
            sel = plays.subset(plays.week == w)
            if len(sel.epa):
                a, b = normal_equations(teams, sel.offense, sel.defense, sel.home_sign, sel.epa)
                xtx, xty = xtx + a, xty + b
            self.cum[w + 1] = (xtx.copy(), xty.copy())

    def before(self, week, prior, lam_off, lam_def):
        xtx, xty = self.cum[week]
        return solve_ratings(self.teams, xtx, xty, prior_off=prior["off"], prior_def=prior["def_"],
                             lam_off=lam_off, lam_def=lam_def, prior_intercept=prior["intercept"],
                             prior_home_edge=prior["home_edge"])


def offense_units(teams, plays: Plays):
    """Per (game, offense): week, offense idx, defense idx, home sign, n, sum EPA, sum EPA^2."""
    acc = defaultdict(lambda: [0, 0.0, 0.0])
    meta = {}
    for wk, g, o, d, h, e in zip(plays.week, plays.game_id, plays.offense, plays.defense,
                                 plays.home_sign, plays.epa):
        a = acc[(g, o)]
        a[0] += 1
        a[1] += e
        a[2] += e * e
        meta[(g, o)] = (int(wk), o, d, h)
    idx = {t: i for i, t in enumerate(teams)}
    rows = [(meta[k][0], idx[meta[k][1]], idx[meta[k][2]], meta[k][3], *acc[k]) for k in acc]
    return np.array(rows, dtype=float)


def walk_forward_loss(wf: WalkForward, units, final_prev, rho_off, rho_def, lam_off, lam_def, weeks):
    prior = prior_from(final_prev, rho_off, rho_def)
    t = len(wf.teams)
    sse = 0.0
    for w in weeks:
        u = units[units[:, 0] == w]
        if not len(u):
            continue
        r = wf.before(w, prior, lam_off, lam_def)
        off = np.array([r.off[x] for x in wf.teams])
        dfn = np.array([r.def_[x] for x in wf.teams])
        pred = r.intercept + r.home_edge * u[:, 3] + off[u[:, 1].astype(int)] + dfn[u[:, 2].astype(int)]
        sse += float(np.sum(u[:, 6] - 2 * pred * u[:, 5] + u[:, 4] * pred ** 2))
    return sse


def game_edges(r, g):
    home_edge = r.off[g["home"]] + r.def_[g["away"]]
    away_edge = r.off[g["away"]] + r.def_[g["home"]]
    return home_edge - away_edge, home_edge + away_edge


def current_method_margin(plays_before: Plays, g):
    """The method the note flags: raw EPA to date, nfl_projection defaults (league-average shrink)."""
    off, dfn = defaultdict(list), defaultdict(list)
    for o, d, e in zip(plays_before.offense, plays_before.defense, plays_before.epa):
        off[o].append(e)
        dfn[d].append(e)
    if not all(off[t] and dfn[t] for t in (g["home"], g["away"])):
        return None
    league = float(np.mean(plays_before.epa))
    p = nfl_projection(np.mean(off[g["home"]]), np.mean(dfn[g["home"]]), np.mean(off[g["away"]]),
                       np.mean(dfn[g["away"]]), league_epa_off=league, league_epa_def=league,
                       hfa=0.0 if g["neutral"] else 1.7)
    return p["margin"]


# --------------------------------------------------------------------------- #
# Comparison with the market
# --------------------------------------------------------------------------- #

def market_metrics(model, market, result=None):
    model, market = np.asarray(model, float), np.asarray(market, float)
    fav = market != 0
    shorter = (np.sign(model[fav]) != np.sign(market[fav])) | (np.abs(model[fav]) < np.abs(market[fav]))
    out = dict(games=int(len(model)),
               corr_with_market=round(float(np.corrcoef(model, market)[0, 1]), 3),
               mean_abs_model=round(float(np.mean(np.abs(model))), 2),
               mean_abs_market=round(float(np.mean(np.abs(market))), 2),
               favourite_shorter_or_flipped=f"{int(shorter.sum())}/{int(fav.sum())}",
               mean_abs_gap_to_market=round(float(np.mean(np.abs(model - market))), 2),
               anchor_failures=f"{int(np.sum(np.abs(model - market) > ANCHOR_MARGIN))}/{len(model)}",
               by_market_size={})
    for lo, hi in ((0, 3), (3, 7), (7, 99)):
        sel = (np.abs(market) >= lo) & (np.abs(market) < hi)
        if sel.any():
            out["by_market_size"][f"{lo}-{hi if hi < 99 else '+'}"] = dict(
                games=int(sel.sum()), mean_abs_model=round(float(np.mean(np.abs(model[sel]))), 2),
                mean_abs_market=round(float(np.mean(np.abs(market[sel]))), 2))
    if result is not None:
        res = np.asarray(result, float)
        ok = ~np.isnan(res)
        if ok.any():
            out["results"] = int(ok.sum())
            out["rmse_vs_result"] = round(float(np.sqrt(np.mean((model[ok] - res[ok]) ** 2))), 2)
            out["market_rmse_vs_result"] = round(float(np.sqrt(np.mean((market[ok] - res[ok]) ** 2))), 2)
    return out


def total_metrics(model, market):
    model, market = np.asarray(model, float), np.asarray(market, float)
    return dict(games=int(len(model)), mean_model=round(float(np.mean(model)), 2),
                mean_market=round(float(np.mean(market)), 2),
                anchor_failures=f"{int(np.sum(np.abs(model - market) > ANCHOR_TOTAL))}/{len(model)}")


# --------------------------------------------------------------------------- #
# fit
# --------------------------------------------------------------------------- #

def qb_starts(games, season, before_week=99):
    """Counter of (qb_id, name) starts per team in completed games."""
    starts = defaultdict(Counter)
    for g in games:
        if g["season"] == season and g["week"] < before_week and g["result"] is not None:
            starts[g["home"]][g["home_qb"]] += 1
            starts[g["away"]][g["away_qb"]] += 1
    return starts


def primary_qbs(games, season, before_week=99):
    return {t: c.most_common(1)[0][0] for t, c in qb_starts(games, season, before_week).items()}


def qb_flags(team, listed, starts_prev, starts_now):
    """Why a team's rating may not describe this game's starter (critical-input prompts)."""
    flags = []
    if not listed[0]:
        return [f"{team}: starter not listed in games.csv"]
    if starts_prev:
        (prev, n), total = starts_prev.most_common(1)[0], sum(starts_prev.values())
        if listed[0] != prev[0]:
            flags.append(f"{team}: {listed[1]} starts; the prior reflects 2025 starter {prev[1]}")
        elif n / total < 0.75:
            flags.append(f"{team}: {prev[1]} started {n}/{total} games in 2025; the prior mixes in other QBs")
    if starts_now:
        (now, n), total = starts_now.most_common(1)[0], sum(starts_now.values())
        if listed[0] != now[0]:
            flags.append(f"{team}: {listed[1]} starts; 2026 ratings mostly reflect {now[1]} "
                         f"({n}/{total} starts): critical input")
    return flags


def week1_qbs(games, season):
    """Each team's starter in its first game of the season."""
    out = {}
    for g in sorted((g for g in games if g["season"] == season and g["result"] is not None),
                    key=lambda x: x["week"]):
        out.setdefault(g["home"], g["home_qb"])
        out.setdefault(g["away"], g["away_qb"])
    return out


def qb_changes(games, season):
    """Teams whose first starter of `season` differs from last season's most frequent starter."""
    prev, first = primary_qbs(games, season - 1), week1_qbs(games, season)
    return {t: dict(previous=prev[t][1], first_start=first[t][1])
            for t in sorted(first) if t in prev and prev[t][0] != first[t][0]}


def projections_for(games, season, weeks, wf, prior, params, plays_season: Plays):
    rows = []
    for g in sorted((g for g in games if g["season"] == season and g["week"] in weeks),
                    key=lambda x: (x["week"], x["game_id"])):
        r = wf.before(g["week"], prior, params["lam_off"], params["lam_def"])
        diff, total_edge = game_edges(r, g)
        proj = nfl_rating_projection(r.off[g["home"]], r.def_[g["home"]], r.off[g["away"]], r.def_[g["away"]],
                                     points_per_epa=params["points_per_epa"],
                                     hfa=0.0 if g["neutral"] else params["hfa"],
                                     total_intercept=params["total_intercept"],
                                     total_per_epa=params["total_per_epa"])
        before = plays_season.subset(plays_season.week < g["week"])
        rows.append(dict(g, model_margin=proj["margin"], model_total=proj["total"],
                         current_method_margin=current_method_margin(before, g) if len(before.epa) else None))
    return rows


def compare(rows, label):
    lined = [r for r in rows if r["spread_line"] is not None]
    res = [np.nan if r["result"] is None else r["result"] for r in lined]
    new = market_metrics([r["model_margin"] for r in lined], [r["spread_line"] for r in lined], res)
    both = [r for r in lined if r["current_method_margin"] is not None]
    bres = [np.nan if r["result"] is None else r["result"] for r in both]
    out = {"window": label,
           "new_model_all_games": new,
           "same_games_as_current_method": {
               "new_model": market_metrics([r["model_margin"] for r in both], [r["spread_line"] for r in both], bres),
               "current_method": market_metrics([r["current_method_margin"] for r in both],
                                                [r["spread_line"] for r in both], bres)} if both else None,
           "totals": total_metrics([r["model_total"] for r in lined if r["total_line"] is not None],
                                   [r["total_line"] for r in lined if r["total_line"] is not None])}
    return out


def cmd_fit(_args):
    p24_path, p24_src = resolve("nflverse-pbp-2024")
    p25_path, p25_src = resolve("nflverse-pbp-2025")
    p26_path, p26_src = resolve("nflverse-pbp-2026")
    g_path, g_src = resolve("nflverse-games")
    games = load_games(g_path)
    teams = teams_of(games, 2025)
    print("loading plays ...", flush=True)
    p24, p25, p26 = load_plays(p24_path), load_plays(p25_path), load_plays(p26_path)
    for season, plays in ((2024, p24), (2025, p25)):
        missing = completed_missing(games, season, plays, 99)
        if missing:
            raise CaptureError(f"{season} play-by-play is missing completed games: {missing[:5]}")

    final24 = season_final(teams, p24)
    weeks25 = range(1, max(p25.week) + 1)
    wf25 = WalkForward(teams, p25, max(p25.week))
    units25 = offense_units(teams, p25)
    print("grid search ...", flush=True)
    grid = []
    for lam_off, lam_def in itertools.product(LAM_GRID, LAM_GRID):
        for rho_off, rho_def in itertools.product(RHO_GRID, RHO_GRID):
            grid.append((walk_forward_loss(wf25, units25, final24, rho_off, rho_def, lam_off, lam_def, weeks25),
                         lam_off, lam_def, rho_off, rho_def))
    grid.sort()
    best_loss, lam_off, lam_def, rho_off, rho_def = grid[0]
    no_prior = min(x for x in grid if x[3] == 0 and x[4] == 0)
    league_shrink = min(x for x in grid if x[3] == 0 and x[4] == 0 and x[1] == LAM_GRID[-1] and x[2] == LAM_GRID[-1])

    # Points mapping from 2025 walk-forward rating differences and results.
    prior25 = prior_from(final24, rho_off, rho_def)
    x, y, tx, ty = [], [], [], []
    for g in (g for g in games if g["season"] == 2025 and g["result"] is not None):
        r = wf25.before(g["week"], prior25, lam_off, lam_def)
        diff, total_edge = game_edges(r, g)
        x.append([diff, 0.0 if g["neutral"] else 1.0])
        y.append(g["result"])
        tx.append([1.0, total_edge])
        ty.append(g["total"])
    (points_per_epa, hfa), *_ = np.linalg.lstsq(np.array(x), np.array(y), rcond=None)
    (total_intercept, total_per_epa), *_ = np.linalg.lstsq(np.array(tx), np.array(ty), rcond=None)
    resid = np.array(y) - np.array(x) @ np.array([points_per_epa, hfa])
    params = dict(lam_off=lam_off, lam_def=lam_def, rho_off=rho_off, rho_def=rho_def,
                  points_per_epa=float(points_per_epa), hfa=float(hfa),
                  total_intercept=float(total_intercept), total_per_epa=float(total_per_epa))

    # 2025 (fit season) and 2026 (held out) against the market.
    rows25 = projections_for(games, 2025, set(weeks25), wf25, prior25, params, p25)
    final25 = season_final(teams, p25)
    prior26 = prior_from(final25, rho_off, rho_def)
    missing26 = completed_missing(games, 2026, p26, 99)
    last26 = max(p26.week)
    wf26 = WalkForward(teams, p26, last26)
    rows26 = projections_for(games, 2026, set(range(1, last26 + 2)), wf26, prior26, params, p26)

    now = datetime.now(timezone.utc).isoformat()
    OUT.mkdir(parents=True, exist_ok=True)
    out_params = dict(
        model=MODEL_ID, fitted_at=now, status="fitted_2025_heldout_2026",
        method=("Ridge play-level EPA model (offense + defense + home edge) centred on each team's prior; "
                "prior = previous season's opponent-adjusted ratings regressed toward average by rho"),
        play_filter=PLAY_FILTER, final_lam=FINAL_LAM,
        hyperparameters=dict(lam_off=lam_off, lam_def=lam_def, rho_off=rho_off, rho_def=rho_def),
        mapping=dict(points_per_epa=params["points_per_epa"], hfa=params["hfa"],
                     total_intercept=params["total_intercept"], total_per_epa=params["total_per_epa"]),
        fit=dict(season=2025, prior_season=2024, objective="walk-forward play-level EPA squared error",
                 grid=dict(lam=LAM_GRID, rho=RHO_GRID), best_sse=best_loss,
                 sse_league_average_prior_best_lam=no_prior[0],
                 sse_league_average_prior_lam_4800=league_shrink[0],
                 top=[dict(sse=s, lam_off=a, lam_def=b, rho_off=c, rho_def=d) for s, a, b, c, d in grid[:8]],
                 margin_fit=dict(games=len(y), residual_sd=round(float(resid.std()), 2))),
        sources=[p24_src, p25_src, g_src])
    atomic_write_text(OUT / "rating-params.json", json.dumps(out_params, indent=2))

    validation = dict(
        model=MODEL_ID, generated_at=now, params=params,
        note=("current_method = raw EPA to date through nfl_projection defaults (w_off 0.25, w_def 0.15, "
              "hfa 1.7): the league-average shrink. Market = nflverse spread_line (home margin)."),
        fit_season_2025=compare(rows25, "2025 weeks 1-18 (hyperparameters fitted on 2025 EPA; mapping on 2025 results)"),
        heldout_2026=compare(rows26, f"2026 weeks 1-{last26 + 1} (held out)"),
        qb_changes_2026=qb_changes(games, 2026),
        heldout_capture=dict(p26_src, completed_games_missing=missing26),
        sources=[p24_src, p25_src, p26_src, g_src])
    atomic_write_text(OUT / "validation.json", json.dumps(validation, indent=2))
    print(json.dumps(dict(params=params, top=out_params["fit"]["top"][:3],
                          no_prior_sse=no_prior[0], league_shrink_sse=league_shrink[0],
                          margin_fit=out_params["fit"]["margin_fit"],
                          fit_2025=validation["fit_season_2025"], heldout_2026=validation["heldout_2026"],
                          qb_changes_2026=validation["qb_changes_2026"], missing26=missing26), indent=2))


# --------------------------------------------------------------------------- #
# build
# --------------------------------------------------------------------------- #

def completed_missing(games, season, plays: Plays, before_week):
    have = set(plays.game_id)
    return [g["game_id"] for g in games
            if g["season"] == season and g["week"] < before_week and g["result"] is not None
            and g["game_id"] not in have]


def cmd_build(args):
    params_doc = load_json(OUT / "rating-params.json")
    hp, mp = params_doc["hyperparameters"], params_doc["mapping"]
    params = dict(hp, **mp)
    p25_path, p25_src = resolve("nflverse-pbp-2025")
    p26_path, p26_src = resolve("nflverse-pbp-2026")
    g_path, g_src = resolve("nflverse-games")
    games = load_games(g_path)
    week = args.week
    teams = teams_of(games, 2026)
    p25, p26 = load_plays(p25_path), load_plays(p26_path)

    missing = completed_missing(games, 2026, p26, week)
    if missing and not args.allow_missing:
        raise CaptureError(f"2026 play-by-play {p26_src['file']} is missing completed games before week {week}: "
                           f"{missing}. Capture a newer file, or pass --allow-missing to build without them.")
    final25 = season_final(teams, p25)
    prior = prior_from(final25, hp["rho_off"], hp["rho_def"])
    wf = WalkForward(teams, p26, week - 1)
    r = wf.before(week, prior, hp["lam_off"], hp["lam_def"])
    used = p26.subset(p26.week < week)
    starts25 = qb_starts(games, 2025)
    starts26 = qb_starts(games, 2026, week)
    primary25, primary26 = primary_qbs(games, 2025), primary_qbs(games, 2026, week)
    now = datetime.now(timezone.utc).isoformat()
    window = f"2026 weeks 1-{week - 1}"
    ratings = dict(
        model=MODEL_ID, built_at=now, sample_window=window, opponent_adjusted=True,
        strength_prior=(f"2025 opponent-adjusted EPA/play regressed (rho_off {hp['rho_off']}, rho_def "
                        f"{hp['rho_def']}); shrink {hp['lam_off']}/{hp['lam_def']} plays (off/def)"),
        params_file="rating-params.json", params_fitted_at=params_doc["fitted_at"],
        intercept=r.intercept, home_edge=r.home_edge,
        completed_games_missing=missing, allow_missing=bool(args.allow_missing),
        teams={t: dict(off=r.off[t], def_=r.def_[t], net=r.net(t),
                       prior_off=prior["off"][t], prior_def=prior["def_"][t],
                       prior_net=prior["off"][t] - prior["def_"][t],
                       plays_off=r.plays_off[t], plays_def=r.plays_def[t],
                       primary_qb_2025=primary25.get(t, (None, None))[1],
                       primary_qb_2026=primary26.get(t, (None, None))[1])
               for t in teams},
        sources=[p25_src, p26_src, g_src])
    atomic_write_text(OUT / f"ratings-2026-before-week{week}.json", json.dumps(ratings, indent=2))

    rows = []
    for g in sorted((g for g in games if g["season"] == 2026 and g["week"] == week), key=lambda x: x["game_id"]):
        hfa = 0.0 if g["neutral"] else mp["hfa"]
        proj = nfl_rating_projection(r.off[g["home"]], r.def_[g["home"]], r.off[g["away"]], r.def_[g["away"]],
                                     points_per_epa=mp["points_per_epa"], hfa=hfa,
                                     total_intercept=mp["total_intercept"], total_per_epa=mp["total_per_epa"])
        prior_only = nfl_rating_projection(prior["off"][g["home"]], prior["def_"][g["home"]],
                                           prior["off"][g["away"]], prior["def_"][g["away"]],
                                           points_per_epa=mp["points_per_epa"], hfa=hfa,
                                           total_intercept=mp["total_intercept"], total_per_epa=mp["total_per_epa"])
        old = current_method_margin(used, g)
        row = dict(game_id=g["game_id"], gameday=g["gameday"], away=g["away"], home=g["home"],
                   venue="neutral" if g["neutral"] else "home", hfa=hfa,
                   margin_home=round(proj["margin"], 2), total=round(proj["total"], 2),
                   prior_only_margin_home=round(prior_only["margin"], 2),
                   current_method_margin_home=None if old is None else round(old, 2),
                   market_margin_home=g["spread_line"], market_total=g["total_line"],
                   listed_qbs=dict(away=g["away_qb"][1], home=g["home_qb"][1]),
                   flags=[])
        if g["spread_line"] is not None:
            row["margin_gap"] = round(proj["margin"] - g["spread_line"], 2)
            row["anchor_margin_ok"] = abs(row["margin_gap"]) <= ANCHOR_MARGIN
        if g["total_line"] is not None:
            row["total_gap"] = round(proj["total"] - g["total_line"], 2)
            row["anchor_total_ok"] = abs(row["total_gap"]) <= ANCHOR_TOTAL
        for side in ("away", "home"):
            team = g[side]
            row["flags"] += qb_flags(team, g[f"{side}_qb"], starts25.get(team), starts26.get(team))
            if any(team in (x["home"], x["away"]) for x in games if x["game_id"] in missing):
                row["flags"].append(f"{team}: a completed game is missing from the play-by-play")
        rows.append(row)
    proj_doc = dict(model=MODEL_ID, built_at=now, week=week, sample_window=window, opponent_adjusted=True,
                    strength_prior=ratings["strength_prior"], ratings_file=f"ratings-2026-before-week{week}.json",
                    market_source=dict(g_src, note="nflverse games.csv spread_line/total_line as of capture; "
                                                   "an anchor reference, not an executable quote"),
                    games=rows)
    atomic_write_text(OUT / f"projections-2026-week{week}.json", json.dumps(proj_doc, indent=2))
    print(json.dumps(dict(window=window, missing=missing,
                          games=[{k: v for k, v in x.items() if k not in ("listed_qbs",)} for x in rows]), indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fit")
    b = sub.add_parser("build")
    b.add_argument("--week", type=int, required=True)
    b.add_argument("--allow-missing", action="store_true",
                   help="build even if completed games are missing from the 2026 capture (recorded)")
    args = parser.parse_args(argv)
    {"fit": cmd_fit, "build": cmd_build}[args.cmd](args)


if __name__ == "__main__":
    main()
