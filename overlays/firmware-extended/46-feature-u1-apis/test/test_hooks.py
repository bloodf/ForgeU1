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
                "U1_HOOK_TMP_DIR": os.path.join(tmp, "staging"),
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
                "U1_HOOK_TMP_DIR": os.path.join(tmp, "staging"),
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
                    "U1_HOOK_TMP_DIR": os.path.join(tmp, "staging"),
                    "U1_EXTENDED_CONFIG_BIN": str(pathlib.Path(tmp, "missing")),
                }
                subprocess.run(
                    ["sh", "-c", f'set -- start; . "{HOOKS}/{hook}/25-ai-detection-guard.sh"'],
                    env=env,
                    check=True,
                )
                self.assertTrue(defect_json.is_file())
                directory, file = log_file.read_text(encoding="utf-8").splitlines()
                self.assertEqual(directory, f"-h lava:lava {defect_json.parent}")
                self.assertTrue(file.startswith(f"-h lava:lava {tmp}/staging/.tmp."), file)

    def test_hooks_refuse_symlinks_and_leak_nothing(self):
        hooks = (
            ("klipper.d/25-u1-extensions.sh", "U1_EXTENSIONS_KLIPPER_CFG", "extended/klipper"),
            ("moonraker.d/20-u1-apis.sh", "U1_APIS_MOONRAKER_CFG", "extended/moonraker"),
            ("moonraker.d/25-ai-detection-guard.sh", "U1_DEFECT_JSON", "snapmaker"),
            ("lmd.d/25-ai-detection-guard.sh", "U1_DEFECT_JSON", "snapmaker"),
        )
        script = '''
            set -- start
            . "$HOOK"
            set | grep -E "^(_u1_|tmp=)"
            for name in _u1_ext _u1_api _u1_ai; do
                type "${name}_linked" "${name}_write" 2>/dev/null | grep function
            done
            echo sourced
        '''
        for hook, variable, directory in hooks:
            for case in ("none", "target", "dangling", "directory", "parent", "staging"):
                with self.subTest(hook=hook, case=case), tempfile.TemporaryDirectory() as name:
                    tmp = pathlib.Path(name)
                    target = tmp / "printer_data/config" / directory / "target"
                    victim = tmp / "victim"
                    staging = tmp / "staging"
                    chown_log = tmp / "chown.log"
                    chown_log.touch()
                    (tmp / "bin").mkdir()
                    for command, body in (("chown", f'printf "%s\\n" "$*" >> "{chown_log}"'),
                                          ("logger", 'printf "%s\\n" "$*" >&2')):
                        stub = tmp / "bin" / command
                        stub.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
                        stub.chmod(0o755)
                    link = {"directory": target.parent, "parent": tmp / "printer_data/config",
                            "staging": staging}.get(case, target)
                    link.parent.mkdir(parents=True, exist_ok=True)
                    if case == "target":
                        victim.write_text("root only\n", encoding="utf-8")
                        victim.chmod(0o600)
                    elif case in ("directory", "parent", "staging"):
                        victim.mkdir(mode=0o755)
                    if case != "none":
                        link.symlink_to(victim)
                    env = {k: v for k, v in os.environ.items() if k != "tmp"}
                    env.update({
                        "PATH": f"{tmp}/bin:{os.environ.get('PATH', '')}",
                        "HOOK": str(HOOKS / hook),
                        "U1_EXTENDED_CONFIG_BIN": str(tmp / "missing"),
                        "U1_REMOTE_SCREEN_VIEW_ONLY_FLAG": str(tmp / "view-only"),
                        "U1_HOOK_TMP_DIR": str(staging),
                        variable: str(target),
                    })
                    result = subprocess.run(["sh", "-c", script], env=env, capture_output=True, text=True, check=True)
                    self.assertEqual(result.stdout, "sourced\n")
                    self.assertEqual(list(tmp.rglob(".tmp.*")), [])
                    if case == "none":
                        self.assertNotIn("Refusing", result.stderr)
                        self.assertEqual(target.stat().st_mode & 0o777, 0o644)
                        self.assertEqual(staging.stat().st_mode & 0o777, 0o700)
                        file = chown_log.read_text(encoding="utf-8").splitlines()[-1]
                        self.assertTrue(file.startswith(f"-h lava:lava {staging}/.tmp."), file)
                        continue
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(chown_log.read_text(encoding="utf-8"), "")
                    if case == "target":
                        # The AI hooks leave any existing file alone, so they do not warn.
                        self.assertEqual(victim.read_text(encoding="utf-8"), "root only\n")
                        self.assertEqual(victim.stat().st_mode & 0o777, 0o600)
                    elif case == "staging":
                        self.assertIn("Failed to write", result.stderr)
                        self.assertFalse(target.exists())
                        self.assertEqual(victim.stat().st_mode & 0o777, 0o755)
                        self.assertEqual(list(victim.iterdir()), [])
                    else:
                        self.assertIn("Refusing to write", result.stderr)
                        if case == "dangling":
                            self.assertFalse(victim.exists())
                        else:
                            self.assertEqual(list(victim.iterdir()), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
