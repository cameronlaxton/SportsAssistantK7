"""Research integrity and analyst/model separation, with fictional offline fixtures."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest

from prop_research import (AnalystView, Forecast, GameLog, PropOffer, report_from_dict,
                           render_report, research_prop)
from track_a_evaluator import CriticalInput, Evidence

NOW = datetime(2026, 10, 11, 15, tzinfo=timezone.utc)


def evidence(ref="synthetic fixture", at=NOW):
    return Evidence(ref, "observed", at)


def games(values=(4, 3, None, 0, 6, 2)):
    return [GameLog(f"g{i}", NOW - timedelta(days=i+1), 2026,
                    "new role" if i < 4 else "old role",
                    {"receptions": value, "targets": 6+i}, evidence())
            for i, value in enumerate(values)]


def view(stance="recommend"):
    return AnalystView("Fictional player 3+ receptions if the role continues", stance,
                       "Opportunity supports investigating the lower reception line.",
                       "A reduced pass workload could remove targets.",
                       "Route participation falls or the starting QB changes.",
                       (evidence(),), ("Verify starting role and the offered price.",))


def report(**kwargs):
    args = dict(season=2026, current_role="new role", as_of=NOW, thresholds=(2, 3, 4), analyst_view=view())
    args.update(kwargs)
    rows = args.pop("games", games())
    return research_prop("Fictional player", "receptions", rows, **args)


def offer(**kwargs):
    args = dict(game_id="upcoming", side="over", line=3.5, odds=-110, other_side_odds=-110,
                book="Fictional book", evidence=evidence())
    args.update(kwargs)
    return PropOffer(**args)


def forecast(**kwargs):
    args = dict(mean=4, distribution="poisson", method="Synthetic opportunity projection", evidence=(evidence(),))
    args.update(kwargs)
    return Forecast(**args)


def test_missing_is_not_zero_and_window_does_not_backfill():
    r = report()
    w = r["windows"]["last_5"]
    assert w["values"] == [4, 3, None, 0, 6]
    assert (w["games"], w["observed"], w["missing"], w["zeros"]) == (5, 4, 1, 1)
    threshold = next(t for t in r["thresholds"] if t["at_least"] == 3)
    assert threshold["windows"]["last_5"]["historical_hit_rate"] == pytest.approx(3/4)
    assert r["windows"]["current_role"]["values"] == [4, 3, None, 0]
    assert r["opportunity"]["targets"]["last_5"]["values"] == [6, 7, 8, 9, 10]
    assert r["forecast"] is None and r["offers"] == []


def test_inactive_future_and_unavailable_results_are_audited_not_used():
    rows = games() + [replace(games()[0], game_id="inactive", participated=False),
                      replace(games()[0], game_id="future", completed_at=NOW + timedelta(hours=1)),
                      replace(games()[0], game_id="late-source", evidence=evidence(at=NOW + timedelta(days=1)))]
    r = report(games=rows)
    assert r["windows"]["season"]["games"] == 6
    assert {e["game_id"] for e in r["excluded"]} == {"inactive", "future", "late-source"}
    assert len(r["sources"]) == 6


def test_role_and_season_windows_do_not_silently_mix():
    rows = games() + [replace(games()[0], game_id="prior", season=2025,
                             completed_at=NOW-timedelta(days=365))]
    r = report(games=rows)
    assert r["windows"]["last_10"]["seasons"] == [2025, 2026]
    assert r["windows"]["season"]["seasons"] == [2026]
    assert r["windows"]["current_role"]["games"] == 4


def test_model_pass_preserves_analyst_recommendation_and_every_threshold():
    r = report(offers=(offer(),), forecast=forecast(),
               critical_inputs=(CriticalInput("QB", "unknown", "check current report"),))
    assert r["offers"][0]["model_evaluation"]["status"] == "PASS"
    assert r["analyst_view"]["stance"] == "recommend"
    assert [t["at_least"] for t in r["thresholds"]] == [2, 3, 4]
    rendered = render_report(r)
    assert "Analyst view: RECOMMEND" in rendered
    assert "Model value: PASS (separate from analyst view)" in rendered
    assert "check current report" in rendered
    json.dumps(r, allow_nan=False)


@pytest.mark.parametrize("rows", [[], games((None,)), games((0,))])
def test_no_minimum_sample_or_hit_rate_gate_on_candidate_review(rows):
    r = report(games=rows)
    assert len(r["thresholds"]) == 3
    assert r["analyst_view"]["stance"] == "recommend"
    assert "Analyst view: RECOMMEND" in render_report(r)


def test_at_least_thresholds_and_exact_line_settlement_are_distinct():
    r = report(games=games((3, 4, 2, 0)), offers=(offer(line=3),))
    h = r["offers"][0]["historical"]["current_role"]
    assert (h["wins"], h["pushes"], h["losses"]) == (1, 1, 2)
    threshold = next(t for t in r["thresholds"] if t["at_least"] == 3)
    assert threshold["windows"]["current_role"]["hits"] == 2
    under = report(games=games((3, 4, 2, 0)), offers=(offer(line=3, side="under"),))
    assert under["offers"][0]["historical"]["current_role"]["wins"] == 2


def test_one_sided_alternate_price_is_retained_without_fake_devig():
    r = report(offers=(offer(other_side_odds=None),), forecast=forecast())
    price = r["offers"][0]
    assert price["forecast_settlement"] is not None
    assert price["model_evaluation"] is None
    assert any("Opposite price" in reason for reason in price["unresolved"])
    assert "candidate retained" in render_report(r)


@pytest.mark.parametrize("priced,expected", [
    (offer(evidence=Evidence("synthetic assumed price", "assumption", NOW)), "DIAGNOSTIC"),
    (offer(odds=150, other_side_odds=150), "ERROR"),  # invalid exhaustive two-way market
])
def test_diagnostic_and_error_price_checks_do_not_erase_research(priced, expected):
    r = report(offers=(priced,), forecast=forecast())
    assert r["offers"][0]["model_evaluation"]["status"] == expected
    assert r["analyst_view"]["stance"] == "recommend"
    rendered = render_report(r)
    assert "Analyst view: RECOMMEND" in rendered and f"Model value: {expected}" in rendered
    assert len(r["thresholds"]) == 3


def test_cli_cannot_overwrite_its_input_or_mix_output_formats(tmp_path, monkeypatch):
    from prop_research import main
    source = tmp_path / "input.json"
    source.write_text('{"sentinel": "preserve source"}', encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["prop_research", str(source), "--output", str(source)])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    assert json.loads(source.read_text())["sentinel"] == "preserve source"


def test_quantiles_are_historical_and_zero_is_retained():
    r = report(games=games((0, 2, 4, 100)))
    assert r["windows"]["current_role"]["historical_p20"] == 0
    assert r["windows"]["current_role"]["median"] == 3
    assert any("not forecast probabilities or guaranteed minimums" in note for note in r["notes"])


def test_no_automatic_forecast_or_value_claim_from_hits():
    r = report(games=games((8, 8, 8, 8)), offers=(offer(),))
    assert r["offers"][0]["forecast_settlement"] is None
    assert r["offers"][0]["model_evaluation"] is None
    assert any("No independent forecast" in reason for reason in r["offers"][0]["unresolved"])


def test_duplicate_games_invalid_counts_and_future_forecasts_are_rejected():
    with pytest.raises(ValueError, match="duplicate"):
        report(games=games() + [games()[0]])
    for value in (-1, 1.5, True, float("nan")):
        with pytest.raises(ValueError):
            replace(games()[0], stats={"receptions": value})
    with pytest.raises(ValueError, match="forecast evidence"):
        report(forecast=forecast(evidence=(evidence(at=NOW+timedelta(days=1)),)))
    with pytest.raises(ValueError, match="timezone-aware"):
        report(as_of=NOW.replace(tzinfo=None))


def test_json_interface_round_trips_without_datetime_objects():
    source = evidence().to_dict()
    spec = dict(player="Fictional player", stat="receptions", season=2026,
                current_role="new role", as_of=NOW.isoformat(), thresholds=[3],
                games=[dict(game_id="g1", completed_at=(NOW-timedelta(days=7)).isoformat(),
                            season=2026, role="new role", stats={"receptions": 3}, evidence=source)],
                offers=[dict(game_id="next", side="over", line=2.5, odds=-150,
                             book="Fictional book", evidence=source)])
    r = report_from_dict(json.loads(json.dumps(spec)))
    assert r["thresholds"][0]["windows"]["season"]["hits"] == 1
    assert r["offers"][0]["other_side_odds"] is None
    json.dumps(r, allow_nan=False)
