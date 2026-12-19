import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import freshness_manifest as fm


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_recent_mtime_does_not_upgrade_historical_stats(self):
        path = self.put("nba_reasoning_engine/team_profiles/2026-27/data/team.md",
                        "# Test — data (2026-27)\n_Generated, fetched 2026-10-06T15:14:44-04:00._\n"
                        "**Stats window:** 2025-26 regular season, 82 games.\n")
        row = fm.inspect_file(path, self.root)
        self.assertEqual(row["season"], "2026-27")
        self.assertIn("2025-26", row["statistical_window"])
        self.assertEqual(row["flags"], [])
        self.assertEqual(row["content_as_of"], "2026-10-06T15:14:44-04:00")

    def test_changelog_fetch_time_is_not_a_document_cutoff(self):
        path = self.put("CHANGELOG.md", "# Changelog\n\n## 2026-12-19 - NBA daily data refresh\n\n"
                        "- `update_nba_data.py --season 2026-27` fetched 2026-12-19T10:49:45-05:00; all files regenerated.\n")
        row = fm.inspect_file(path, self.root)
        self.assertEqual(row["content_as_of"], fm.UNKNOWN)
        prose = self.put("index.md", "# Index\n\nBuilt from the NBA API data fetched 2026-12-14T23:15:52-05:00.\n")
        self.assertEqual(fm.inspect_file(prose, self.root)["content_as_of"], "2026-12-14T23:15:52-05:00")

    def test_identity_results_line_labels_by_season(self):
        form = ("## Regular-season form through 2026-12-13\n\n"
                "**2026-27 regular season, 24 games (15-9).** Last 10 games: 7-3.\n")
        old = self.put("nba_reasoning_engine/team_profiles/2026-27/old.md",
                       "# Old — Tactical Identity (2026-27)\n\n" + form +
                       "_Data: data/old.md fetched 2026-10-19T12:11:01-04:00, stats window 2025-26 regular season, "
                       "82 games (46-36). Last reviewed 2026-10-21._\n")
        new = self.put("nba_reasoning_engine/team_profiles/2026-27/new.md",
                       "# New — Tactical Identity (2026-27)\n\n"
                       "_Data: data/new.md fetched 2026-12-14T23:15:52-05:00, stats window 2026-27 regular season, "
                       "25 games (16-9). Last reviewed 2026-12-14._\n\n" + form)
        old_row, new_row = fm.inspect_file(old, self.root), fm.inspect_file(new, self.root)
        self.assertTrue(old_row["statistical_window"].startswith("2026-27 regular season, 24 games (15-9). Historical: 2025-26"))
        self.assertTrue(new_row["statistical_window"].startswith("2026-27 regular season, 25 games (16-9)"))
        self.assertIn("Results line: 2026-27 regular season, 24 games (15-9)", new_row["statistical_window"])
        self.assertNotIn("Historical", new_row["statistical_window"])

    def test_nfl_pair_and_release_mismatch_are_visible(self):
        md = self.put("2026/team.md", "profile")
        profile = dict(team="Test", season=2026, source_sha256="wrong",
                       snapshot=dict(week=6, bye_week=5, updated_at="2026-10-07T12:00:00Z",
                                     sample_window="2026 Weeks 1–4", provider_timestamps_line="Injuries Week 4"))
        path = self.put("2026/team.json", json.dumps(profile))
        self.put("2026/active-release.json", json.dumps(dict(released_at="2026-10-07", files=[dict(file="2026/team.json", sha256="wrong")])))
        fm.write_nfl_current(path.parent)
        current = (path.parent / "CURRENT.md").read_text(encoding="utf-8")
        self.assertIn("JSON/source Markdown hash mismatch", current)
        self.assertIn("release hash mismatch", current)
        self.assertIn("2026 Weeks 1–4", current)
        self.assertIn("| 6 | 5 |", current)
        self.assertEqual(md.read_text(), "profile")

    def test_archive_and_raw_are_excluded_unknown_not_inferred(self):
        self.put("nfl_prediction_engine/team_profiles/2026/team.md", "# No metadata")
        self.put("nfl_prediction_engine/team_profiles/2026/archive/week-4/team.md", "old")
        self.put("nba_reasoning_engine/data/nba/2026-27/raw/secret.json", "{}")
        rows = fm.records(fm.active_files(self.root), self.root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["statistical_window"], fm.UNKNOWN)
        self.assertIn("folder scope only", rows[0]["season"])

    def test_shared_tools_are_inventoried(self):
        self.put("shared/prop_research.py", "# tool")
        self.put("shared/PROP-RESEARCH.md", "# guide")
        self.put("shared/tests/test_prop_research.py", "# test")
        paths = sorted(p.relative_to(self.root).as_posix() for p in fm.active_files(self.root))
        self.assertEqual(paths, ["shared/PROP-RESEARCH.md", "shared/prop_research.py"])

    def test_nba_manifest_separates_identity_review_from_data(self):
        identity = self.put("profiles/2026-27/team.md", "# Team — Tactical Identity (2026-27)\n"
                            "_Data: data/team.md fetched 2026-10-01, stats window 2025-26 regular season. Last reviewed 2026-10-02._")
        self.put("profiles/2026-27/data/team.md", "# Team — data (2026-27)\n"
                 "_Generated, fetched 2026-10-06T15:00:00-04:00._\n**Stats window:** 2025-26 regular season, 82 games.")
        state = self.put("data/2026-27/state.json", json.dumps(dict(requested_season="2026-27", stats_season="2025-26", fetched_at="2026-10-06")))
        digest = hashlib.sha256(identity.read_bytes()).hexdigest()
        fm.write_nba_manifest(identity.parent, state)
        result = json.loads((identity.parent / "MANIFEST.json").read_text())
        self.assertEqual(len(result["files"]), 3)
        identity_row = next(r for r in result["files"] if r["path"] == "team.md")
        self.assertIn("identity reviewed 2026-10-02", identity_row["content_as_of"])
        self.assertEqual(hashlib.sha256(identity.read_bytes()).hexdigest(), digest)

    def test_hash_detects_change_even_when_mtime_preserved(self):
        path = self.put("file.md", "before")
        first = fm.inspect_file(path, self.root)
        path.write_text("after!", encoding="utf-8")
        os.utime(path, ns=(first["mtime_ns"], first["mtime_ns"]))
        second = fm.inspect_file(path, self.root)
        self.assertEqual(first["mtime_ns"], second["mtime_ns"])
        self.assertNotEqual(first["sha256"], second["sha256"])


if __name__ == "__main__":
    unittest.main()
