#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Isolated tests for bespok3d-pkg catalog parsing, verification, placement and removal."""

import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

TEST_DIR = os.path.dirname(os.path.realpath(__file__))
OVERLAY_DIR = os.path.dirname(TEST_DIR)
BESPOK3D_PKG = os.path.join(OVERLAY_DIR, "root/usr/local/bin/bespok3d-pkg")


def make_b3(dest, manifest, files, extra_zip_entries=None):
    file_entries = []
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, content in files.items():
            raw = content.encode("utf-8") if isinstance(content, str) else content
            info = zipfile.ZipInfo(rel)
            info.external_attr = (0o755 if rel.startswith("files/bin/") else 0o644) << 16
            zf.writestr(info, raw)
            file_entries.append({
                "path": rel,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "mode": "755" if rel.startswith("files/bin/") else "644",
            })
        for info, raw in extra_zip_entries or []:
            zf.writestr(info, raw)
        full_manifest = dict(manifest)
        full_manifest.setdefault("files", file_entries)
        zf.writestr("manifest.json", json.dumps(full_manifest))
    return full_manifest


class Bespok3dPkgTest(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.tmp = td.name
        self.root = os.path.join(self.tmp, "bespok3d")
        self.nginx = os.path.join(self.tmp, "nginx")
        self.klipper_cfg = os.path.join(self.tmp, "klipper_cfg")
        self.moonraker_cfg = os.path.join(self.tmp, "moonraker_cfg")
        self.klipper_extras = os.path.join(self.tmp, "klipper_extras")
        self.moonraker_comp = os.path.join(self.tmp, "moonraker_comp")
        self.ui_modules = os.path.join(self.tmp, "ui_modules")
        self.cfg = os.path.join(self.tmp, "extended2.cfg")
        self.downloads = os.path.join(self.tmp, "downloads")
        for d in (
            self.nginx,
            self.klipper_cfg,
            self.moonraker_cfg,
            self.klipper_extras,
            self.moonraker_comp,
            self.ui_modules,
            self.downloads,
        ):
            os.makedirs(d, exist_ok=True)
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write("[components]\nbespok3d_plugins: true\n")

        self.init_stub = os.path.join(self.tmp, "init-stub")
        with open(self.init_stub, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\necho \"$2: running\"\nexit 0\n")
        os.chmod(self.init_stub, 0o755)

        self.curl_stub = os.path.join(self.tmp, "curl-stub")
        with open(self.curl_stub, "w", encoding="utf-8") as f:
            f.write(
                "#!/usr/bin/env python3\n"
                "import os, shutil, sys\n"
                "args = sys.argv[1:]\n"
                "out = args[args.index('-o') + 1]\n"
                "url = args[-1]\n"
                "src = os.path.join(os.environ['FAKE_DL_DIR'], url.rsplit('/', 1)[-1])\n"
                "shutil.copyfile(src, out)\n"
            )
        os.chmod(self.curl_stub, 0o755)

        # Stands in for `nginx -t`: fails when a snippet contains `broken`.
        self.nginx_test = os.path.join(self.tmp, "nginx-test")
        with open(self.nginx_test, "w", encoding="utf-8") as f:
            f.write(f'if cat "{self.nginx}"/* 2>/dev/null | grep -q broken; then echo "unknown directive" >&2; exit 1; fi\n')

        self.env = {
            **os.environ,
            "BESPOK3D_ROOT": self.root,
            "BESPOK3D_NGINX_DIR": self.nginx,
            "BESPOK3D_KLIPPER_CFG_DIR": self.klipper_cfg,
            "BESPOK3D_MOONRAKER_CFG_DIR": self.moonraker_cfg,
            "BESPOK3D_KLIPPER_EXTRAS_DIR": self.klipper_extras,
            "BESPOK3D_MOONRAKER_COMPONENTS_DIR": self.moonraker_comp,
            "BESPOK3D_UI_MODULES_DIR": self.ui_modules,
            "BESPOK3D_EXTENDED_CFG": self.cfg,
            "BESPOK3D_CURL": self.curl_stub,
            "BESPOK3D_INIT_SCRIPT": self.init_stub,
            "BESPOK3D_INDEX_URL": "https://example.invalid/index.json",
            "BESPOK3D_NGINX_TEST_CMD": f"sh {self.nginx_test}",
            "FAKE_DL_DIR": self.downloads,
        }

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", BESPOK3D_PKG, *args],
            env=self.env,
            capture_output=True,
            text=True,
        )

    def write_index(self, plugins):
        with open(os.path.join(self.downloads, "index.json"), "w", encoding="utf-8") as f:
            json.dump({"schema_version": 1, "name": "Bespok3d", "plugins": plugins}, f)

    def test_refresh_conflict_guard_and_status(self):
        self.write_index([
            {
                "name": "panda-pwr",
                "title": "Panda PWR",
                "version": "0.1.0",
                "tagline": "Power monitoring",
                "category": "system",
                "download_url": "https://example.invalid/panda-pwr-0.1.0.b3",
            },
            {
                "name": "fluidd",
                "title": "Fluidd",
                "version": "0.3.0",
                "download_url": "https://example.invalid/fluidd-0.3.0.b3",
            },
            {
                "name": "u1-base-foo",
                "title": "U1 Base Foo",
                "version": "0.1.0",
                "download_url": "https://example.invalid/u1-base-foo.b3",
            },
        ])
        res = self.run_cli("refresh")
        self.assertEqual(res.returncode, 0, res.stderr)

        st = json.loads(self.run_cli("status", "--json").stdout)
        by_name = {c["name"]: c for c in st["catalog"]}
        self.assertEqual(by_name["panda-pwr"]["compatibility"], "compatible")
        self.assertEqual(by_name["fluidd"]["compatibility"], "included_in_forgeu1")
        self.assertEqual(by_name["u1-base-foo"]["compatibility"], "included_in_forgeu1")

        bad = self.run_cli("install", "fluidd")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("already included in ForgeU1", bad.stderr)

    def test_install_update_and_clean_uninstall(self):
        fp = "a" * 64
        files = {
            "files/bin/sample-app": "#!/bin/sh\necho ok\n",
            "files/etc/nginx/locations/sample.conf": "location /sample/ { alias $BESPOK3D/var/lib/sample/; }\n",
            "files/klipper/sample.cfg": "# sample $BESPOK3D\n",
            "files/moonraker/sample.cfg": "[update_manager sample]\n",
            "files/extras/sample_extra.py": "# extra\n",
            "files/components/sample_comp.py": "# comp\n",
            "files/ui/sample.js": "console.log('ok');\n",
        }
        make_b3(
            os.path.join(self.downloads, "sample-0.1.0.b3"),
            {
                "name": "sample",
                "title": "Sample",
                "version": "0.1.0",
                "author": "tester",
                "fingerprint": fp,
                "endpoints": [{"label": "Sample", "path": "/sample/"}],
                "install": {
                    "data": ["sample"],
                    "place": [
                        {"class": "system-bin", "src": "files/bin/sample-app"},
                        {"class": "web-location", "src": "files/etc/nginx/locations/sample.conf"},
                        {"class": "klipper-config", "src": "files/klipper/sample.cfg"},
                        {"class": "moonraker-config", "src": "files/moonraker/sample.cfg"},
                        {"class": "klipper-extra", "src": "files/extras/sample_extra.py"},
                        {"class": "moonraker-component", "src": "files/components/sample_comp.py"},
                        {"class": "ui-module", "src": "files/ui/sample.js"},
                    ],
                    "service": [
                        {"name": "sample", "command": "$BESPOK3D/bin/sample-app", "args": ["--port", "9001"], "ports": [9001]}
                    ],
                },
            },
            files,
        )
        self.write_index([{
            "name": "sample",
            "title": "Sample",
            "version": "0.1.0",
            "fingerprint": fp,
            "download_url": "https://example.invalid/sample-0.1.0.b3",
        }])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("install", "sample")
        self.assertEqual(res.returncode, 0, res.stderr)

        nginx_conf = os.path.join(self.nginx, "bespok3d-sample-sample.conf")
        self.assertTrue(os.path.islink(nginx_conf))
        with open(nginx_conf, "r", encoding="utf-8") as f:
            self.assertIn(self.root, f.read())
        self.assertTrue(os.path.islink(os.path.join(self.klipper_cfg, "bespok3d-sample-sample.cfg")))
        self.assertTrue(os.path.islink(os.path.join(self.moonraker_cfg, "bespok3d-sample-sample.cfg")))
        self.assertTrue(os.path.islink(os.path.join(self.klipper_extras, "sample_extra.py")))
        self.assertTrue(os.path.islink(os.path.join(self.moonraker_comp, "sample_comp.py")))
        self.assertTrue(os.path.islink(os.path.join(self.ui_modules, "sample.js")))
        svc_file = os.path.join(self.root, "services/sample.json")
        self.assertTrue(os.path.isfile(svc_file))
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.root, "bin/sample-app")).st_mode), 0o755)

        # Update detection
        make_b3(
            os.path.join(self.downloads, "sample-0.2.0.b3"),
            {
                "name": "sample",
                "title": "Sample",
                "version": "0.2.0",
                "install": {"place": [{"class": "system-bin", "src": "files/bin/sample-app"}]},
            },
            {"files/bin/sample-app": "#!/bin/sh\necho v2\n"},
        )
        self.write_index([{
            "name": "sample",
            "title": "Sample",
            "version": "0.2.0",
            "download_url": "https://example.invalid/sample-0.2.0.b3",
        }])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        st = json.loads(self.run_cli("status", "--json").stdout)
        self.assertEqual(st["updates_available"], 1)
        self.assertEqual(self.run_cli("update", "--all").returncode, 0)
        self.assertFalse(os.path.lexists(nginx_conf))
        st2 = json.loads(self.run_cli("status", "--json").stdout)
        self.assertEqual(st2["installed"][0]["version"], "0.2.0")

        # Clean uninstall removes every placed symlink and service descriptor
        self.assertEqual(self.run_cli("uninstall", "sample").returncode, 0)
        self.assertFalse(os.path.lexists(os.path.join(self.root, "bin/sample-app")))
        self.assertFalse(os.path.lexists(svc_file))
        self.assertFalse(os.path.exists(os.path.join(self.root, "plugins/sample")))

    def test_refuses_traversal_sha_mismatch_collision_and_instrument(self):
        # Path traversal
        bad_zip = os.path.join(self.downloads, "trav.b3")
        with zipfile.ZipFile(bad_zip, "w") as zf:
            zf.writestr("../escape", "bad")
            zf.writestr("manifest.json", json.dumps({"name": "trav", "files": []}))
        res = self.run_cli("install", "https://example.invalid/trav.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("traversal", res.stderr.lower())

        # SHA mismatch
        sha_zip = os.path.join(self.downloads, "badsha.b3")
        with zipfile.ZipFile(sha_zip, "w") as zf:
            zf.writestr("files/bin/x", "real")
            zf.writestr("manifest.json", json.dumps({
                "name": "badsha",
                "files": [{"path": "files/bin/x", "sha256": "0" * 64}],
            }))
        res = self.run_cli("install", "https://example.invalid/badsha.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SHA-256 mismatch", res.stderr)

        # Instrument refusal
        inst_zip = os.path.join(self.downloads, "inst.b3")
        make_b3(
            inst_zip,
            {
                "name": "instplug",
                "install": {"instrument": [{"class": "klipper-source", "name": "a.py", "diff": "a.patch"}]},
            },
            {"a.patch": "--- a\n+++ b\n"},
        )
        res = self.run_cli("install", "https://example.invalid/inst.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unsupported", res.stderr.lower())

        # Kernel module refusal
        ko_zip = os.path.join(self.downloads, "ko.b3")
        make_b3(
            ko_zip,
            {
                "name": "koplug",
                "install": {"place": [{"class": "kernel-module", "src": "files/foo.ko"}]},
            },
            {"files/foo.ko": b"ko"},
        )
        res = self.run_cli("install", "https://example.invalid/ko.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)

        # Collision refusal
        existing = os.path.join(self.klipper_extras, "taken.py")
        with open(existing, "w", encoding="utf-8") as f:
            f.write("# forgeu1\n")
        col_zip = os.path.join(self.downloads, "col.b3")
        make_b3(
            col_zip,
            {
                "name": "colplug",
                "install": {"place": [{"class": "klipper-extra", "src": "files/taken.py"}]},
            },
            {"files/taken.py": "# plugin\n"},
        )
        res = self.run_cli("install", "https://example.invalid/col.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("collision", res.stderr.lower())

    def test_relink_fingerprint_name_binding_semver_and_ro_preflight(self):
        fp = "b" * 64
        make_b3(
            os.path.join(self.downloads, "demo-1.0.0.b3"),
            {
                "name": "demo",
                "title": "Demo",
                "version": "1.0.0",
                "fingerprint": fp,
                "install": {
                    "place": [
                        {"class": "klipper-extra", "src": "files/extras/demo.py"},
                        {"class": "web-location", "src": "files/nginx/demo.conf"},
                    ]
                },
            },
            {
                "files/extras/demo.py": "# demo\n",
                "files/nginx/demo.conf": "location /demo/ {}\n",
            },
        )
        # Catalog fingerprint missing in archive manifest must fail.
        make_b3(
            os.path.join(self.downloads, "nofp-1.0.0.b3"),
            {"name": "nofp", "version": "1.0.0", "install": {"place": []}},
            {},
        )
        # Catalog name mismatch must fail.
        make_b3(
            os.path.join(self.downloads, "evil-1.0.0.b3"),
            {"name": "other", "version": "1.0.0", "fingerprint": fp, "install": {"place": []}},
            {},
        )
        self.write_index([
            {
                "name": "demo",
                "version": "1.0.0",
                "fingerprint": fp,
                "download_url": "https://example.invalid/demo-1.0.0.b3",
            },
            {
                "name": "nofp",
                "version": "1.0.0",
                "fingerprint": fp,
                "download_url": "https://example.invalid/nofp-1.0.0.b3",
            },
            {
                "name": "evil",
                "version": "1.0.0",
                "fingerprint": fp,
                "download_url": "https://example.invalid/evil-1.0.0.b3",
            },
        ])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        self.assertNotEqual(self.run_cli("install", "nofp").returncode, 0)
        bad_name = self.run_cli("install", "evil")
        self.assertNotEqual(bad_name.returncode, 0)
        self.assertIn("does not match", bad_name.stderr)

        # Valid install records placed_links; relink recreates wiped symlinks.
        self.assertEqual(self.run_cli("install", "demo").returncode, 0)
        extra_link = os.path.join(self.klipper_extras, "demo.py")
        nginx_link = os.path.join(self.nginx, "bespok3d-demo-demo.conf")
        os.unlink(extra_link)
        os.unlink(nginx_link)
        relink = self.run_cli("relink")
        self.assertEqual(relink.returncode, 0, relink.stderr)
        self.assertTrue(os.path.islink(extra_link))
        self.assertTrue(os.path.islink(nginx_link))

        # Pre-release sorting: 1.0.0-beta is NOT newer than 1.0.0; 1.0.0 IS newer than 1.0.0-beta.
        self.write_index([{
            "name": "demo",
            "version": "1.0.0-beta",
            "download_url": "https://example.invalid/demo-1.0.0-beta.b3",
        }])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        st = json.loads(self.run_cli("status", "--json").stdout)
        self.assertEqual(st["updates_available"], 0)

        # Read-only destination aborts uninstall before removing record (skipped when running as root).
        if os.geteuid() != 0:
            os.chmod(self.klipper_extras, 0o555)
            try:
                ro = self.run_cli("uninstall", "demo")
                self.assertNotEqual(ro.returncode, 0)
                self.assertIn("not writable", ro.stderr)
                self.assertTrue(os.path.isfile(os.path.join(self.root, "installed/demo.json")))
            finally:
                os.chmod(self.klipper_extras, 0o755)

    def test_permissions_disabled_unlink_unlisted_service_collision_and_rollback(self):
        import stat
        import importlib.util
        import importlib.machinery
        from unittest import mock

        # 1. Installed plugin dir must be 0o755 (not 0o700 from TemporaryDirectory).
        make_b3(
            os.path.join(self.downloads, "perm-1.0.0.b3"),
            {
                "name": "perm",
                "version": "1.0.0",
                "install": {
                    "place": [{"class": "klipper-extra", "src": "files/perm.py"}],
                    "service": [{"name": "shared-svc", "command": "/bin/true", "autostart": True}],
                },
            },
            {"files/perm.py": "# perm\n"},
        )
        self.write_index([{
            "name": "perm",
            "version": "1.0.0",
            "download_url": "https://example.invalid/perm-1.0.0.b3",
        }])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        self.assertEqual(self.run_cli("install", "perm").returncode, 0)
        perm_dir = os.path.join(self.root, "plugins", "perm")
        self.assertEqual(stat.S_IMODE(os.stat(perm_dir).st_mode), 0o755)

        # relink repairs an existing 0o700 plugin directory.
        os.chmod(perm_dir, 0o700)
        self.assertEqual(self.run_cli("relink").returncode, 0)
        self.assertEqual(stat.S_IMODE(os.stat(perm_dir).st_mode), 0o755)

        # 2. Unlisted file inside .b3 archive is refused.
        unlisted_zip = os.path.join(self.downloads, "unlisted.b3")
        with zipfile.ZipFile(unlisted_zip, "w") as zf:
            manifest = {"name": "unlisted", "version": "1.0.0", "files": [], "install": {"place": []}}
            zf.writestr("manifest.json", json.dumps(manifest))
            zf.writestr("files/sneaky.py", "# sneaky\n")
        res = self.run_cli("install", "https://example.invalid/unlisted.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unlisted", res.stderr.lower())

        # 3. Cross-plugin service name collision is refused.
        make_b3(
            os.path.join(self.downloads, "svc2.b3"),
            {
                "name": "svc2",
                "version": "1.0.0",
                "install": {
                    "place": [],
                    "service": [{"name": "shared-svc", "command": "/bin/true"}],
                },
            },
            {},
        )
        res = self.run_cli("install", "https://example.invalid/svc2.b3", "--force-url")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("collision", res.stderr.lower())

        # 4. Copy failure during upgrade restores old dir and restarts previous service.
        make_b3(
            os.path.join(self.downloads, "perm-2.0.0.b3"),
            {
                "name": "perm",
                "version": "2.0.0",
                "install": {
                    "place": [{"class": "klipper-extra", "src": "files/perm.py"}],
                    "service": [{"name": "shared-svc", "command": "/bin/true", "autostart": True}],
                },
            },
            {"files/perm.py": "# perm v2\n"},
        )
        loader = importlib.machinery.SourceFileLoader("bespok3d_pkg_mod", BESPOK3D_PKG)
        spec = importlib.util.spec_from_loader("bespok3d_pkg_mod", loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        init_log = os.path.join(self.tmp, "init.log")
        with open(self.init_stub, "w", encoding="utf-8") as f:
            f.write(f"#!/bin/sh\necho \"$1 $2\" >> \"{init_log}\"\nexit 0\n")
        os.chmod(self.init_stub, 0o755)
        with mock.patch.dict(os.environ, self.env):
            paths = mod.get_paths()
            with mock.patch.object(mod.shutil, "copytree", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    mod.install_from_archive(paths, os.path.join(self.downloads, "perm-2.0.0.b3"))
        with open(os.path.join(perm_dir, "files", "perm.py"), "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), "# perm\n")
        with open(init_log, "r", encoding="utf-8") as f:
            log_lines = [l.strip() for l in f.read().splitlines() if l.strip()]
        self.assertEqual(log_lines[-2:], ["stop shared-svc", "restart shared-svc"])

        # 5. relink when bespok3d_plugins: false unlinks symlinks without deleting regular files.
        extra_link = os.path.join(self.klipper_extras, "perm.py")
        self.assertTrue(os.path.islink(extra_link))
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write("[components]\nbespok3d_plugins: false\n")
        relink_off = self.run_cli("relink")
        self.assertEqual(relink_off.returncode, 0, relink_off.stderr)
        self.assertFalse(os.path.lexists(extra_link))

        # Re-enable and replace recorded path with a regular file: neither relink(off) nor uninstall deletes it.
        with open(extra_link, "w", encoding="utf-8") as f:
            f.write("# user file\n")
        self.assertEqual(self.run_cli("relink").returncode, 0)
        self.assertTrue(os.path.isfile(extra_link) and not os.path.islink(extra_link))
        self.assertEqual(self.run_cli("uninstall", "perm").returncode, 0)
        self.assertTrue(os.path.isfile(extra_link))
        with open(extra_link, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), "# user file\n")

    def publish(self, name, version, files=None, **install):
        """Make `<name>-<version>.b3` and return its catalog entry."""
        archive = f"{name}-{version}.b3"
        make_b3(os.path.join(self.downloads, archive), {"name": name, "version": version, "install": install}, files or {})
        return {"name": name, "version": version, "download_url": f"https://example.invalid/{archive}"}

    def publish_web(self, name, version, conf):
        return self.publish(name, version, {"files/w.conf": conf}, place=[{"class": "web-location", "src": "files/w.conf"}])

    def install_all(self, *entries):
        self.write_index(entries)
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        for entry in entries:
            res = self.run_cli("install", entry["name"])
            self.assertEqual(res.returncode, 0, res.stderr)

    def set_enabled(self, value):
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write(f"[components]\nbespok3d_plugins: {value}\n")

    def test_nginx_rejects_snippet(self):
        link = os.path.join(self.nginx, "bespok3d-web-w.conf")
        broken = self.publish_web("web", "1.0.0", "broken\n")
        self.write_index([broken])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("install", "web")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unknown directive", res.stderr)
        self.assertFalse(os.path.lexists(link))
        self.assertFalse(os.path.exists(os.path.join(self.root, "plugins/web")))
        self.assertFalse(os.path.exists(os.path.join(self.root, "installed/web.json")))

        # A broken update keeps the working version, and does not stop the other updates.
        self.install_all(self.publish_web("web", "1.0.0", "location /v1/ {}\n"), self.publish("aaa", "1.0.0"), self.publish("zzz", "1.0.0"))
        self.write_index([self.publish_web("web", "2.0.0", "broken\n"), self.publish("aaa", "2.0.0"), self.publish("zzz", "2.0.0")])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("update", "--all")
        self.assertEqual(res.returncode, 1)
        self.assertIn("Updated 2 of 3 plugins.", res.stdout)
        self.assertIn("Failed: web", res.stderr)
        versions = {p["name"]: p["version"] for p in json.loads(self.run_cli("status", "--json").stdout)["installed"]}
        self.assertEqual(versions, {"aaa": "2.0.0", "web": "1.0.0", "zzz": "2.0.0"})
        with open(link, encoding="utf-8") as f:
            self.assertEqual(f.read(), "location /v1/ {}\n")

        # `relink` at boot removes the snippets when nginx would not start.
        with open(os.path.join(self.root, "plugins/web/files/w.conf"), "w", encoding="utf-8") as f:
            f.write("broken\n")
        res = self.run_cli("relink")
        self.assertEqual(res.returncode, 0)
        self.assertIn("WARNING: unlinked the web locations", res.stderr)
        self.assertFalse(os.path.lexists(link))

    def test_interrupted_swap_is_restored(self):
        entry = self.publish_web("web", "1.0.0", "location /v1/ {}\n")
        self.install_all(entry)
        plugin_dir = os.path.join(self.root, "plugins/web")
        os.rename(plugin_dir, plugin_dir + ".old")
        self.assertEqual(self.run_cli("relink").returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(self.nginx, "bespok3d-web-w.conf")))
        os.rename(plugin_dir, plugin_dir + ".old")
        self.write_index([self.publish_web("web", "2.0.0", "broken\n")])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        self.assertNotEqual(self.run_cli("install", "web").returncode, 0)
        with open(os.path.join(plugin_dir, "files/w.conf"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "location /v1/ {}\n")

    def test_install_while_disabled_activates_nothing(self):
        init_log = os.path.join(self.tmp, "init.log")
        with open(self.init_stub, "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\necho "$1 $2" >> "{init_log}"\n')
        self.set_enabled("false")
        place = [{"class": "web-location", "src": "files/w.conf"}]
        entry = self.publish("web", "1.0.0", {"files/w.conf": "location /v1/ {}\n"}, place=place,
                             service=[{"name": "web", "command": "/bin/true"}])
        self.write_index([entry])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("install", "web")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("without activating it", res.stdout)
        link = os.path.join(self.nginx, "bespok3d-web-w.conf")
        self.assertFalse(os.path.lexists(link))
        self.assertFalse(os.path.exists(init_log))
        self.set_enabled("true")
        self.assertEqual(self.run_cli("relink").returncode, 0)
        self.assertTrue(os.path.exists(link))

    def test_two_disabled_plugins_cannot_claim_one_target(self):
        self.set_enabled("false")
        place = [{"class": "klipper-extra", "src": "files/same.py"}]
        self.install_all(self.publish("one", "1.0.0", {"files/same.py": "# 1\n"}, place=place))
        self.write_index([self.publish("two", "1.0.0", {"files/same.py": "# 2\n"}, place=place)])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("install", "two")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("collision with plugin 'one'", res.stderr)

    def test_data_directories_have_one_owner(self):
        self.install_all(self.publish("one", "1.0.0", data=["shared"]))
        self.write_index([self.publish("two", "1.0.0", data=["shared"])])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("install", "two")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Data directory collision with plugin 'one'", res.stderr)

        # Both plugins may already be installed by a version without that check.
        data_dir = os.path.join(self.root, "var/lib/shared")
        with open(os.path.join(self.root, "installed/two.json"), "w", encoding="utf-8") as f:
            json.dump({"name": "two", "version": "1.0.0", "data_dirs": [data_dir]}, f)
        res = self.run_cli("uninstall", "two", "--purge-data")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(os.path.isdir(data_dir))
        self.assertEqual(self.run_cli("uninstall", "one", "--purge-data").returncode, 0)
        self.assertFalse(os.path.exists(data_dir))

    def test_validate_nginx_creates_runtime_dirs(self):
        import importlib.machinery
        import importlib.util
        from unittest import mock

        loader = importlib.machinery.SourceFileLoader("bespok3d_pkg_ngx", BESPOK3D_PKG)
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)

        log_dir = os.path.join(self.tmp, "var-log-nginx")
        cache_dir = os.path.join(self.tmp, "var-cache-nginx")
        nginx_stub = os.path.join(self.tmp, "nginx-stub")
        with open(nginx_stub, "w", encoding="utf-8") as f:
            f.write(
                f'#!/bin/sh\n'
                f'test -d "{log_dir}" && test -d "{cache_dir}" || {{ echo "missing runtime dir" >&2; exit 1; }}\n'
                f'exit 0\n'
            )
        os.chmod(nginx_stub, 0o755)
        with (
            mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "BESPOK3D_NGINX_TEST_CMD"}, clear=True),
            mock.patch.object(mod, "NGINX_BIN", nginx_stub),
            mock.patch.object(mod, "NGINX_RUNTIME_DIRS", (log_dir, cache_dir)),
        ):
            mod._validate_nginx({"nginx": self.nginx})
        self.assertTrue(os.path.isdir(log_dir))
        self.assertTrue(os.path.isdir(cache_dir))

    def test_update_all_continues_past_corrupt_archive(self):
        self.install_all(self.publish("aaa", "1.0.0"), self.publish("bad", "1.0.0"))
        bad_entry = self.publish("bad", "2.0.0", {"files/data.txt": "payload " * 200})
        bad_path = os.path.join(self.downloads, "bad-2.0.0.b3")
        raw = bytearray(open(bad_path, "rb").read())
        with zipfile.ZipFile(bad_path, "r") as zf:
            info = zf.getinfo("files/data.txt")
            data_offset = info.header_offset + 30 + len(info.filename.encode("utf-8")) + len(info.extra)
            raw[data_offset] ^= 0xFF
            raw[data_offset + 1] ^= 0xFF
        with open(bad_path, "wb") as f:
            f.write(raw)
        self.write_index([self.publish("aaa", "2.0.0"), bad_entry])
        self.assertEqual(self.run_cli("refresh").returncode, 0)
        res = self.run_cli("update", "--all")
        self.assertEqual(res.returncode, 1)
        self.assertIn("Updated 1 of 2 plugins.", res.stdout)
        self.assertIn("Failed: bad", res.stderr)
        versions = {p["name"]: p["version"] for p in json.loads(self.run_cli("status", "--json").stdout)["installed"]}
        self.assertEqual(versions, {"aaa": "2.0.0", "bad": "1.0.0"})

    def test_umask_077_install_and_relink_repair_root_and_plugins_dirs(self):
        fresh_root = os.path.join(self.tmp, "bespok3d-umask")
        env = dict(self.env, BESPOK3D_ROOT=fresh_root)
        self.write_index([self.publish("perm2", "1.0.0", {"files/p.py": "# p\n"})])
        subprocess.run(
            [sys.executable, "-B", BESPOK3D_PKG, "refresh"],
            env=env, check=True, capture_output=True, text=True,
        )
        res = subprocess.run(
            [sys.executable, "-B", BESPOK3D_PKG, "install", "perm2"],
            env=env, capture_output=True, text=True,
            preexec_fn=lambda: os.umask(0o077),
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        plugins_dir = os.path.join(fresh_root, "plugins")
        self.assertEqual(stat.S_IMODE(os.stat(fresh_root).st_mode), 0o755)
        self.assertEqual(stat.S_IMODE(os.stat(plugins_dir).st_mode), 0o755)

        os.chmod(fresh_root, 0o700)
        os.chmod(plugins_dir, 0o700)
        relink = subprocess.run(
            [sys.executable, "-B", BESPOK3D_PKG, "relink"],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(relink.returncode, 0, relink.stderr)
        self.assertEqual(stat.S_IMODE(os.stat(fresh_root).st_mode), 0o755)
        self.assertEqual(stat.S_IMODE(os.stat(plugins_dir).st_mode), 0o755)


if __name__ == "__main__":
    unittest.main(verbosity=2)
