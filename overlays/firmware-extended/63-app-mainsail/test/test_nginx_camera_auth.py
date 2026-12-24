#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for camera authentication in `S49nginx_conf`.

Runs the real init script on a scratch tree (paths come from the
environment) with a mock `fluidd` site and the real `mainsail` site:

- `protect_cameras` off or unset: `sites-enabled/<frontend>` links straight
  to `sites-available/<frontend>` and no active copy exists
- on: the link points to the active copy, every `/webcam/` to `/webcam4/`
  location has `auth_request /webcam_auth_check;`, and nothing else changes
- the stock site file is never modified
- running again, or starting from a site that already has the directive,
  does not add a second one
- turning it off again removes the active copy
- failed protection keeps the previous protected site and rejects direct links
- `webcam-auth.conf` has the internal check location and no `map`

Run: PYTHONDONTWRITEBYTECODE=1 python3 -B test_nginx_camera_auth.py
"""

import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
INIT = OVERLAY_DIR / "root" / "etc" / "init.d" / "S49nginx_conf"
MAINSAIL = OVERLAY_DIR / "root" / "etc" / "nginx" / "sites-available" / "mainsail"
WEBCAM_AUTH = (OVERLAY_DIR / "root" / "etc" / "nginx" / "fluidd.d"
               / "webcam-auth.conf")
CONFIG_PY = (OVERLAY_DIR.parent / "02-firmware-config" / "root" / "usr"
             / "local" / "bin" / "extended-config.py")

DIRECTIVE = "auth_request /webcam_auth_check;"

FLUIDD = """\
server {
    listen 80 default_server;
    root /home/lava/fluidd;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /webcam/ {
        proxy_buffering off;
        proxy_pass http://mjpgstreamer1/;
    }

    location /webcam2/ {
        proxy_buffering off;
        proxy_pass http://mjpgstreamer2/;
    }

    location /webcam3/ {
        proxy_buffering off;
        proxy_pass http://mjpgstreamer3/;
    }

    location /webcam4/ {
        proxy_buffering off;
        proxy_pass http://mjpgstreamer4/;
    }

    location /webcamera-docs/ {
        root /srv;
    }

    include /etc/nginx/fluidd.d/*.conf;
}
"""

NO_WEBCAM = """\
server {
    listen 80 default_server;
    location / {
        try_files $uri /index.html;
    }
}
"""


def webcam_blocks(text):
    """Map each `/webcam[0-9]*/` location to its block body."""
    blocks = {}
    for m in re.finditer(
            r"location\s+(/webcam[0-9]*/)\s*\{(.*?)\n\s*\}", text, re.S):
        blocks[m.group(1)] = m.group(2)
    return blocks


class NginxCameraAuthTest(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="ngx"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.available = self.tmp / "sites-available"
        self.enabled = self.tmp / "sites-enabled"
        self.available.mkdir()
        self.enabled.mkdir()
        (self.available / "fluidd").write_text(FLUIDD)
        shutil.copy(MAINSAIL, self.available / "mainsail")
        self.cfg = self.tmp / "extended2.cfg"
        self.active = self.tmp / "nginx-site-active.conf"
        self.env = dict(
            os.environ,
            EXTENDED_CFG=str(self.cfg),
            EXTENDED_CONFIG_PY=str(CONFIG_PY),
            SITES_AVAILABLE=str(self.available),
            SITES_ENABLED=str(self.enabled),
            ACTIVE_SITE=str(self.active),
        )

    def _config(self, frontend=None, protect=None):
        lines = ["[web]"]
        if frontend is not None:
            lines.append(f"frontend = {frontend}")
        if protect is not None:
            lines.append(f"protect_cameras = {protect}")
        self.cfg.write_text("\n".join(lines) + "\n")

    def _run(self, action="restart", *, fails=False):
        proc = subprocess.run(["sh", str(INIT), action], env=self.env,
                              capture_output=True, text=True, timeout=30)
        if fails:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("ERROR: Could not protect", proc.stderr)
        else:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc

    def _link(self, name):
        path = self.enabled / name
        self.assertTrue(path.is_symlink(), f"{path} is not a symlink")
        return pathlib.Path(os.readlink(path))

    # -- protection off ---------------------------------------------------
    def test_default_is_direct_link(self):
        self.cfg.write_text("[web]\nfrontend = mainsail\n")
        self._run()
        self.assertEqual(self._link("mainsail"), self.available / "mainsail")
        self.assertFalse(self.active.exists())

    def test_off_is_direct_link_for_fluidd(self):
        self._config(protect="false")
        self._run("start")
        self.assertEqual(self._link("fluidd"), self.available / "fluidd")
        self.assertFalse((self.enabled / "mainsail").exists())
        self.assertFalse(self.active.exists())

    def test_missing_config_defaults_to_fluidd_unprotected(self):
        self._run()
        self.assertEqual(self._link("fluidd"), self.available / "fluidd")

    # -- protection on ----------------------------------------------------
    def _check_protected(self, frontend):
        source = (self.available / frontend).read_text()
        self.assertEqual(self._link(frontend), self.active)
        protected = self.active.read_text()
        blocks = webcam_blocks(protected)
        self.assertEqual(sorted(blocks),
                         ["/webcam/", "/webcam2/", "/webcam3/", "/webcam4/"])
        for loc, body in blocks.items():
            self.assertEqual(body.count(DIRECTIVE), 1, loc)
            self.assertEqual(body.count('proxy_set_header Cookie "";'), 1, loc)
        # Only the four directive + cookie-strip line pairs were added.
        added = [l for l in protected.splitlines() if l not in source.splitlines()]
        self.assertEqual([l.strip() for l in added],
                         [DIRECTIVE, 'proxy_set_header Cookie "";'] * 4)
        self.assertEqual(len(protected.splitlines()),
                         len(source.splitlines()) + 8)
        # Non-webcam locations are untouched.
        self.assertEqual(protected.count(DIRECTIVE), 4)
        self.assertEqual((self.available / frontend).read_text(), source)

    def test_on_protects_mock_fluidd(self):
        self._config(protect="true")
        self._run()
        self._check_protected("fluidd")
        docs = re.search(r"location /webcamera-docs/ \{(.*?)\}",
                         self.active.read_text(), re.S).group(1)
        self.assertNotIn("auth_request", docs)

    def test_on_protects_real_mainsail(self):
        self._config(frontend="mainsail", protect="true")
        self._run()
        self._check_protected("mainsail")

    def test_directive_is_inside_the_block_before_proxy_pass(self):
        self._config(protect="true")
        self._run()
        text = self.active.read_text()
        for n in ("", "2", "3", "4"):
            i = text.index(f"location /webcam{n}/ {{")
            j = text.index("proxy_pass", i)
            self.assertIn(DIRECTIVE, text[i:j])

    def test_second_run_is_idempotent(self):
        self._config(protect="true")
        self._run()
        first = self.active.read_text()
        self._run("reload")
        self.assertEqual(self.active.read_text(), first)
        self.assertEqual(first.count(DIRECTIVE), 4)

    def test_site_that_already_has_the_directive_gets_no_second_one(self):
        site = FLUIDD.replace(
            "location /webcam2/ {\n",
            f"location /webcam2/ {{\n        {DIRECTIVE}\n")
        (self.available / "fluidd").write_text(site)
        self._config(protect="true")
        self._run()
        blocks = webcam_blocks(self.active.read_text())
        for loc, body in blocks.items():
            self.assertEqual(body.count(DIRECTIVE), 1, loc)

    def test_turning_off_removes_active_copy_and_relinks(self):
        self._config(protect="true")
        self._run()
        self.assertTrue(self.active.exists())
        self._config(protect="false")
        self._run()
        self.assertFalse(self.active.exists())
        self.assertEqual(self._link("fluidd"), self.available / "fluidd")

    def test_switching_frontend_keeps_only_one_link(self):
        self._config(frontend="fluidd", protect="true")
        self._run()
        self._config(frontend="mainsail", protect="true")
        self._run()
        self.assertFalse((self.enabled / "fluidd").exists())
        self.assertEqual(self._link("mainsail"), self.active)
        self.assertIn("mainsail-error.log", self.active.read_text())

    def test_missing_locations_cannot_leave_a_direct_link(self):
        self._config(protect="false")
        self._run()
        (self.available / "fluidd").write_text(NO_WEBCAM)
        self._config(protect="true")
        self._run(fails=True)
        self.assertFalse((self.enabled / "fluidd").is_symlink())
        self.assertFalse(self.active.exists())

    def test_partial_protection_keeps_previous_site(self):
        self._config(protect="true")
        self._run()
        previous = self.active.read_bytes()
        for source in (
            NO_WEBCAM,
            FLUIDD.replace("location /webcam2/", "location\n        /webcam2/"),
            FLUIDD.replace("location /webcam2/ {", "location /webcam2/\n    {"),
            FLUIDD.replace("location /webcam3/ {", "location /webcam3/ {\n        auth_request off;"),
        ):
            with self.subTest(source=source):
                (self.available / "fluidd").write_text(source)
                self._run(fails=True)
                self.assertEqual(self._link("fluidd"), self.active)
                self.assertEqual(self.active.read_bytes(), previous)
                self.assertFalse(pathlib.Path(str(self.active) + ".tmp").exists())

    def test_unwritable_temp_keeps_previous_frontend(self):
        self._config(protect="true")
        self._run()
        previous = self.active.read_bytes()
        pathlib.Path(str(self.active) + ".tmp").mkdir()
        self._config(frontend="mainsail", protect="true")
        self._run(fails=True)
        self.assertEqual(self._link("fluidd"), self.active)
        self.assertEqual(self.active.read_bytes(), previous)
        self.assertFalse((self.enabled / "mainsail").is_symlink())

    def test_corrupt_or_invalid_protect_setting_fails_closed(self):
        # Corrupt extended2.cfg, blank value, inline comment, and unknown values stay online
        # with camera protection forced on instead of removing the whole web UI.
        for label, content in (
            ("corrupt_ini", "not-an-ini-header\nprotect_cameras = false\n"),
            ("corrupt_no_key", "not-an-ini-header\n"),
            ("blank_value", "[web]\nprotect_cameras:\n"),
            ("inline_comment", "[web]\nprotect_cameras: false ; note\n"),
            ("unknown_maybe", "[web]\nprotect_cameras = maybe\n"),
            ("unknown_enabled", "[web]\nprotect_cameras = enabled\n"),
        ):
            with self.subTest(case=label):
                self._config(protect="false")
                self._run()
                self.cfg.write_text(content)
                proc = self._run("restart")
                self.assertIn("WARNING:", proc.stderr)
                self._check_protected("fluidd")

        # Non-zero exit from extended-config.py also forces camera protection on.
        fail_cfg = self.tmp / "fail-extended-config.py"
        fail_cfg.write_text("#!/bin/sh\nif [ \"$3\" = \"web\" ] && [ \"$4\" = \"protect_cameras\" ]; then exit 1; fi\nexec \"%s\" \"$@\"\n" % CONFIG_PY)
        fail_cfg.chmod(0o755)
        self._config(protect="false")
        self._run()
        env_fail = dict(self.env, EXTENDED_CONFIG_PY=str(fail_cfg))
        proc = subprocess.run(["sh", str(INIT), "restart"], env=env_fail,
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("WARNING: Could not read", proc.stderr)
        self._check_protected("fluidd")

        # If write_protected_site fails under a corrupt/unknown value, fail closed and unlink direct link.
        self._config(protect="false")
        self._run()
        (self.available / "fluidd").write_text(NO_WEBCAM)
        self.cfg.write_text("not-an-ini-header\n")
        self._run("restart", fails=True)
        self.assertFalse((self.enabled / "fluidd").is_symlink())
        self.assertFalse(self.active.exists())
        (self.available / "fluidd").write_text(FLUIDD)

        # Case-insensitive valid booleans are accepted accurately.
        for val, protected in (("Yes", True), ("ON", True), ("FALSE", False), ("Off", False), ("No", False)):
            with self.subTest(value=val):
                self._config(protect=val)
                self._run()
                if protected:
                    self.assertEqual(self._link("fluidd"), self.active)
                else:
                    self.assertEqual(self._link("fluidd"), self.available / "fluidd")
                    self.assertFalse(self.active.exists())

    def _check_unreadable_config_is_protected(self):
        proc = self._run()
        self.assertIn("WARNING: Cannot read", proc.stderr)
        self.assertIn("WARNING: Unreadable or invalid", proc.stderr)
        self._check_protected("fluidd")

    def test_directory_as_config_fails_closed(self):
        self.cfg.mkdir()
        self._check_unreadable_config_is_protected()

    @unittest.skipIf(os.geteuid() == 0, "root can read every file")
    def test_config_without_read_permission_fails_closed(self):
        self._config(protect="true")
        self.cfg.chmod(0)
        self._check_unreadable_config_is_protected()

    # -- webcam-auth.conf -------------------------------------------------
    def test_webcam_auth_conf_shape(self):
        text = WEBCAM_AUTH.read_text()
        code = "\n".join(l for l in text.splitlines()
                         if not l.lstrip().startswith("#"))
        self.assertIn("location = /webcam_auth_check {", code)
        self.assertIn("internal;", code)
        self.assertNotRegex(code, r"(?m)^\s*map\s")
        self.assertIn("proxy_method GET;", code)
        self.assertIn('set $webcam_token_arg "";', code)
        self.assertIn('if ($request_uri ~ "[?&](token=[^&]+)")', code)
        self.assertIn("proxy_pass http://apiserver/server/info$webcam_token_arg;",
                      code)
        self.assertIn("proxy_pass_request_body off;", code)
        self.assertIn('proxy_set_header Content-Length "";', code)
        self.assertIn("proxy_set_header X-Original-URI $request_uri;", code)
        self.assertIn("proxy_set_header X-Real-IP $remote_addr;", code)
        self.assertIn("proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;",
                      code)
        self.assertIn('set $webcam_cookie_auth "Bearer $cookie_moonraker_token";',
                      code)
        self.assertIn("proxy_set_header Authorization $webcam_auth;", code)
        self.assertIn("proxy_set_header X-Api-Key $http_x_api_key;", code)
        # Inside `if`, only `set`.
        for body in re.findall(r"if \([^)]*\) \{(.*?)\}", code, re.S):
            for stmt in filter(None, (s.strip() for s in body.split(";"))):
                self.assertTrue(stmt.startswith("set "), stmt)


if __name__ == "__main__":
    unittest.main()
