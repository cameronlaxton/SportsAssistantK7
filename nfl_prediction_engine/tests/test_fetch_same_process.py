"""Fetch-then-build in one process: web bodies must reach page_for without touching disk."""

from pathlib import Path
import io
import sys

import pytest

engine = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(engine / "team_profiles/2026/sources"))
sys.path.insert(0, str(engine.parent / "_archive/historical-research-2026/nfl/profile-scripts"))
import capture_lib  # noqa: E402
import fetch_profile_sources_oct3 as oct3  # noqa: E402
from fetch_week5_sources import select_sources  # noqa: E402


class FakeResponse(io.BytesIO):
    url = "https://www.example.org/final"

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_oct3_fetch_registers_body_for_page_for(tmp_path, monkeypatch):
    monkeypatch.delenv("PROFILE_REPLAY_WEB", raising=False)
    monkeypatch.setattr(oct3, "ROOT", tmp_path)
    monkeypatch.setattr(oct3.urllib.request, "urlopen", lambda *a, **kw: FakeResponse(b"<html>coaches</html>"))
    records = oct3.fetch(("ARI", "azcardinals.com"))
    assert [r.get("error") for r in records] == [None, None]
    for entry in records:
        assert capture_lib.page_for(tmp_path, entry).read_text() == "<html>coaches</html>"
    assert not list(tmp_path.iterdir())          # metadata only; no HTML on disk


URLS = {"sumer-offense": "u1", "nflverse-pbp": "u2", "nfl-injuries": "u3", "nfl-news-00": "u4", "nfl-news-01": "u5"}


@pytest.mark.parametrize("args,build,expected", [
    ([], False, ["sumer-offense", "nflverse-pbp", "nfl-injuries"]),
    (["--news"], False, ["nfl-news-00", "nfl-news-01"]),
    (["--news"], True, ["sumer-offense", "nflverse-pbp", "nfl-news-00", "nfl-news-01"]),
    (["sumer-offense"], True, ["sumer-offense"]),
])
def test_week5_selection_fetches_build_inputs_with_news(args, build, expected):
    fetched = {"nfl-injuries"} if "--news" in args else set()
    assert list(select_sources(URLS, args, build, fetched)) == expected
