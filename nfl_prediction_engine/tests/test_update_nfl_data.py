import json
from datetime import datetime, timezone

import update_nfl_data as u

NOW = datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc)


def fake(bodies):
    def fetch(url):
        return bodies["pbp" if "play_by_play" in url else "games"]
    return fetch


def test_writes_dated_captures_with_metadata(tmp_path):
    results = u.update(2026, tmp_path, fetch=fake({"pbp": b"pbp-bytes", "games": b"games-bytes"}), now=NOW)
    assert [r["status"] for r in results] == ["written", "written"]
    stamp = NOW.astimezone().strftime("%Y-%m-%d")
    pbp = tmp_path / f"nflverse-pbp-2026-{stamp}.csv.gz"
    assert pbp.read_bytes() == b"pbp-bytes"
    meta = json.loads((tmp_path / (pbp.name + ".metadata.json")).read_text())
    assert meta["key"] == "nflverse-pbp" and meta["bytes"] == 9
    assert meta["url"].endswith("play_by_play_2026.csv.gz")
    assert "final_url" not in meta


def test_unchanged_capture_is_not_written_again(tmp_path):
    bodies = {"pbp": b"same", "games": b"same-games"}
    u.update(2026, tmp_path, fetch=fake(bodies), now=NOW)
    later = datetime(2026, 12, 23, 15, 0, tzinfo=timezone.utc)
    results = u.update(2026, tmp_path, fetch=fake(bodies), now=later)
    assert [r["status"] for r in results] == ["unchanged", "unchanged"]
    assert len(list(tmp_path.glob("*.metadata.json"))) == 2


def test_dry_run_and_empty_response(tmp_path):
    results = u.update(2026, tmp_path, fetch=fake({"pbp": b"x", "games": b"y"}), now=NOW, dry_run=True)
    assert [r["status"] for r in results] == ["would write"] * 2
    assert not list(tmp_path.iterdir())
    try:
        u.update(2026, tmp_path, fetch=fake({"pbp": b"", "games": b"y"}), now=NOW)
    except SystemExit as err:
        assert "empty response" in str(err)
    else:
        raise AssertionError("empty body should stop the update")
    assert not list(tmp_path.iterdir())
