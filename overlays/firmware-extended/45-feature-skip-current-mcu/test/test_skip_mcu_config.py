#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
# SPDX-FileCopyrightText: Copyright (c) 2026 @Jordan Ruthe

"""Isolated tests for the `awk` config gate in `01-skip-current-mcu-flash.patch`."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PATCH_FILE = os.path.join(OVERLAY_DIR, "patches/01-skip-current-mcu-flash.patch")
CONFIG_LITERAL = "/oem/printer_data/config/extended/extended2.cfg"


def extract_gate_snippet():
    """Extract the exact shell + awk gate block added by `01-skip-current-mcu-flash.patch`."""
    with open(PATCH_FILE, "r", encoding="utf-8") as f:
        added_lines = [line[1:] for line in f if line.startswith("+") and not line.startswith("+++")]

    start = None
    end = None
    for idx, line in enumerate(added_lines):
        if 'skip_current_mcu_flash="false"' in line:
            start = idx
        elif start is not None and line.strip() == "fi":
            end = idx + 1
            break

    if start is None or end is None:
        raise AssertionError("Could not locate skip_current_mcu_flash gate in patch")

    snippet = "".join(added_lines[start:end])
    if CONFIG_LITERAL not in snippet:
        raise AssertionError(f"Expected {CONFIG_LITERAL} in extracted snippet")
    return snippet


class SkipMcuConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snippet = extract_gate_snippet()

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="test-skip-mcu-config-")
        self.cfg_path = os.path.join(self.tmpdir, "extended2.cfg")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _eval_config(self, content=None, raw_bytes=None):
        if raw_bytes is not None:
            with open(self.cfg_path, "wb") as f:
                f.write(raw_bytes)
        elif content is not None:
            with open(self.cfg_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif os.path.exists(self.cfg_path):
            os.unlink(self.cfg_path)

        shell_script = (
            self.snippet.replace(CONFIG_LITERAL, self.cfg_path)
            + '\nprintf "%s\\n" "$skip_current_mcu_flash"\n'
        )
        res = subprocess.run(
            ["/bin/bash", "-c", shell_script],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"stderr:\n{res.stderr}")
        return res.stdout.strip()

    def test_missing_file_defaults_false(self):
        self.assertEqual(self._eval_config(None), "false")

    def test_default_and_commented_key_defaults_false(self):
        cfg = (
            "[components]\n"
            "# skip_current_mcu_flash: true\n"
            "; skip_current_mcu_flash = 1\n"
            "upgrade: none\n"
        )
        self.assertEqual(self._eval_config(cfg), "false")

    def test_explicit_false_and_non_truthy_values(self):
        for val in ("false", "FALSE", "0", "no", "off", "", "maybe"):
            with self.subTest(val=val):
                cfg = f"[components]\nskip_current_mcu_flash: {val}\n"
                self.assertEqual(self._eval_config(cfg), "false")

    def test_truthy_values_delimiters_whitespace_and_comments(self):
        cases = [
            "[components]\nskip_current_mcu_flash: true\n",
            "[components]\nskip_current_mcu_flash = TRUE\n",
            "  [ components ]  # section comment\n  skip_current_mcu_flash : True  # inline\n",
            "[components]\n\tskip_current_mcu_flash\t=\t1 ; semicolon comment\n",
            "[components]\nSkip_Current_MCU_Flash: yes\n",
            "[components]\nskip_current_mcu_flash: ON\n",
        ]
        for cfg in cases:
            with self.subTest(cfg=cfg):
                self.assertEqual(self._eval_config(cfg), "true")

    def test_crlf_line_endings(self):
        raw = b"[components]\r\nskip_current_mcu_flash: true\r\n"
        self.assertEqual(self._eval_config(raw_bytes=raw), "true")

    def test_inline_comment_does_not_turn_false_into_true(self):
        cfg = "[components]\nskip_current_mcu_flash: false # true\n"
        self.assertEqual(self._eval_config(cfg), "false")

    def test_duplicate_keys_and_blank_lines(self):
        cfg_last_false = (
            "[components]\n"
            "\n"
            "skip_current_mcu_flash: true\n"
            "\n"
            "skip_current_mcu_flash: false\n"
        )
        self.assertEqual(self._eval_config(cfg_last_false), "false")

        cfg_last_true = (
            "[components]\n"
            "skip_current_mcu_flash: false\n"
            "\n"
            "upgrade: none\n"
            "\n"
            "skip_current_mcu_flash = yes\n"
        )
        self.assertEqual(self._eval_config(cfg_last_true), "true")

    def test_same_named_key_in_other_sections_ignored(self):
        cfg_other_only = (
            "[web]\n"
            "skip_current_mcu_flash: true\n"
            "\n"
            "[components]\n"
            "upgrade: none\n"
            "\n"
            "[other]\n"
            "skip_current_mcu_flash: true\n"
        )
        self.assertEqual(self._eval_config(cfg_other_only), "false")

        cfg_components_true_other_false = (
            "[components]\n"
            "skip_current_mcu_flash: true\n"
            "\n"
            "[other]\n"
            "skip_current_mcu_flash: false\n"
        )
        self.assertEqual(self._eval_config(cfg_components_true_other_false), "true")

    def test_malformed_file_defaults_false(self):
        cfg = "skip_current_mcu_flash: true\n[components\nskip_current_mcu_flash: true\n"
        self.assertEqual(self._eval_config(cfg), "false")

    def test_patch_hunk_headers_match_line_counts(self):
        """Verify unified diff hunk line counts in the patch are internally consistent."""
        with open(PATCH_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        hunk_re = re.compile(r"^@@ -(\d+),(\d+) \+(\d+),(\d+) @@")
        hunks = []
        i = 0
        while i < len(lines):
            m = hunk_re.match(lines[i])
            if m:
                old_start, old_cnt, new_start, new_cnt = map(int, m.groups())
                i += 1
                actual_old = 0
                actual_new = 0
                while i < len(lines) and not lines[i].startswith("@@ "):
                    if lines[i].startswith("-"):
                        actual_old += 1
                    elif lines[i].startswith("+"):
                        actual_new += 1
                    elif lines[i].startswith(" "):
                        actual_old += 1
                        actual_new += 1
                    i += 1
                self.assertEqual(actual_old, old_cnt, f"old line count mismatch in hunk -{old_start}")
                self.assertEqual(actual_new, new_cnt, f"new line count mismatch in hunk +{new_start}")
                hunks.append((old_start, old_cnt, new_start, new_cnt))
            else:
                i += 1
        self.assertEqual(len(hunks), 2)
        delta = hunks[0][3] - hunks[0][1]
        self.assertEqual(hunks[1][2], hunks[1][0] + delta)


if __name__ == "__main__":
    unittest.main(verbosity=2)
