#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for 08-guard-power-during-print.patch.

Applies the patch to a scratch copy of the stock `machine.py` and drives
`Machine._handle_machine_request` with a fake Klippy:

- `printing` and `paused` reject reboot and shutdown with 409
- `systemUpgrade.sh` and `rk_ota` in `/proc/<pid>/cmdline` reject reboot and shutdown with 409 even when Klippy is unreachable or `protect_active_print = false`
- `standby`, `complete`, `cancelled` and `error` go through to the provider
- `[web] protect_active_print = false` lets the request through
- a missing or broken config keeps the guard on
- an unreachable Klippy lets the request through

Run: PYTHONDONTWRITEBYTECODE=1 python3 -B test_power_guard.py
"""

import asyncio
import enum
import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
PATCH = (OVERLAY_DIR / "patches" / "home" / "lava" / "moonraker"
         / "08-guard-power-during-print.patch")
REF = pathlib.Path(
    "/tmp/u1-2.2.0-ref/moonraker/moonraker/components/machine.py")


class FakeServerError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


class FakeKlippyAPIs:
    def __init__(self, state="standby", fail=False):
        self.state = state
        self.fail = fail
        self.queries = 0

    async def query_objects(self, objects, default=None):
        self.queries += 1
        if self.fail:
            if default is None:
                return default
            raise FakeServerError("Klippy Disconnected", 503)
        return {"print_stats": {"state": self.state}}


class FakeProvider:
    def __init__(self):
        self.calls = []

    async def reboot(self):
        self.calls.append("reboot")

    async def shutdown(self):
        self.calls.append("shutdown")


class FakeServer:
    error = FakeServerError

    def __init__(self, kapis):
        self.kapis = kapis

    def lookup_component(self, name, default=None):
        if name == "klippy_apis":
            return self.kapis
        return default


class FakeRequest:
    def __init__(self, ep):
        self.ep = ep

    def get_endpoint(self):
        return self.ep


def _load(tmp: pathlib.Path):
    dst = tmp / "moonraker" / "components" / "machine.py"
    dst.parent.mkdir(parents=True)
    shutil.copy(REF, dst)
    subprocess.run(
        ["patch", "-F", "0", "--no-backup-if-mismatch", "-p1",
         "-d", str(tmp), "-i", str(PATCH)],
        check=True, capture_output=True)

    for pkg in ("moonraker", "moonraker.components"):
        m = types.ModuleType(pkg)
        m.__path__ = []
        sys.modules[pkg] = m
    sys.modules["distro"] = types.ModuleType("distro")
    cfgh = types.ModuleType("moonraker.confighelper")
    cfgh.FileSourceWrapper = object
    sys.modules["moonraker.confighelper"] = cfgh
    utils = types.ModuleType("moonraker.utils")
    for n in ("source_info", "cansocket", "sysfs_devs", "load_system_module",
              "open_sync_file", "write_text_sync"):
        setattr(utils, n, None)
    utils.json_wrapper = types.SimpleNamespace()
    sys.modules["moonraker.utils"] = utils
    common = types.ModuleType("moonraker.common")
    common.RequestType = enum.IntFlag("RequestType", {"GET": 1, "POST": 2})
    common.KlippyState = enum.Enum("KlippyState", "READY")
    sys.modules["moonraker.common"] = common

    name = "moonraker.components.machine"
    spec = importlib.util.spec_from_file_location(name, str(dst))
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "moonraker.components"
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class PowerGuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not REF.is_file():
            raise unittest.SkipTest(f"{REF} missing")
        cls._tmp = tempfile.TemporaryDirectory()
        cls.mod = _load(pathlib.Path(cls._tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self._cfgdir = tempfile.TemporaryDirectory()
        self.cfg = pathlib.Path(self._cfgdir.name) / "extended2.cfg"
        self.mod.EXTENDED_CFG_PATH = str(self.cfg)
        self._procdir = tempfile.TemporaryDirectory()
        self.proc = pathlib.Path(self._procdir.name)
        self.mod.PROC_ROOT = str(self.proc)

    def tearDown(self):
        self._procdir.cleanup()
        self._cfgdir.cleanup()

    def _write_proc(self, pid, cmdline_bytes):
        d = self.proc / str(pid)
        d.mkdir(exist_ok=True)
        (d / "cmdline").write_bytes(cmdline_bytes)

    def _machine(self, kapis):
        m = object.__new__(self.mod.Machine)
        m.server = FakeServer(kapis)
        m.inside_container = False
        m.sys_provider = FakeProvider()
        return m

    def _call(self, state="standby", ep="/machine/reboot", fail=False):
        kapis = FakeKlippyAPIs(state, fail)
        m = self._machine(kapis)
        try:
            ret = asyncio.run(m._handle_machine_request(FakeRequest(ep)))
        except FakeServerError as e:
            return e, m.sys_provider.calls
        return ret, m.sys_provider.calls

    def test_active_states_are_rejected_with_409(self):
        for ep, call in (("/machine/reboot", "reboot"),
                         ("/machine/shutdown", "shutdown")):
            for state in ("printing", "paused"):
                err, calls = self._call(state, ep)
                self.assertIsInstance(err, FakeServerError, (ep, state))
                self.assertEqual(err.status_code, 409)
                self.assertIn("print is active", str(err))
                self.assertEqual(calls, [])

    def test_idle_states_go_through(self):
        for state in ("standby", "complete", "cancelled", "error"):
            ret, calls = self._call(state, "/machine/reboot")
            self.assertEqual(ret, "ok", state)
            self.assertEqual(calls, ["reboot"])
        ret, calls = self._call("standby", "/machine/shutdown")
        self.assertEqual(calls, ["shutdown"])

    def test_guard_can_be_disabled(self):
        for val in ("false", "0", "no", "off"):
            self.cfg.write_text(f"[web]\nprotect_active_print = {val}\n")
            ret, calls = self._call("printing")
            self.assertEqual((ret, calls), ("ok", ["reboot"]), val)

    def test_guard_on_with_explicit_true_and_missing_key(self):
        self.cfg.write_text("[web]\nprotect_active_print = true\n")
        self.assertEqual(self._call("printing")[0].status_code, 409)
        self.cfg.write_text("[web]\nfrontend = fluidd\n")
        self.assertEqual(self._call("paused")[0].status_code, 409)

    def test_broken_config_keeps_guard_on(self):
        self.cfg.write_text("[web\nprotect_active_print = false\n")
        self.assertEqual(self._call("printing")[0].status_code, 409)
        self.cfg.write_bytes(b"[web]\nprotect_active_print = \xff\n")
        self.assertEqual(self._call("printing")[0].status_code, 409)

    def test_missing_config_keeps_guard_on(self):
        self.assertEqual(self._call("printing")[0].status_code, 409)

    def test_unreachable_klippy_lets_request_through(self):
        ret, calls = self._call(fail=True)
        self.assertEqual((ret, calls), ("ok", ["reboot"]))

    def test_disabled_guard_does_not_query_klippy(self):
        self.cfg.write_text("[web]\nprotect_active_print = false\n")
        kapis = FakeKlippyAPIs("printing")
        m = self._machine(kapis)
        asyncio.run(m._handle_machine_request(FakeRequest("/machine/reboot")))
        self.assertEqual(kapis.queries, 0)

    def test_upgrade_process_rejects_even_without_klippy_or_guard(self):
        self.cfg.write_text("[web]\nprotect_active_print = false\n")
        cases = (
            b"/home/lava/bin/systemUpgrade.sh\x00upgrade\x00",
            b"/bin/bash\x00/home/lava/bin/systemUpgrade.sh\x00upgrade\x00",
            b"/usr/bin/rk_ota\x00--misc=update\x00",
        )
        for cmdline in cases:
            self._write_proc(1234, cmdline)
            for ep in ("/machine/reboot", "/machine/shutdown"):
                err, calls = self._call(state="standby", ep=ep, fail=True)
                self.assertIsInstance(err, FakeServerError, (cmdline, ep))
                self.assertEqual(err.status_code, 409)
                self.assertIn("firmware upgrade", str(err))
                self.assertEqual(calls, [])

    def test_non_upgrade_proc_entries_let_request_through(self):
        self._write_proc(100, b"/usr/bin/python3\x00/home/lava/moonraker.py\x00")
        self._write_proc(101, b"/bin/grep\x00systemUpgrade.sh\x00")
        (self.proc / "not-a-pid").mkdir()
        ret, calls = self._call(state="standby", ep="/machine/reboot")
        self.assertEqual((ret, calls), ("ok", ["reboot"]))


if __name__ == "__main__":
    unittest.main()
