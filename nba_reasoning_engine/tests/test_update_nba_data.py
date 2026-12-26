"""update_nba_data with a fake nba_api client: fetch states, distill, writers, changes, archive."""

import json
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

import update_nba_data as up

IND, BOS = 1610612754, 1610612738
TEAMS = [{"id": IND, "abbreviation": "IND", "full_name": "Indiana Pacers"},
         {"id": BOS, "abbreviation": "BOS", "full_name": "Boston Celtics"}]
TODAY = date(2026, 10, 19)


def league(gp=82):
    return {
        "Base": [{"TEAM_ID": IND, "GP": gp, "W": 19, "L": gp - 19, "FGA": 88.0, "FG3A": 35.0, "PLUS_MINUS": -7.8},
                 {"TEAM_ID": BOS, "GP": gp, "W": 56, "L": gp - 56, "FGA": 90.0, "FG3A": 42.0, "PLUS_MINUS": 7.7}],
        "Advanced": [{"TEAM_ID": IND, "GP": gp, "OFF_RATING": 110.1, "DEF_RATING": 117.9, "NET_RATING": -7.8,
                      "PACE": 101.8, "AST_PCT": 0.62},
                     {"TEAM_ID": BOS, "GP": gp, "OFF_RATING": 120.0, "DEF_RATING": 111.7, "NET_RATING": 8.3,
                      "PACE": 95.6, "AST_PCT": 0.585}],
        "Four Factors": [{"TEAM_ID": t, "GP": gp, "EFG_PCT": e} for t, e in ((IND, 0.53), (BOS, 0.553))],
        "Opponent": [{"TEAM_ID": t, "GP": gp, "OPP_FGA": 88.0, "OPP_FG3A": f} for t, f in ((IND, 36.0), (BOS, 40.0))],
    }


def game(gid, utc, away, home):
    return {"gameId": gid, "gameDateTimeUTC": utc, "gameStatusText": "", "arenaName": "A", "arenaCity": "C",
            "homeTeam": {"teamTricode": home}, "awayTeam": {"teamTricode": away}}


SCHEDULE = {"leagueSchedule": {"gameDates": [
    {"games": [game("0012600001", "2026-10-10T23:00:00Z", "IND", "BOS")]},  # preseason: ignored
    {"games": [game("0022600001", "2026-10-21T00:00:00Z", "IND", "BOS")]},   # Oct 20, 8pm ET
    {"games": [game("0022600002", "2026-10-21T23:30:00Z", "BOS", "IND")]},   # Oct 21: back-to-back
    {"games": [game("0022600003", "2026-10-24T23:00:00Z", "IND", "BOS")]},
]}}


class FakeClient:
    def __init__(self, seasons, roster=None, fail=None, coaches=None):
        self.seasons, self.fail, self.calls = seasons, fail, []
        self.coaches = coaches or {IND: "Rick Carlisle", BOS: "Joe Mazzulla"}
        self.roster = roster if roster is not None else [
            {"PERSON_ID": 1, "DISPLAY_FIRST_LAST": "Pascal Siakam", "TEAM_ID": IND},
            {"PERSON_ID": 2, "DISPLAY_FIRST_LAST": "Tyrese Haliburton", "TEAM_ID": IND},
            {"PERSON_ID": 3, "DISPLAY_FIRST_LAST": "Kelly Oubre Jr.", "TEAM_ID": IND},
            {"PERSON_ID": 4, "DISPLAY_FIRST_LAST": "Rookie Guy", "TEAM_ID": IND},
            {"PERSON_ID": 9, "DISPLAY_FIRST_LAST": "Derrick White", "TEAM_ID": BOS}]

    def fetch(self, endpoint, raw=False, **p):
        self.calls.append((endpoint, p))
        if endpoint == self.fail:
            raise up.FetchError(f"boom {endpoint}")
        s = p.get("season") or p.get("season_nullable")
        if endpoint == "team_stats":
            tables = self.seasons.get(s)
            rows = tables[p["measure_type_detailed_defense"]] if tables else \
                [{"TEAM_ID": t["id"], "GP": 0} for t in TEAMS]
            return {"LeagueDashTeamStats": rows}
        if endpoint == "all_players":
            return {"CommonAllPlayers": self.roster}
        if endpoint == "player_stats":
            if s == "2024-25":
                rows = [{"PLAYER_ID": 2, "PLAYER_NAME": "Tyrese Haliburton", "TEAM_ID": IND,
                         "TEAM_ABBREVIATION": "IND", "GP": 73, "MIN": 33.6, "PTS": 18.6}]
            else:
                rows = [{"PLAYER_ID": 1, "PLAYER_NAME": "Pascal Siakam", "TEAM_ID": IND, "TEAM_ABBREVIATION": "IND",
                         "GP": 62, "MIN": 33.2, "PTS": 24.0, "REB": 6.6, "AST": 3.8, "FG3M": 1.7, "FG3A": 4.7},
                        {"PLAYER_ID": 3, "PLAYER_NAME": "Kelly Oubre Jr.", "TEAM_ID": 99, "TEAM_ABBREVIATION": "PHI",
                         "GP": 50, "MIN": 31.5, "PTS": 14.1},
                        {"PLAYER_ID": 5, "PLAYER_NAME": "Gone Guy", "TEAM_ID": IND, "TEAM_ABBREVIATION": "IND",
                         "GP": 40, "MIN": 22.0, "PTS": 9.0},
                        {"PLAYER_ID": 9, "PLAYER_NAME": "Derrick White", "TEAM_ID": BOS, "TEAM_ABBREVIATION": "BOS",
                         "GP": 77, "MIN": 34.1, "PTS": 16.5}]
            if p["measure_type_detailed_defense"] == "Advanced":
                rows = [{"PLAYER_ID": r["PLAYER_ID"], "USG_PCT": 0.25, "TS_PCT": 0.58} for r in rows]
            return {"LeagueDashPlayerStats": rows}
        if endpoint == "game_logs":
            return {"PlayerGameLogs": [
                {"PLAYER_ID": 1, "PLAYER_NAME": "Pascal Siakam", "TEAM_ABBREVIATION": "IND",
                 "GAME_DATE": f"2026-04-{d:02d}T00:00:00", "MIN": 30.0 + d % 3, "PTS": 20 + d, "REB": 6,
                 "AST": 3, "FG3M": 1} for d in range(1, 15)]}
        if endpoint == "playtypes":
            return {"SynergyPlayType": [{"TEAM_ID": IND, "PLAY_TYPE": p["play_type_nullable"],
                                         "TYPE_GROUPING": p["type_grouping_nullable"].title(), "GP": 79,
                                         "POSS": 5.0, "POSS_PCT": 0.05, "PPP": 1.0, "PERCENTILE": 0.5}]}
        if endpoint == "schedule":
            return SCHEDULE
        if endpoint == "team_roster":
            return {"CommonTeamRoster": [], "Coaches": [
                {"COACH_NAME": "Assistant A", "COACH_TYPE": "Assistant Coach", "IS_ASSISTANT": 1, "SORT_SEQUENCE": 2},
                {"COACH_NAME": self.coaches[p["team_id"]], "COACH_TYPE": "Head Coach", "IS_ASSISTANT": 0,
                 "SORT_SEQUENCE": 1},
                {"COACH_NAME": "Trainer T", "COACH_TYPE": "Trainer", "IS_ASSISTANT": 1, "SORT_SEQUENCE": 9}]}
        raise AssertionError(endpoint)


def run(tmp_path, client=None, argv=(), today=TODAY):
    client = client or FakeClient({"2026-27": None, "2025-26": league()})
    up.main(list(argv), client=client, teams=TEAMS, profiles_root=tmp_path / "profiles",
            data_root=tmp_path / "data", today=today)
    return client, tmp_path / "profiles" / "2026-27"


def test_preseason_run_writes_every_output(tmp_path):
    client, season_dir = run(tmp_path)
    ind = (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")
    assert "stats are from 2025-26 (no 2026-27 regular-season games found for any team" in ind
    assert "| Net rating | -7.8 | 2/2 | quality |" in ind
    assert "| Kelly Oubre Jr. (PHI) |" in ind
    assert "| Pascal Siakam | 62 | 33.2 | 24.0 |" in ind and "/ 1.0" in ind  # last-10 column
    assert "- Tyrese Haliburton: 2024-25 with IND: 73 GP, 33.6 MPG, 18.6 PPG" in ind
    assert "- Rookie Guy: no NBA regular-season games in 2024-25 or 2025-26" in ind
    assert "- Gone Guy: 40 GP, 22.0 MPG, 9.0 PPG" in ind
    assert "at BOS (season opener)" in ind and "vs BOS (back-to-back)" in ind
    assert "## Offensive play types" in ind
    assert "**Coaching staff (2026-27, nba_api):** Rick Carlisle (Head Coach); Assistant A (Assistant Coach)" in ind
    sched = (season_dir / "schedule.md").read_text(encoding="utf-8")
    assert "IND at BOS, 8:00 PM ET" in sched and "BOS at IND" in sched
    assert "BOS: back-to-back" in sched and "Oct 10" not in sched  # preseason game excluded
    changes = (season_dir / "CHANGES.md").read_text(encoding="utf-8")
    assert "**Identity review suggested:** BOS, IND" in changes
    assert (tmp_path / "data" / "2026-27" / "game_logs_2025-26.json").is_file()
    assert sum(1 for e, _ in client.calls if e == "playtypes") == 2 * len(up.PLAY_TYPES)
    state = json.loads((tmp_path / "data" / "2026-27" / "state.json").read_text())
    assert state["requested_season"] == "2026-27"
    assert state["stats_season"] == "2025-26"
    assert state["fallback_reason"]
    manifest = json.loads((season_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    data_row = next(r for r in manifest["files"] if r["path"] == "data/indiana-pacers.md")
    assert "2025-26 regular season" in data_row["statistical_window"]
    assert (season_dir / "MANIFEST.md").is_file()


def test_second_run_archives_and_diffs(tmp_path):
    _, season_dir = run(tmp_path)
    (season_dir / "indiana-pacers.md").write_text("# identity", encoding="utf-8")
    (season_dir / "boston-celtics.md").write_text("# identity", encoding="utf-8")
    roster = FakeClient({}).roster
    moved = [r for r in roster if r["PERSON_ID"] != 1]  # Siakam (33 MPG) leaves IND
    run(tmp_path, client=FakeClient({"2026-27": None, "2025-26": league()}, roster=moved))
    archives = list((season_dir / "archive").iterdir())
    assert len(archives) == 1 and (archives[0] / "indiana-pacers.md").read_text() == "# identity"
    changes = (season_dir / "CHANGES.md").read_text(encoding="utf-8")
    assert "**Identity review suggested:** IND" in changes
    assert "- removed Pascal Siakam" in changes and "## BOS\n- no material change" in changes


def test_head_coach_change_flags_a_review(tmp_path):
    _, season_dir = run(tmp_path)
    for slug in ("indiana-pacers", "boston-celtics"):
        (season_dir / f"{slug}.md").write_text("# identity", encoding="utf-8")
    run(tmp_path, client=FakeClient({"2026-27": None, "2025-26": league()},
                                    coaches={IND: "New Coach", BOS: "Joe Mazzulla"}))
    changes = (season_dir / "CHANGES.md").read_text(encoding="utf-8")
    assert "**Identity review suggested:** IND" in changes
    assert "- head coach Rick Carlisle -> New Coach" in changes


def test_coaches_can_be_skipped(tmp_path):
    client, season_dir = run(tmp_path, argv=["--no-coaches"])
    assert not any(e == "team_roster" for e, _ in client.calls)
    assert "Coaching staff" not in (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")


def test_small_sample_season_adds_baseline_and_last_season_logs(tmp_path):
    client = FakeClient({"2026-27": league(gp=5), "2025-26": league()})
    _, season_dir = run(tmp_path, client=client)
    ind = (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")
    assert "| Metric | 2026-27 value | League rank | Type | 2025-26 value | 2025-26 rank |" in ind
    seasons = {p.get("season_nullable") for e, p in client.calls if e == "game_logs"}
    assert seasons == {"2026-27", "2025-26"}


def test_no_playtypes_reuses_the_last_fetch(tmp_path):
    run(tmp_path)
    client, season_dir = run(tmp_path, argv=["--no-playtypes"])
    assert not any(e == "playtypes" for e, _ in client.calls)
    ind = (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")
    assert "carried over from the fetch of" in ind


def test_a_zero_share_beside_real_possessions_is_missing(tmp_path):
    rows = {"Isolation": (10.0, 0.0), "Transition": (14.0, 0.124), "Handoff": (0.0, 0.0)}

    class ZeroShares(FakeClient):
        def fetch(self, endpoint, raw=False, **p):
            result = super().fetch(endpoint, raw=raw, **p)
            if endpoint == "playtypes" and p["play_type_nullable"] in rows:
                poss, share = rows[p["play_type_nullable"]]
                result["SynergyPlayType"][0].update(POSS=poss, POSS_PCT=share)
            return result

    _, season_dir = run(tmp_path, client=ZeroShares({"2026-27": None, "2025-26": league()}))
    ind = (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")
    assert "| Isolation | 79 | 10.0 | n/a | 1.00 |" in ind
    assert "| Handoff | 79 | 0.0 | 0.0% | 1.00 |" in ind  # a true zero stays
    assert ind.index("| Transition |") < ind.index("| Isolation |") < ind.index("| Spotup |")


def test_failed_fetch_overwrites_nothing(tmp_path):
    _, season_dir = run(tmp_path)
    before = (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match="Nothing was overwritten"):
        run(tmp_path, client=FakeClient({"2026-27": None, "2025-26": league()}, fail="all_players"))
    assert (season_dir / "data" / "indiana-pacers.md").read_text(encoding="utf-8") == before
    metas = list((tmp_path / "data" / "2026-27" / "raw").glob("*/meta.json"))
    assert any(json.loads(m.read_text())["status"] == "failed" for m in metas)


def test_rest_days_and_recent_lines():
    games = up.parse_schedule(SCHEDULE)
    rest = up.rest_days(games)
    assert [g["date"].isoformat() for g in games] == ["2026-10-20", "2026-10-21", "2026-10-24"]
    assert rest["0022600001:IND"] is None and rest["0022600002:IND"] == 0 and rest["0022600003:IND"] == 2
    logs = [{"PLAYER_ID": 1, "GAME_DATE": f"2026-04-{d:02d}", "MIN": "30:30" if d == 14 else 30.0,
             "PTS": d, "REB": 1, "AST": 1, "FG3M": 0, "TEAM_ABBREVIATION": "IND"} for d in range(1, 15)]
    r = up.recent_lines(logs)[1]
    assert r["games"] == 10 and r["from"] == "2026-04-05" and r["to"] == "2026-04-14"
    assert r["ppg"] == pytest.approx(sum(range(5, 15)) / 10) and r["mpg"] == pytest.approx(30.05)


class TradedClient(FakeClient):
    """Siakam's dashboard row says IND, but his first games were logged with LAC."""

    def fetch(self, endpoint, raw=False, **p):
        result = super().fetch(endpoint, raw=raw, **p)
        if endpoint == "game_logs":
            for g in result["PlayerGameLogs"][:4]:
                g["TEAM_ABBREVIATION"] = "LAC"
        return result


def in_season_client(client_class=FakeClient):
    return client_class({"2026-27": league(gp=20), "2025-26": league()})


def test_traded_player_is_attributed_from_game_logs(tmp_path):
    _, season_dir = run(tmp_path, client=in_season_client(TradedClient))
    ind = (season_dir / "data" / "indiana-pacers.md").read_bytes()
    assert b"| Pascal Siakam (LAC) |" in ind
    assert b"\r" not in ind


def test_rerender_rebuilds_team_data_without_fetching(tmp_path):
    _, season_dir = run(tmp_path, client=in_season_client())
    data = season_dir / "data" / "indiana-pacers.md"
    schedule = (season_dir / "schedule.md").read_bytes()
    stamp = next((tmp_path / "data" / "2026-27" / "raw").iterdir()).name
    data.write_text("stale render\n", encoding="utf-8")

    class NoNetwork:
        def fetch(self, *a, **k):
            raise AssertionError("re-render must not fetch")

    run(tmp_path, client=NoNetwork(), argv=["--rerender", stamp])
    assert "Pascal Siakam" in data.read_text(encoding="utf-8")
    assert (season_dir / "schedule.md").read_bytes() == schedule


NOW = datetime(2026, 12, 22, 21, 50, tzinfo=ZoneInfo("America/New_York"))


def fetch_only(tmp_path, monkeypatch, *argv, client=None, at=NOW):
    monkeypatch.setattr(up, "_now", lambda: at)
    client = client or FakeClient({"2026-27": None, "2025-26": league()})
    code = up.main(["--fetch-only", *argv], client=client, teams=TEAMS, profiles_root=tmp_path / "profiles",
                   data_root=tmp_path / "data", today=at.date())
    return code, client, tmp_path / "data" / "2026-27"


def test_fetch_only_writes_stamp_and_logs_but_no_tracked_files(tmp_path, monkeypatch):
    code, client, data = fetch_only(tmp_path, monkeypatch)
    assert code == 0 and (data / "game_logs_2025-26.json").is_file()
    stamp = json.loads((data / "fetch_stamp.json").read_text())
    assert stamp["fetched_at"] == NOW.isoformat(timespec="seconds") and stamp["stats_season"] == "2025-26"
    assert not (data / "state.json").exists() and not (tmp_path / "profiles").exists()
    assert not (data / "fetch.lock").exists()


def test_fetch_only_leaves_state_json_for_the_next_full_run(tmp_path, monkeypatch):
    _, season_dir = run(tmp_path)
    state = (tmp_path / "data" / "2026-27" / "state.json").read_bytes()
    changes = (season_dir / "CHANGES.md").read_bytes()
    code, _, _ = fetch_only(tmp_path, monkeypatch)
    assert code == 0
    assert (tmp_path / "data" / "2026-27" / "state.json").read_bytes() == state
    assert (season_dir / "CHANGES.md").read_bytes() == changes


def test_if_stale_skips_only_a_fetch_from_today_after_nine(tmp_path, monkeypatch):
    fetch_only(tmp_path, monkeypatch)
    code, client, _ = fetch_only(tmp_path, monkeypatch, "--if-stale", at=NOW.replace(hour=22))
    assert code == 0 and client.calls == []
    code, client, _ = fetch_only(tmp_path, monkeypatch, "--if-stale", at=NOW.replace(day=23, hour=9, minute=25))
    assert code == 0 and client.calls  # yesterday's fetch is stale
    early = tmp_path / "data" / "2026-27" / "fetch_stamp.json"
    early.write_text(json.dumps({"fetched_at": NOW.replace(day=24, hour=8).isoformat()}))
    code, client, _ = fetch_only(tmp_path, monkeypatch, "--if-stale", at=NOW.replace(day=24, hour=9, minute=25))
    assert client.calls  # a pre-9 AM fetch does not count


def test_fetch_only_failure_and_lock(tmp_path, monkeypatch):
    code, _, data = fetch_only(tmp_path, monkeypatch,
                               client=FakeClient({"2026-27": None, "2025-26": league()}, fail="all_players"))
    assert code == 1 and not (data / "fetch_stamp.json").exists() and not (data / "fetch.lock").exists()
    assert "FAILED" in (data / "fetch_only.log").read_text()
    (data / "fetch.lock").write_text("")
    code, client, _ = fetch_only(tmp_path, monkeypatch)
    assert code == 0 and client.calls == []  # a live lock means another fetch is running
