#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for the OctoEverywhere package and Moonraker API key lookup.

Runs the real script with `OE_*` overrides that point it at a scratch tree
and a mock Moonraker unix socket. The daemon's Python is a wrapper that
passes `-c` through to the host Python and, for `-m moonraker_octoeverywhere`,
writes the decoded config JSON to a file instead of starting the plugin.

- a key is read over the socket and lands in `MoonrakerApiKey`, also when it
  holds quotes, backslashes or shell syntax
- an empty answer (authentication off) and a JSON-RPC error leave the member out
- a missing socket is retried, then the daemon starts without a key
- a socket that appears late is picked up by the retry
- the key never shows up in stdout or stderr

Run: PYTHONDONTWRITEBYTECODE=1 python3 -B test_octoeverywhered_auth.py
"""

import base64
import configparser
import json
import os
import pathlib
import runpy
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest

OVERLAY = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = OVERLAY / "root/usr/local/sbin/octoeverywhered"
PACKAGE = OVERLAY / "root/usr/local/share/extended-pkg/octoeverywhere"
EXTENDED_PKG = OVERLAY.parent / "01-system-utils/root/usr/local/bin/extended-pkg"


class OctoEverywherePackageTest(unittest.TestCase):
    def test_manifest_pins_release_zip(self):
        builder = runpy.run_path(str(OVERLAY.parents[2] / "scripts/build_apps_manifest.py"))
        pkg = builder["parse_pkg_definition"](PACKAGE)
        self.assertEqual(pkg["version"], "5.5.2")
        self.assertEqual(pkg["url"], "https://github.com/QuinnDamerell/"
                         f"OctoPrint-OctoEverywhere/archive/refs/tags/{pkg['version']}.zip")
        self.assertEqual(pkg["sha256"],
                         "e9a7250d63ec4c22ad59c2624919b04cd6f221d5a275a052b5a12da60115ddcb")
        self.assertEqual(pkg["strip_components"], 1)

    def test_bad_checksum_keeps_installed_venv(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = pathlib.Path(directory)
            app = tmp / "app"
            old = app / "OctoPrint-OctoEverywhere-5.4.1"
            (old / "venv/bin").mkdir(parents=True)
            (old / "venv/bin/python3").write_text("previous interpreter")
            (app / "latest").symlink_to(old.name)
            (tmp / PACKAGE.name).write_text(
                PACKAGE.read_text() + '\nPKG_APP_DIR="$PKG_SHARE_DIR/app"\n')
            curl = tmp / "curl"
            curl.write_text('#!/usr/bin/env python3\nimport pathlib, sys\n'
                            'pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"corrupt")\n')
            curl.chmod(0o755)
            env = dict(os.environ, PKG_SHARE_DIR=directory, PKG_OVERRIDE_DIR=directory,
                       PKG_CURL=str(curl), PKG_LIMITS_HELPER="", LC_ALL="C")
            if sys.platform == "darwin":
                checksum = tmp / "sha256sum"
                checksum.write_text('#!/bin/sh\nexec shasum -a 256 "$@"\n')
                checksum.chmod(0o755)
                env["PATH"] = directory + os.pathsep + env["PATH"]
            proc = subprocess.run(["bash", EXTENDED_PKG, PACKAGE.name, "upgrade"],
                                  env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn(".zip: FAILED", proc.stdout)
            self.assertIn("Checksum verification failed", proc.stdout)
            self.assertEqual(os.readlink(app / "latest"), old.name)
            self.assertEqual((app / "latest/venv/bin/python3").read_text(), "previous interpreter")
            self.assertFalse((app / "tmp").exists())


class MockMoonraker:
    """Unix socket server answering `access.get_api_key`."""

    def __init__(self, path, result=None, error=None, drop_first=0):
        self.path = path
        self.result = result
        self.error = error
        self.drop_first = drop_first
        self.requests = []
        self._stop = threading.Event()
        self._srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._srv.bind(path)
        self._srv.listen(4)
        self._srv.settimeout(0.2)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self):
        while not self._stop.is_set():
            try:
                conn, _ = self._srv.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            with conn:
                buf = b""
                while b"\x03" not in buf:
                    data = conn.recv(4096)
                    if not data:
                        break
                    buf += data
                if b"\x03" not in buf:
                    continue
                req = json.loads(buf.split(b"\x03", 1)[0])
                self.requests.append(req)
                if self.drop_first > 0:
                    self.drop_first -= 1
                    continue
                resp = {"jsonrpc": "2.0", "id": req["id"]}
                if self.error is not None:
                    resp["error"] = self.error
                else:
                    resp["result"] = self.result
                conn.sendall(json.dumps(resp).encode() + b"\x03")

    def close(self):
        self._stop.set()
        self._srv.close()
        self._thread.join(2)


class OctoEverywhereAuthTest(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="oe", dir="/tmp"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        app = self.tmp / "app"
        (app / "latest" / "venv" / "bin").mkdir(parents=True)
        self.capture = self.tmp / "config.b64"
        wrapper = app / "latest" / "venv" / "bin" / "python3"
        wrapper.write_text(
            "#!/bin/sh\n"
            'if [ "$1" = "-m" ]; then\n'
            '  [ "$2" = moonraker_octoeverywhere ] || exit 1\n'
            '  printf %s "$3" > "$OE_TEST_CAPTURE"; exit 0\n'
            'fi\n'
            f'exec "{sys.executable}" -B "$@"\n')
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR)
        cfgtool = self.tmp / "extended-config.py"
        cfgtool.write_text("#!/bin/sh\nexit 0\n")
        cfgtool.chmod(0o755)
        self.sock = str(self.tmp / "m.sock")
        self.env = dict(
            os.environ,
            OE_APP_DIR=str(app),
            OE_STATE_DIR=str(self.tmp / "state"),
            OE_EXTENDED_CONFIG=str(cfgtool),
            OE_CONF=str(self.tmp / "octoeverywhere.conf"),
            OE_MOONRAKER_SOCK=self.sock,
            OE_KEY_TIMEOUT="4",
            OE_KEY_RETRY="0.5",
            OE_TEST_CAPTURE=str(self.capture),
        )

    def _run(self):
        t0 = time.monotonic()
        proc = subprocess.run(["bash", str(SCRIPT)], env=self.env,
                              capture_output=True, text=True, timeout=30)
        self.elapsed = time.monotonic() - t0
        self.assertEqual(proc.returncode, 0, proc.stderr)
        raw = self.capture.read_text()
        return json.loads(base64.b64decode(raw)), proc

    def _serve(self, **kw):
        srv = MockMoonraker(self.sock, **kw)
        self.addCleanup(srv.close)
        return srv

    def test_key_is_forwarded(self):
        self.env["OE_EXTENDED_CONFIG"] = str(
            OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py")
        pathlib.Path(self.env["OE_CONF"]).touch()
        srv = self._serve(result="0123456789abcdef")
        cfg, proc = self._run()
        conf = configparser.ConfigParser()
        conf.read(self.env["OE_CONF"])
        self.assertEqual(conf["companion"]["ip_or_hostname"], "localhost")
        self.assertEqual(conf["companion"]["port"], "7125")
        self.assertEqual(cfg["MoonrakerApiKey"], "0123456789abcdef")
        self.assertTrue(cfg["IsCompanion"])
        self.assertEqual(cfg["ServiceName"], "octoeverywhere")
        self.assertEqual(cfg["RepoRootFolder"], str(self.tmp / "app/latest"))
        self.assertEqual(cfg["VirtualEnvPath"], str(self.tmp / "app/latest/venv"))
        self.assertEqual(srv.requests[0]["method"], "access.get_api_key")
        self.assertNotIn("0123456789abcdef", proc.stdout + proc.stderr)

    def test_key_with_quotes_and_shell_syntax_stays_literal(self):
        marker = self.tmp / "pwned"
        key = f'a"b\\c$(touch {marker})`touch {marker}`\'; touch {marker} #'
        self._serve(result=key)
        cfg, proc = self._run()
        self.assertEqual(cfg["MoonrakerApiKey"], key)
        self.assertFalse(marker.exists())
        self.assertNotIn(key, proc.stdout + proc.stderr)

    def test_empty_answer_leaves_key_out(self):
        self._serve(result="")
        cfg, _ = self._run()
        self.assertNotIn("MoonrakerApiKey", cfg)
        self.assertTrue(cfg["IsCompanion"])

    def test_null_answer_leaves_key_out(self):
        self._serve(result=None)
        cfg, _ = self._run()
        self.assertNotIn("MoonrakerApiKey", cfg)

    def test_rpc_error_leaves_key_out_without_retrying(self):
        srv = self._serve(error={"code": -32601, "message": "Method not found"})
        cfg, proc = self._run()
        self.assertNotIn("MoonrakerApiKey", cfg)
        self.assertEqual(len(srv.requests), 1)
        self.assertLess(self.elapsed, 3)

    def test_missing_socket_times_out_and_starts_without_key(self):
        self.env["OE_KEY_TIMEOUT"] = "2"
        cfg, proc = self._run()
        self.assertNotIn("MoonrakerApiKey", cfg)
        self.assertGreaterEqual(self.elapsed, 1.5)
        self.assertLess(self.elapsed, 10)
        self.assertIn("attempt", proc.stderr)
        self.assertIn("authentication will not work", proc.stderr)

    def test_dropped_connection_is_retried(self):
        srv = self._serve(result="retried-key", drop_first=2)
        cfg, _ = self._run()
        self.assertEqual(cfg["MoonrakerApiKey"], "retried-key")
        self.assertEqual(len(srv.requests), 3)

    def test_socket_that_appears_late_is_picked_up(self):
        holder = {}

        def late():
            time.sleep(1.2)
            holder["srv"] = MockMoonraker(self.sock, result="late-key")

        t = threading.Thread(target=late)
        t.start()
        try:
            cfg, _ = self._run()
        finally:
            t.join()
            if "srv" in holder:
                holder["srv"].close()
        self.assertEqual(cfg["MoonrakerApiKey"], "late-key")


if __name__ == "__main__":
    unittest.main()
