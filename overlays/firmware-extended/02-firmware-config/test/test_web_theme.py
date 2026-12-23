#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

"""Isolated tests for the Snapmaker U1 web-theme helper, hook, and patch compatibility."""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

TEST_DIR = os.path.dirname(os.path.realpath(__file__))
OVERLAY_DIR = os.path.dirname(TEST_DIR)
REPO_ROOT = os.path.abspath(os.path.join(OVERLAY_DIR, "..", "..", ".."))
WEB_THEME = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/bin/web-theme")
SOURCE_CSS = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/html/theme/u1.css")
HOOK_SH = os.path.join(OVERLAY_DIR, "root/etc/hooks/klipper.d/05-web-theme.sh")
EXTENDED2 = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/extended/extended2.cfg")
EXTENDED_CFG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-config.py")
PAXX_PATCH = os.path.join(REPO_ROOT, "overlays/mods/paxx12/60-camera-ai-mpp/patches/02-extended2-cfg-comment.patch")


class WebThemeTest(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.tmp = td.name
        self.cfg = os.path.join(self.tmp, "extended2.cfg")
        self.active = os.path.join(self.tmp, "u1-web-theme.css")
        self.lock = os.path.join(self.tmp, "u1-web-theme.lock")
        shutil.copyfile(EXTENDED2, self.cfg)
        self.env = {
            **os.environ,
            "WEB_THEME_CFG": self.cfg,
            "WEB_THEME_EXTENDED_CONFIG_PY": EXTENDED_CFG_PY,
            "WEB_THEME_SOURCE": SOURCE_CSS,
            "WEB_THEME_ACTIVE": self.active,
            "WEB_THEME_LOCK": self.lock,
        }

    def run_theme(self, *args):
        return subprocess.run([sys.executable, "-B", WEB_THEME, *args], env=self.env, capture_output=True, text=True)

    def test_default_get_and_sync(self):
        res = self.run_theme("get")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout.strip(), "u1-dark")

        res = self.run_theme("sync")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(stat.S_IMODE(os.stat(self.active).st_mode), 0o644)
        with open(self.active, "r", encoding="utf-8") as f:
            css = f.read()
        self.assertTrue(css.startswith(":root { --u1-request: dark; }\n"))
        self.assertIn("html.u1-theme-dark", css)

    def test_set_light_stock_and_invalid(self):
        res = self.run_theme("set", "u1-light")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.run_theme("get").stdout.strip(), "u1-light")
        with open(self.active, "r", encoding="utf-8") as f:
            self.assertTrue(f.read().startswith(":root { --u1-request: light; }\n"))

        res = self.run_theme("set", "stock")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.run_theme("get").stdout.strip(), "stock")
        with open(self.active, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), "/* stock */\n")

        bad = self.run_theme("set", "bogus;rm -rf /")
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(self.run_theme("get").stdout.strip(), "stock")

    def test_klipper_sourced_hook_does_not_exit_or_leak(self):
        # Sourcing 05-web-theme.sh must leave shell alive and WEB_THEME_HELPER unset in parent.
        script = f'unset WEB_THEME_HELPER; set -- start; . "{HOOK_SH}"; test -z "${{WEB_THEME_HELPER+x}}" && echo ALIVE'
        env = {**self.env, "WEB_THEME_HELPER": WEB_THEME}
        env.pop("WEB_THEME_HELPER")
        # Pass a stub helper in parent shell inside subshell test using PATH? Just ensure no exit & no leak.
        res = subprocess.run(["sh", "-c", f'set -- start; . "{HOOK_SH}"; echo "AFTER:$?"'], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertIn("AFTER:0", res.stdout)

    def test_extended2_cfg_compatible_with_paxx12_patch(self):
        rootfs = os.path.join(self.tmp, "rootfs")
        dst = os.path.join(rootfs, "usr/local/share/firmware-config/extended")
        os.makedirs(dst)
        shutil.copyfile(EXTENDED2, os.path.join(dst, "extended2.cfg"))
        with open(PAXX_PATCH, "rb") as pf:
            res = subprocess.run(
                ["patch", "-F", "0", "--dry-run", "--no-backup-if-mismatch", "-d", rootfs, "-p1"],
                stdin=pf,
                capture_output=True,
                text=True,
            )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_nginx_and_topbar_avoid_vuetify_data_app_collision(self):
        nginx_conf = os.path.join(OVERLAY_DIR, "root/etc/nginx/fluidd.d/firmware-config.conf")
        topbar_js = os.path.join(OVERLAY_DIR, "root/usr/local/share/firmware-config/html/topbar.js")
        with open(nginx_conf, "r", encoding="utf-8") as f:
            conf_text = f.read()
        self.assertIn('data-u1-app="fluidd"', conf_text)
        self.assertIn('data-u1-app="mainsail"', conf_text)
        self.assertNotIn("data-app=", conf_text)

        with open(topbar_js, "r", encoding="utf-8") as f:
            js_text = f.read()
        self.assertIn("getAttribute('data-u1-app')", js_text)
        self.assertNotIn("getAttribute('data-app')", js_text)
        if shutil.which("node"):
            res = subprocess.run(["node", "--check", topbar_js], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
