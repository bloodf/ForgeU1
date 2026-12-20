#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for 05-metadata-anchor-and-line-width-percent.patch and
06-klippy-apis-line-width-percent.patch (original work by @LixNix, #824).

Applies every Moonraker patch of this overlay, in filename order with
GNU `patch -F 0`, to a scratch copy of the stock `metadata.py` and
`klippy_apis.py`, then drives the real code:

- `parse_line_width` returns None for `line_width = 105%`
- `parse_line_width_percent` returns 105.0 for it
- plain mm widths keep working
- anchored footer regexes do not match `support_nozzle_diameter`
- `KlippyAPI._fill_metadata` forwards `LINE_WIDTH_PERCENT`

Run: PYTHONDONTWRITEBYTECODE=1 python3 -B test_line_width_percent.py
"""

import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
PATCH_DIR = OVERLAY_DIR / "patches" / "home" / "lava" / "moonraker"
REF_ROOT = pathlib.Path("/tmp/u1-2.2.0-ref/moonraker")
FILES = (
    "moonraker/components/file_manager/metadata.py",
    "moonraker/components/klippy_apis.py",
)
# Patches that touch other files are applied too, but only to files we copy.
NEEDED = (
    "01-metadata-filament-weights-colors.patch",
    "01_fix_unescaped_quotes.patch",
    "02-metadata-thumbnail-subdir-path.patch",
    "03-metadata-thumbnail-subdir-path-cura.patch",
    "05-metadata-anchor-and-line-width-percent.patch",
    "06-klippy-apis-line-width-percent.patch",
)

FOOTER = (
    "; support_nozzle_diameter = 0\n"
    "; nozzle_diameter = 0.4,0.6\n"
    "; line_width = 105%\n"
    "; filament_diameter = 1.75\n"
)


def _patched_tree(tmp: pathlib.Path) -> pathlib.Path:
    for rel in FILES:
        dst = tmp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REF_ROOT / rel, dst)
    for name in NEEDED:
        subprocess.run(
            ["patch", "-F", "0", "--no-backup-if-mismatch", "-p1",
             "-d", str(tmp), "-i", str(PATCH_DIR / name)],
            check=True, capture_output=True,
        )
    return tmp


def _load(name: str, path: pathlib.Path, pkg: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = pkg
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class LineWidthPercentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not REF_ROOT.is_dir():
            raise unittest.SkipTest(f"{REF_ROOT} missing")
        cls._tmp = tempfile.TemporaryDirectory()
        tree = _patched_tree(pathlib.Path(cls._tmp.name))

        pil = types.ModuleType("PIL")
        pil.Image = types.SimpleNamespace(Image=object)
        sys.modules.setdefault("PIL", pil)
        sys.modules.setdefault("PIL.Image", pil.Image)
        cls.metadata = _load(
            "metadata_under_test", tree / FILES[0], "")

        for pkg in ("moonraker", "moonraker.components"):
            m = types.ModuleType(pkg)
            m.__path__ = []
            sys.modules[pkg] = m
        utils = types.ModuleType("moonraker.utils")
        utils.Sentinel = types.SimpleNamespace(MISSING=object())
        common = types.ModuleType("moonraker.common")
        for n in ("WebRequest", "APITransport", "RequestType",
                  "TransportType", "KlippyState"):
            setattr(common, n, object)
        sys.modules["moonraker.utils"] = utils
        sys.modules["moonraker.common"] = common
        cls.apis = _load(
            "moonraker.components.klippy_apis", tree / FILES[1],
            "moonraker.components")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _slicer(self, footer: str):
        s = self.metadata.PrusaSlicer("x.gcode")
        s.footer_data = footer
        s.header_data = ""
        return s

    def test_percent_width_is_not_reported_as_mm(self):
        s = self._slicer(FOOTER)
        self.assertIsNone(s.parse_line_width())
        self.assertEqual(s.parse_line_width_percent(), 105.0)

    def test_mm_width_unchanged(self):
        s = self._slicer("; line_width = 0.42\n")
        self.assertEqual(s.parse_line_width(), 0.42)
        self.assertIsNone(s.parse_line_width_percent())

    def test_base_slicer_has_percent_default(self):
        s = self.metadata.UnknownSlicer("x.gcode")
        self.assertIsNone(s.parse_line_width_percent())

    def test_anchored_regexes_skip_support_nozzle_diameter(self):
        s = self._slicer(FOOTER)
        self.assertEqual(s.parse_nozzle_diameter_list(), [0.4, 0.6])
        only_support = self._slicer("; support_nozzle_diameter = 0.8\n")
        self.assertIsNone(only_support.parse_nozzle_diameter_list())

    def test_other_list_keys_are_anchored(self):
        s = self._slicer(
            "; wipe_filament_diameter = 9\n; filament_diameter = 1.75\n")
        self.assertEqual(s.parse_filament_diameter(), [1.75])

    def test_line_width_percent_is_a_metadata_field(self):
        self.assertIn("line_width_percent", self.metadata.SUPPORTED_DATA)

    def test_klippy_apis_forwards_line_width_percent(self):
        out = self.apis.KlippyAPI._fill_metadata(
            None, {"line_width_percent": 105.0}, "SDCARD_PRINT_FILE")
        self.assertIn(' LINE_WIDTH_PERCENT="105.0"', out)
        out = self.apis.KlippyAPI._fill_metadata(None, {}, "X")
        self.assertNotIn("LINE_WIDTH_PERCENT", out)


if __name__ == "__main__":
    unittest.main()
