#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for Wave 7 sourced hooks (`moonraker.d`, `klipper.d`, `lmd.d`)."""

import json
import os
import pathlib
import subprocess
import tempfile
import unittest

OVERLAY = pathlib.Path(__file__).resolve().parents[1]
HOOKS = OVERLAY / "root/etc/hooks"


class HooksTest(unittest.TestCase):
    def test_all_hooks_syntax_and_no_exit(self):
        for path in HOOKS.rglob("*.sh"):
            r = subprocess.run(["sh", "-n", str(path)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{path}: {r.stderr}")
            text = path.read_text(encoding="utf-8")
            for line in text.splitlines():
                stripped = line.strip()
                if stripped.startswith("#"):
                    continue
                self.assertFalse(stripped == "exit" or stripped.startswith("exit "), f"exit in sourced hook {path}")

    def test_moonraker_and_klipper_and_lmd_hooks(self):
        ext_cfg_py = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"
        with tempfile.TemporaryDirectory() as tmp:
            mr_cfg = os.path.join(tmp, "20_u1_apis.cfg")
            kl_cfg = os.path.join(tmp, "25_u1_extensions.cfg")
            ext_cfg = os.path.join(tmp, "extended2.cfg")
            defect_json = os.path.join(tmp, "defect_detection.json")
            vo_flag = os.path.join(tmp, "remote-screen-view-only")
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\n[components]\ngui: helixscreen\n[web]\nremote_screen_view_only: true\n")
            env = {
                **os.environ,
                "U1_APIS_MOONRAKER_CFG": mr_cfg,
                "U1_EXTENSIONS_KLIPPER_CFG": kl_cfg,
                "U1_EXTENDED_CFG": ext_cfg,
                "U1_DEFECT_JSON": defect_json,
                "U1_REMOTE_SCREEN_VIEW_ONLY_FLAG": vo_flag,
                "U1_EXTENDED_CONFIG_BIN": str(ext_cfg_py),
            }
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOKS}/moonraker.d/20-u1-apis.sh"'], env=env, check=True)
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOKS}/klipper.d/25-u1-extensions.sh"'], env=env, check=True)
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOKS}/lmd.d/25-ai-detection-guard.sh"'], env=env, check=True)

            mr_text = pathlib.Path(mr_cfg).read_text(encoding="utf-8")
            for sec in ("[rfid_api]", "[print_schedule]", "[calibration_api]", "[u1_health]",
                        "[camera_controls]", "[ai_detection]", "[print_preflight]", "[night_mode]"):
                self.assertIn(sec, mr_text)
            self.assertTrue(os.path.exists(vo_flag))
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: paxx12\n[web]\nremote_screen_view_only: false\n")
            subprocess.run(["sh", "-c", f'set -- start; . "{HOOKS}/moonraker.d/20-u1-apis.sh"'], env=env, check=True)
            self.assertFalse(os.path.exists(vo_flag))
            kl_text = pathlib.Path(kl_cfg).read_text(encoding="utf-8")
            for sec in ("[u1_chamber_soak]", "[u1_pause_at_layer]", "[u1_quiet_mode]", "[u1_toolchange_stats]",
                        "RESULTAT_PHASE_STEPPING"):
                self.assertIn(sec, kl_text)
            defect = json.loads(pathlib.Path(defect_json).read_text(encoding="utf-8"))
            self.assertTrue(defect["main_enable"])
            self.assertTrue(defect["noodle"]["enable"])
            self.assertTrue(defect["clean_bed"]["enable"])

            lmd_hook = (HOOKS / "lmd.d/25-ai-detection-guard.sh").read_text(encoding="utf-8")
            self.assertIn("/home/lava/printer_data/config/snapmaker/defect_detection.json", lmd_hook)
            self.assertNotIn("/persistent/defect_detection.json", lmd_hook)

    def test_moonraker_ai_detection_guard_runs_when_camera_disabled(self):
        ext_cfg_py = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"
        with tempfile.TemporaryDirectory() as tmp:
            ext_cfg = os.path.join(tmp, "extended2.cfg")
            defect_json = os.path.join(tmp, "defect_detection.json")
            log_file = os.path.join(tmp, "logger.log")
            bin_dir = os.path.join(tmp, "bin")
            os.makedirs(bin_dir)
            fake_logger = os.path.join(bin_dir, "logger")
            with open(fake_logger, "w", encoding="utf-8") as f:
                f.write(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{log_file}"\n')
            os.chmod(fake_logger, 0o755)
            with open(ext_cfg, "w", encoding="utf-8") as f:
                f.write("[camera]\ninternal: none\n[components]\ngui: helixscreen\n")
            env = {
                **os.environ,
                "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}",
                "U1_EXTENDED_CFG": ext_cfg,
                "U1_DEFECT_JSON": defect_json,
                "U1_EXTENDED_CONFIG_BIN": str(ext_cfg_py),
            }
            subprocess.run(
                ["sh", "-c", f'set -- start; . "{HOOKS}/moonraker.d/25-ai-detection-guard.sh"'],
                env=env,
                check=True,
            )
            defect = json.loads(pathlib.Path(defect_json).read_text(encoding="utf-8"))
            self.assertTrue(defect["main_enable"])
            self.assertTrue(defect["noodle"]["enable"])
            self.assertTrue(defect["clean_bed"]["enable"])
            self.assertFalse(defect["wraphead"]["enable"])
            logged = pathlib.Path(log_file).read_text(encoding="utf-8")
            self.assertIn("user.warning", logged)
            self.assertIn("internal=paxx12 or snapmaker", logged)
            self.assertIn("gui=helixscreen", logged)

    def test_ai_detection_guard_sets_owner_of_created_directory(self):
        for hook in ("moonraker.d", "lmd.d"):
            with self.subTest(hook=hook), tempfile.TemporaryDirectory() as tmp:
                bin_dir = pathlib.Path(tmp, "bin")
                bin_dir.mkdir()
                log_file = pathlib.Path(tmp, "chown.log")
                for name, body in (("chown", f'printf "%s\\n" "$*" >> "{log_file}"'), ("logger", ":")):
                    fake = bin_dir / name
                    fake.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
                    fake.chmod(0o755)
                defect_json = pathlib.Path(tmp, "config/snapmaker/defect_detection.json")
                env = {
                    **os.environ,
                    "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}",
                    "U1_DEFECT_JSON": str(defect_json),
                    "U1_EXTENDED_CONFIG_BIN": str(pathlib.Path(tmp, "missing")),
                }
                subprocess.run(
                    ["sh", "-c", f'set -- start; . "{HOOKS}/{hook}/25-ai-detection-guard.sh"'],
                    env=env,
                    check=True,
                )
                self.assertTrue(defect_json.is_file())
                self.assertEqual(
                    log_file.read_text(encoding="utf-8").splitlines(),
                    [f"lava:lava {defect_json.parent}", f"lava:lava {defect_json}"],
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
