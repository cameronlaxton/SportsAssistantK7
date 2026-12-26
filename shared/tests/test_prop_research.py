"""Performance-vs-line research integrity, situational splits and opt-in price math,
with fictional offline fixtures."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest

from prop_research import (AnalystView, Forecast, GameLog, PropOffer, ReferenceLine,
                           VolumeProjection, report_from_dict, render_report, research_prop)
from track_a_evaluator import CriticalInput, Evidence

NOW = datetime(2026, 10, 11, 15, tzinfo=timezone.utc)
OPPONENTS = ("DAL", "NYG", "DAL", "PHI", "WAS", "DAL")


def evidence(ref="synthetic fixture", at=NOW):
    return Evidence(ref, "observed", at)


def games(values=(4, 3, None, 0, 6, 2)):
    return [GameLog(f"g{i}", NOW - timedelta(days=i+1), 2026,
                    "new role" if i < 4 else "old role",
                    {"receptions": value, "targets": 6+i}, evidence(),
                    context={"opponent": OPPONENTS[i % len(OPPONENTS)], "prime_time": i % 2 == 0,
                             "team_spread": -3.5 + i})
            for i, value in enumerate(values)]


def view(stance="solid"):
    return AnalystView("Fictional player 3+ receptions if the role continues", stance,
                       "Opportunity supports investigating the lower reception line.",
                       "A reduced pass workload could remove targets.",
                       "Route participation falls or the starting QB changes.",
                       (evidence(),), ("Verify starting role and the offered price.",),
                       ("Fictional opponent plays heavy zone, which feeds short targets.",))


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


def test_games_left_out_by_the_cutoff_are_disclosed():
    late = [replace(g, evidence=evidence(at=NOW + timedelta(hours=1))) if g.game_id == "g0" else g for g in games()]
    r = report(games=late)
    assert {"game_id": "g0", "reason": "result evidence unavailable at cutoff"} in r["excluded"]
    assert any("after the analysis cutoff" in n for n in r["notes"])
    text = render_report(r)
    assert "Left out of every window: 1 result evidence unavailable at cutoff." in text
    assert "Left out of every window" not in render_report(report())


def test_long_situational_detail_is_capped_in_markdown_only():
    many = [GameLog(f"m{i}", NOW - timedelta(days=i+1), 2026, "new role", {"receptions": 3}, evidence(),
                    context={"prime_time": True}) for i in range(15)]
    r = report(games=many, situations={"prime_time": True})
    assert len(r["situations"][0]["games"]) == 15
    assert "and 3 earlier (all listed in the JSON record)" in render_report(r)


def test_missing_is_not_zero_and_window_does_not_backfill():
    r = report()
    w = r["windows"]["last_5"]
    assert w["values"] == [4, 3, None, 0, 6]
    assert (w["games"], w["observed"], w["missing"], w["zeros"]) == (5, 4, 1, 1)
    threshold = next(t for t in r["thresholds"] if t["at_least"] == 3)
    assert threshold["windows"]["last_5"]["historical_hit_rate"] == pytest.approx(3/4)
    assert r["windows"]["current_role"]["values"] == [4, 3, None, 0]
    assert r["opportunity"]["targets"]["last_5"]["values"] == [6, 7, 8, 9, 10]
    assert r["forecast"] is None and r["offers"] == [] and r["line_comparison"] == []
    assert any("No line supplied" in note for note in r["notes"])


def test_inactive_future_and_unavailable_results_are_audited_not_used():
    rows = games() + [replace(games()[0], game_id="inactive", participated=False),
                      replace(games()[0], game_id="future", completed_at=NOW + timedelta(hours=1)),
                      replace(games()[0], game_id="late-source", evidence=evidence(at=NOW + timedelta(days=1)))]
    r = report(games=rows, situations={"opponent": "DAL"})
    assert r["windows"]["season"]["games"] == 6
    assert {e["game_id"] for e in r["excluded"]} == {"inactive", "future", "late-source"}
    assert len(r["sources"]) == 6
    assert len(r["windows"]["situation:vs DAL"]["game_ids"]) == 3  # excluded copies never enter a split


def test_role_and_season_windows_do_not_silently_mix():
    rows = games() + [replace(games()[0], game_id="prior", season=2025,
                             completed_at=NOW-timedelta(days=365))]
    r = report(games=rows)
    assert r["windows"]["last_10"]["seasons"] == [2025, 2026]
    assert r["windows"]["season"]["seasons"] == [2026]
    assert r["windows"]["current_role"]["games"] == 4


def test_situational_splits_span_seasons_and_count_untagged_games():
    rows = games() + [replace(games()[0], game_id="prior-dal", season=2025, role="2025 role",
                             completed_at=NOW - timedelta(days=300), stats={"receptions": 7}),
                      replace(games()[0], game_id="untagged", completed_at=NOW - timedelta(days=200),
                              context={})]
    r = report(games=rows, situations={"opponent": "DAL", "prime_time": True})
    dal = next(s for s in r["situations"] if s["label"] == "vs DAL")
    assert [g["game_id"] for g in dal["games"]] == ["g0", "g2", "g5", "prior-dal"]
    assert [g["value"] for g in dal["games"]] == [4, None, 2, 7]
    assert dal["untagged"] == 1 and {g["season"] for g in dal["games"]} == {2025, 2026}
    prime = next(s for s in r["situations"] if s["label"] == "Prime time")
    assert [g["game_id"] for g in prime["games"]] == ["g0", "g2", "g4", "prior-dal"]
    assert any("untagged is not the same as not matching" in note for note in r["notes"])


def test_list_range_and_labelled_splits():
    r = report(situations=[{"tag": "opponent", "in": ["NYG", "PHI", "WAS"], "label": "NFC East rivals"},
                           {"tag": "team_spread", "min": -3.5, "max": -1.5},
                           {"tag": "opponent", "equals": "DAL"}])
    by_label = {s["label"]: s for s in r["situations"]}
    assert [g["game_id"] for g in by_label["NFC East rivals"]["games"]] == ["g1", "g3", "g4"]
    assert [g["game_id"] for g in by_label["team_spread -3.5 to -1.5"]["games"]] == ["g0", "g1", "g2"]
    assert "vs DAL" in by_label
    with pytest.raises(ValueError, match="unique"):
        report(situations=[{"tag": "opponent", "equals": "DAL"}, {"tag": "opponent", "equals": "DAL"}])


def test_booleans_never_match_numbers():
    rows = [replace(g, context={"prime_time": 1}) for g in games()]
    r = report(games=rows, situations={"prime_time": True})
    assert r["situations"][0]["games"] == []


def test_line_comparison_counts_over_push_under_and_lenses():
    r = report(games=games((3, 4, 2, 0)), offers=(offer(line=3),),
               reference_lines=(ReferenceLine("Fictional site projection", 3.5, "fixture"),),
               situations={"opponent": "DAL"})
    at3, at35 = r["line_comparison"]
    assert (at3["line"], at35["line"]) == (3, 3.5)
    role = at3["windows"]["current_role"]
    assert (role["over"], role["push"], role["under"]) == (1, 1, 2)
    assert role["mean_minus_line"] == pytest.approx(9 / 4 - 3)
    assert role["median_minus_line"] == pytest.approx(2.5 - 3)
    dal = at3["windows"]["situation:vs DAL"]
    assert (dal["observed"], dal["over"], dal["under"]) == (2, 0, 1) and dal["push"] == 1
    assert at3["lenses"]["windows_compared"] == 5
    assert at3["lenses"]["median"] == {"above": 0, "at": 0, "below": 5}
    assert at35["windows"]["situation:vs DAL"]["under"] == 2
    assert at35["labels"] == ["Fictional site projection (fixture)"]
    rendered = render_report(r)
    assert "### Against 3 (over -110 / under -110, Fictional book)" in rendered
    assert "| vs DAL |" in rendered and "Median above the line in" in rendered


def test_reference_lines_alone_are_comparisons_not_picks():
    r = report(reference_lines=(ReferenceLine("Book line seen without price", 3.5),))
    assert r["offers"] == [] and len(r["line_comparison"]) == 1
    assert any("needs the actual line and price" in note for note in r["notes"])


def test_default_report_has_no_ev_or_model_verdict():
    r = report(offers=(offer(),), forecast=forecast(),
               critical_inputs=(CriticalInput("QB", "unknown", "check current report"),))
    assert r["value_check"] is False
    price = r["offers"][0]
    assert price["model_evaluation"] is None and price["unresolved"] == []
    assert price["forecast_settlement"] is not None  # the projection itself is kept
    rendered = render_report(r)
    assert "Model value" not in rendered and " EV " not in rendered and "edge" not in rendered
    assert "Call: SOLID" in rendered and "Projection: mean 4" in rendered
    assert "QB: unknown — check current report" in rendered
    assert "Context and game plan:" in rendered and "heavy zone" in rendered


def test_value_check_is_opt_in_and_never_rewrites_the_call():
    r = report(offers=(offer(),), forecast=forecast(), value_check=True,
               critical_inputs=(CriticalInput("QB", "unknown", "check current report"),))
    assert r["offers"][0]["model_evaluation"]["status"] == "PASS"
    assert r["analyst_view"]["stance"] == "solid"
    assert [t["at_least"] for t in r["thresholds"]] == [2, 3, 4]
    rendered = render_report(r)
    assert "Call: SOLID" in rendered
    assert "Model value (requested price math): PASS" in rendered
    json.dumps(r, allow_nan=False)


def test_value_check_reports_what_it_could_not_price():
    r = report(offers=(offer(other_side_odds=None),), value_check=True)
    reasons = r["offers"][0]["unresolved"]
    assert any("no independent forecast" in x for x in reasons)
    assert any("opposite price" in x for x in reasons)
    assert r["offers"][0]["model_evaluation"] is None


@pytest.mark.parametrize("priced,expected", [
    (offer(evidence=Evidence("synthetic assumed price", "assumption", NOW)), "DIAGNOSTIC"),
    (offer(odds=150, other_side_odds=150), "ERROR"),  # invalid exhaustive two-way market
])
def test_requested_price_checks_do_not_erase_research(priced, expected):
    r = report(offers=(priced,), forecast=forecast(), value_check=True)
    assert r["offers"][0]["model_evaluation"]["status"] == expected
    assert r["analyst_view"]["stance"] == "solid"
    rendered = render_report(r)
    assert "Call: SOLID" in rendered and f"Model value (requested price math): {expected}" in rendered
    assert len(r["thresholds"]) == 3


@pytest.mark.parametrize("rows", [[], games((None,)), games((0,))])
def test_no_minimum_sample_or_hit_rate_gate_on_candidate_review(rows):
    r = report(games=rows, offers=(offer(),), situations={"opponent": "DAL"})
    assert len(r["thresholds"]) == 3
    assert r["analyst_view"]["stance"] == "solid"
    assert "Call: SOLID" in render_report(r)


def test_at_least_thresholds_and_exact_line_settlement_are_distinct():
    r = report(games=games((3, 4, 2, 0)), offers=(offer(line=3),))
    h = r["offers"][0]["historical"]["current_role"]
    assert (h["wins"], h["pushes"], h["losses"]) == (1, 1, 2)
    threshold = next(t for t in r["thresholds"] if t["at_least"] == 3)
    assert threshold["windows"]["current_role"]["hits"] == 2
    under = report(games=games((3, 4, 2, 0)), offers=(offer(line=3, side="under"),))
    assert under["offers"][0]["historical"]["current_role"]["wins"] == 2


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


def test_no_automatic_forecast_from_hits():
    r = report(games=games((8, 8, 8, 8)), offers=(offer(),), value_check=True)
    assert r["offers"][0]["forecast_settlement"] is None
    assert r["offers"][0]["model_evaluation"] is None


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError, match="duplicate"):
        report(games=games() + [games()[0]])
    for value in (-1, 1.5, True, float("nan")):
        with pytest.raises(ValueError):
            replace(games()[0], stats={"receptions": value})
    with pytest.raises(ValueError, match="context tag"):
        replace(games()[0], context={"wind": float("inf")})
    with pytest.raises(ValueError, match="forecast evidence"):
        report(forecast=forecast(evidence=(evidence(at=NOW+timedelta(days=1)),)))
    with pytest.raises(ValueError, match="timezone-aware"):
        report(as_of=NOW.replace(tzinfo=None))
    with pytest.raises(ValueError, match="stance"):
        view(stance="hammer")
    with pytest.raises(ValueError, match="min/max"):
        report(situations={"team_spread": {"min": "a lot"}})


def test_volume_projection_is_volume_times_rate():
    # Season: receptions (4, 3, None, 0, 6, 2) on targets 6..11; known pairs exclude the None game.
    r = report(projection=VolumeProjection("targets"), offers=(offer(),))
    p = r["projection"]
    rate = (4 + 3 + 0 + 6 + 2) / (6 + 7 + 9 + 10 + 11)
    volume = 0.6 * (sum(range(6, 12)) / 6) + 0.4 * ((6 + 7 + 9 + 10 + 11) / 5)
    assert p["rate"] == pytest.approx(rate) and p["projected_volume"] == pytest.approx(volume)
    assert p["mean"] == pytest.approx(volume * rate)
    assert r["line_comparison"][0]["projection_minus_line"] == pytest.approx(volume * rate - 3.5)
    assert "Volume x rate projection" in render_report(r)
    fixed = report(projection=VolumeProjection("targets", volume=5, volume_why="fixture report",
                                               context=1.1, context_why="fixture pace"))
    assert fixed["projection"]["mean"] == pytest.approx(5 * rate * 1.1)
    with pytest.raises(ValueError, match="volume_why"):
        VolumeProjection("targets", volume=5)
    with pytest.raises(ValueError, match="context_why"):
        VolumeProjection("targets", context=1.2)
    missing = report(projection=VolumeProjection("routes"))
    assert missing["projection"]["error"] and "unavailable" in render_report(missing)


def test_season_labels_work_for_nba_style_seasons():
    rows = [replace(g, season="2026-27") for g in games()]
    r = report(games=rows, season="2026-27", situations={"with:Fictional Star": False})
    assert r["windows"]["season"]["games"] == 6
    assert r["situations"][0]["label"] == "Without Fictional Star"


def test_quick_mode_reads_builder_output(tmp_path, capsys):
    from prop_research import main
    rows = [dict(game_id=g.game_id, completed_at=g.completed_at.isoformat(), season=g.season,
                 role=g.role, stats=g.stats, context=g.context, evidence=g.evidence.to_dict())
            for g in games()]
    logs = tmp_path / "logs.json"
    logs.write_text(json.dumps({"players": {"Fictional Receiver@AAA": {
        "games": rows, "gaps": [], "warnings": [],
        "upcoming": {"situations": {"opponent": "DAL", "prime_time": True}}}}}), encoding="utf-8")
    out = tmp_path / "report.json"
    main(["--logs", str(logs), "--player", "receiver", "--stat", "receptions", "--line", "3.5",
          "--suggested", "--situation", "team_spread=-3.5..-1.5", "--situation", "opponent=NYG,PHI",
          "--volume-stat", "targets", "--as-of", NOW.isoformat(), "--output", str(out)])
    printed = capsys.readouterr().out
    assert "### Against 3.5 (line checked by the analyst)" in printed
    report_json = json.loads(out.read_text(encoding="utf-8"))["reports"][0]
    labels = [s["label"] for s in report_json["situations"]]
    assert labels == ["vs NYG, PHI", "Prime time", "team_spread -3.5 to -1.5"]
    assert report_json["current_role"] == "new role" and report_json["projection"]["mean"] > 0
    with pytest.raises(SystemExit):
        main(["--logs", str(logs), "--player", "receiver"])  # quick mode needs --stat


def test_json_interface_round_trips_without_datetime_objects():
    source = evidence().to_dict()
    spec = dict(player="Fictional player", stat="receptions", season=2026,
                current_role="new role", as_of=NOW.isoformat(), thresholds=[3],
                situations={"opponent": "DAL", "venue": "home"},
                reference_lines=[{"label": "Fictional projection", "line": 3.5}],
                games=[dict(game_id="g1", completed_at=(NOW-timedelta(days=7)).isoformat(),
                            season=2026, role="new role", stats={"receptions": 3},
                            context={"opponent": "DAL", "venue": "home"}, evidence=source)],
                analyst_view=dict(selection="Over 2.5", stance="lean", reason="Fixture reason",
                                  counterargument="Fixture counter", falsifier="Fixture falsifier",
                                  context=["Fixture game-plan note"], evidence=[source]),
                offers=[dict(game_id="next", side="over", line=2.5, odds=-150,
                             book="Fictional book", evidence=source)])
    r = report_from_dict(json.loads(json.dumps(spec)))
    assert r["thresholds"][0]["windows"]["season"]["hits"] == 1
    assert r["offers"][0]["other_side_odds"] is None
    assert [s["label"] for s in r["situations"]] == ["vs DAL", "Home games"]
    assert r["analyst_view"]["context"] == ("Fixture game-plan note",)
    json.dumps(r, allow_nan=False)
    assert "Fixture game-plan note" in render_report(r)


def test_player_lookup_ignores_accents():
    from prop_research import _find_player
    players = {"Test Čenterić": {}, "Test Center": {}}
    assert _find_player(players, "test centeric") == "Test Čenterić"
    assert _find_player(players, "test center") == "Test Center"
