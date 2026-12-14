"""sports_sim — betting simulation & calibration toolkit (refactored from sim_toolkit.py).

Reference implementation for KBA 05. Self-contained: needs only numpy and scipy.
Nothing here touches a database, an API key, or the network — you supply the inputs
and it returns distributions.

Modules map to the KBA 05 sections:

    odds          1. odds and vig
    game_models   2-3. normal game model + NBA possession Monte Carlo + variance reference
    soccer        4. Poisson / Dixon-Coles
    props         5. player props
    parlays       6. correlation and parlays
    staking       7. staking
    calibration   8. calibration, shrinkage, bankroll simulation
    sanity        9. mandatory market-anchor gate
    team_ratings  NFL opponent-adjusted team ratings with a team-strength prior (KBA 02)

These are calculation helpers. None of them decides that a wager is eligible: an
model-qualified Track A BET comes only from ``track_a_evaluator.evaluate()``.
Research and independent analyst recommendations are not gated by that model verdict.

Everything public is re-exported here, so both of these work:

    from sports_sim import devig, normal_game, market_anchor_check
    import sports_sim as ss;  ss.kelly(0.55, -110)
"""

from __future__ import annotations

from .calibration import (
    bets_needed,
    brier,
    calibration_table,
    drawdown_sim,
    log_loss,
    shrink_to_market,
)
from .game_models import (
    EMPIRICAL_SD,
    calibrate_sd,
    implied_team_sd_and_corr,
    margin_from_prob,
    nba_projection,
    nfl_projection,
    NFL_KEY_MODEL,
    NFL_KEY_NUMBERS,
    NFL_NORMAL_MODEL,
    nfl_spread_cover_prob,
    nfl_spread_push_prob,
    normal_game,
    sim_possessions,
)
from .odds import (
    american_to_decimal,
    american_to_prob,
    devig,
    ev_per_unit,
    ev_with_push,
    hold,
    overround,
    prob_to_american,
)
from .parlays import correlated_parlay, parlay_fair_odds, validate_corr_matrix
from .props import nb_params, prop_over, prop_over_under_push, anytime_touchdown_prob, prop_poisson_push
from .sanity import market_anchor_check
from .soccer import market_probs_from_matrix, score_matrix, soccer_lambdas
from .staking import kelly, kelly_with_push
from .team_ratings import (
    TeamRatings,
    fit_ratings,
    nfl_rating_projection,
    normal_equations,
    regress_ratings,
    solve_ratings,
)

__version__ = "1.1.0"

__all__ = [
    # odds
    "american_to_prob", "american_to_decimal", "prob_to_american",
    "devig", "overround", "hold", "ev_per_unit", "ev_with_push",
    # game models
    "EMPIRICAL_SD", "implied_team_sd_and_corr", "normal_game", "margin_from_prob",
    "nba_projection", "sim_possessions", "calibrate_sd",
    "nfl_projection", "NFL_KEY_NUMBERS", "NFL_KEY_MODEL", "NFL_NORMAL_MODEL",
    "nfl_spread_cover_prob", "nfl_spread_push_prob",
    # NFL team ratings (opponent-adjusted, team-strength prior)
    "TeamRatings", "normal_equations", "solve_ratings", "fit_ratings", "regress_ratings",
    "nfl_rating_projection",
    # soccer / hockey
    "score_matrix", "market_probs_from_matrix", "soccer_lambdas",
    # props
    "nb_params", "prop_over", "prop_over_under_push",
    "anytime_touchdown_prob", "prop_poisson_push",
    # parlays
    "correlated_parlay", "parlay_fair_odds", "validate_corr_matrix",
    # staking
    "kelly", "kelly_with_push",
    # calibration
    "brier", "log_loss", "calibration_table", "shrink_to_market",
    "bets_needed", "drawdown_sim",
    # sanity
    "market_anchor_check",
]
