#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Contract tests for nginx auth_request blocks (JWT, cookie, X-Api-Key, oneshot)."""

import ipaddress
import json
import pathlib
import re
import secrets
import shlex
import subprocess
import tempfile
import unittest

OVERLAYS = pathlib.Path(__file__).resolve().parents[2]
FW_CONF = OVERLAYS / "02-firmware-config/root/etc/nginx/fluidd.d/firmware-config.conf"
AUTH_CHECK = OVERLAYS / "61-app-remote-screen/root/etc/nginx/fluidd.d/auth-check.conf"
REMOTE_SCREEN = OVERLAYS / "61-app-remote-screen/root/etc/nginx/fluidd.d/remote-screen.conf"
WEBCAM_AUTH = OVERLAYS / "63-app-mainsail/root/etc/nginx/fluidd.d/webcam-auth.conf"
CAMERA_CONTROLS = OVERLAYS / "60-app-camera/root/etc/nginx/fluidd.d/camera-controls.conf"
AUTH_CFG = OVERLAYS / "32-feature-klipper-tweaks/root/usr/local/share/firmware-config/tweaks/moonraker/authorization.cfg"


def strip_comments(text):
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def extract_location(code, header):
    idx = code.index(header)
    brace = code.index("{", idx)
    depth = 0
    for pos in range(brace, len(code)):
        if code[pos] == "{":
            depth += 1
        elif code[pos] == "}":
            depth -= 1
            if depth == 0:
                return code[brace + 1:pos]
    raise AssertionError(f"unclosed block: {header}")


def simulate_moonraker_auth(headers, query_token=None, cookie_token=None, api_key="secret-key",
                            valid_jwt="good-jwt", valid_oneshot="good-ost", force_logins=True,
                            enable_api_key=True, has_users=True):
    """Simulate nginx auth_check forwarding into Moonraker GET /server/info."""
    auth = headers.get("Authorization", "")
    if not auth and not headers.get("X-Api-Key") and not query_token and cookie_token:
        auth = f"Bearer {cookie_token}"
    if auth.startswith("Bearer "):
        return 200 if auth[7:] == valid_jwt else 401
    if query_token and query_token == valid_oneshot:
        return 200
    if enable_api_key and headers.get("X-Api-Key") == api_key:
        return 200
    if force_logins and has_users:
        return 401
    return 200


class NginxAuthContractsTest(unittest.TestCase):
    def assert_cookie_fallback(self, body, cookie_var, auth_var):
        cookie = body.index(f'set ${cookie_var} "Bearer $cookie_moonraker_token";')
        fallback = body.index(f'set ${auth_var} ${cookie_var};')
        self.assertIn(f'set ${auth_var} $http_authorization;', body[:fallback])
        self.assertIn(f'if (${auth_var} = "")', body[:fallback])
        for condition in ('$http_x_api_key != ""', '$request_uri ~ "[?&](token=[^&]+)"'):
            guard = extract_location(body[cookie:fallback], f"if ({condition})")
            self.assertIn(f'set ${cookie_var} "";', guard)

    def assert_valid_auth_block(self, path, header, cookie_var, auth_var, token_var):
        code = strip_comments(path.read_text(encoding="utf-8"))
        self.assertNotRegex(code, r"(?m)^\s*map\s")
        body = extract_location(code, header)
        self.assert_cookie_fallback(body, cookie_var, auth_var)
        self.assertIn("internal;", body)
        self.assertIn("proxy_method GET;", body)
        self.assertIn(f'set ${token_var} "";', body)
        self.assertIn('if ($request_uri ~ "[?&](token=[^&]+)")', body)
        self.assertIn(f'set ${token_var} "?$1";', body)
        self.assertIn(f"proxy_pass http://apiserver/server/info${token_var};", body)
        self.assertNotIn("/access/user", body)
        self.assertIn("proxy_pass_request_body off;", body)
        self.assertIn('proxy_set_header Content-Length "";', body)
        self.assertIn(f'set ${cookie_var} "Bearer $cookie_moonraker_token";', body)
        self.assertIn(f"proxy_set_header Authorization ${auth_var};", body)
        self.assertIn("proxy_set_header X-Api-Key $http_x_api_key;", body)
        self.assertIn("proxy_set_header X-Real-IP $remote_addr;", body)
        self.assertIn("proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;", body)
        for if_body in re.findall(r"if \([^)]*\) \{(.*?)\}", body, re.S):
            for stmt in filter(None, (s.strip() for s in if_body.split(";"))):
                self.assertTrue(stmt.startswith("set "), stmt)

    def test_firmware_config_auth_check_and_api_proxy(self):
        self.assert_valid_auth_block(
            FW_CONF, "location = /firmware-config/auth_check {",
            "fwcfg_cookie_auth", "fwcfg_auth", "fwcfg_token_arg"
        )
        code = strip_comments(FW_CONF.read_text(encoding="utf-8"))
        api_body = extract_location(code, "location /firmware-config/api/ {")
        self.assertIn("auth_request /firmware-config/auth_check;", api_body)
        self.assertIn("proxy_set_header Authorization $http_authorization;", api_body)
        self.assertIn("proxy_set_header X-Api-Key $http_x_api_key;", api_body)

    def test_admin_password_goes_to_curl_over_stdin(self):
        security = (OVERLAYS / "02-firmware-config/root/usr/local/share/firmware-config/functions"
                    / "15_settings_security.yaml").read_text(encoding="utf-8")
        post = next(line for line in security.splitlines() if 'POST "$URL/access/user"' in line)
        password = secrets.token_hex(8)
        curl_path = "/usr/local/bin/curl "
        self.assertIn(curl_path, post)
        with tempfile.TemporaryDirectory() as tmp:
            curl = pathlib.Path(tmp, "curl")
            curl.write_text(
                "#!/bin/sh\n"
                "printf '%s\\0' \"$@\" > curl.argv\n"
                "cat > curl.stdin\n",
                encoding="utf-8",
            )
            curl.chmod(0o755)
            post = post.replace(curl_path, f"{shlex.quote(str(curl))} ", 1)
            subprocess.run(
                ["sh", "-ec", f'read -r PASSWORD\nURL=http://127.0.0.1:1\n{post}'],
                cwd=tmp,
                input=f"{password}\n",
                text=True,
                check=True,
                timeout=5,
            )
            argv = pathlib.Path(tmp, "curl.argv").read_text(encoding="utf-8").split("\0")[:-1]
            self.assertEqual(argv, [
                "-s", "-X", "POST", "http://127.0.0.1:1/access/user",
                "-H", "Content-Type: application/json", "--data-binary", "@-",
            ])
            stdin = pathlib.Path(tmp, "curl.stdin").read_text(encoding="utf-8")
            self.assertEqual(json.loads(stdin), {"username": "admin", "password": password})

    def test_firmware_config_auth_check_when_moonraker_is_down(self):
        code = strip_comments(FW_CONF.read_text(encoding="utf-8"))
        body = extract_location(code, "location = /firmware-config/auth_check {")
        self.assertIn("error_page 502 504 = @fwcfg_auth_down;", body)
        security = (OVERLAYS / "02-firmware-config/root/usr/local/share/firmware-config/functions"
                    / "15_settings_security.yaml").read_text(encoding="utf-8")
        auth_cfg = re.search(r"test -f (\S+/authorization\.cfg) && echo \"enabled\"", security).group(1)
        down = extract_location(code, "location @fwcfg_auth_down {")
        match = re.match(
            r"^\s*internal;\s*if \(-f " + re.escape(auth_cfg) +
            r"\) \{\s*return 401;\s*\}\s*"
            r'if \(\$remote_addr !~\* "([^"]+)"\) \{\s*return 401;\s*\}\s*'
            r"return 204;\s*$",
            down,
        )
        self.assertIsNotNone(match, down)
        pattern = match.group(1)
        trusted_nets = tuple(ipaddress.ip_network(n) for n in (
            "10.0.0.0/8",
            "127.0.0.0/8",
            "169.254.0.0/16",
            "172.16.0.0/12",
            "192.168.0.0/16",
            "100.64.0.0/10",
            "fe80::/10",
            "::1/128",
        ))
        addrs = (
            "10.0.0.1", "10.255.255.254",
            "127.0.0.1", "127.255.255.254",
            "169.254.0.1", "169.254.255.254",
            "172.16.0.0", "172.24.10.5", "172.31.255.255",
            "192.168.0.1", "192.168.255.254",
            "100.64.0.0", "100.100.100.200", "100.127.255.255",
            "fe80::1", "febf::1234", "FE80::1",
            "::1",
            "::ffff:192.168.1.5", "::ffff:10.0.0.1", "::ffff:100.64.0.1", "::ffff:8.8.8.8",
            "9.255.255.255", "11.0.0.1",
            "126.255.255.255", "128.0.0.1",
            "169.253.255.255", "169.255.0.1",
            "172.15.255.255", "172.32.0.1",
            "192.167.255.255", "192.169.0.1",
            "100.63.255.255", "100.128.0.1",
            "8.8.8.8", "1.1.1.1",
            "::2", "::10", "fe7f::1", "fec0::1", "fd00::1", "2001:db8::1",
        )
        for addr in addrs:
            ip = ipaddress.ip_address(addr)
            check_ip = ip.ipv4_mapped if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped else ip
            expected = any(check_ip in net for net in trusted_nets)
            with self.subTest(addr):
                self.assertEqual(bool(re.search(pattern, addr, re.I)), expected)

    def test_remote_screen_auth_check(self):
        self.assert_valid_auth_block(
            AUTH_CHECK, "location = /auth_check {",
            "auth_check_cookie", "auth_check_header", "auth_check_token_arg"
        )

    def test_remote_screen_touch_refuses_other_sites(self):
        code = strip_comments(REMOTE_SCREEN.read_text(encoding="utf-8"))
        body = extract_location(code, "location /screen/touch {")
        self.assertIn("auth_request /auth_check;", body)
        guard = re.search(r'if \(\$http_sec_fetch_site ~\* "([^"]+)"\) \{\s*return 403;\s*\}', body)
        self.assertIsNotNone(guard)
        for value, refused in (("cross-site", True), ("same-site", True), ("Cross-Site", True),
                               ("same-origin", False), ("none", False), ("", False)):
            with self.subTest(value):
                self.assertEqual(bool(re.search(guard.group(1), value, re.I)), refused)

        self.assertIn('set $screen_touch_origin "$http_origin|$http_host";', body)
        origin = re.search(r'if \(\$screen_touch_origin !~\* "([^"]+)"\) \{\s*return 403;\s*\}', body)
        self.assertIsNotNone(origin)
        for value, allowed in (
            ("|10.0.0.1", True),
            ("http://10.0.0.1|10.0.0.1", True),
            ("https://10.0.0.1|10.0.0.1", True),
            ("http://U1.local|u1.local", True),
            ("http://10.0.0.1:8080|10.0.0.1:8080", True),
            ("http://[::1]:80|[::1]:80", True),
            ("https://u1.example.ts.net|u1.example.ts.net", True),
            ("http://evil.com|10.0.0.1", False),
            ("null|10.0.0.1", False),
            ("http://10.0.0.1.evil.com|10.0.0.1", False),
            ("http://10.0.0.1:8080|10.0.0.1", False),
            ("http://10.0.0.1@evil.com|10.0.0.1", False),
            ("http://user@10.0.0.1|user@10.0.0.1", False),
            ("http://10.0.0.1/|10.0.0.1", False),
            ("http://10.0.0.1/|10.0.0.1/", False),
        ):
            with self.subTest(value):
                self.assertEqual(bool(re.search(origin.group(1), value, re.I)), allowed)

    def test_webcam_auth_check(self):
        self.assert_valid_auth_block(
            WEBCAM_AUTH, "location = /webcam_auth_check {",
            "webcam_cookie_auth", "webcam_auth", "webcam_token_arg"
        )

    def test_camera_controls_forward_query_once(self):
        code = strip_comments(CAMERA_CONTROLS.read_text(encoding="utf-8"))
        for suffix, endpoint in (("", "internal"), ("2", "usb")):
            body = extract_location(code, f"location = /webcam{suffix}/api/controls {{")
            self.assert_cookie_fallback(body, f"camctrl{suffix}_cookie_auth", f"camctrl{suffix}_auth")
            self.assertNotIn("auth_request", body)
            self.assertIn(f"proxy_pass http://apiserver/server/camera_controls/{endpoint}$is_args$args;", body)
            self.assertIn(f"proxy_set_header Authorization $camctrl{suffix}_auth;", body)
            self.assertIn("proxy_set_header X-Api-Key $http_x_api_key;", body)

    def test_authorization_cfg_enables_api_key(self):
        text = AUTH_CFG.read_text(encoding="utf-8")
        self.assertIn("force_logins: true", text)
        self.assertIn("enable_api_key: true", text)

    def test_auth_semantics_matrix(self):
        self.assertEqual(simulate_moonraker_auth({"Authorization": "Bearer good-jwt"}), 200)
        self.assertEqual(simulate_moonraker_auth({}, cookie_token="good-jwt"), 200)
        self.assertEqual(simulate_moonraker_auth({"X-Api-Key": "secret-key"}), 200)
        self.assertEqual(simulate_moonraker_auth({}, query_token="good-ost"), 200)
        self.assertEqual(simulate_moonraker_auth({"X-Api-Key": "secret-key"}, cookie_token="expired"), 200)
        self.assertEqual(simulate_moonraker_auth({}, query_token="good-ost", cookie_token="expired"), 200)
        self.assertEqual(simulate_moonraker_auth({"Authorization": "Bearer expired", "X-Api-Key": "secret-key"}), 401)
        self.assertEqual(simulate_moonraker_auth({}, cookie_token="expired"), 401)
        self.assertEqual(simulate_moonraker_auth({}), 401)
        self.assertEqual(simulate_moonraker_auth({"X-Api-Key": "wrong"}), 401)
        self.assertEqual(simulate_moonraker_auth({"Authorization": "Bearer bad"}, cookie_token="good-jwt"), 401)
        self.assertEqual(simulate_moonraker_auth({}, force_logins=False), 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
