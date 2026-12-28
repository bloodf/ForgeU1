#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Exercise the shared Syncthing routes with nginx and two HTTP test servers."""

from contextlib import ExitStack, contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
from threading import Thread
import time
import unittest

OVERLAYS = Path(__file__).resolve().parents[2]
REPO = OVERLAYS.parents[1]
AUTH = OVERLAYS / "61-app-remote-screen/root/etc/nginx/fluidd.d/auth-check.conf"
SYNCTHING = OVERLAYS / "71-app-syncthing/root/etc/nginx/fluidd.d/syncthing.conf"
MAINSAIL = OVERLAYS / "63-app-mainsail/root/etc/nginx/sites-available/mainsail"
FLUIDD_PATCH = REPO / "overlays/common/04-nginx-fluidd.d/patches/04-nginx-fluidd-d.patch"
FLUIDD = Path(os.environ.get("FLUIDD_STOCK_SITE", str(
    REPO / "tmp/extracted-2.2.0/rootfs/etc/nginx/sites-available/fluidd"
)))
NGINX = os.environ.get("NGINX") or shutil.which("nginx")


class QuietHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Moonraker(QuietHandler):
    def do_GET(self):
        authorized = (
            self.path == "/server/info" and (
                self.headers.get("Authorization") == "Bearer valid-jwt"
                or self.headers.get("X-Api-Key") == "valid-key"
            )
        ) or self.path == "/server/info?token=valid-oneshot"
        self.send_response(204 if authorized else 401)
        self.end_headers()


class Syncthing(QuietHandler):
    def do_GET(self):
        if self.path == "/redirect":
            self.send_response(307)
            self.send_header("Location", "/next")
        else:
            self.send_response(200)
        self.send_header("Set-Cookie", "sessionid-TEST=session; Path=/")
        self.end_headers()
        self.wfile.write(json.dumps({
            "path": self.path,
            "host": self.headers.get("Host"),
            "authorization": self.headers.get("Authorization"),
            "api_key": self.headers.get("X-Api-Key"),
            "cookie": self.headers.get("Cookie"),
        }).encode())


@contextmanager
def serve(handler):
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


def request(port, path, **headers):
    connection = HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        return response.status, response.headers, response.read()
    finally:
        connection.close()


@unittest.skipUnless(NGINX, "install nginx with the auth_request module")
class SyncthingNginxTest(unittest.TestCase):
    def exercise_site(self, source, patches=()):
        with ExitStack() as stack:
            temp = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            moonraker = stack.enter_context(serve(Moonraker))
            syncthing = stack.enter_context(serve(Syncthing))
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                port = listener.getsockname()[1]

            site = temp / "site.conf"
            site.write_text(source.read_text())
            for patch in patches:
                subprocess.run(["patch", "--fuzz=0", str(site), "-i", str(patch)],
                               check=True, capture_output=True, text=True)

            includes = temp / "fluidd.d"
            includes.mkdir()
            shutil.copyfile(AUTH, includes / AUTH.name)
            (includes / SYNCTHING.name).write_text(SYNCTHING.read_text().replace(
                "127.0.0.1:8384", f"127.0.0.1:{syncthing}"
            ))
            config = re.sub(
                r"(?m)^    (?:listen [^;]+;\n(?:    listen [^;]+;\n)*"
                r"|include /oem/forgeu1-https/active/[^;]+;\n)",
                f"    listen 127.0.0.1:{port};\n", site.read_text(), count=1,
            ).replace("/etc/nginx/fluidd.d/", f"{includes}/")
            site.write_text(re.sub(
                r"(?m)^    error_log /var/log/nginx/[^;]+;",
                f"    error_log {temp}/error.log;", config,
            ))
            conf = temp / "nginx.conf"
            conf.write_text(f"""
pid {temp}/nginx.pid;
error_log stderr;
daemon off;
events {{}}
http {{
    access_log off;
    client_body_temp_path {temp}/client_body;
    proxy_temp_path {temp}/proxy;
    fastcgi_temp_path {temp}/fastcgi;
    uwsgi_temp_path {temp}/uwsgi;
    scgi_temp_path {temp}/scgi;
    map $http_upgrade $connection_upgrade {{ default upgrade; '' close; }}
    upstream apiserver {{ server 127.0.0.1:{moonraker}; }}
    upstream mjpgstreamer1 {{ server 127.0.0.1:1; }}
    upstream mjpgstreamer2 {{ server 127.0.0.1:1; }}
    upstream mjpgstreamer3 {{ server 127.0.0.1:1; }}
    upstream mjpgstreamer4 {{ server 127.0.0.1:1; }}
    include {site};
}}
""")
            command = [NGINX, "-e", "stderr", "-p", f"{temp}/", "-c", str(conf)]
            result = subprocess.run([*command, "-t"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            with subprocess.Popen(command, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.PIPE, text=True) as nginx:
                try:
                    self.wait_for_nginx(nginx, port)
                    self.check_requests(port)
                finally:
                    if nginx.poll() is None:
                        nginx.terminate()
                    nginx.communicate(timeout=5)

    def wait_for_nginx(self, nginx, port):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and nginx.poll() is None:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    return
            except ConnectionRefusedError:
                time.sleep(0.05)
        self.fail("nginx did not start")

    def check_requests(self, port):
        self.assertEqual(request(port, "/auth_check")[0], 404)
        for credentials in ({}, {"Authorization": "Bearer invalid"},
                            {"Cookie": "moonraker_token=expired"},
                            {"X-Api-Key": "invalid"}):
            with self.subTest(rejected=credentials):
                self.assertEqual(request(port, "/syncthing/", **credentials)[0], 401)

        cases = [
            ("/syncthing/", "/", {"Authorization": "Bearer valid-jwt"}),
            ("/syncthing/", "/", {"Cookie": "moonraker_token=valid-jwt"}),
            ("/syncthing/", "/", {"X-Api-Key": "valid-key", "Cookie": "moonraker_token=expired"}),
            ("/syncthing/rest/test?before=1&token=valid-oneshot&after=2",
             "/rest/test?before=1&after=2", {"Cookie": "moonraker_token=expired"}),
            ("/syncthing/?token=valid-oneshot", "/", {}),
        ]
        for path, upstream_path, credentials in cases:
            with self.subTest(path=path, credentials=credentials):
                status, headers, body = request(port, path, **credentials)
                self.assertEqual(status, 200, body)
                self.assertEqual(json.loads(body), {
                    "path": upstream_path, "host": "localhost",
                    "authorization": None, "api_key": None, "cookie": None,
                })
                self.assertEqual(headers["Set-Cookie"], "sessionid-TEST=session; Path=/syncthing/")

        login = {"Cookie": "moonraker_token=valid-jwt; sessionid-TEST=session; CSRF-Token-TEST=csrf"}
        status, headers, body = request(port, "/syncthing/redirect", **login)
        self.assertEqual(status, 307)
        self.assertTrue(headers["Location"].endswith("/syncthing/next"), headers["Location"])
        self.assertEqual(json.loads(body)["cookie"], "CSRF-Token-TEST=csrf; sessionid-TEST=session")
        status, headers, _ = request(port, "/syncthing?token=valid-oneshot")
        self.assertEqual(status, 308)
        self.assertTrue(headers["Location"].endswith("/syncthing/?token=valid-oneshot"))

    def test_mainsail_site(self):
        self.exercise_site(MAINSAIL)

    @unittest.skipUnless(FLUIDD.is_file(), "set FLUIDD_STOCK_SITE to the extracted stock site")
    def test_fluidd_site(self):
        self.exercise_site(FLUIDD, (FLUIDD_PATCH,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
