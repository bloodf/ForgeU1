#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for the OctoEverywhere package and Moonraker API key lookup.

Set OE_TEST_ZIP to the pinned 5.5.2 archive to exercise upstream startup
and validation with only the host replaced. The socket tests also run offline.
"""

import configparser
import hashlib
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
import zipfile

OVERLAY = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = OVERLAY / "root/usr/local/sbin/octoeverywhered"
PACKAGE = OVERLAY / "root/usr/local/share/extended-pkg/octoeverywhere"
EXTENDED_PKG = OVERLAY.parent / "01-system-utils/root/usr/local/bin/extended-pkg"


RELEASE_SHA256 = "e9a7250d63ec4c22ad59c2624919b04cd6f221d5a275a052b5a12da60115ddcb"
RELEASE_ZIP = os.environ.get("OE_TEST_ZIP")
CONFIG_TOOL = OVERLAY.parent / "02-firmware-config/root/usr/local/bin/extended-config.py"


class OctoEverywherePackageTest(unittest.TestCase):
    def test_manifest_pins_release_zip(self):
        builder = runpy.run_path(str(OVERLAY.parents[2] / "scripts/build_apps_manifest.py"))
        pkg = builder["parse_pkg_definition"](PACKAGE)
        self.assertEqual(pkg["version"], "5.5.2")
        self.assertEqual(pkg["url"], "https://github.com/QuinnDamerell/"
                         f"OctoPrint-OctoEverywhere/archive/refs/tags/{pkg['version']}.zip")
        self.assertEqual(pkg["sha256"], RELEASE_SHA256)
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
        latest = app / "latest"
        (latest / "venv/bin/python3").symlink_to(sys.executable)
        self.capture = self.tmp / "host.json"
        self.conf = self.tmp / "config/octoeverywhere.conf"
        self.logs = self.tmp / "logs"
        self.logs.mkdir()
        (latest / "linux_host").mkdir()
        (latest / "moonraker_octoeverywhere").mkdir()
        (latest / "linux_host/startup.py").write_text("""
import base64, json
class Startup:
    def GetJsonFromArgs(self, argv):
        raw = base64.urlsafe_b64decode(argv[1]).decode()
        return raw, json.loads(raw)
""")
        (latest / "moonraker_octoeverywhere/__main__.py").write_text("""
import json, os, sys
from linux_host.startup import Startup
raw, settings = Startup().GetJsonFromArgs(sys.argv)
assert "MoonrakerApiKey" not in json.loads(raw)
assert "MoonrakerApiKey" not in Startup().GetJsonFromArgs(sys.argv)[1]
with open(os.environ["OE_TEST_CAPTURE"], "w") as out:
    json.dump(settings, out)
""")
        self.sock = str(self.tmp / "m.sock")
        self.env = dict(
            os.environ,
            OE_APP_DIR=str(app),
            OE_STATE_DIR=str(self.tmp / "state"),
            OE_EXTENDED_CONFIG=str(CONFIG_TOOL),
            OE_CONF=str(self.conf),
            OE_LOG_DIR=str(self.logs),
            PYTHONDONTWRITEBYTECODE="1",
            OE_MOONRAKER_SOCK=self.sock,
            OE_KEY_TIMEOUT="4",
            OE_KEY_RETRY="0.5",
            OE_TEST_CAPTURE=str(self.capture),
        )

    def _launch(self):
        t0 = time.monotonic()
        proc = subprocess.run(["bash", str(SCRIPT)], env=self.env,
                              capture_output=True, text=True, timeout=30)
        self.elapsed = time.monotonic() - t0
        return proc

    def _run(self):
        proc = self._launch()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(self.capture.read_text()), proc

    def _serve(self, **kw):
        srv = MockMoonraker(self.sock, **kw)
        self.addCleanup(srv.close)
        return srv

    def test_key_is_forwarded(self):
        srv = self._serve(result="0123456789abcdef")
        cfg, proc = self._run()
        self.assertEqual(stat.S_IMODE(self.conf.stat().st_mode), 0o600)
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

    def test_restart_keeps_existing_settings(self):
        self._serve(result="")
        self._run()
        with self.conf.open("a") as out:
            out.write("\n[other]\nvalue = keep\n")
        before = self.conf.read_bytes(), self.conf.stat().st_mtime_ns
        self._run()
        self.assertEqual(before, (self.conf.read_bytes(), self.conf.stat().st_mtime_ns))

    def test_config_directory_creation_failure_stops_startup(self):
        self.conf.parent.touch()
        srv = self._serve(result="")
        self.assertNotEqual(self._launch().returncode, 0)
        self.assertFalse(self.capture.exists())
        self.assertFalse(srv.requests)

    def test_symlink_stops_startup(self):
        self.conf.parent.mkdir()
        target = self.tmp / "target"
        target.write_text("untouched")
        self.conf.symlink_to(target)
        srv = self._serve(result="")
        self.assertNotEqual(self._launch().returncode, 0)
        self.assertEqual(target.read_text(), "untouched")
        self.assertFalse(self.capture.exists())
        self.assertFalse(srv.requests)

    def test_failed_companion_write_stops_startup(self):
        srv = self._serve(result="")
        tool = self.tmp / "fail-write"
        self.env["OE_EXTENDED_CONFIG"] = str(tool)
        for field in ("ip_or_hostname", "port"):
            with self.subTest(field=field):
                tool.write_text(f'#!/bin/sh\n[ "$1:$4" != "add:{field}" ] || exit 1\n'
                                f'exec "{CONFIG_TOOL}" "$@"\n')
                tool.chmod(0o755)
                self.assertNotEqual(self._launch().returncode, 0)
                self.assertFalse(self.capture.exists())
                self.assertFalse(srv.requests)

    @unittest.skipUnless(RELEASE_ZIP, "set OE_TEST_ZIP to the 5.5.2 release archive")
    def test_release_startup_and_validation_logs(self):
        self.assertEqual(hashlib.sha256(pathlib.Path(RELEASE_ZIP).read_bytes()).hexdigest(),
                         RELEASE_SHA256)
        latest = self.tmp / "app/latest"
        with zipfile.ZipFile(RELEASE_ZIP) as archive:
            for name in ("linux_host/startup.py", "moonraker_octoeverywhere/__main__.py",
                         "linux_host/__init__.py", "moonraker_octoeverywhere/__init__.py"):
                (latest / name).write_bytes(archive.read("OctoPrint-OctoEverywhere-5.5.2/" + name))
        (latest / "moonraker_octoeverywhere/moonrakerhost.py").write_text("""
import configparser, json, os, sys

class MoonrakerHost:
    def __init__(self, folder, *args):
        conf = configparser.ConfigParser()
        conf.read(os.path.join(folder, "octoeverywhere.conf"))
        assert conf["companion"]["ip_or_hostname"] == "localhost"
        assert conf["companion"]["port"] == "7125"

    def RunBlocking(self, *args):
        with open(os.environ["OE_TEST_CAPTURE"], "w") as out:
            json.dump(args[7], out)
        sys.exit(0)
""")
        # Check the interpreter arguments and environment without recording unrelated secrets.
        (latest / "sitecustomize.py").write_text("""
import atexit, base64, os, sys

initial = tuple(sys.argv), os.environ.copy()

@atexit.register
def check():
    if "oe-secret" in repr((initial, sys.argv, os.environ.copy())):
        print("secret exposed")
    if len(sys.argv) == 2:
        raw = base64.urlsafe_b64decode(sys.argv[1]).decode()
        if "MoonrakerApiKey" in raw or "oe-secret" in raw:
            print("secret exposed")
        print("checked startup arguments")
""")
        key = r"""oe-secret"\$(false)`false`';#"""
        srv = self._serve(result=key)
        for attempt, valid in enumerate((True, False), 1):
            with self.subTest(valid=valid):
                if not valid:
                    self.logs.rmdir()
                proc = self._launch()
                self.assertEqual(len(srv.requests), attempt)
                logs = proc.stdout + proc.stderr
                self.assertIn("checked startup arguments", proc.stdout)
                self.assertIn("Loading Service Config:", proc.stdout)
                self.assertNotIn("oe-secret", logs)
                self.assertNotIn("secret exposed", logs)
                self.assertNotIn("MoonrakerApiKey", logs)
                if valid:
                    self.assertEqual(proc.returncode, 0, logs)
                    self.assertEqual(json.loads(self.capture.read_text()), key)
                    self.capture.unlink()
                else:
                    self.assertEqual(proc.returncode, 1)
                    self.assertIn("LogFolder is a path", proc.stderr)
                    self.assertIn("Config: {", proc.stderr)
                    self.assertFalse(self.capture.exists())

    def test_key_with_quotes_and_shell_syntax_stays_literal(self):
        marker = self.tmp / "pwned"
        key = f'a"b\\c$(touch {marker})`touch {marker}`\'; touch {marker} #'
        self._serve(result=key)
        cfg, proc = self._run()
        self.assertEqual(cfg["MoonrakerApiKey"], key)
        self.assertFalse(marker.exists())
        self.assertNotIn(key, proc.stdout + proc.stderr)

    def test_key_preserves_whitespace(self):
        key = "  leading\nmultiline  "
        self._serve(result=key)
        cfg, proc = self._run()
        self.assertEqual(cfg["MoonrakerApiKey"], key)
        self.assertNotIn(key, proc.stdout + proc.stderr)
        self.assertNotIn("multiline", proc.stdout + proc.stderr)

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
        self.assertIn("Moonraker returned no API key", proc.stderr)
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
