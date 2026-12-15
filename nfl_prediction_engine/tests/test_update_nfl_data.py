"""update_nfl_data.py: immutable captures, metadata, coverage and failure handling (offline, fictional data)."""

from datetime import datetime, timezone
import gzip
import json

import sys

import update_nfl_data as up

# capture_lib lives with the 2026 sources; tests that swap PROFILES_ROOT must still import it.
sys.path.insert(0, str(up.PROFILES_ROOT / "2026" / "sources"))

NOW = datetime(2026, 1, 6, 15, 0, tzinfo=timezone.utc)

GAMES = (
    "game_id,season,game_type,week,gameday,result\n"
    "2025_01_AAA_BBB,2025,REG,1,2025-09-07,3\n"
    "2025_01_CCC_DDD,2025,REG,1,2025-09-08,-7\n"
    "2025_02_AAA_CCC,2025,REG,2,2025-09-14,10\n"
    "2025_02_BBB_DDD,2025,REG,2,2025-09-15,NA\n"
    "2025_03_AAA_DDD,2025,REG,3,2025-09-21,\n"
    "2024_01_AAA_BBB,2024,REG,1,2024-09-08,1\n"
).encode()


def pbp(*game_ids):
    rows = ["game_id,week,season_type"] + [f"{g},{int(g.split('_')[1])},REG" for g in game_ids]
    return gzip.compress(("\n".join(rows) + "\n").encode())


def fake_fetch(bodies, failures=()):
    def fetch(url):
        for key, body in bodies.items():
            if key in url:
                if key in failures:
                    raise TimeoutError("timed out")
                return body, url + "?sig=secret"
        raise AssertionError(url)
    return fetch


def test_coverage_marks_complete_weeks_and_pending_games():
    cov = up.coverage(pbp("2025_01_AAA_BBB", "2025_01_CCC_DDD", "2025_02_AAA_CCC"), GAMES, 2025)
    assert cov["latest_complete_week"] == 1
    assert cov["latest_week_with_results"] == 2
    assert cov["weeks"]["2"] == dict(game_type="REG", scheduled=2, final=1, in_pbp=1,
                                     last_gameday="2025-09-14", complete=False)
    assert cov["pending_in_started_weeks"] == [dict(game_id="2025_02_BBB_DDD", week="2", gameday="2025-09-15")]
    assert cov["final_games_missing_from_pbp"] == []


def test_final_game_missing_from_pbp_is_reported_not_counted():
    cov = up.coverage(pbp("2025_01_AAA_BBB"), GAMES, 2025)
    assert cov["latest_complete_week"] is None
    assert cov["final_games_missing_from_pbp"] == ["2025_01_CCC_DDD", "2025_02_AAA_CCC"]


def test_capture_writes_files_metadata_and_manifest(tmp_path):
    bodies = {"play_by_play_2025": pbp("2025_01_AAA_BBB", "2025_01_CCC_DDD"), "games.csv": GAMES,
              "ftn_charting_2025": b"nflverse_game_id,week\n"}
    result = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW)
    files = {e["key"]: e["file"] for e in result["captures"]}
    assert files == {"nflverse-pbp-2025": "nflverse-pbp-2025-2026-01-06.csv.gz",
                     "nflverse-games": "nflverse-games-2026-01-06.csv",
                     "ftn-charting": "ftn-charting-2026-01-06.csv"}
    meta = json.loads((tmp_path / "nflverse-games-2026-01-06.csv.metadata.json").read_text())
    assert meta["retrieved_at"] == NOW.isoformat() and meta["bytes"] == len(GAMES)
    assert "sig=" not in json.dumps(meta) and "sig=" not in (tmp_path / up.MANIFEST_NAME).read_text()
    manifest = json.loads((tmp_path / up.MANIFEST_NAME).read_text())
    assert manifest["coverage"]["latest_complete_week"] == 1 and manifest["errors"] == []


def test_refetch_never_overwrites_and_failure_keeps_last_good(tmp_path):
    bodies = {"play_by_play_2025": pbp("2025_01_AAA_BBB"), "games.csv": GAMES}
    up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW, ftn=False)
    bodies["play_by_play_2025"] = pbp("2025_01_AAA_BBB", "2025_01_CCC_DDD")
    later = NOW.replace(hour=18)
    second = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=later, ftn=False)
    pbp_entry = next(e for e in second["captures"] if e["key"] == "nflverse-pbp-2025")
    assert pbp_entry["file"] == "nflverse-pbp-2025-2026-01-06-20260106T180000Z.csv.gz"
    assert gzip.decompress((tmp_path / "nflverse-pbp-2025-2026-01-06.csv.gz").read_bytes()).count(b"\n") == 2

    third = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies, failures={"games.csv"}),
                           now=later.replace(hour=20), ftn=False)
    failed = next(e for e in third["captures"] if e["key"] == "nflverse-games")
    assert "TimeoutError" in failed["error"]
    assert failed["last_known_good"]["file"] == "nflverse-games-2026-01-06.csv"
    assert third["errors"] == [dict(key="nflverse-games", required=True, error=failed["error"])]
    assert third["coverage"] is None


def test_dry_run_writes_nothing(tmp_path):
    bodies = {"play_by_play_2025": pbp("2025_01_AAA_BBB"), "games.csv": GAMES}
    result = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW, ftn=False, dry_run=True)
    assert list(tmp_path.iterdir()) == [] and result["coverage"]["latest_week_with_results"] == 2


def test_default_season_rolls_over_in_march():
    assert up.default_season(datetime(2027, 2, 8, tzinfo=timezone.utc)) == 2026
    assert up.default_season(datetime(2026, 12, 14, tzinfo=timezone.utc)) == 2026


def test_truncated_gzip_is_recorded_as_a_failure(tmp_path):
    bodies = {"play_by_play_2025": pbp("2025_01_AAA_BBB"), "games.csv": GAMES}
    up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW, ftn=False)
    bodies["play_by_play_2025"] = bodies["play_by_play_2025"][:-4]
    result = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW.replace(hour=18), ftn=False)
    failed = next(e for e in result["captures"] if e["key"] == "nflverse-pbp-2025")
    assert "EOFError" in failed["error"] and failed["last_known_good"]["file"] == "nflverse-pbp-2025-2026-01-06.csv.gz"
    assert result["coverage"] is None and result["errors"][0]["key"] == "nflverse-pbp-2025"


def test_skipped_ftn_keeps_its_record_for_a_later_fallback(tmp_path):
    bodies = {"play_by_play_2025": pbp("2025_01_AAA_BBB"), "games.csv": GAMES, "ftn_charting_2025": b"a,b\n"}
    up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW)
    skipped = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies), now=NOW.replace(hour=18), ftn=False)
    kept = next(e for e in skipped["captures"] if e["key"] == "ftn-charting")
    assert kept["retrieved_at"] == NOW.isoformat() and kept["skipped_in_batch"] == "20260106T180000Z"
    later = up.capture_all(2025, tmp_path, fetch=fake_fetch(bodies, failures={"ftn_charting_2025"}),
                           now=NOW.replace(hour=20))
    failed = next(e for e in later["captures"] if e["key"] == "ftn-charting")
    assert failed["last_known_good"]["file"] == "ftn-charting-2026-01-06.csv"


def test_cli_dry_run_creates_no_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(up, "PROFILES_ROOT", tmp_path)
    monkeypatch.setattr(up, "http_fetch", fake_fetch({"play_by_play_2031": pbp("2031_01_AAA_BBB"),
                                                      "games.csv": GAMES}))
    assert up.main(["--season", "2031", "--no-ftn", "--dry-run"]) == 0
    assert list(tmp_path.iterdir()) == []


def test_cli_dry_run_skips_pages(tmp_path, monkeypatch):
    import nfl_team_data
    monkeypatch.setattr(up, "PROFILES_ROOT", tmp_path)
    monkeypatch.setattr(up, "http_fetch", fake_fetch({"play_by_play_2031": pbp("2031_01_AAA_BBB"),
                                                      "games.csv": GAMES}))
    monkeypatch.setattr(nfl_team_data, "write_pages", lambda *a, **k: (_ for _ in ()).throw(AssertionError("wrote")))
    assert up.main(["--season", "2031", "--no-ftn", "--dry-run"]) == 0
