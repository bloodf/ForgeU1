#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated unit tests for 03-fix-klippy-ready-state.patch.

Verifies that KlippyConnection.state reports KlippyState.READY while
server:klippy_ready listeners run, reverts to KlippyState.STARTUP if a ready
listener fails, and keeps _klippy_initializing True until ready listeners
return.
"""

import asyncio
import enum
import importlib.util
import json
import os
import pathlib
import re
import sys
import tempfile
import types
import unittest


OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
PATCH_DIR = OVERLAY_DIR / "patches" / "home" / "lava" / "moonraker"
READY_PATCH = PATCH_DIR / "03-fix-klippy-ready-state.patch"
REF_KC = pathlib.Path(
    "/tmp/u1-2.2.0-ref/moonraker/moonraker/components/klippy_connection.py"
)


class _FakeKlippyState(enum.Enum):
    DISCONNECTED = "disconnected"
    STARTUP = "startup"
    READY = "ready"
    ERROR = "error"
    SHUTDOWN = "shutdown"

    def __init__(self, value: str) -> None:
        self._msg = value

    @property
    def message(self) -> str:
        return self._msg

    def set_message(self, msg: str) -> None:
        self._msg = msg

    @classmethod
    def from_string(cls, val: str, msg: str = "") -> "_FakeKlippyState":
        member = cls[val.upper()]
        member.set_message(msg)
        return member


class _FakeServerError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def _apply_unified_patch(src_text: str, patch_text: str) -> str:
    """Apply a single-file unified diff with zero fuzz (stdlib fallback)."""
    src_lines = src_text.splitlines(keepends=True)
    hunk_re = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
    lines = patch_text.splitlines(keepends=True)
    idx = 0
    offset = 0
    while idx < len(lines):
        m = hunk_re.match(lines[idx])
        if not m:
            idx += 1
            continue
        old_start = int(m.group(1)) - 1 + offset
        old_count = int(m.group(2) or "1")
        idx += 1
        old_chunk = []
        new_chunk = []
        while idx < len(lines) and not lines[idx].startswith("@@ "):
            hline = lines[idx]
            if hline.startswith("--- ") or hline.startswith("+++ "):
                break
            prefix = hline[0]
            body = hline[1:]
            if prefix == " ":
                old_chunk.append(body)
                new_chunk.append(body)
            elif prefix == "-":
                old_chunk.append(body)
            elif prefix == "+":
                new_chunk.append(body)
            else:
                raise ValueError(f"Unexpected diff line: {hline!r}")
            idx += 1
        if len(old_chunk) != old_count:
            raise ValueError(
                f"Hunk old line count mismatch: expected {old_count}, "
                f"got {len(old_chunk)}"
            )
        # Match at old_start or find exact match when an earlier patch shifted lines.
        pos = old_start
        if src_lines[pos:pos + old_count] != old_chunk:
            found = -1
            for cand in range(len(src_lines) - old_count + 1):
                if src_lines[cand:cand + old_count] == old_chunk:
                    if found != -1:
                        raise ValueError("Ambiguous hunk context")
                    found = cand
            if found == -1:
                raise ValueError(f"Hunk failed to apply cleanly around line {old_start + 1}")
            pos = found
        src_lines[pos:pos + old_count] = new_chunk
        offset += len(new_chunk) - old_count
    return "".join(src_lines)


def _install_moonraker_stubs() -> None:
    for pkg_name in ("moonraker", "moonraker.components"):
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = []
        sys.modules[pkg_name] = pkg

    utils_mod = types.ModuleType("moonraker.utils")
    utils_mod.ServerError = _FakeServerError
    utils_mod.get_unix_peer_credentials = lambda writer, name="": {}
    jsonw = types.SimpleNamespace(loads=json.loads, dumps=json.dumps)
    utils_mod.json_wrapper = jsonw
    sys.modules["moonraker.utils"] = utils_mod

    common_mod = types.ModuleType("moonraker.common")
    common_mod.KlippyState = _FakeKlippyState
    common_mod.RequestType = enum.IntFlag(
        "RequestType", {"GET": 1, "POST": 2, "DELETE": 4}
    )
    sys.modules["moonraker.common"] = common_mod


def _load_klippy_connection_module(kc_path: pathlib.Path):
    _install_moonraker_stubs()
    mod_name = "moonraker.components.klippy_connection"
    spec = importlib.util.spec_from_file_location(mod_name, str(kc_path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


class _FakeKlippyAPIs:
    def __init__(self, state: str = "ready", state_message: str = "Printer is ready") -> None:
        self.state = state
        self.state_message = state_message

    async def get_klippy_info(self, send_id: bool = False):
        return {
            "software_version": "v2.2.0-test",
            "state": self.state,
            "state_message": self.state_message,
        }

    async def list_endpoints(self):
        return {"endpoints": []}

    async def subscribe_objects(self, objs):
        return {}

    async def subscribe_gcode_output(self):
        return {}

    async def get_object_list(self):
        return ["virtual_sdcard", "display_status", "pause_resume"]

    async def query_objects(self, objs):
        return {"configfile": {"config": {}}}

    async def register_method(self, method: str):
        return {}


class _FakeServer:
    def __init__(self, apis: _FakeKlippyAPIs, on_ready=None) -> None:
        self._apis = apis
        self._on_ready = on_ready
        self.events = []

    def get_event_loop(self):
        return None

    def is_running(self) -> bool:
        return False

    def add_log_rollover_item(self, name: str, item: str) -> None:
        pass

    def register_endpoint(self, *args, **kwargs) -> None:
        pass

    def lookup_component(self, name: str, default=None):
        if name == "klippy_apis":
            return self._apis
        return default

    def send_event(self, event: str, *args):
        self.events.append(event)

        async def _coro():
            if event == "server:klippy_ready" and self._on_ready is not None:
                res = self._on_ready()
                if asyncio.iscoroutine(res):
                    await res

        return _coro()


class _FakeConfig:
    def __init__(self, server: _FakeServer) -> None:
        self._server = server

    def get_server(self) -> _FakeServer:
        return self._server

    def getpath(self, key: str, default: pathlib.Path) -> pathlib.Path:
        return default


def _build_harness(mod, klippy_state: str = "ready", on_ready=None):
    apis = _FakeKlippyAPIs(state=klippy_state)
    server = _FakeServer(apis=apis, on_ready=on_ready)
    conn = mod.KlippyConnection(_FakeConfig(server))
    # Simulate an open UDS connection mid-initialization, matching
    # _init_klippy_connection right before calling _check_ready().
    conn.writer = object()
    conn._klippy_identified = False
    conn._klippy_started = False
    conn._klippy_initializing = True
    conn._startup_begin_time = 0.0
    conn._startup_event_sent = False
    conn._state = mod.KlippyState.STARTUP
    conn._save_path_info = lambda: None
    return conn, server, apis


class KlippyReadyStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = None
        if len(sys.argv) >= 2 and os.path.isfile(sys.argv[1]):
            cls.patched_path = pathlib.Path(sys.argv[1])
            cls.unpatched_path = REF_KC if REF_KC.is_file() else None
            return

        if not REF_KC.is_file():
            raise unittest.SkipTest(f"Reference file not found: {REF_KC}")

        cls._tmpdir = tempfile.TemporaryDirectory(prefix="kc-ready-test-")
        raw = REF_KC.read_text(encoding="utf-8")
        for patch_file in sorted(PATCH_DIR.glob("*.patch")):
            ptext = patch_file.read_text(encoding="utf-8")
            if "moonraker/components/klippy_connection.py" in ptext:
                raw = _apply_unified_patch(raw, ptext)
        cls.patched_path = pathlib.Path(cls._tmpdir.name) / "klippy_connection.py"
        cls.patched_path.write_text(raw, encoding="utf-8")
        cls.unpatched_path = REF_KC

    @classmethod
    def tearDownClass(cls) -> None:
        if cls._tmpdir is not None:
            cls._tmpdir.cleanup()

    def test_state_is_ready_during_klippy_ready_event(self) -> None:
        mod = _load_klippy_connection_module(self.patched_path)
        observed = {}

        conn_holder = {}

        async def on_ready():
            c = conn_holder["conn"]
            observed["state_during_ready"] = c.state
            observed["started_during_ready"] = c._klippy_started
            observed["initializing_during_ready"] = c._klippy_initializing

        conn, _, _ = _build_harness(mod, klippy_state="ready", on_ready=on_ready)
        conn_holder["conn"] = conn
        self.assertEqual(conn.state, mod.KlippyState.STARTUP)

        asyncio.run(conn._check_ready())

        self.assertEqual(observed.get("state_during_ready"), mod.KlippyState.READY)
        self.assertTrue(observed.get("started_during_ready"))
        self.assertTrue(observed.get("initializing_during_ready"))
        self.assertEqual(conn.state, mod.KlippyState.READY)
        self.assertTrue(conn._klippy_started)
        self.assertFalse(conn._klippy_initializing)

    def test_state_reverts_to_startup_when_ready_listener_raises(self) -> None:
        mod = _load_klippy_connection_module(self.patched_path)
        observed = {}
        conn_holder = {}

        async def failing_ready():
            c = conn_holder["conn"]
            observed["state_before_error"] = c.state
            raise RuntimeError("ready listener failed")

        conn, _, _ = _build_harness(mod, klippy_state="ready", on_ready=failing_ready)
        conn_holder["conn"] = conn

        with self.assertRaises(mod.ServerError):
            asyncio.run(conn._check_ready())

        self.assertEqual(observed.get("state_before_error"), mod.KlippyState.READY)
        self.assertFalse(conn._klippy_started)
        self.assertTrue(conn._klippy_initializing)
        self.assertEqual(conn.state, mod.KlippyState.STARTUP)

    def test_non_ready_terminal_state_still_completes_startup(self) -> None:
        mod = _load_klippy_connection_module(self.patched_path)
        conn, server, _ = _build_harness(mod, klippy_state="error")

        asyncio.run(conn._check_ready())

        self.assertNotIn("server:klippy_ready", server.events)
        self.assertTrue(conn._klippy_started)
        self.assertFalse(conn._klippy_initializing)
        self.assertEqual(conn.state, mod.KlippyState.ERROR)

    def test_negative_control_unpatched_reports_startup_during_ready(self) -> None:
        if self.unpatched_path is None:
            self.skipTest("Unpatched reference file unavailable")
        mod = _load_klippy_connection_module(self.unpatched_path)
        observed = {}
        conn_holder = {}

        async def on_ready():
            observed["state"] = conn_holder["conn"].state

        conn, _, _ = _build_harness(mod, klippy_state="ready", on_ready=on_ready)
        conn_holder["conn"] = conn
        asyncio.run(conn._check_ready())

        self.assertEqual(observed.get("state"), mod.KlippyState.STARTUP)


if __name__ == "__main__":
    ut_argv = [sys.argv[0]] + [a for a in sys.argv[1:] if a.startswith("-")]
    unittest.main(argv=ut_argv)
