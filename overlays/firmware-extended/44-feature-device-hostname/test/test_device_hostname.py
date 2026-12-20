#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
# SPDX-FileCopyrightText: Copyright (c) 2026 @Alex Tacescu

"""Isolated tests for `device-hostname` and `S39device-hostname`."""

import configparser
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(OVERLAY_DIR)))
SCRIPT = os.path.join(OVERLAY_DIR, "root/usr/local/sbin/device-hostname")
INIT_SCRIPT = os.path.join(OVERLAY_DIR, "root/etc/init.d/S39device-hostname")
EXTENDED_CONFIG_PY = os.path.join(
    REPO_ROOT, "overlays/firmware-extended/02-firmware-config/root/usr/local/bin/extended-config.py"
)


class DeviceHostnameTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="test-device-hostname-")
        self.bin_dir = os.path.join(self.tmpdir, "bin")
        self.run_dir = os.path.join(self.tmpdir, "run")
        self.etc_dir = os.path.join(self.tmpdir, "etc")
        self.domain_dir = os.path.join(self.run_dir, "dhcp-domain")
        self.dhcpcd_pid_dir = os.path.join(self.run_dir, "dhcpcd")
        os.makedirs(self.bin_dir)
        os.makedirs(self.domain_dir)
        os.makedirs(self.dhcpcd_pid_dir)
        os.makedirs(self.etc_dir)

        self.hostname_state = os.path.join(self.tmpdir, "current_hostname")
        with open(self.hostname_state, "w", encoding="utf-8") as f:
            f.write("U1\n")

        self.etc_hostname = os.path.join(self.etc_dir, "hostname")
        with open(self.etc_hostname, "w", encoding="utf-8") as f:
            f.write("U1\n")

        self.etc_hosts = os.path.join(self.etc_dir, "hosts")
        with open(self.etc_hosts, "w", encoding="utf-8") as f:
            f.write("127.0.0.1\tlocalhost\n127.0.1.1\tU1\n")

        self.product_info = os.path.join(self.tmpdir, "product_info.json")
        with open(self.product_info, "w", encoding="utf-8") as f:
            json.dump({"device_name": "Workshop U1"}, f)

        self.extended_cfg = os.path.join(self.tmpdir, "extended2.cfg")
        with open(self.extended_cfg, "w", encoding="utf-8") as f:
            f.write("[network]\n# hostname_mode: stock\n")

        self.mode_cache = os.path.join(self.run_dir, "device-hostname.mode")
        self.custom_cache = os.path.join(self.run_dir, "device-hostname.custom")
        self.dhcp_log = os.path.join(self.tmpdir, "dhcpcd.log")
        self.watcher_log = os.path.join(self.tmpdir, "watcher.log")

        # Fake `hostname` binary backed by a temp file.
        self._write_exec(
            os.path.join(self.bin_dir, "hostname"),
            "#!/bin/sh\n"
            f'if [ $# -eq 0 ]; then cat {shlex.quote(self.hostname_state)}; '
            f'else printf "%s\\n" "$1" > {shlex.quote(self.hostname_state)}; fi\n',
        )

        # Fake `dhcpcd` binary recording renewal calls.
        self._write_exec(
            os.path.join(self.bin_dir, "dhcpcd"),
            "#!/bin/sh\n"
            f'printf "%s\\n" "$*" >> {shlex.quote(self.dhcp_log)}\n',
        )

        # Fake `logger` no-op.
        self._write_exec(os.path.join(self.bin_dir, "logger"), "#!/bin/sh\nexit 0\n")

        # Wrapper for `extended-config.py` using the active Python without bytecode.
        self.config_wrapper = os.path.join(self.tmpdir, "extended-config-wrapper.sh")
        self._write_exec(
            self.config_wrapper,
            "#!/bin/sh\n"
            f"exec {shlex.quote(sys.executable)} -B {shlex.quote(EXTENDED_CONFIG_PY)} \"$@\"\n",
        )

        # Fake init script recording watcher start/stop invocations.
        self.fake_init = os.path.join(self.tmpdir, "fake-init.sh")
        self._write_exec(
            self.fake_init,
            "#!/bin/sh\n"
            f'printf "%s\\n" "$1" >> {shlex.quote(self.watcher_log)}\n',
        )

        # Create a live PID file for wlan0 (using our own PID so `kill -0` succeeds).
        with open(os.path.join(self.dhcpcd_pid_dir, "wlan0.pid"), "w", encoding="utf-8") as f:
            f.write(f"{os.getpid()}\n")

    def tearDown(self):
        for p in (self.etc_hostname, self.etc_hosts):
            if os.path.exists(p):
                os.chmod(p, 0o644)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write_exec(self, path, content):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        os.chmod(path, 0o755)

    def _env(self, extra=None):
        env = os.environ.copy()
        env.update(
            {
                "PYTHONDONTWRITEBYTECODE": "1",
                "DEVICE_HOSTNAME_BIN_DIR": self.bin_dir,
                "DEVICE_HOSTNAME_PRODUCT_INFO": self.product_info,
                "DEVICE_HOSTNAME_EXTENDED_CFG": self.extended_cfg,
                "DEVICE_HOSTNAME_EXTENDED_CONFIG_BIN": self.config_wrapper,
                "DEVICE_HOSTNAME_DOMAIN_DIR": self.domain_dir,
                "DEVICE_HOSTNAME_DHCPCD_PID_DIR": self.dhcpcd_pid_dir,
                "DEVICE_HOSTNAME_ETC_HOSTNAME": self.etc_hostname,
                "DEVICE_HOSTNAME_ETC_HOSTS": self.etc_hosts,
                "DEVICE_HOSTNAME_MODE_CACHE": self.mode_cache,
                "DEVICE_HOSTNAME_CUSTOM_CACHE": self.custom_cache,
                "DEVICE_HOSTNAME_INIT_SCRIPT": self.fake_init,
            }
        )
        if extra:
            env.update(extra)
        return env

    def _run(self, *args, check=True, extra_env=None):
        res = subprocess.run(
            [SCRIPT, *args],
            capture_output=True,
            text=True,
            env=self._env(extra_env),
        )
        if check and res.returncode != 0:
            self.fail(
                f"device-hostname {args} exited {res.returncode}\n"
                f"stdout:\n{res.stdout}\nstderr:\n{res.stderr}"
            )
        return res

    def _current_hostname(self):
        with open(self.hostname_state, "r", encoding="utf-8") as f:
            return f.read().strip()

    def _read_file(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def test_sanitize(self):
        cases = [
            ("U1", "u1"),
            ("Kim's U1 #2", "kims-u1-2"),
            ("Workshop U1", "workshop-u1"),
            ("打印机", ""),
            ("---My__Printer!!!---", "my-printer"),
            ("a" * 62 + "-b", "a" * 62),
            ("a" * 70, "a" * 63),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                res = self._run("sanitize", raw)
                self.assertEqual(res.stdout.strip(), expected)

    def test_stock_default_keeps_u1_and_does_not_renew_or_watch(self):
        self._run("apply")

        self.assertEqual(self._current_hostname(), "U1")
        self.assertEqual(self._read_file(self.mode_cache).strip(), "stock")
        self.assertEqual(self._run("mode").stdout.strip(), "stock")
        self.assertFalse(os.path.exists(self.dhcp_log))

        # `watch` returns immediately in stock mode without polling.
        res = self._run("watch")
        self.assertEqual(res.returncode, 0)
        self.assertFalse(os.path.exists(self.dhcp_log))

        # `S39device-hostname start` does not start a watcher in stock mode.
        ssd_log = os.path.join(self.tmpdir, "ssd.log")
        self._write_exec(
            os.path.join(self.bin_dir, "start-stop-daemon"),
            f'#!/bin/sh\nprintf "%s\\n" "$*" >> {shlex.quote(ssd_log)}\n',
        )
        init_env = self._env(
            {
                "PATH": f"{self.bin_dir}:{os.environ.get('PATH', '')}",
                "DEVICE_HOSTNAME_DAEMON": SCRIPT,
                "DEVICE_HOSTNAME_PIDFILE": os.path.join(self.run_dir, "device-hostname.pid"),
            }
        )
        init_res = subprocess.run(
            ["/bin/sh", INIT_SCRIPT, "start"],
            capture_output=True,
            text=True,
            env=init_env,
        )
        self.assertEqual(init_res.returncode, 0, init_res.stderr)
        self.assertIn("U1", init_res.stdout)
        self.assertFalse(os.path.exists(ssd_log))

    def test_auto_mode_and_switch_back_to_stock(self):
        res = self._run("set-mode", "auto")
        self.assertIn("Hostname: workshop-u1", res.stdout)
        self.assertEqual(self._current_hostname(), "workshop-u1")
        self.assertEqual(self._read_file(self.etc_hostname).strip(), "workshop-u1")
        self.assertIn("127.0.1.1\tworkshop-u1", self._read_file(self.etc_hosts))
        self.assertEqual(self._read_file(self.mode_cache).strip(), "auto")
        self.assertEqual(self._run("mode").stdout.strip(), "auto")
        self.assertIn("-n wlan0", self._read_file(self.dhcp_log))
        self.assertEqual(self._read_file(self.watcher_log).strip().splitlines(), ["start-watcher"])

        # Non-ASCII printer name falls back to `u1`.
        with open(self.product_info, "w", encoding="utf-8") as f:
            json.dump({"device_name": "打印机"}, f)
        self._run("apply")
        self.assertEqual(self._current_hostname(), "u1")

        # Switching back to stock restores `U1`, renews DHCP, and stops watcher.
        res = self._run("set-mode", "stock")
        self.assertIn("Hostname: U1", res.stdout)
        self.assertEqual(self._current_hostname(), "U1")
        self.assertEqual(self._read_file(self.etc_hostname).strip(), "U1")
        self.assertIn("127.0.1.1\tU1", self._read_file(self.etc_hosts))
        self.assertEqual(self._read_file(self.mode_cache).strip(), "stock")
        self.assertEqual(
            self._read_file(self.watcher_log).strip().splitlines(),
            ["start-watcher", "stop-watcher"],
        )

    def test_override_mode_and_validation(self):
        res = self._run("set-custom", "Shop-Printer")
        self.assertIn("Hostname: shop-printer", res.stdout)
        self.assertEqual(self._current_hostname(), "shop-printer")
        self.assertEqual(self._read_file(self.mode_cache).strip(), "override")
        self.assertEqual(self._read_file(self.custom_cache).strip(), "shop-printer")
        self.assertEqual(self._run("mode").stdout.strip(), "override")

        cfg = configparser.RawConfigParser()
        cfg.read(self.extended_cfg, encoding="utf-8")
        self.assertEqual(cfg.get("network", "hostname_mode").strip(), "custom")
        self.assertEqual(cfg.get("network", "hostname").strip(), "shop-printer")

        # Invalid hostname is rejected.
        bad = self._run("set-custom", "-bad_name!", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(self._current_hostname(), "shop-printer")

    @unittest.skipIf(os.geteuid() == 0, "root can write to read-only files")
    def test_read_only_etc_hostname_and_hosts_do_not_abort_apply(self):
        os.chmod(self.etc_hostname, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        os.chmod(self.etc_hosts, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

        res = self._run("set-custom", "ro-printer")
        self.assertEqual(res.returncode, 0)
        self.assertEqual(self._current_hostname(), "ro-printer")
        self.assertEqual(self._read_file(self.mode_cache).strip(), "override")
        self.assertIn("-n wlan0", self._read_file(self.dhcp_log))
        self.assertIn("not writable", res.stdout)

    def test_mode_uses_cache_without_python3(self):
        self._run("set-mode", "auto")

        # Replace python3 with a failing stub in PATH and verify `mode` still works.
        no_py_dir = os.path.join(self.tmpdir, "no-python-bin")
        os.makedirs(no_py_dir)
        self._write_exec(os.path.join(no_py_dir, "python3"), "#!/bin/sh\nexit 99\n")

        res = self._run("mode", extra_env={"DEVICE_HOSTNAME_BIN_DIR": no_py_dir})
        self.assertEqual(res.stdout.strip(), "auto")

        # Also verify missing cache defaults to stock without invoking python3.
        os.unlink(self.mode_cache)
        res = self._run("mode", extra_env={"DEVICE_HOSTNAME_BIN_DIR": no_py_dir})
        self.assertEqual(res.stdout.strip(), "stock")

    def test_fqdn_with_and_without_dhcp_domain(self):
        self._run("set-custom", "lab-u1")
        self.assertEqual(self._run("fqdn").stdout.strip(), "lab-u1")

        with open(os.path.join(self.domain_dir, "wlan0"), "w", encoding="utf-8") as f:
            f.write("home.lan extra.lan\n")
        self.assertEqual(self._run("fqdn").stdout.strip(), "lab-u1.home.lan")

        with open(os.path.join(self.domain_dir, "wlan0"), "w", encoding="utf-8") as f:
            f.write("..<img src=x onerror=alert(1)>..\n")
        self.assertEqual(self._run("fqdn").stdout.strip(), "lab-u1.img")


if __name__ == "__main__":
    unittest.main(verbosity=2)
