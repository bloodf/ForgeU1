#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
"""Tests which configs make 20-smart-flow-vars.sh link its [save_variables] section."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import types
import unittest

HOOK = (pathlib.Path(__file__).resolve().parents[1]
        / "root/etc/hooks/klipper.d/20-smart-flow-vars.sh")
SECTION = "[save_variables]\nfilename: /tmp/vars.cfg\n"
KLIPPER_PATCH_DIR = (pathlib.Path(__file__).resolve().parents[2]
                     / "11-patch-klipper/patches/home/lava/klipper")
FLOW_REF = pathlib.Path(
    "/tmp/u1-2.2.0-ref/klipper/klippy/extras/flow_calibrator.py")
SMART_FLOW_CFG = (pathlib.Path(__file__).resolve().parents[1]
                  / "root/usr/local/share/firmware-config/tweaks/klipper/smart_flow_calibration.cfg")


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.config = pathlib.Path(tmp.name)
        self.klipper = self.config / "extended/klipper"
        self.klipper.mkdir(parents=True)
        self.link = self.klipper / "smart_flow_save_variables.cfg"
        self.write("printer.cfg", "[include extended/klipper/*.cfg]\n")
        self.write("extended/klipper/smart_flow_calibration.cfg", "[gcode_macro X]\ngcode:\n")

    def write(self, name, text):
        (self.config / name).parent.mkdir(parents=True, exist_ok=True)
        (self.config / name).write_text(text)

    def linked(self, action="start"):
        # S60klipper sources the hook, so do the same
        subprocess.run(["sh", "-c", 'set -- "$1" "$2"; hook=$2; . "$hook"', "S60klipper", action, str(HOOK)],
                       env={**os.environ, "SMART_FLOW_CONFIG_DIR": str(self.config)},
                       check=True, stdout=subprocess.DEVNULL)
        return self.link.is_symlink()

    def test_links_when_enabled(self):
        self.assertTrue(self.linked())
        self.assertTrue(self.linked())  # its own link is not a conflict
        self.assertTrue(self.linked("restart"))

    def test_removes_the_link_when_disabled(self):
        self.linked()
        (self.klipper / "smart_flow_calibration.cfg").unlink()
        self.assertFalse(self.linked())

    def test_stop_changes_nothing(self):
        self.assertFalse(self.linked("stop"))

    def test_other_section_wins(self):
        for name in ("printer.cfg", "extended/klipper/custom.cfg", "macros/deep/vars.cfg"):
            with self.subTest(name):
                self.setUp()
                self.linked()
                self.write(name, SECTION)
                self.assertFalse(self.linked())

    def test_ignores_comments_and_default_files(self):
        self.write("extended/klipper/custom.cfg", "#" + SECTION)
        self.write("printer.cfg.default", SECTION)
        self.assertTrue(self.linked())

    def test_multiace(self):
        self.write("extended/ace.cfg", SECTION)
        ace_link = self.klipper / "multiace.cfg"
        ace_link.symlink_to(self.config / "extended/ace.cfg")
        self.assertFalse(self.linked())
        ace_link.unlink()  # multiACE disabled: ace.cfg stays, but is not loaded
        self.assertTrue(self.linked())
        self.write("printer.cfg", "[include extended/ace.cfg]\n")
        self.assertFalse(self.linked())


class FlowCalibratorPatchTest(unittest.TestCase):
    def test_cfg_requires_current_k_before_skipping(self):
        text = SMART_FLOW_CFG.read_text(encoding="utf-8")
        self.assertEqual(text.count("printer.flow_calibrator.current_k"), 2)
        self.assertEqual(text.count("ns.skip = has_k and is_loaded"), 2)

    def test_patch_applies_and_records_pl_pa_and_status(self):
        if not FLOW_REF.is_file():
            raise unittest.SkipTest(f"{FLOW_REF} missing")
        with tempfile.TemporaryDirectory() as tmp:
            dst = pathlib.Path(tmp) / "klippy/extras/flow_calibrator.py"
            dst.parent.mkdir(parents=True)
            shutil.copy(FLOW_REF, dst)
            for name in ("13_flow_calibrator_line_width_percent.patch",
                         "15_flow_calibrator_end_result.patch"):
                subprocess.run(
                    ["patch", "-F", "0", "--no-backup-if-mismatch", "-p1",
                     "-d", tmp, "-i", str(KLIPPER_PATCH_DIR / name)],
                    check=True, capture_output=True)
            ns = {}
            code = dst.read_text(encoding="utf-8")
            compile(code, str(dst), "exec")
            # Extract and exercise FlowCalibrator._apply_calibrate_k and get_status.
            import ast
            tree = ast.parse(code)
            cls = next(n for n in tree.body
                       if isinstance(n, ast.ClassDef) and n.name == "FlowCalibrator")
            methods = [n for n in cls.body
                       if isinstance(n, ast.FunctionDef)
                       and n.name in ("_apply_calibrate_k", "get_status")]
            wrapper = ast.Module(
                body=[ast.ClassDef(name="FlowCalibrator", bases=[], keywords=[],
                                   body=methods, decorator_list=[])],
                type_ignores=[])
            ast.fix_missing_locations(wrapper)
            exec(compile(wrapper, str(dst), "exec"), ns)

            recorded = []
            estepper = types.SimpleNamespace(
                name="extruder", pressure_advance=0.042,
                pressure_advance_smooth_time=0.03)
            extruder = types.SimpleNamespace(
                get_name=lambda: "extruder", extruder_stepper=estepper)
            vsd = types.SimpleNamespace(
                record_pl_print_pressure_advance=lambda d: recorded.append(d))
            fc = ns["FlowCalibrator"]()
            fc._current_k = {"extruder": 0.042}
            fc._set_pressure_advance = lambda e, k: None
            fc._printer = types.SimpleNamespace(
                lookup_object=lambda name, default=None:
                {"extruder": extruder, "virtual_sdcard": vsd}.get(name, default))

            self.assertEqual(fc.get_status(0.0), {"current_k": {"extruder": 0.042}})
            fc._apply_calibrate_k(0)
            self.assertEqual(recorded, [{"extruder": [0.042, 0.03]}])


if __name__ == "__main__":
    unittest.main()
