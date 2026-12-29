#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise the HTTPS listeners and real auth snippets with nginx on Linux."""

from http.client import HTTPConnection, HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import os
import re
import runpy
import shlex
import shutil
import socket
import ssl
import subprocess
import tempfile
import threading
import unittest


OVERLAY = Path(__file__).resolve().parents[1]
OVERLAYS = OVERLAY.parent
MANAGER = OVERLAY / "root/usr/local/sbin/forgeu1-https"
MAINSAIL = OVERLAYS / "63-app-mainsail/root/etc/nginx/sites-available/mainsail"
SNIPPETS = (
    (OVERLAY, "acme-http.conf"),
    (OVERLAYS / "02-firmware-config", "firmware-config.conf"),
    (OVERLAYS / "61-app-remote-screen", "auth-check.conf"),
    (OVERLAYS / "63-app-mainsail", "webcam-auth.conf"),
    (OVERLAYS / "71-app-syncthing", "syncthing.conf"),
    (OVERLAYS / "72-app-ai-assistant", "ai-assistant.conf"),
)
REMOTE = "127.0.0.2"
COOKIE = {"Cookie": "moonraker_token=test-login-token"}
PROTECTED = ("/firmware-config/api/settings", "/syncthing/", "/ai-assistant/status", "/webcam/")


class AppBoundary(BaseHTTPRequestHandler):
    def do_GET(self):
        status = 200
        if self.path.startswith("/server/info"):
            authenticated = (
                self.headers.get("Authorization") == "Bearer test-login-token"
                or self.headers.get("X-Api-Key") == "test-api-key"
                or self.path == "/server/info?token=test-oneshot"
            )
            status = 200 if authenticated else 401
        if self.path == "/websocket" and self.headers.get("Upgrade") == "websocket":
            self.send_response(101)
            self.send_header("Upgrade", "websocket")
            self.send_header("Connection", "Upgrade")
            self.end_headers()
            return
        self.send_response(status)
        self.end_headers()
        self.wfile.write(b"app")

    def log_message(self, *_):
        pass


class HttpsContractTest(unittest.TestCase):
    def setUp(self):
        nginx = shutil.which("nginx")
        self.assertIsNotNone(nginx, "Install nginx with http_ssl and http_auth_request.")
        directory = tempfile.TemporaryDirectory(prefix="forgeu1-https-test-")
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.tmp.chmod(0o755)
        self.addCleanup(os.umask, os.umask(0o077))
        self.state = self.tmp / "state"
        self.state.mkdir()
        self.active = self.state / "active"
        self.webroot = self.tmp / "challenge"
        self.webroot.mkdir(mode=0o755)
        self.webroot.chmod(0o755)
        self.recovery = self.tmp / "recover"
        self.ports = {}
        with socket.socket() as http, socket.socket() as tls, socket.socket() as check:
            for port, reserved in ((80, http), (443, tls), (4443, check)):
                reserved.bind(("", 0))
                self.ports[port] = reserved.getsockname()[1]

        app = ThreadingHTTPServer(("127.0.0.1", 0), AppBoundary)
        self.addCleanup(app.server_close)
        threading.Thread(target=app.serve_forever, daemon=True).start()
        self.addCleanup(app.shutdown)
        upstream = f"127.0.0.1:{app.server_port}"
        snippets = self.tmp / "fluidd.d"
        snippets.mkdir()
        for overlay, filename in SNIPPETS:
            source = (overlay / "root/etc/nginx/fluidd.d" / filename).read_text()
            source = source.replace("/run/forgeu1-acme-webroot", str(self.webroot))
            source = source.replace("127.0.0.1:9091", upstream).replace("127.0.0.1:8384", upstream)
            (snippets / filename).write_text(source)

        site = MAINSAIL.read_text().replace("/oem/forgeu1-https", str(self.state))
        site = site.replace("/etc/nginx/fluidd.d", str(snippets))
        site = site.replace("/var/log/nginx/mainsail-error.log", str(self.tmp / "error.log"))
        site = site.replace("/home/lava/mainsail", str(self.webroot))
        site = site.replace("location /webcam/ {", "location /webcam/ {\n        auth_request /webcam_auth_check;")
        (self.tmp / "site.conf").write_text(site)
        shared = (OVERLAY / "root/etc/nginx/conf.d/https-servers.conf").read_text()
        (self.tmp / "https-servers.conf").write_text(shared.replace("/oem/forgeu1-https", str(self.state)))
        upstreams = "".join(f"upstream {name} {{ server {upstream}; }}\n"
                            for name in ("apiserver", *(f"mjpgstreamer{i}" for i in range(1, 5))))
        pid = self.tmp / "nginx.pid"
        config = self.tmp / "nginx.conf"
        config.write_text(f"""
pid {pid};
error_log {self.tmp}/error.log;
events {{}}
http {{
    access_log off;
    client_body_temp_path {self.tmp}/client_temp;
    proxy_temp_path {self.tmp}/proxy_temp;
    fastcgi_temp_path {self.tmp}/fastcgi_temp;
    uwsgi_temp_path {self.tmp}/uwsgi_temp;
    scgi_temp_path {self.tmp}/scgi_temp;
    map $http_upgrade $connection_upgrade {{ default upgrade; '' close; }}
    {upstreams}
    include {self.tmp}/https-servers.conf;
    include {self.tmp}/site.conf;
}}
""")
        self.nginx = [nginx, "-p", str(self.tmp), "-c", str(config)]
        self.addCleanup(self.stop_nginx)
        init = self.tmp / "restart"
        cmd = shlex.join(self.nginx)
        init.write_text(f"""#!/bin/sh
if [ -s {pid} ]; then
    {cmd} -s stop >/dev/null 2>&1 || exit
    for step in 1 2 3 4 5 6 7 8 9 10; do
        [ -s {pid} ] || break
        sleep 0.1
    done
fi
exec {cmd}
""")
        init.chmod(0o700)

        self.run_action = runpy.run_path(str(MANAGER))["run"]
        manager = self.run_action.__globals__
        render = manager["render"]

        def render_on_test_ports(generation, policy):
            render(generation, policy)
            for path in generation.glob("*.conf"):
                code = re.sub(r"(listen (?:\S+:)?|\$host:)(80|443|4443)\b",
                              lambda match: f"{match[1]}{self.ports[int(match[2])]}", path.read_text())
                path.write_text(code)

        self.addCleanup(patch.stopall)
        patch.dict(manager, ROOT=self.state, WEBROOT=self.webroot, RECOVERY=self.recovery,
                   CHALLENGE=snippets / "acme-http.conf", NGINX=self.nginx,
                   TLS_LOCAL=("127.0.0.1", self.ports[443]), ACME=self.tmp / "acme.sh",
                   INIT=str(init), render=render_on_test_ports).start()
        self.SetupError = manager["SetupError"]
        self.write_settings('{"names": ["127.0.0.2"]}')
        self.run_action("boot")
        self.command(*self.nginx, "-t")
        self.command(*self.nginx)

    def command(self, *args):
        result = subprocess.run(args, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def stop_nginx(self):
        if (self.tmp / "nginx.pid").exists():
            self.command(*self.nginx, "-s", "stop")

    def write_settings(self, value):
        (self.state / "settings.json").write_text(value)

    def request(self, port, path, *, headers=None, host=REMOTE, client=None):
        if port == 80:
            connection = HTTPConnection(host, self.ports[port], timeout=4)
        else:
            context = ssl.create_default_context(cafile=self.active / "fullchain.pem")
            if client is not None:
                context.load_cert_chain(*client)
            connection = HTTPSConnection(host, self.ports[port], timeout=4, context=context)
        try:
            connection.request("GET", path, headers=headers or {})
            with connection.getresponse() as response:
                return response.status, response.getheader("Location"), response.read()
        finally:
            connection.close()

    def make_client(self, name):
        ca = self.tmp / f"{name}-ca.pem"
        issuer = self.tmp / f"{name}-ca.key"
        key, csr, cert = (self.tmp / f"{name}.{ext}" for ext in ("key", "csr", "pem"))
        self.command("openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt",
                     "ec_paramgen_curve:prime256v1", "-nodes", "-days", "1",
                     "-subj", f"/CN={name} CA", "-addext", "basicConstraints=critical,CA:TRUE",
                     "-keyout", issuer, "-out", ca)
        self.command("openssl", "req", "-newkey", "ec", "-pkeyopt",
                     "ec_paramgen_curve:prime256v1", "-nodes", "-subj", f"/CN={name}",
                     "-keyout", key, "-out", csr)
        ext = self.tmp / "client-ext.cnf"
        ext.write_text("basicConstraints=critical,CA:FALSE\nextendedKeyUsage=clientAuth\n")
        self.command("openssl", "x509", "-req", "-in", csr, "-CA", ca, "-CAkey", issuer,
                     "-CAcreateserial", "-days", "1", "-extfile", ext, "-out", cert)
        return ca, (cert, key)

    def test_disabled_then_https_keeps_existing_auth(self):
        self.assertEqual(self.request(80, PROTECTED[0], headers=COOKIE)[0], 200)
        self.assertEqual(self.request(80, PROTECTED[0])[0], 401)
        self.assertEqual((self.active / "mainsail.conf").read_text().strip(),
                         f"listen {self.ports[80]} default_server;")
        self.assertEqual((self.active / "fluidd.conf").read_text().splitlines(),
                         [f"listen {self.ports[80]};", f"listen [::]:{self.ports[80]};"])
        self.run_action("self-signed")
        for path in PROTECTED:
            with self.subTest(path=path):
                self.assertEqual(self.request(80, path, headers={"Host": "localhost", **COOKIE})[:2],
                                 (302, f"https://localhost{path}"))
                self.assertEqual(self.request(443, path)[0], 401)
                self.assertEqual(self.request(443, path, headers=COOKIE)[0], 200)
        self.assertEqual(self.request(443, PROTECTED[0], headers={"X-Api-Key": "test-api-key"})[0], 200)
        self.assertEqual(self.request(443, "/syncthing/?token=test-oneshot")[0], 200)
        self.assertEqual(self.request(443, "/firmware-config/auth_check", headers=COOKIE)[0], 404)
        self.assertEqual(self.request(443, "/websocket", headers={
            "Upgrade": "websocket", "Connection": "Upgrade",
        })[0], 101)
        challenge = self.webroot / ".well-known/acme-challenge"
        challenge.mkdir(parents=True)
        challenge.parent.chmod(0o755)
        challenge.chmod(0o755)
        (challenge / "sample").write_text("test ACME authorization")
        (challenge / "sample").chmod(0o644)
        self.assertEqual(self.request(80, "/.well-known/acme-challenge/sample")[2],
                         b"test ACME authorization")

    def test_preflight_then_mtls_and_recovery(self):
        self.run_action("self-signed")
        with self.assertRaisesRegex(self.SetupError, "Start preflight"):
            self.run_action("required")
        ca, client = self.make_client("trusted")
        _, stranger = self.make_client("untrusted")
        shutil.copyfile(ca, self.state / "client-ca.pem")
        self.run_action("preflight")
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 200)
        self.assertEqual(self.request(443, "/https-check")[:2],
                         (302, f"https://{REMOTE}:{self.ports[4443]}/https-check"))
        self.assertIn(b"NONE", self.request(4443, "/https-check")[2])
        self.assertIn(b"SUCCESS", self.request(4443, "/https-check", client=client)[2])
        self.assertIn(b"FAILED:", self.request(4443, "/https-check", client=stranger)[2])
        self.assertEqual(self.request(4443, PROTECTED[0], headers=COOKIE, client=client)[0], 404)
        (self.state / "client-ca.pem").write_text("replace candidate only")
        self.run_action("required")
        self.assertEqual(self.request(80, PROTECTED[0], headers=COOKIE)[0], 302)
        self.assertEqual(self.request(80, PROTECTED[0], host="127.0.0.1", headers=COOKIE)[0], 200)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 400)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE, client=stranger)[0], 400)
        self.assertEqual(self.request(443, PROTECTED[0], client=client)[0], 401)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE, client=client)[0], 200)
        with self.assertRaises(ConnectionRefusedError):
            self.request(4443, "/https-check", client=client)
        self.recovery.touch()
        self.run_action("recover")
        self.assertFalse(self.recovery.exists())
        self.assertEqual(self.request(80, PROTECTED[0], headers=COOKIE)[0], 200)
        with self.assertRaises(ConnectionRefusedError):
            socket.create_connection((REMOTE, self.ports[443]), timeout=4)

    def test_invalid_update_keeps_active_certificate(self):
        self.run_action("self-signed")
        previous = self.active.readlink()
        cert = (self.active / "fullchain.pem").read_bytes()
        key = (self.active / "key.pem").read_bytes()
        (self.state / "fullchain.pem").write_bytes(cert)
        (_, (_, different_key)) = self.make_client("different")
        shutil.copyfile(different_key, self.state / "key.pem")
        with self.assertRaisesRegex(self.SetupError, "nginx rejected"):
            self.run_action("manual")
        self.assertEqual(self.active.readlink(), previous)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 200)
        (self.state / "key.pem").write_bytes(key)
        self.run_action("manual")
        previous = self.active.readlink()
        self.run_action("update")
        self.assertNotEqual(self.active.readlink(), previous)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 200)
        self.assertEqual((self.active / "key.pem").stat().st_mode & 0o777, 0o600)

    def test_acme_install_and_renewal_reload(self):
        # Stand in for the ACME client at its CLI and certificate-output boundary.
        acme = self.tmp / "acme.sh"
        acme.write_text("""#!/bin/sh
while [ "$#" -gt 0 ]; do
    case "$1" in
        --keylength) keylength="$2"; shift ;;
        --cert-home) home="$2"; shift ;;
        -d) domain="$2"; shift ;;
    esac
    shift
done
[ "$keylength" = "ec-384" ] || exit 1
[ "$domain" = "printer.example.net" ] || exit 1
dir="$home/${domain}_ecc"
mkdir -p "$dir" || exit
exec openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:secp384r1 \
    -nodes -days 1 -subj "/CN=$domain" -addext "subjectAltName=IP:127.0.0.2" \
    -keyout "$dir/$domain.key" -out "$dir/fullchain.cer"
""")
        acme.chmod(0o700)
        self.write_settings('{"acme": {"domains": ["printer.example.net"]}}')
        self.run_action("acme")
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 200)
        old_cert = (self.active / "fullchain.pem").read_bytes()
        old_pid = (self.tmp / "nginx.pid").read_text()
        self.write_settings('{"acme": {"domains": ["unapplied.example.net"]}}')
        self.run_action("cron")
        self.assertNotEqual((self.active / "fullchain.pem").read_bytes(), old_cert)
        self.assertEqual((self.tmp / "nginx.pid").read_text(), old_pid)
        self.assertEqual(self.request(443, PROTECTED[0], headers=COOKIE)[0], 200)


if __name__ == "__main__":
    unittest.main()
