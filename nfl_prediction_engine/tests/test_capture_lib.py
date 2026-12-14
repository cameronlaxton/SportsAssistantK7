"""Capture immutability, manifest resolution and release manifests (offline, temp dirs)."""

from pathlib import Path
import json
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "team_profiles/2026/sources"))
from capture_lib import (CaptureError, manifest_problems, merge_entry, release_manifest,  # noqa: E402
                         resolve_capture, sha256_bytes, write_capture)


def entry(root, key, name, body):
    (root / name).write_bytes(body)
    return dict(key=key, file=name, bytes=len(body), sha256=sha256_bytes(body), retrieved_at="2026-10-06T00:00:00+00:00")


def test_capture_is_never_overwritten(tmp_path):
    assert write_capture(tmp_path, "sumer-offense-2026-10-06.html", b"v1", "B1") == "sumer-offense-2026-10-06.html"
    assert write_capture(tmp_path, "sumer-offense-2026-10-06.html", b"v1", "B2") == "sumer-offense-2026-10-06.html"
    new = write_capture(tmp_path, "sumer-offense-2026-10-06.html", b"v2", "B3")
    assert new == "sumer-offense-2026-10-06-B3.html"
    assert (tmp_path / "sumer-offense-2026-10-06.html").read_bytes() == b"v1"
    assert (tmp_path / new).read_bytes() == b"v2"


def test_failed_refetch_keeps_last_good_only_as_explicit_fallback(tmp_path):
    good = entry(tmp_path, "sumer-offense", "s.html", b"body")
    failed = merge_entry(dict(key="sumer-offense", url="u", error="timeout"), good)
    assert failed["error"] == "timeout" and failed["last_known_good"] == good
    with pytest.raises(CaptureError, match="not allowed"):
        resolve_capture([failed], "sumer-offense", tmp_path)
    assert resolve_capture([failed], "sumer-offense", tmp_path, allow_last_known_good=True).name == "s.html"
    again = merge_entry(dict(key="sumer-offense", url="u", error="timeout 2"), failed)
    assert again["last_known_good"] == good


def test_resolution_verifies_bytes_and_hash(tmp_path):
    e = entry(tmp_path, "k", "k.html", b"original")
    assert resolve_capture([e], "k", tmp_path) == tmp_path / "k.html"
    (tmp_path / "k.html").write_bytes(b"tampered")
    with pytest.raises(CaptureError, match="does not match"):
        resolve_capture([e], "k", tmp_path)
    (tmp_path / "k.html").unlink()
    with pytest.raises(CaptureError, match="missing"):
        resolve_capture([e], "k", tmp_path)
    with pytest.raises(CaptureError, match="not in the source manifest"):
        resolve_capture([e], "other", tmp_path)


def test_manifest_problems_separate_required_from_context(tmp_path):
    manifest = [entry(tmp_path, "need", "n.html", b"n"), dict(key="ctx", url="u", error="reset"),
                dict(key="need2", url="u", error="reset")]
    problems, optional = manifest_problems(manifest, tmp_path, {"need", "need2", "absent"})
    assert any("need2" in p for p in problems) and any("absent" in p for p in problems)
    assert optional == [{"key": "ctx", "error": "reset"}]


def test_release_manifest_uses_relative_paths(tmp_path):
    (tmp_path / "2026").mkdir()
    for name in ("2026/a.md", "README.md"):
        (tmp_path / name).write_text(name, encoding="utf-8")
    release = release_manifest([tmp_path / "2026/a.md", tmp_path / "README.md"], {"generator": "t"}, base=tmp_path)
    assert [f["file"] for f in release["files"]] == ["2026/a.md", "README.md"]
    assert json.dumps(release)


def test_active_release_matches_published_files():
    root = Path(__file__).resolve().parents[1] / "team_profiles"
    release = json.loads((root / "2026/active-release.json").read_text(encoding="utf-8"))
    assert len(release["files"]) == 32 * 2 + 2
    for item in release["files"]:
        assert sha256_bytes((root / item["file"]).read_bytes()) == item["sha256"], item["file"]
