#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for 07-mdns-hostname-alias.patch.

Applies the patch to a scratch copy of the stock `zeroconf.py` and checks:

- `[network] mdns_hostname_alias` parsing: default true, false, bad file
- the alias `_http._tcp` service: type, name, port, SRV target, addresses
- no alias for an invalid label, an empty name or the stock instance name
- the stock `service_info` is registered unchanged next to the alias
- alias is unregistered and re-registered in `_update_service`,
  `_update_properties` and `close`

Run: PYTHONDONTWRITEBYTECODE=1 python3 -B test_mdns_alias.py
"""

import asyncio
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
         / "07-mdns-hostname-alias.patch")
REF = pathlib.Path(
    "/tmp/u1-2.2.0-ref/moonraker/moonraker/components/zeroconf.py")


class FakeInfo:
    def __init__(self, type_, name, addresses=None, port=0, properties=None,
                 server=None):
        self.type = type_
        self.name = name
        self.addresses = addresses
        self.port = port
        self.properties = properties
        self.server = server


class FakeRunner:
    def __init__(self):
        self.calls = []

    async def register_services(self, infos):
        self.calls.append(("register", list(infos)))

    async def unregister_services(self, infos):
        self.calls.append(("unregister", list(infos)))


def _load(tmp: pathlib.Path):
    dst = tmp / "moonraker" / "components" / "zeroconf.py"
    dst.parent.mkdir(parents=True)
    shutil.copy(REF, dst)
    subprocess.run(
        ["patch", "-F", "0", "--no-backup-if-mismatch", "-p1",
         "-d", str(tmp), "-i", str(PATCH)],
        check=True, capture_output=True)

    zc = types.ModuleType("zeroconf")
    zc.IPVersion = types.SimpleNamespace(V4Only=4, V6Only=6)
    zc_async = types.ModuleType("zeroconf.asyncio")
    zc_async.AsyncServiceInfo = FakeInfo
    zc_async.AsyncZeroconf = object
    sys.modules["zeroconf"] = zc
    sys.modules["zeroconf.asyncio"] = zc_async
    for pkg in ("moonraker", "moonraker.components"):
        m = types.ModuleType(pkg)
        m.__path__ = []
        sys.modules[pkg] = m
    common = types.ModuleType("moonraker.common")
    common.RequestType = types.SimpleNamespace(POST=2, GET=1)
    common.TransportType = types.SimpleNamespace(HTTP=1)
    sys.modules["moonraker.common"] = common
    machine = types.ModuleType("moonraker.components.machine")
    machine.MACHINE_TYPE = "test"
    sys.modules["moonraker.components.machine"] = machine

    name = "moonraker.components.zeroconf"
    spec = importlib.util.spec_from_file_location(name, str(dst))
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "moonraker.components"
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class MdnsAliasTest(unittest.TestCase):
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
        self.mod.MDNS_ALIAS_CFG = str(self.cfg)

    def tearDown(self):
        self._cfgdir.cleanup()

    def _reg(self, mdns_name="printer", instance="SN123456"):
        reg = object.__new__(self.mod.ZeroconfRegistrar)
        reg.mdns_name = mdns_name
        reg._instance_name = instance
        reg._http_port = 80
        reg.addresses = [b"\xc0\xa8\x01\x02"]
        reg.bound_all = True
        reg.lock = asyncio.Lock()
        reg.runner = FakeRunner()
        reg.zc_service_props = {"sn": instance}
        reg.zc_service_name = f"{instance}.{self.mod.ZC_SERVICE_TYPE}"
        reg.server_name = f"{instance}.local."
        reg.service_info = FakeInfo(
            self.mod.ZC_SERVICE_TYPE, reg.zc_service_name)
        reg.alias_info = None
        reg.ssdp_server = None
        reg._sn_watcher_task = None
        return reg

    # -- config parsing ---------------------------------------------------
    def test_default_enabled_without_file(self):
        self.assertTrue(self.mod._mdns_alias_enabled())

    def test_default_enabled_without_key(self):
        self.cfg.write_text("[web]\nfrontend = fluidd\n")
        self.assertTrue(self.mod._mdns_alias_enabled())

    def test_false_disables(self):
        for val in ("false", "False", "0", "no", "off"):
            self.cfg.write_text(f"[network]\nmdns_hostname_alias = {val}\n")
            self.assertFalse(self.mod._mdns_alias_enabled(), val)

    def test_true_enables(self):
        self.cfg.write_text("[network]\nmdns_hostname_alias = true\n")
        self.assertTrue(self.mod._mdns_alias_enabled())

    def test_broken_file_keeps_default(self):
        self.cfg.write_text("no section header\n[network\n")
        self.assertTrue(self.mod._mdns_alias_enabled())
        self.cfg.write_bytes(b"[network]\nmdns_hostname_alias = \xff\xfe\n")
        self.assertTrue(self.mod._mdns_alias_enabled())

    # -- alias info -------------------------------------------------------
    def test_alias_info_fields(self):
        info = self._reg("mylab")._build_alias_info()
        self.assertEqual(info.type, "_http._tcp.local.")
        self.assertEqual(info.name, "mylab._http._tcp.local.")
        self.assertEqual(info.port, 80)
        self.assertEqual(info.server, "mylab.local.")
        self.assertEqual(info.addresses, [b"\xc0\xa8\x01\x02"])

    def test_alias_skipped_for_bad_labels(self):
        for bad in ("", "-lead", "trail-", "has.dot", "sp ace", "a" * 64,
                    "ünï"):
            self.assertIsNone(self._reg(bad)._build_alias_info(), repr(bad))

    def test_alias_accepts_boundary_labels(self):
        for ok in ("a", "a-b", "A1", "a" * 63):
            self.assertIsNotNone(self._reg(ok)._build_alias_info(), ok)

    def test_alias_skipped_when_equal_to_instance_name(self):
        self.assertIsNone(
            self._reg("sn123456", "SN123456")._build_alias_info())

    def test_alias_skipped_when_disabled(self):
        self.cfg.write_text("[network]\nmdns_hostname_alias = false\n")
        self.assertIsNone(self._reg()._build_alias_info())

    def test_stock_u1_skipped_in_stock_mode(self):
        self.assertIsNone(self._reg("U1")._build_alias_info())
        self.cfg.write_text("[network]\nhostname_mode = stock\n")
        self.assertIsNone(self._reg("U1")._build_alias_info())

    def test_stock_u1_uses_system_hostname_in_auto_and_custom_modes(self):
        orig = self.mod.socket.gethostname
        self.mod.socket.gethostname = lambda: "workshop-u1.home.lan"
        try:
            for mode in ("auto", "custom"):
                self.cfg.write_text(f"[network]\nhostname_mode = {mode}\n")
                info = self._reg("U1")._build_alias_info()
                self.assertIsNotNone(info, mode)
                self.assertEqual(info.server, "workshop-u1.local.")
                self.assertEqual(info.name, "workshop-u1._http._tcp.local.")
        finally:
            self.mod.socket.gethostname = orig

    def test_custom_mdns_name_kept_in_stock_mode(self):
        self.cfg.write_text("[network]\nhostname_mode = stock\n")
        info = self._reg("mylab")._build_alias_info()
        self.assertIsNotNone(info)
        self.assertEqual(info.server, "mylab.local.")

    # -- lifecycle --------------------------------------------------------
    def test_update_service_reregisters_alias_with_new_addresses(self):
        reg = self._reg()
        reg.alias_info = reg._build_alias_info()
        old_stock, old_alias = reg.service_info, reg.alias_info
        new = b"\x0a\x00\x00\x07"
        reg._extract_ip_addresses = lambda network: iter([new])
        asyncio.run(reg._update_service({}))
        kinds = [c[0] for c in reg.runner.calls]
        self.assertEqual(kinds, ["unregister", "register"])
        self.assertEqual(reg.runner.calls[0][1], [old_stock, old_alias])
        stock, alias = reg.runner.calls[1][1]
        self.assertIs(stock, reg.service_info)
        self.assertIsNot(alias, old_alias)
        self.assertEqual(alias.addresses, [new])
        self.assertEqual(stock.server, "SN123456.local.")

    def test_update_properties_reregisters_alias(self):
        reg = self._reg()
        reg.alias_info = reg._build_alias_info()
        asyncio.run(reg._update_properties({"link_mode": "lan"}))
        self.assertEqual([c[0] for c in reg.runner.calls],
                         ["unregister", "register"])
        self.assertEqual(len(reg.runner.calls[1][1]), 2)

    def test_update_drops_alias_when_disabled_meanwhile(self):
        reg = self._reg()
        reg.alias_info = reg._build_alias_info()
        self.cfg.write_text("[network]\nmdns_hostname_alias = false\n")
        asyncio.run(reg._update_properties({"link_mode": "lan"}))
        self.assertEqual(len(reg.runner.calls[0][1]), 2)
        self.assertEqual(len(reg.runner.calls[1][1]), 1)
        self.assertIsNone(reg.alias_info)

    def test_close_unregisters_alias(self):
        reg = self._reg()
        reg.alias_info = reg._build_alias_info()
        asyncio.run(reg.close())
        self.assertEqual(reg.runner.calls,
                         [("unregister", [reg.service_info, reg.alias_info])])


if __name__ == "__main__":
    unittest.main()
