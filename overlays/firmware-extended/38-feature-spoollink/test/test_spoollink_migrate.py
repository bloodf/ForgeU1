#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Isolated tests for `spoollink_migrate.py` against a fake Spoolman HTTP server."""

import http.server
import json
import pathlib
import subprocess
import sys
import threading
import unittest
from urllib.parse import parse_qs, urlsplit

MIGRATE = pathlib.Path(__file__).resolve().parents[1] / "root/usr/local/bin/spoollink_migrate.py"


class FakeSpoolman(http.server.BaseHTTPRequestHandler):
    def reply(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        srv = self.server
        if url.path == "/api/v1/info":
            self.reply(srv.info_code, {"version": srv.version})
        elif url.path == "/api/v1/field/spool":
            self.reply(200, [{"key": "card_uids"}])
        elif url.path == "/api/v1/spool":
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            srv.queries.append(query)
            offset = 0 if srv.ignore_offset else int(query.get("offset", 0))
            self.reply(200, srv.spools[offset:offset + int(query["limit"])])
        else:
            self.reply(404, {})

    def change(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length)) if length else None
        self.server.changes.append((self.command, self.path, body))
        self.reply(200, {})

    do_POST = do_PATCH = do_DELETE = change

    def log_message(self, *args):
        pass


class MigrateTest(unittest.TestCase):
    def setUp(self):
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeSpoolman)
        self.srv.info_code, self.srv.version = 200, "0.27.0"
        self.srv.ignore_offset = False
        self.srv.spools, self.srv.queries, self.srv.changes = [], [], []
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def migrate(self, store):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(MIGRATE), "--host",
             f"http://127.0.0.1:{self.srv.server_port}", store],
            capture_output=True, text=True, timeout=60)
        return result.returncode, result.stdout

    def test_info_http_500_fails(self):
        self.srv.info_code = 500
        for store in ("card_uids", "native"):
            with self.subTest(store=store):
                code, out = self.migrate(store)
                self.assertEqual(code, 1, out)
                self.assertIn("HTTP 500", out)
        self.assertEqual(self.srv.changes, [])

    def test_server_without_native_tags(self):
        self.srv.version = "0.26.0"
        self.assertEqual(self.migrate("card_uids"), (0, "Moved 0 card(s) to card_uids.\n"))
        self.assertEqual(self.migrate("native")[0], 1)
        self.assertEqual(self.srv.changes, [])

    def test_spools_past_the_first_page_are_migrated(self):
        self.srv.spools = [{"id": i} for i in range(1, 2002)]
        self.srv.spools[-1]["extra"] = {"card_uids": '"04AABB"'}
        code, out = self.migrate("native")
        self.assertEqual((code, out), (0, "Moved 1 card(s) to native tags.\n"))
        self.assertEqual([q["offset"] for q in self.srv.queries], ["0", "1000", "2000"])
        self.assertTrue(all(q["allow_archived"] == "true" for q in self.srv.queries))
        self.assertEqual(self.srv.changes[0], ("POST", "/api/v1/spool/2001/tag", {"uid": "04AABB"}))

        self.srv.spools[-1] = {"id": 2001, "tags": [{"uid": "04AABB"}]}
        self.assertEqual(self.migrate("card_uids"), (0, "Moved 1 card(s) to card_uids.\n"))
        self.assertEqual(self.srv.changes[-1][:2], ("DELETE", "/api/v1/spool/2001/tag/04AABB"))

    def test_exact_page_ends_on_an_empty_page(self):
        self.srv.spools = [{"id": i} for i in range(1, 1001)]
        self.assertEqual(self.migrate("native")[0], 0)
        self.assertEqual([q["offset"] for q in self.srv.queries], ["0", "1000"])

    def test_server_ignoring_offset_fails_without_changes(self):
        self.srv.ignore_offset = True
        self.srv.spools = [{"id": i, "extra": {"card_uids": f'"{i:08X}"'}} for i in range(1, 1002)]
        code, out = self.migrate("native")
        self.assertEqual(code, 1, out)
        self.assertEqual(len(self.srv.queries), 2)
        self.assertEqual(self.srv.changes, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
