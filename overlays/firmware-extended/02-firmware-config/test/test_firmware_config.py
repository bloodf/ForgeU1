#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Tests for `firmware-config.py` over HTTP, with a fake Moonraker and temporary files."""

import concurrent.futures
import importlib.util
import io
import json
import os
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OVERLAY_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FIRMWARE_CONFIG_PY = os.path.join(OVERLAY_DIR, "root/usr/local/bin/firmware-config.py")

spec = importlib.util.spec_from_file_location("firmware_config", FIRMWARE_CONFIG_PY)
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)


def setting(get_cmd, **extra):
    return {"label": "S", "get_cmd": get_cmd, "default": "def", "options": {}, **extra}


class Server(ThreadingHTTPServer):
    request_queue_size = 64


class ServerTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.timeout = fc.READ_TIMEOUT
        self.addCleanup(setattr, fc, "READ_TIMEOUT", self.timeout)
        self.cfg = self.path("extended2.cfg")
        self.patch("EXTENDED_CFG", self.cfg)
        # Nothing listens here, so the print state is unknown.
        self.patch("MOONRAKER_URL", "http://127.0.0.1:1")
        self.patch("ACTIONS_CGROUP", self.path("no-cgroup/ext/actions"))
        self.patch("log", lambda _msg: None)

    def patch(self, name, value):
        self.addCleanup(setattr, fc, name, getattr(fc, name))
        setattr(fc, name, value)

    def path(self, name):
        return os.path.join(self.tmp, name)

    def serve(self, **functions):
        class Handler(fc.FirmwareConfigHandler):
            html_dir = self.tmp
            read_pool = fc.ReadPool(fc.READ_WORKERS)
            operation_lock = threading.Lock()

        self.handler = Handler
        Handler.functions = functions
        server = Server(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_address[1]}"
        return Handler.read_pool

    def get(self, path):
        with urllib.request.urlopen(self.url + path, timeout=30) as r:
            return json.load(r)

    def post(self, path, data=None, headers={}):
        req = urllib.request.Request(self.url + path, data=data, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode()

    def assert_refused(self, code, text, path, data=None, headers={}):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.post(path, data, headers)
        with caught.exception as response:
            body = response.read().decode()
        self.assertEqual(response.code, code, body)
        self.assertIn(text, body)

    def wait_for(self, path):
        deadline = time.monotonic() + 5
        while not os.path.exists(path):
            self.assertLess(time.monotonic(), deadline, f"{path} not created")
            time.sleep(0.01)


class ReadPoolTest(ServerTestCase):
    def test_overlapping_page_loads_use_at_most_the_pool_size(self):
        lock = threading.Lock()
        active = peak = 0
        real_run = fc.run_read_cmd

        def tracked_run(cmd):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                return real_run(cmd)
            finally:
                with lock:
                    active -= 1

        fc.run_read_cmd = tracked_run
        self.addCleanup(setattr, fc, "run_read_cmd", real_run)
        self.serve(
            status={"s": {"items": [{"label": str(i), "cmd": f"sleep 0.05; echo {i}"} for i in range(8)]}},
            settings={"g": {"items": {str(i): setting(["sh", "-c", f"sleep 0.05; echo s{i}"]) for i in range(8)}}},
        )
        with concurrent.futures.ThreadPoolExecutor(16) as clients:
            results = list(clients.map(self.get, ["/api/status", "/api/settings"] * 8))
        self.assertEqual(peak, fc.READ_WORKERS)
        for status, settings in zip(results[::2], results[1::2]):
            self.assertEqual([i["value"] for i in status["s"]["items"]], [str(i) for i in range(8)])
            self.assertEqual([i["current"] for i in settings["g"]["items"]], [f"s{i}" for i in range(8)])

    def test_identical_running_commands_are_shared_but_not_cached(self):
        runs = self.path("runs")
        pool = self.serve(status={"s": {"items": [{"label": "L", "cmd": f"echo x >> {runs}; sleep 0.5; echo ok"}]}})
        with concurrent.futures.ThreadPoolExecutor(5) as clients:
            list(clients.map(self.get, ["/api/status"] * 5))
        with open(runs) as f:
            self.assertEqual(len(f.readlines()), 1)
        self.get("/api/status")
        with open(runs) as f:
            self.assertEqual(len(f.readlines()), 2)
        self.assertEqual(pool._inflight, {})

    def test_read_after_a_change_does_not_share_an_older_command(self):
        value, started = self.path("value"), self.path("started")
        with open(value, "w") as f:
            f.write("old")
        # Reads the value first, then stays in flight until after the change.
        get_cmd = ["sh", "-c", f"v=$(cat {value}); touch {started}; sleep 1; echo $v"]
        options = {"new": {"label": "New", "cmd": ["sh", "-c", f"printf new > {value}"]}}
        self.serve(settings={"g": {"items": {"k": setting(get_cmd, options=options)}}})
        with concurrent.futures.ThreadPoolExecutor(1) as client:
            before = client.submit(self.get, "/api/settings")
            self.wait_for(started)
            self.assertIn("SUCCESS:", self.post("/api/settings/k/new"))
            self.assertFalse(before.done())
            after = self.get("/api/settings")
            self.assertEqual(before.result()["g"]["items"][0]["current"], "old")
        self.assertEqual(after["g"]["items"][0]["current"], "new")

    def test_if_cmd_gates_the_command(self):
        ran = self.path("ran")
        self.serve(
            status={
                "no": {"if_cmd": "false", "items": [{"label": "L", "cmd": f"touch {ran}; echo x"}]},
                "empty": {"if_cmd": "true", "items": [{"label": "L", "cmd": "true"}]},
                "yes": {"if_cmd": "true", "items": [{"label": "L", "cmd": "echo x"}, {"label": "N"}]},
            },
            settings={"g": {"items": {
                "no": setting(["touch", ran], if_cmd="false"),
                "yes": setting(["echo", "v"], if_cmd="true"),
            }}},
            actions={"g": {"items": {"no": {"if_cmd": "false"}, "yes": {"if_cmd": "true"}, "always": {}}}},
        )
        status = self.get("/api/status")
        self.assertEqual(list(status), ["yes"])
        self.assertEqual([i["value"] for i in status["yes"]["items"]], ["x", None])
        self.assertEqual([(i["id"], i["current"], i["default"]) for i in self.get("/api/settings")["g"]["items"]],
                         [("yes", "v", "def")])
        self.assertEqual([i["id"] for i in self.get("/api/actions")["g"]["items"]], ["yes", "always"])
        self.assertFalse(os.path.exists(ran))

    def test_failed_command_uses_the_default(self):
        self.serve(
            settings={"g": {"items": {
                "fails": setting(["sh", "-c", "echo x; exit 1"]),
                "missing": setting(["/no/such/command"]),
                "ok": setting(["echo", "on"]),
            }}},
            links={k: {"url": k, "icon": "", "label": k, "condition": {"setting": k, "value": v}}
                   for k, v in (("fails", "def"), ("ok", "on"), ("missing", "other"))},
        )
        self.assertEqual([i["current"] for i in self.get("/api/settings")["g"]["items"]], ["def", "def", "on"])
        self.assertEqual([i["url"] for i in self.get("/api/links")], ["fails", "ok"])

    def test_timeout_frees_the_worker_and_kills_children(self):
        fc.READ_TIMEOUT = 0.3
        alive = self.path("alive")
        start = time.monotonic()
        self.assertIsNone(fc.run_read_cmd(f"(sleep 1; touch {alive}) | cat; true"))
        self.assertLess(time.monotonic() - start, 0.9)
        time.sleep(1.2)
        self.assertFalse(os.path.exists(alive))

    def test_timeout_does_not_include_time_in_the_queue(self):
        fc.READ_TIMEOUT = 1
        pool = fc.ReadPool(1)
        futures = [pool.submit(f"sleep 0.6; echo {i}") for i in range(3)]
        self.assertEqual([f.result() for f in futures], [(0, "0"), (0, "1"), (0, "2")])

    def test_action_runs_while_the_pool_is_full(self):
        pool = self.serve(actions={"g": {"items": {"ping": {"message": "ok", "cmd": ["echo", "pong"]}}}})
        busy = [pool.submit(f"sleep 2; echo {i}") for i in range(fc.READ_WORKERS * 2)]
        self.assertIn("pong", self.post("/api/action/ping"))
        self.assertFalse(any(f.done() for f in busy))


def action(cmd, **extra):
    return {"g": {"items": {"run": {"message": "ok", "cmd": cmd, **extra}}}}


class RequestGuardTest(ServerTestCase):
    def fake_moonraker(self, state, auth=None):
        class Moonraker(BaseHTTPRequestHandler):
            def do_GET(self):
                denied = auth and self.headers.get("Authorization") != auth
                self.send_response(401 if denied else 200)
                self.end_headers()
                if not denied:
                    self.wfile.write(json.dumps({"result": {"status": {"print_stats": {"state": state}}}}).encode())

            def log_message(self, *_args):
                pass

        server = Server(("127.0.0.1", 0), Moonraker)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        fc.MOONRAKER_URL = f"http://127.0.0.1:{server.server_address[1]}"

    def test_cross_origin_posts_are_refused(self):
        ran = self.path("ran")
        self.serve(actions=action(["touch", ran]))
        for headers in (
            {"Origin": "http://evil.example"},
            {"Origin": "null"},
            {"Origin": self.url + "0"},
            {"Sec-Fetch-Site": "cross-site"},
            {"Sec-Fetch-Site": "same-site", "Origin": self.url},
        ):
            with self.subTest(headers):
                self.assert_refused(403, "Cross-origin", "/api/action/run", b"{}", headers)
        self.assertFalse(os.path.exists(ran))
        for headers in (
            {},
            {"Origin": self.url, "Sec-Fetch-Site": "same-origin"},
            {"Origin": "http://PRINTER", "Host": "printer"},
            {"Sec-Fetch-Site": "none"},
        ):
            with self.subTest(headers):
                self.assertIn("SUCCESS:", self.post("/api/action/run", headers=headers))

    def test_input_validation(self):
        out = self.path("out")
        options = {"set": {
            "label": "Set",
            "inputs": [{"name": "HOST", "regex": "^[a-z]+$"}, {"name": "NAME", "regex": "[a-z]+", "optional": True}],
            "cmd": ["sh", "-c", f'echo "$HOST/${{NAME-unset}}" > {out}'],
        }}
        self.serve(settings={"g": {"items": {"k": setting(["true"], options=options)}}})

        def update(**inputs):
            return json.dumps(inputs).encode()

        for inputs in ({"HOST": "abc\n"}, {"HOST": "abc\nx: y"}, {"HOST": "abc1"}, {"HOST": ""}, {},
                       {"HOST": "abc", "NAME": "1"}, {"HOST": "abc", "NAME": "a\n"}):
            with self.subTest(inputs):
                self.assert_refused(400, "Invalid or missing input", "/api/settings/k/set", update(**inputs))
        self.assertFalse(os.path.exists(out))

        for inputs, expected in (({"HOST": "abc"}, "abc/"), ({"HOST": "abc", "NAME": ""}, "abc/"),
                                 ({"HOST": "abc", "NAME": "x"}, "abc/x")):
            with self.subTest(inputs):
                self.assertIn("SUCCESS:", self.post("/api/settings/k/set", update(**inputs)))
                with open(out) as f:
                    self.assertEqual(f.read().strip(), expected)

    def test_command_finishes_after_the_client_disconnects(self):
        done, started, go = self.path("done"), self.path("started"), self.path("go")
        # More output than the pipe holds, so it only finishes if the server keeps reading.
        script = (f"touch {started}; while [ ! -e {go} ]; do sleep 0.05; done; "
                  f"i=0; while [ $i -lt 5000 ]; do echo 'a line of at least 40 characters of output'; i=$((i+1)); done; "
                  f"touch {done}")
        self.serve(actions=action(["sh", "-c", script]))
        host, port = self.url[len("http://"):].split(":")
        with socket.create_connection((host, int(port))) as client:
            client.sendall(b"POST /api/action/run HTTP/1.0\r\n\r\n")
            self.wait_for(started)
        with open(go, "w"):
            pass
        self.wait_for(done)
        # The lock is free again once the command is done.
        self.assertTrue(self.handler.operation_lock.acquire(timeout=5))
        self.handler.operation_lock.release()

    def test_only_one_change_at_a_time(self):
        started, go = self.path("started"), self.path("go")
        options = {"on": {"label": "On", "cmd": ["true"]}}
        self.serve(
            actions=action(["sh", "-c", f"touch {started}; while [ ! -e {go} ]; do sleep 0.05; done"]),
            settings={"g": {"items": {"k": setting(["true"], options=options)}}},
            upgrade_url={"shell": "true"}, upgrade_upload={"shell": "true", "upload_path": self.path("up")},
        )
        with concurrent.futures.ThreadPoolExecutor(1) as client:
            running = client.submit(self.post, "/api/action/run")
            self.wait_for(started)
            for path in ("/api/action/run", "/api/settings/k/on", "/api/upgrade/url", "/api/upgrade/upload",
                         "/api/config/restore"):
                with self.subTest(path):
                    self.assert_refused(409, "Another operation is already in progress", path, b"x" * 300000)
            with open(go, "w"):
                pass
            self.assertIn("SUCCESS:", running.result())
        self.assertIn("SUCCESS:", self.post("/api/settings/k/on"))

    def test_active_print_blocks_marked_changes(self):
        ran = self.path("ran")
        cmd = ["touch", ran]
        options = {"on": {"label": "On", "cmd": cmd, "block_while_printing": True}, "off": {"label": "Off", "cmd": ["true"]}}
        self.serve(
            actions={"g": {"items": {
                "blocked": {"message": "", "cmd": cmd, "block_while_printing": True, "background": True},
                "free": {"message": "", "cmd": ["true"]},
            }}},
            settings={"g": {"items": {
                "option": setting(["true"], options=options),
                "whole": setting(["true"], options={"off": options["off"]}, block_while_printing=True),
            }}},
            upgrade_url={"shell": "touch " + ran}, upgrade_upload={"shell": "touch " + ran, "upload_path": self.path("up")},
        )
        url = json.dumps({"url": "http://x"}).encode()
        multipart = {"Content-Type": "multipart/form-data; boundary=b"}
        for state in ("printing", "paused"):
            self.fake_moonraker(state)
            for path, data, headers in (
                ("/api/action/blocked", None, {}), ("/api/settings/option/on", None, {}),
                ("/api/settings/whole/off", None, {}), ("/api/upgrade/url", url, {}),
                ("/api/upgrade/upload", b"x" * 300000, multipart), ("/api/config/restore", b"x" * 300000, multipart),
            ):
                with self.subTest(path, state=state):
                    self.assert_refused(409, f"Refused while a print is active ({state})", path, data, headers)
            self.assertIn("SUCCESS:", self.post("/api/action/free"))
            self.assertIn("SUCCESS:", self.post("/api/settings/option/off"))
        self.assertFalse(os.path.exists(ran))

        with open(self.cfg, "w") as f:
            f.write("[web]\nprotect_active_print: false\n")
        self.assertIn("SUCCESS:", self.post("/api/settings/option/on"))
        os.unlink(self.cfg)
        self.fake_moonraker("complete")
        self.assertIn("SUCCESS:", self.post("/api/settings/option/on"))
        fc.MOONRAKER_URL = "http://127.0.0.1:1"
        self.assertIn("SUCCESS:", self.post("/api/settings/option/on"))

        items = {item["id"]: item for item in self.get("/api/settings")["g"]["items"]}
        self.assertTrue(items["whole"]["block_while_printing"])
        self.assertTrue(items["option"]["options"]["on"]["block_while_printing"])
        self.assertTrue(self.get("/api/actions")["g"]["items"][0]["block_while_printing"])

    def test_print_state_is_read_with_the_login_of_the_user(self):
        self.fake_moonraker("printing", auth="Bearer token")
        self.serve(actions=action(["true"], block_while_printing=True))
        self.assert_refused(409, "print is active", "/api/action/run", headers={"Authorization": "Bearer token"})

    def test_update_setting_forwards_auth_headers_and_cookie_fallback(self):
        out = self.path("auth_env")
        options = {"on": {"label": "On", "cmd": [
            "sh", "-c",
            f'printf "%s|%s" "${{MOONRAKER_AUTH_HEADER:-}}" "${{MOONRAKER_API_KEY:-}}" > {out}',
        ]}}
        self.serve(settings={"g": {"items": {"k": setting(["true"], options=options)}}})

        self.assertIn("SUCCESS:", self.post(
            "/api/settings/k/on",
            headers={"Authorization": "Bearer hdr-tok", "X-Api-Key": "api-123"},
        ))
        with open(out, encoding="utf-8") as f:
            self.assertEqual(f.read(), "Bearer hdr-tok|api-123")

        self.assertIn("SUCCESS:", self.post(
            "/api/settings/k/on",
            headers={"Cookie": "other=1; moonraker_token=ck-tok"},
        ))
        with open(out, encoding="utf-8") as f:
            self.assertEqual(f.read(), "Bearer ck-tok|")

    def test_commands_leave_the_cgroup_of_the_service(self):
        actions_cgroup = self.path("ext/actions")
        fc.ACTIONS_CGROUP = actions_cgroup
        os.mkdir(self.path("ext"))
        self.serve(actions=action(["sh", "-c", 'echo "pid=$$ arg=$1"', "sh", "a  b"]))
        output = self.post("/api/action/run")
        with open(os.path.join(actions_cgroup, "cgroup.procs")) as f:
            self.assertIn(f"pid={f.read().strip()} arg=a  b", output)
        with open(os.path.join(actions_cgroup, "memory.max")) as f:
            self.assertEqual(f.read(), "max")


class ConfigRestoreTest(ServerTestCase):
    def setUp(self):
        super().setUp()
        self.parent = self.path("config")
        self.extended = os.path.join(self.parent, "extended")
        os.makedirs(self.extended)
        self.patch("EXTENDED_DIR", self.extended)
        with open(os.path.join(self.extended, "extended2.cfg"), "w") as f:
            f.write("old")
        self.serve()

    def archive(self, *members):
        """Build a .tar.gz of (name, content or TarInfo type, size) entries."""
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode="w:gz") as tar:
            for name, content in members:
                info = tarfile.TarInfo(name)
                if isinstance(content, bytes) and len(content) != 1:
                    info.size = len(content)
                    tar.addfile(info, io.BytesIO(content))
                else:
                    info.type, info.linkname = content, "/etc/passwd"
                    tar.addfile(info)
        return out.getvalue()

    def restore(self, data, call=None):
        body = (b'--b\r\nContent-Disposition: form-data; name="file"; filename="x.tar.gz"\r\n'
                b'Content-Type: application/gzip\r\n\r\n' + data + b"\r\n--b--\r\n")
        headers = {"Content-Type": "multipart/form-data; boundary=b"}
        return (call or self.post)("/api/config/restore", body, headers)

    def assert_restore_refused(self, code, text, data):
        self.restore(data, lambda *args: self.assert_refused(code, text, *args))
        # Neither the config nor the folder around it changed.
        self.assertEqual(os.listdir(self.parent), ["extended"])
        self.assertEqual(self.read("extended2.cfg"), "old")

    def read(self, name, folder=None):
        with open(os.path.join(folder or self.extended, name)) as f:
            return f.read()

    def test_restore(self):
        for number, prefix in enumerate(("extended/", "./", ""), 1):
            with self.subTest(prefix):
                previous = self.read("extended2.cfg")
                new = f"new {number}"
                output = self.restore(self.archive(
                    (prefix + "klipper", tarfile.DIRTYPE),
                    (prefix + "extended2.cfg", new.encode()),
                    (prefix + "moonraker/a.cfg", b"[a]\n"),
                ))
                self.assertIn(f"extended.backup.{number}", output)
                self.assertTrue(output.rstrip().splitlines()[-1].startswith("SUCCESS:"))
                self.assertEqual(self.read("extended2.cfg"), new)
                self.assertEqual(self.read("moonraker/a.cfg"), "[a]\n")
                self.assertTrue(os.path.isdir(os.path.join(self.extended, "klipper")))
                self.assertEqual(self.read("extended2.cfg", f"{self.extended}.backup.{number}"), previous)
                self.assertEqual(len(os.listdir(self.parent)), number + 1)

    def test_unsafe_archives_are_refused(self):
        cfg = ("extended/extended2.cfg", b"new")
        for text, member in (
            ("Unsafe path", ("extended/../../evil", b"xx")),
            ("Unsafe path", ("/tmp/evil", b"xx")),
            ("files and folders", ("extended/link", tarfile.SYMTYPE)),
            ("files and folders", ("extended/link", tarfile.LNKTYPE)),
            ("files and folders", ("extended/fifo", tarfile.FIFOTYPE)),
            ("files and folders", ("extended/dev", tarfile.CHRTYPE)),
            ("same name", ("extended/extended2.cfg/x", b"xx")),
            ("2 MB", ("extended/big", bytes(fc.RESTORE_MAX_FILE + 1))),
        ):
            with self.subTest(member[0], text=text):
                self.assert_restore_refused(400, text, self.archive(cfg, member))

    def test_archive_limits(self):
        cfg = ("extended2.cfg", b"new")
        too_many = [(f"f{i}", b"") for i in range(fc.RESTORE_MAX_MEMBERS)]
        too_big = [(f"f{i}", bytes(fc.RESTORE_MAX_FILE)) for i in range(5)]
        self.assert_restore_refused(400, "500 entries", self.archive(cfg, *too_many))
        self.assert_restore_refused(400, "10 MB when unpacked", self.archive(cfg, *too_big))
        self.assert_restore_refused(400, "10 MB when unpacked", self.archive(cfg, ("f", bytes(20 * fc.MIB))))
        self.assert_restore_refused(400, "10 MB", bytes(fc.RESTORE_MAX_UPLOAD + 1))
        self.assert_restore_refused(413, "10 MB", bytes(fc.RESTORE_MAX_UPLOAD + fc.MIB))

    def test_invalid_uploads_are_refused(self):
        good = self.archive(("extended2.cfg", os.urandom(5000)))
        self.assert_restore_refused(400, "Not a valid .tar.gz", b"not an archive")
        self.assert_restore_refused(400, "Not a valid .tar.gz", good[:len(good) // 2])
        self.assert_restore_refused(400, "No file", b"")
        self.assert_restore_refused(400, "does not contain extended2.cfg", self.archive(("other.cfg", b"xx")))

    def test_failed_move_puts_the_old_config_back(self):
        with self.assertRaises(OSError):
            fc.replace_config_dir(self.path("missing"), self.extended)
        self.assertEqual(os.listdir(self.parent), ["extended"])

    def test_restore_can_be_disabled(self):
        with open(self.cfg, "w") as f:
            f.write("[web]\nconfig_restore: false\n")
        self.assert_restore_refused(403, "disabled", self.archive(("extended2.cfg", b"new")))


class DocsFallbackTest(ServerTestCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(setattr, fc.FirmwareConfigHandler, "docs_cache", None)
        self.repo_root = os.path.abspath(os.path.join(OVERLAY_DIR, "..", "..", ".."))

    def test_static_docs_bundle_is_served(self):
        with open(self.path("docs-bundle.json"), "w", encoding="utf-8") as f:
            json.dump({"static": True}, f)
        self.serve()
        self.assertEqual(self.get("/docs-bundle.json"), {"static": True})

    def test_dev_docs_disabled_by_default(self):
        self.serve()
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.get("/docs-bundle.json")
        self.assertEqual(caught.exception.code, 404)

    def test_dev_docs_generated_when_enabled(self):
        fc.FirmwareConfigHandler.docs_cache = fc.DevDocsCache(self.repo_root)
        self.serve()
        data = self.get("/docs-bundle.json")
        self.assertEqual(data["version"], 1)
        self.assertGreaterEqual(len(data["docs"]), 37)
        ref = self.get("/docs-reference.json")
        self.assertEqual(ref["source_sha256"], data["generated"]["source_sha256"])


class CapabilitiesAndBlockTest(ServerTestCase):
    def test_capabilities_default_and_extended(self):
        ver = self.path("FULLVERSION")
        base = self.path("BASE_VERSION")
        prof = self.path("BUILD_PROFILE")
        src = self.path("SOURCE_URL")
        auth = self.path("authorization.cfg")
        active = self.path("active")
        for p, val in (
            (ver, "2.2.0-bloodf-develop-test\n"),
            (base, "2.2.0.262\n"),
            (prof, "extended\n"),
            (src, "https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n"),
        ):
            with open(p, "w", encoding="utf-8") as f:
                f.write(val)
        self.patch("FULLVERSION_PATH", ver)
        self.patch("BASE_VERSION_PATH", base)
        self.patch("BUILD_PROFILE_PATH", prof)
        self.patch("SOURCE_URL_PATH", src)
        self.patch("AUTH_CFG_PATH", auth)
        self.patch("ACTIVE_LAYER_LINK", active)
        self.serve()

        caps = self.get("/api/capabilities")
        self.assertEqual(caps["api_version"], 1)
        self.assertEqual(caps["brand"], "ForgeU1")
        self.assertEqual(caps["fork"], "bloodf")
        self.assertEqual(caps["codename"], "bloodf")
        self.assertEqual(caps["version"], "2.2.0-bloodf-develop-test")
        self.assertEqual(caps["base_version"], "2.2.0.262")
        self.assertIsNone(caps["active_layer"])
        self.assertEqual(caps["auth_mode"], "none")
        self.assertEqual(caps["screen_gui"], "snapmaker")
        self.assertFalse(caps["remote_screen_view_only"])
        self.assertTrue(caps["block_while_printing_complete"])
        self.assertEqual([c["id"] for c in caps["cameras"]], ["internal"])
        self.assertIn("spoollink_status", caps["endpoints"])
        self.assertEqual(caps["endpoints"]["night_mode_status"], "/server/night_mode/status")
        self.assertEqual(caps["endpoints"]["print_preflight_reprint"], "/server/print_preflight/reprint")
        self.assertEqual(caps["endpoints"]["remote_screen_mode"], "/screen/mode")

        with open(auth, "w", encoding="utf-8") as f:
            f.write("[authorization]\nforce_logins: true\n")
        os.symlink("layer-2.2.0-bloodf-wave7", active)
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write("[camera]\ninternal: paxx12\nusb: paxx12\n[components]\ngui: helixscreen\n[web]\nremote_screen_view_only: true\n")

        caps2 = self.get("/api/capabilities")
        self.assertEqual(caps2["auth_mode"], "force_logins")
        self.assertEqual(caps2["active_layer"], "2.2.0-bloodf-wave7")
        self.assertEqual(caps2["screen_gui"], "helixscreen")
        self.assertTrue(caps2["remote_screen_view_only"])
        self.assertEqual([c["id"] for c in caps2["cameras"]], ["internal", "usb"])
        self.assertEqual(caps2["cameras"][1]["controls_api"], "/webcam2/api/controls")

    def test_settings_always_expose_boolean_block_while_printing(self):
        self.serve(settings={"g": {"items": {
            "blocked": setting(["echo", "a"], block_while_printing=True, options={"on": {"label": "On"}}),
            "per_opt": setting(["echo", "b"], options={"a": {"label": "A", "block_while_printing": True}, "b": {"label": "B"}}),
            "all_opts": setting(["echo", "c"], options={"a": {"label": "A", "block_while_printing": True}}),
            "safe": setting(["echo", "d"], options={"on": {"label": "On"}}),
        }}})
        items = {i["id"]: i for i in self.get("/api/settings")["g"]["items"]}
        self.assertIs(items["blocked"]["block_while_printing"], True)
        self.assertIs(items["blocked"]["options"]["on"]["block_while_printing"], True)
        self.assertIs(items["per_opt"]["block_while_printing"], False)
        self.assertIs(items["per_opt"]["options"]["a"]["block_while_printing"], True)
        self.assertIs(items["per_opt"]["options"]["b"]["block_while_printing"], False)
        self.assertIs(items["all_opts"]["block_while_printing"], True)
        self.assertIs(items["all_opts"]["options"]["a"]["block_while_printing"], True)
        self.assertIs(items["safe"]["block_while_printing"], False)
        self.assertIs(items["safe"]["options"]["on"]["block_while_printing"], False)

    def test_all_klipper_restart_and_reboot_yamls_block_while_printing(self):
        import glob
        import re
        import yaml

        overlays_dir = os.path.dirname(OVERLAY_DIR)
        cmd_re = re.compile(r"(?:^|[\s;&|])(?:/etc/init\.d/S60klipper\s+restart|(?:/sbin/)?reboot)(?:\s|$|;|&|\|)")

        def executes_risky_cmd(obj):
            cmd = obj.get("cmd")
            if not cmd:
                return False
            script = cmd[-1] if isinstance(cmd, list) else str(cmd)
            for line in script.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or stripped.startswith("echo "):
                    continue
                if cmd_re.search(stripped):
                    return True
            return False

        merged = fc.load_functions_from_dir(self.tmp)
        for path in sorted(glob.glob(os.path.join(overlays_dir, "*/root/usr/local/share/firmware-config/functions/*.yaml"))):
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            fc.deep_merge(merged, data)

        missing = []
        for grp, gdata in merged["settings"].items():
            for sid, sdata in (gdata.get("items") or {}).items():
                sbwp = bool(sdata.get("block_while_printing"))
                for ok, ov in (sdata.get("options") or {}).items():
                    if executes_risky_cmd(ov) and not (sbwp or ov.get("block_while_printing")):
                        missing.append(f"settings.{grp}.{sid}.{ok}")
        for key in ("actions", "quick_actions"):
            for grp, gdata in merged[key].items():
                for aid, adata in (gdata.get("items") or {}).items():
                    if executes_risky_cmd(adata) and not adata.get("block_while_printing"):
                        missing.append(f"{key}.{grp}.{aid}")
        self.assertEqual(missing, [], f"Missing block_while_printing: {missing}")


class UpdatesAndBespok3dApiTest(ServerTestCase):
    def setUp(self):
        super().setUp()
        self.pkg_dir = self.path("extended-pkg")
        self.ov_dir = self.path("extended-pkg-ov")
        self.apps_dir = self.path("apps")
        os.makedirs(self.pkg_dir)
        os.makedirs(self.ov_dir)
        os.makedirs(os.path.join(self.apps_dir, "helixscreen", "helixscreen-1.1.4"))
        os.symlink("helixscreen-1.1.4", os.path.join(self.apps_dir, "helixscreen", "latest"))
        with open(os.path.join(self.pkg_dir, "helixscreen"), "w", encoding="utf-8") as f:
            f.write('PKG_LABEL="HelixScreen"\nPKG_VERSION=1.1.5\nPKG_PREFIX="helixscreen"\n')

        self.ext_pkg_bin = self.path("fake-extended-pkg")
        with open(self.ext_pkg_bin, "w", encoding="utf-8") as f:
            f.write('#!/bin/sh\necho "ran:$*"\nexit 0\n')
        os.chmod(self.ext_pkg_bin, 0o755)

        self.b3_bin = self.path("fake-bespok3d-pkg")
        with open(self.b3_bin, "w", encoding="utf-8") as f:
            f.write(
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['status', '--json']:\n"
                "    print(json.dumps({'available': True, 'enabled': True, 'updates_available': 0, 'installed': [], 'catalog': [{'name': 'panda-pwr', 'version': '0.1.0', 'compatibility': 'compatible'}]}))\n"
                "else:\n"
                "    print('b3:' + ' '.join(sys.argv[1:]))\n"
            )
        os.chmod(self.b3_bin, 0o755)

        self.patch("EXTENDED_PKG_DIR", self.pkg_dir)
        self.patch("EXTENDED_PKG_OVERRIDE_DIR", self.ov_dir)
        self.patch("EXTENDED_PKG_APPS_DIR", self.apps_dir)
        self.patch("EXTENDED_PKG_BIN", self.ext_pkg_bin)
        self.patch("BESPOK3D_PKG_BIN", self.b3_bin)
        self.patch("BASE_VERSION_PATH", self.path("BASE_VERSION"))
        self.patch("FULLVERSION_PATH", self.path("FULLVERSION"))
        self.patch("BUILD_PROFILE_PATH", self.path("BUILD_PROFILE"))
        self.patch("SOURCE_URL_PATH", self.path("SOURCE_URL"))
        self.patch("ACTIVE_LAYER_LINK", self.path("active"))
        self.patch("ACTIVE_LAYER_STATUS_PATH", self.path("active.json"))
        self.patch("PENDING_LAYER_PATH", self.path("pending.json"))
        with open(self.path("BASE_VERSION"), "w", encoding="utf-8") as f:
            f.write("2.2.0.262\n")
        with open(self.path("FULLVERSION"), "w", encoding="utf-8") as f:
            f.write("2.2.0-forgeu1-1\n")
        self.serve()

    def test_overview_managed_apps_and_bespok3d_routes(self):
        ov = self.get("/api/updates/overview")
        self.assertEqual(ov["firmware"]["base_version"], "2.2.0.262")
        self.assertEqual(ov["managed_apps"][0]["id"], "helixscreen")
        self.assertTrue(ov["managed_apps"][0]["installed"])
        self.assertTrue(ov["managed_apps"][0]["needs_upgrade"])
        self.assertEqual(ov["bespok3d"]["catalog"][0]["name"], "panda-pwr")
        ids = {p["id"] for p in ov["companion_plugins"]}
        self.assertIn("u1control", ids)
        self.assertIn("spooler", ids)
        self.assertNotIn("kobracontrol", ids)

        caps = self.get("/api/capabilities")
        self.assertIn("bespok3d_plugins", caps["features"])

        res = json.loads(self.post("/api/apps/helixscreen/upgrade"))
        self.assertTrue(res["ok"])
        self.assertEqual(res["output"], "ran:helixscreen upgrade")

        self.assert_refused(404, "Unknown package", "/api/apps/notreal/upgrade")
        self.assert_refused(400, "Unsupported action", "/api/apps/helixscreen/rm")

        b3_res = json.loads(self.post(
            "/api/bespok3d/install",
            data=json.dumps({"target": "panda-pwr"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        ))
        self.assertTrue(b3_res["ok"])
        self.assertEqual(b3_res["output"], "b3:install panda-pwr")
        self.assert_refused(
            400,
            "Invalid plugin name",
            "/api/bespok3d/install",
            data=json.dumps({"target": "../evil"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

    def test_print_active_blocks_app_and_bespok3d_mutations(self):
        class PrintingHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"result":{"status":{"print_stats":{"state":"printing"}}}}')

            def log_message(self, *_args):
                pass

        mr = ThreadingHTTPServer(("127.0.0.1", 0), PrintingHandler)
        threading.Thread(target=mr.serve_forever, daemon=True).start()
        self.addCleanup(mr.server_close)
        self.addCleanup(mr.shutdown)
        self.patch("MOONRAKER_URL", f"http://127.0.0.1:{mr.server_address[1]}")

        self.assert_refused(409, "print is active", "/api/apps/helixscreen/upgrade")
        self.assert_refused(
            409,
            "print is active",
            "/api/bespok3d/install",
            data=json.dumps({"target": "panda-pwr"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )


class FastReadCmdTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.cfg = os.path.join(self.td.name, "extended2.cfg")
        self.flag = os.path.join(self.td.name, "present.cfg")
        self.absent = os.path.join(self.td.name, "absent.cfg")
        self.defect = os.path.join(self.td.name, "defect_detection.json")
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write("[web]\ntheme: u1-light\n[spoolman]\nhost: http://example.local:7912\n[components]\nfork_upgrade: auto\n")
        with open(self.flag, "w", encoding="utf-8") as f:
            f.write("ok\n")
        with open(self.defect, "w", encoding="utf-8") as f:
            json.dump({"main_enable": False, "noodle": {"enable": True}}, f)
        self._old_env = {k: os.environ.get(k) for k in ("WEB_THEME_CFG", "U1_DEFECT_JSON")}
        os.environ["WEB_THEME_CFG"] = self.cfg
        os.environ["U1_DEFECT_JSON"] = self.defect
        fc._ini_cache.clear()
        self.addCleanup(self._restore_env)

    def _restore_env(self):
        for k, v in self._old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        fc._ini_cache.clear()

    def test_fast_read_commands_match_expected_outputs(self):
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "get", self.cfg, "web", "theme", "u1-dark"]), (0, "u1-light"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "get", self.cfg, "web", "missing", "fallback"]), (0, "fallback"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "get", self.cfg, "web", "missing"]), (1, ""))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "has", self.cfg, "spoolman"]), (0, "yes"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "has", self.cfg, "nope"]), (1, "no"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/share/firmware-config/bin/web-theme", "get"]), (0, "u1-light"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/share/firmware-config/bin/ai-detection-ctl", "get", "main_enable"]), (0, "disabled"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/share/firmware-config/bin/ai-detection-ctl", "get", "noodle"]), (0, "enabled"))
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/share/firmware-config/bin/ai-detection-ctl", "get", "wraphead"]), (0, "disabled"))

        self.assertEqual(fc._try_fast_read_cmd(f"test -f {self.flag}"), (0, ""))
        self.assertEqual(fc._try_fast_read_cmd(f"test -f {self.absent}"), (1, ""))
        self.assertEqual(fc._try_fast_read_cmd(f"test -f {self.flag} -a ! -f {self.absent}"), (0, ""))
        self.assertEqual(fc._try_fast_read_cmd(f"[ ! -e {self.absent} ] && [ -s {self.flag} ]"), (0, ""))
        self.assertEqual(fc._try_fast_read_cmd(f"[ -s {self.flag} ]"), (0, ""))
        self.assertEqual(
            fc._try_fast_read_cmd(
                f'[ ! -e {self.absent} ] && [ -s {self.flag} ] && [ "$(/usr/local/bin/extended-config.py get {self.cfg} components fork_upgrade auto)" != "none" ]'
            ),
            (0, ""),
        )
        self.assertEqual(
            fc._try_fast_read_cmd(
                f'test -n "$(/usr/local/bin/extended-config.py get {self.cfg} spoolman host \'\' 2>/dev/null)"'
            ),
            (0, ""),
        )
        self.assertEqual(
            fc._try_fast_read_cmd(
                f'test "$(/usr/local/bin/extended-config.py get {self.cfg} components fork_upgrade auto)" = "auto"'
            ),
            (0, ""),
        )

        self.assertEqual(fc._try_fast_read_cmd(["bash", "-c", f'test -f {self.flag} && echo "enabled" || echo "disabled"']), (0, "enabled"))
        self.assertEqual(
            fc._try_fast_read_cmd(["bash", "-c", f"/usr/local/bin/extended-config.py get {self.cfg} web theme u1-dark 2>/dev/null"]),
            (0, "u1-light"),
        )
        self.assertEqual(
            fc._try_fast_read_cmd([
                "bash", "-c",
                f'VALUE=$(/usr/local/bin/extended-config.py get {self.cfg} components fork_upgrade auto 2>/dev/null)\nif [ "$VALUE" = "auto" ]; then echo "enabled"; else echo "disabled"; fi',
            ]),
            (0, "enabled"),
        )
        self.assertEqual(
            fc._try_fast_read_cmd([
                "bash", "-c",
                f'val=$(/usr/local/bin/extended-config.py get {self.cfg} spoolman host "")\n[ -n "$val" ] && echo "true" || echo "false"',
            ]),
            (0, "true"),
        )

        # Unknown commands must return None so run_read_cmd falls back to subprocess.
        self.assertIsNone(fc._try_fast_read_cmd(["uname", "-a"]))
        self.assertIsNone(fc._try_fast_read_cmd("test -d /sys/bus/mmc/devices/mmc0:*"))
        self.assertIsNone(fc._try_fast_read_cmd(["bash", "-c", "echo custom | tr a-z A-Z"]))

    def test_fast_ext_get_matches_real_script_and_invalidates_on_replace(self):
        script = os.path.join(OVERLAY_DIR, "root/usr/local/bin/extended-config.py")
        real = subprocess.run([sys.executable, "-B", script, "get", self.cfg, "web", "theme", "u1-dark"], capture_output=True, text=True)
        fast = fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "get", self.cfg, "web", "theme", "u1-dark"])
        self.assertEqual(fast, (real.returncode, real.stdout.strip()))

        tmp = self.cfg + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("[web]\ntheme: stock\n")
        os.replace(tmp, self.cfg)
        self.assertEqual(fc._try_fast_read_cmd(["/usr/local/bin/extended-config.py", "get", self.cfg, "web", "theme", "u1-dark"]), (0, "stock"))


class AuditGuardsTest(ServerTestCase):
    def test_print_protection_forwards_cookie_and_query_token(self):
        seen = []

        class FakeMoonraker(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append((self.path, self.headers.get("Authorization")))
                body = json.dumps({"result": {"status": {"print_stats": {"state": "printing"}}}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        mr = ThreadingHTTPServer(("127.0.0.1", 0), FakeMoonraker)
        threading.Thread(target=mr.serve_forever, daemon=True).start()
        self.addCleanup(mr.server_close)
        self.addCleanup(mr.shutdown)
        self.patch("MOONRAKER_URL", f"http://127.0.0.1:{mr.server_address[1]}")
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write("[web]\nprotect_active_print: true\n")
        self.serve(
            upgrade_url={"shell": "true"},
            settings={"g": {"items": {"k": {"label": "K", "block_while_printing": True, "options": {"on": {"label": "On", "cmd": ["true"]}}}}}},
        )

        # Cookie auth forwards Bearer header to Moonraker and blocks with 409.
        req = urllib.request.Request(
            self.url + "/api/settings/k/on",
            data=b"{}",
            method="POST",
            headers={"Cookie": "moonraker_token=abc.def.ghi", "Content-Type": "application/json"},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=10)
        self.assertEqual(ctx.exception.code, 409)
        self.assertEqual(seen[-1][1], "Bearer abc.def.ghi")

        # ?token= query param forwards token to Moonraker and rejects bad URL scheme with 400.
        req2 = urllib.request.Request(
            self.url + "/api/upgrade/url?token=oneshot123",
            data=json.dumps({"url": "https://example.invalid/fw.bin"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx2:
            urllib.request.urlopen(req2, timeout=10)
        self.assertEqual(ctx2.exception.code, 409)
        self.assertIn("token=oneshot123", seen[-1][0])

        req_bad = urllib.request.Request(
            self.url + "/api/upgrade/url",
            data=json.dumps({"url": "file:///etc/passwd"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx3:
            urllib.request.urlopen(req_bad, timeout=10)
        self.assertEqual(ctx3.exception.code, 400)

    def test_truncated_multipart_upload_rejected(self):
        self.serve(upgrade_upload={"upload_path": self.path("up.bin"), "shell": "true"})
        boundary = "----testbound"
        body = (
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="file"; filename="fw.bin"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n"
            "partial-content-no-closing-boundary"
        ).encode()
        req = urllib.request.Request(
            self.url + "/api/upgrade/upload",
            data=body,
            method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=10)
        self.assertEqual(ctx.exception.code, 400)
        self.assertFalse(os.path.exists(self.path("up.bin")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
