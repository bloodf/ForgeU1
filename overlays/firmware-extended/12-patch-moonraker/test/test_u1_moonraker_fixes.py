#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

"""Isolated checks for Snapmaker/u1-moonraker patches 09, 10, and 11."""

import ast
import os
import re
import unittest

PATCH_DIR = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "patches", "home", "lava", "moonraker")
)
MISSING_BASE_PARSERS = (
    "parse_filament_volume_type",
    "parse_process_flow_support",
    "parse_print_sequence",
    "parse_outer_wall_speed_list",
    "parse_outer_wall_acceleration_list",
)


class U1MoonrakerPatchesTest(unittest.TestCase):
    def _read_patch(self, name: str) -> str:
        with open(os.path.join(PATCH_DIR, name), encoding="utf-8") as f:
            return f.read()

    def test_job_state_copies_initial_print_stats(self):
        patch_text = self._read_patch("09-job-state-copy-initial-print-stats.patch")
        self.assertIn(
            '+        self.last_print_stats = dict(result.get("print_stats", {}))',
            patch_text,
        )
        # Verify the dict copy prevents aliasing mutation like JobState encounters.
        cached = {"state": "standby"}
        result = {"print_stats": cached}
        last = dict(result.get("print_stats", {}))
        cached["state"] = "printing"
        self.assertEqual(last["state"], "standby")

    def test_metadata_base_slicer_adds_missing_u1_parsers(self):
        patch_text = self._read_patch("10-metadata-base-slicer-u1-parsers.patch")
        added_lines = [
            line[1:]
            for line in patch_text.splitlines()
            if line.startswith("+") and not line.startswith("+++")
        ]
        snippet = "class BaseSlicer:\n" + "\n".join(added_lines)
        tree = ast.parse(snippet)
        cls = tree.body[0]
        methods = {node.name for node in cls.body if isinstance(node, ast.FunctionDef)}
        for name in MISSING_BASE_PARSERS:
            self.assertIn(name, methods)

    def test_cors_allows_x_request_id(self):
        patch_text = self._read_patch("11-cors-allow-x-request-id.patch")
        self.assertRegex(
            patch_text,
            re.compile(r'^\+\s*"X-Api-Key, Cache-Control, X-Request-Id"', re.MULTILINE),
        )


if __name__ == "__main__":
    unittest.main()
