#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
# SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

"""Unit tests for scripts/generate_changelog.py."""

import importlib.machinery
import importlib.util
import pathlib
import subprocess
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "generate_changelog.py"


def _load_module():
    loader = importlib.machinery.SourceFileLoader("generate_changelog", str(SCRIPT_PATH))
    spec = importlib.util.spec_from_loader("generate_changelog", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


gc = _load_module()


class GenerateChangelogTests(unittest.TestCase):
    def test_filter_semver_tags_ignores_upstream_and_legacy(self):
        tags = [
            "rolling",
            "wave-6.1",
            "v1.0.0-paxx12-10",
            "v1.0.0-paxx12-11",
            "v2.2.0-forgeu1-1",
            "v2.2.0-bloodf-1",
            "v1.0.0-rc.1",
            "v1.10.0",
            "v1.2.0",
            "v1.0.0",
        ]
        self.assertEqual(gc.filter_semver_tags(tags), ["v1.0.0", "v1.2.0", "v1.10.0"])

    def test_extract_changelog_section_normalizes_headings(self):
        text = "\n".join([
            "# Changelog",
            "",
            "## [1.1.0] - 2027-01-10",
            "",
            "### Features",
            "",
            "- Future item",
            "",
            "## [1.0.0] - 2026-12-23",
            "",
            "### Features",
            "",
            "- Initial release",
            "",
            "### Bug Fixes",
            "",
            "- Fix race condition",
            "",
        ])
        section = gc.extract_changelog_section(text, "v1.0.0")
        self.assertIsNotNone(section)
        self.assertIn("## Features\n\n- Initial release", section)
        self.assertIn("## Bug Fixes\n\n- Fix race condition", section)
        self.assertNotIn("Future item", section)
        self.assertIsNone(gc.extract_changelog_section(text, "9.9.9"))

    def test_classify_commit_and_contributors_dedup(self):
        self.assertEqual(gc.classify_commit("feat(ota): support SemVer tags"), "Features")
        self.assertEqual(gc.classify_commit("Add modular layer rollback"), "Features")
        self.assertEqual(gc.classify_commit("fix: prevent duplicate spool ID"), "Bug Fixes")
        self.assertEqual(gc.classify_commit("docs: update install guide"), "Documentation")
        self.assertEqual(gc.classify_commit("chore: refresh workflow caches"), "Improvements")

        raw = "\x1e".join([
            "\x1f".join([
                "aaa1111",
                "feat: add plugin center",
                "jordanruthe",
                "Co-authored-by: Jordan Ruthe <j@example.com>\nCo-authored-by: Claude Opus 5.5 <c@example.com>",
            ]),
            "\x1f".join([
                "bbb2222",
                "fix(rfid): guard empty payload",
                "Alice Smith",
                "Co-authored-by: dependabot[bot] <bot@example.com>\nCo-authored-by: devin <d@example.com>",
            ]),
            "\x1f".join([
                "ccc3333",
                "docs: clarify recovery steps",
                "Bob Jones",
                "",
            ]),
        ])
        commits = gc.parse_git_log_records(raw)
        notes = gc.build_notes_from_commits(
            commits,
            "https://github.com/bloodf/ForgeU1",
            "v1.0.0..v1.0.1",
        )
        self.assertIn("## Features\n\n- feat: add plugin center (`aaa1111`)", notes)
        self.assertIn("## Bug Fixes\n\n- fix(rfid): guard empty payload (`bbb2222`)", notes)
        self.assertIn("## Documentation\n\n- docs: clarify recovery steps (`ccc3333`)", notes)
        self.assertIn("- Alice Smith", notes)
        self.assertIn("- Bob Jones", notes)
        self.assertIn("- Jordan Ruthe", notes)
        self.assertNotIn("jordanruthe", notes)
        self.assertNotIn("Claude", notes)
        self.assertNotIn("dependabot", notes)
        self.assertNotIn("devin", notes)
        self.assertIn("/compare/v1.0.0...v1.0.1", notes)
        self.assertIn("/blob/main/HEROES.md", notes)

    def test_render_template_preserves_checksums_placeholder(self):
        template = "Header v{{VERSION}} (base {{BASE_VERSION}})\n\n<!-- CHANGELOG_PLACEHOLDER -->\n\n<!-- CHECKSUMS_PLACEHOLDER -->\n"
        out = gc.render_template(template, "## Features\n\n- Item", "v1.0.0", "2.2.0")
        self.assertIn("Header v1.0.0 (base 2.2.0)", out)
        self.assertIn("## Features\n\n- Item", out)
        self.assertIn("<!-- CHECKSUMS_PLACEHOLDER -->", out)
        self.assertNotIn("<!-- CHANGELOG_PLACEHOLDER -->", out)

    def test_release_template_puts_lead_notes_in_notice_at_the_end(self):
        template = (REPO_ROOT / "RELEASE.md").read_text(encoding="utf-8")
        body = "- **Install the full Base.**\n- Not tested.\n\n## Features\n\n- Item"
        out = gc.render_template(template, body, "v1.4.0", "2.2.0")
        self.assertTrue(out.startswith("## Features\n\n- Item"))
        notice = out.index("## Notice")
        self.assertGreater(notice, out.index("<!-- CHECKSUMS_PLACEHOLDER -->"))
        self.assertGreater(out.index("- **Install the full Base.**"), notice)
        self.assertLess(out.index("- Not tested."), out.index("> **ForgeU1 notice**"))
        self.assertNotIn("CHANGELOG_NOTICE_PLACEHOLDER", out)

    def test_cli_filters_merges_and_ignores_legacy_tags(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            env = {
                "GIT_AUTHOR_NAME": "Tester",
                "GIT_AUTHOR_EMAIL": "t@example.com",
                "GIT_COMMITTER_NAME": "Tester",
                "GIT_COMMITTER_EMAIL": "t@example.com",
                "HOME": tmp,
                "PATH": subprocess.os.environ.get("PATH", ""),
            }

            def git(*args):
                subprocess.run(["git", "-C", str(repo), *args], check=True, env=env, capture_output=True)

            git("init", "-b", "main")
            (repo / "a.txt").write_text("1\n")
            git("add", "a.txt")
            git("commit", "-m", "feat: base commit")
            git("tag", "v1.0.0-paxx12-10")
            git("tag", "v1.0.0")

            git("checkout", "-b", "feature")
            (repo / "b.txt").write_text("2\n")
            git("add", "b.txt")
            git("commit", "-m", "fix: patch bug")
            git("checkout", "main")
            git("merge", "--no-ff", "feature", "-m", "Merge feature branch")

            prev = gc.find_previous_semver_tag(str(repo), "1.0.1")
            self.assertEqual(prev, "v1.0.0")
            commits = gc.read_git_commits(str(repo), f"{prev}..HEAD")
            self.assertEqual(len(commits), 1)
            self.assertEqual(commits[0]["subject"], "fix: patch bug")

    def test_compare_link_strips_origin_prefix(self):
        notes = gc.build_notes_from_commits(
            [{"hash": "abc1234", "subject": "fix: test", "author": "Alice", "coauthors": []}],
            "https://github.com/bloodf/ForgeU1",
            "origin/main..origin/v1.0.2",
        )
        self.assertIn("**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/main...v1.0.2", notes)

    def test_compare_head_overrides_version_tag_for_rolling(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            env = {
                "GIT_AUTHOR_NAME": "Tester",
                "GIT_AUTHOR_EMAIL": "t@example.com",
                "GIT_COMMITTER_NAME": "Tester",
                "GIT_COMMITTER_EMAIL": "t@example.com",
                "HOME": tmp,
                "PATH": subprocess.os.environ.get("PATH", ""),
            }

            def git(*args):
                subprocess.run(["git", "-C", str(repo), *args], check=True, env=env, capture_output=True)

            git("init", "-b", "main")
            (repo / "a.txt").write_text("1\n")
            git("add", "a.txt")
            git("commit", "-m", "feat: base commit")
            git("checkout", "-b", "develop")
            (repo / "b.txt").write_text("2\n")
            git("add", "b.txt")
            git("commit", "-m", "fix: rolling preview fix")

            out_file = repo / "notes.md"
            rc = gc.main([
                "--repo-dir", str(repo),
                "--version", "v1.0.1-dev.abc1234",
                "--range", "main..HEAD",
                "--compare-head", "rolling",
                "--output", str(out_file),
            ])
            self.assertEqual(rc, 0)
            notes = out_file.read_text(encoding="utf-8")
            self.assertIn("/compare/main...rolling", notes)
            self.assertNotIn("v1.0.1-dev.abc1234", notes)


if __name__ == "__main__":
    unittest.main()
