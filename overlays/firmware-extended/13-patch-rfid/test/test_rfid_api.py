#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for Moonraker's `rfid_api` component."""

import asyncio
import importlib.util
import pathlib
import sys
import types
import unittest

OVERLAY = pathlib.Path(__file__).resolve().parents[1]
MOD_PATH = OVERLAY / "root/home/lava/moonraker/moonraker/components/rfid_api.py"


def load_rfid_api():
    pkg = types.ModuleType("moonraker_rfid_test")
    pkg.__path__ = []
    common = types.ModuleType("moonraker_rfid_test.common")

    class RequestType:
        GET = "GET"
        POST = "POST"

    common.RequestType = RequestType
    comp_pkg = types.ModuleType("moonraker_rfid_test.components")
    comp_pkg.__path__ = [str(MOD_PATH.parent)]
    sys.modules["moonraker_rfid_test"] = pkg
    sys.modules["moonraker_rfid_test.common"] = common
    sys.modules["moonraker_rfid_test.components"] = comp_pkg
    spec = importlib.util.spec_from_file_location("moonraker_rfid_test.components.rfid_api", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rfid_api = load_rfid_api()


class FakeError(Exception):
    pass


class FakeRequest:
    def __init__(self, args=None):
        self.args = dict(args or {})

    def get_int(self, key, default=None):
        return int(self.args[key]) if key in self.args else default

    def get_str(self, key, default=""):
        return str(self.args[key]) if key in self.args else default

    def get(self, key, default=None):
        return self.args.get(key, default)


class FakeKlippyConn:
    def __init__(self, connected=True):
        self._connected = connected

    def is_connected(self):
        return self._connected


class FakeKlippyApis:
    def __init__(self):
        self.calls = []
        self.responses = {}
        self.objects = {
            "filament_detect": {"info": [{"CARD_UID": [0x04, 0xAA, 0xBB], "CARD_TYPE": "NTAG215"}]},
            "print_task_config": {
                "filament_vendor": ["Snapmaker"],
                "filament_type": ["PLA"],
                "filament_sub_type": ["Basic"],
                "filament_color_rgba": ["FF0000FF"],
                "filament_spool_id": [7],
            },
        }

    async def _send_klippy_request(self, method, args):
        self.calls.append((method, args))
        resp = self.responses.get(method)
        if isinstance(resp, Exception):
            raise resp
        return resp

    async def query_objects(self, objects):
        return self.objects


class FakeServer:
    error = FakeError

    def __init__(self, apis, conn):
        self.apis = apis
        self.conn = conn
        self.endpoints = {}

    def lookup_component(self, name, default=None):
        if name == "klippy_apis":
            return self.apis
        if name == "klippy_connection":
            return self.conn
        return default

    def register_endpoint(self, path, method, handler):
        self.endpoints[(path, method)] = handler


class FakeConfig:
    def __init__(self, server):
        self._server = server

    def get_server(self):
        return self._server


class RfidApiTest(unittest.TestCase):
    def make(self, connected=True):
        apis = FakeKlippyApis()
        conn = FakeKlippyConn(connected)
        server = FakeServer(apis, conn)
        comp = rfid_api.load_component(FakeConfig(server))
        return comp, apis, conn, server

    def test_peek_write_cancel_status(self):
        comp, apis, _, server = self.make()
        apis.responses["filament_tag_writer/peek"] = {
            "channel": 1, "state": "idle", "uid": "04AABB", "chip": "NTAG215",
            "writable": True, "free_bytes": 496, "current_openspool": None,
            "error_code": None, "message": "ok",
        }
        res = asyncio.run(server.endpoints[("/server/rfid/peek", "POST")](FakeRequest({"channel": 1})))
        self.assertTrue(res["writer_enabled"])
        self.assertEqual(res["chip"], "NTAG215")
        self.assertEqual(apis.calls[-1], ("filament_tag_writer/peek", {"channel": 1}))

        apis.responses["filament_tag_writer/write"] = {
            "channel": 1, "state": "writing", "uid": "04AABB", "chip": "NTAG215",
            "writable": True, "free_bytes": 400, "current_openspool": None,
            "error_code": None, "message": "writing",
        }
        wres = asyncio.run(server.endpoints[("/server/rfid/write", "POST")](FakeRequest({
            "channel": 1, "uid": "04AABB", "type": "PLA", "color_hex": "FF0000", "brand": "Test",
        })))
        self.assertEqual(wres["state"], "writing")
        self.assertEqual(apis.calls[-1][1]["brand"], "Test")

        apis.responses["filament_tag_writer/status"] = {
            "channel": 1, "state": "idle", "uid": "04AABB", "chip": "NTAG215",
            "writable": True, "free_bytes": 400, "current_openspool": None,
            "error_code": None, "message": "",
        }
        sres = asyncio.run(server.endpoints[("/server/rfid/status", "GET")](FakeRequest()))
        self.assertEqual(len(sres["channels"]), 4)
        self.assertEqual(sres["channels"][0]["uid"], "04AABB")
        self.assertEqual(sres["channels"][0]["spool_id"], 7)

        apis.responses["filament_tag_writer/cancel"] = {"channel": -1, "state": "idle", "error_code": None, "message": "none"}
        cres = asyncio.run(server.endpoints[("/server/rfid/cancel", "POST")](FakeRequest()))
        self.assertEqual(cres["message"], "none")

    def test_disabled_writer_and_offline_and_bad_channel(self):
        comp, apis, conn, server = self.make()
        apis.responses["filament_tag_writer/status"] = RuntimeError("Unknown endpoint")
        sres = asyncio.run(server.endpoints[("/server/rfid/status", "GET")](FakeRequest()))
        self.assertFalse(sres["writer_enabled"])
        self.assertEqual(sres["error_code"], "writer_disabled")

        # Klipper's `webhooks.py` error when `[filament_tag_writer]` is not loaded
        apis.responses["filament_tag_writer/peek"] = RuntimeError(
            "webhooks: No registered callback for path 'filament_tag_writer/peek'")
        pres = asyncio.run(server.endpoints[("/server/rfid/peek", "POST")](FakeRequest({"channel": 2})))
        self.assertIs(pres["writer_enabled"], False)
        self.assertEqual(pres["state"], "disabled")
        self.assertEqual(pres["error_code"], "writer_disabled")
        self.assertEqual(pres["channel"], 2)

        apis.responses["filament_tag_writer/status"] = RuntimeError("Tag UID missing in request")
        eres = asyncio.run(server.endpoints[("/server/rfid/status", "GET")](FakeRequest()))
        self.assertTrue(eres["writer_enabled"])
        self.assertEqual(eres["error_code"], "klippy_error")

        conn._connected = False
        ores = asyncio.run(server.endpoints[("/server/rfid/peek", "POST")](FakeRequest({"channel": 0})))
        self.assertEqual(ores["error_code"], "klippy_offline")

        with self.assertRaises(FakeError):
            asyncio.run(server.endpoints[("/server/rfid/peek", "POST")](FakeRequest({"channel": 4})))


if __name__ == "__main__":
    unittest.main(verbosity=2)
