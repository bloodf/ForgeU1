#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated tests for modular extended layers, app manifests, and extended-module."""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import pathlib
import subprocess
import tarfile
import tempfile
import time
import unittest
from unittest import mock

OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = OVERLAY_DIR.parents[2]
EXTENDED_MODULE_PATH = OVERLAY_DIR / "root" / "usr" / "local" / "bin" / "extended-module"
BUILD_LAYER_PATH = REPO_ROOT / "scripts" / "build_modular_artifacts.py"
BUILD_MANIFEST_PATH = REPO_ROOT / "scripts" / "build_apps_manifest.py"


def _load(name: str, path: pathlib.Path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


em = _load("extended_module", EXTENDED_MODULE_PATH)
bm = _load("build_modular_artifacts", BUILD_LAYER_PATH)
ba = _load("build_apps_manifest", BUILD_MANIFEST_PATH)


# Oldest to newest. The same order applies in `web/src/lib/firmware-releases.ts`.
VERSION_ORDER = (
    "1.0.3", "1.0.4-develop-aaa", "1.0.4-develop-abc1234", "1.0.4-hotfix1", "1.0.4-hotfix10", "1.0.4-alpha1",
    "1.0.4-beta2", "1.0.4-rc1", "1.0.4-rc2", "1.0.4-rc10", "1.0.4", "1.0.5",
)
NOT_SEMVER = ("vv1.0.4", "2.2.0.262", "unknown", "", "1.0.4-", "1.0", "1.0.4 beta", "1.0.4-rc1\n2")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def _make_layer_tar(path: pathlib.Path, manifest: dict, extra_entries: list) -> bytes:
    """Create a layer .tar.gz containing manifest.json and (name, mode, bytes_or_link, type)."""
    with tarfile.open(path, "w:gz") as tar:
        mbytes = json.dumps(manifest).encode("utf-8")
        mi = tarfile.TarInfo("manifest.json")
        mi.mode = 0o644
        mi.size = len(mbytes)
        tar.addfile(mi, io.BytesIO(mbytes))
        for item in extra_entries:
            name, mode, data = item[0], item[1], item[2]
            t = item[3] if len(item) > 3 else tarfile.REGTYPE
            ti = tarfile.TarInfo(name)
            ti.mode = mode
            ti.type = t
            if t == tarfile.SYMTYPE:
                ti.linkname = data
                tar.addfile(ti)
            elif t == tarfile.DIRTYPE:
                tar.addfile(ti)
            else:
                ti.size = len(data)
                tar.addfile(ti, io.BytesIO(data))
    return path.read_bytes()


def _make_release(ver: str, assets_map: dict, rolling: bool = False) -> dict:
    tag = "rolling" if rolling else f"v{ver}"
    rows = []
    assets = []
    for idx, (name, blob) in enumerate(assets_map.items()):
        rows.append(f"| {name} | {_md5_bytes(blob)} | {_sha256_bytes(blob)} | {len(blob)} |")
        assets.append({
            "id": 200 + idx,
            "name": name,
            "size": len(blob),
            "browser_download_url": (
                f"https://github.com/bloodf/SnapmakerU1-Extended-Firmware/"
                f"releases/download/{tag}/{name}"
            ),
        })
    body = "\n".join([
        "## New Features and Key Changes",
        "",
        "- Update web UI and SpoolLink",
        "",
        "## Checksums",
        "",
        "| File | MD5 | SHA256 | Size |",
        "| --- | --- | --- | --- |",
        *rows,
    ])
    return {
        "tag_name": tag,
        "name": f"Rolling: v{ver}" if rolling else f"v{ver}",
        "body": body,
        "assets": assets,
    }


class ModularArtifactsBuildTests(unittest.TestCase):
    def test_snapshot_and_package_diff_only_changed_overlay_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "rootfs"
            snap = pathlib.Path(tmp) / "stock.json"
            out_tar = pathlib.Path(tmp) / "layer.tar.gz"

            # Stock files
            (root / "etc").mkdir(parents=True)
            (root / "etc" / "FULLVERSION").write_text("2.2.0-bloodf-1\n")
            (root / "etc" / "BUILD_VERSION").write_text("2.2.0-bloodf-1-gabc\n")
            (root / "etc" / "BASE_VERSION").write_text("2.2.0.262_20261207151246\n")
            (root / "etc" / "BUILD_PROFILE").write_text("extended\n")
            (root / "etc" / "FIRMWARE_SOURCE_URL").write_text(
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n"
            )
            klippy = root / "home/lava/klipper/klippy/extras"
            klippy.mkdir(parents=True)
            (klippy / "unchanged.py").write_text("# stock\n")
            (klippy / "patched.py").write_text("# stock\n")
            (klippy / "__pycache__").mkdir()
            (klippy / "__pycache__" / "junk.pyc").write_bytes(b"junk")

            self.assertEqual(bm.cmd_snapshot(str(root), str(snap)), 0)

            # Extended overlay modifications
            (klippy / "patched.py").write_text("# patched\n")
            (klippy / "added.py").write_text("# added\n")
            fc = root / "usr/local/share/firmware-config"
            fc.mkdir(parents=True)
            (fc / "app.js").write_text("// ui\n")
            (fc / ".DS_Store").write_bytes(b"ds")
            bin_dir = root / "usr/local/bin"
            bin_dir.mkdir(parents=True)
            suid_file = bin_dir / "firmware-config.py"
            suid_file.write_text("#!/usr/bin/env python3\n")
            os.chmod(suid_file, 0o4755)
            # Core recovery script must never appear in layer
            init_dir = root / "etc/init.d"
            init_dir.mkdir(parents=True)
            (init_dir / "S49extended-config").write_text("#!/bin/sh\n")

            self.assertEqual(bm.cmd_package(str(root), str(snap), str(out_tar)), 0)
            self.assertEqual(os.stat(out_tar).st_mode & 0o777, 0o644)
            with tarfile.open(out_tar, "r:gz") as tar:
                names = {m.name for m in tar.getmembers()}
                self.assertIn("manifest.json", names)
                self.assertIn("home/lava/klipper/klippy/extras/patched.py", names)
                self.assertIn("home/lava/klipper/klippy/extras/added.py", names)
                self.assertNotIn("home/lava/klipper/klippy/extras/unchanged.py", names)
                self.assertNotIn("home/lava/klipper/klippy/extras/__pycache__/junk.pyc", names)
                self.assertIn("usr/local/share/firmware-config/app.js", names)
                self.assertNotIn("usr/local/share/firmware-config/.DS_Store", names)
                self.assertNotIn("etc/init.d/S49extended-config", names)
                fc_member = tar.getmember("usr/local/bin/firmware-config.py")
                self.assertEqual(fc_member.mode & 0o6000, 0)
                manifest = json.load(tar.extractfile("manifest.json"))
                self.assertEqual(manifest["profile"], "extended")
                self.assertEqual(manifest["base_version"], "2.2.0.262_20261207151246")
                self.assertEqual(manifest["overlay_file_count"], 2)

    def test_packaged_layer_extracts_without_unsafe_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "rootfs"
            snap = pathlib.Path(tmp) / "stock.json"
            out_tar = pathlib.Path(tmp) / "layer.tar.gz"
            staging = pathlib.Path(tmp) / "staging"
            snap.write_text("{}")

            fluidd = root / "home/lava/fluidd"
            (fluidd / "assets").mkdir(parents=True)
            (fluidd / "assets/app.js").write_text("// ui\n")
            (fluidd / "app.js").symlink_to("assets/app.js")
            (fluidd / "static").symlink_to("assets")
            (fluidd / "absolute.cfg").symlink_to("/usr/local/share/pushraker/klipper.cfg")
            (fluidd / "absolute-dir").symlink_to(tmp)
            (fluidd / "escaping").symlink_to("../../../../outside")
            etc_hooks = root / "etc/hooks"
            etc_hooks.mkdir(parents=True)
            (etc_hooks / "escaping").symlink_to("../../../outside")

            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                self.assertEqual(bm.cmd_package(str(root), str(snap), str(out_tar)), 0)
            em._safe_extract_layer(str(out_tar), str(staging))

            layer = staging / "home/lava/fluidd"
            self.assertEqual(os.readlink(layer / "app.js"), "assets/app.js")
            self.assertEqual((layer / "app.js").read_text(), "// ui\n")
            self.assertEqual(os.readlink(layer / "static"), "assets")
            for rel in (
                "home/lava/fluidd/absolute.cfg", "home/lava/fluidd/absolute-dir",
                "home/lava/fluidd/escaping", "etc/hooks/escaping",
            ):
                self.assertFalse(os.path.lexists(staging / rel), rel)
                self.assertIn(f"layer: {rel} -> ", log.getvalue())

    def test_build_apps_manifest_parses_repo_packages(self):
        manifest = ba.build_manifest(
            str(REPO_ROOT / "overlays"),
            "2.2.0-bloodf-2",
            "https://github.com/bloodf/SnapmakerU1-Extended-Firmware",
        )
        self.assertEqual(manifest["schema"], 1)
        packages = manifest["packages"]
        self.assertEqual(set(packages), {"helixscreen", "octoeverywhere", "tailscale", "multiace", "syncthing"})
        self.assertEqual(packages["syncthing"]["version"], "2.2.0")
        for entry in packages.values():
            self.assertTrue(entry["url"].startswith("https://"))
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
            self.assertIn(entry["strip_components"], (0, 1))


class ExtendedModuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test-extended-module-")
        self.root = pathlib.Path(self.tmp)
        self.src = self.root / "FIRMWARE_SOURCE_URL"
        self.full = self.root / "FULLVERSION"
        self.base = self.root / "BASE_VERSION"
        self.prof = self.root / "BUILD_PROFILE"
        self.cfg = self.root / "extended2.cfg"
        self.ext_dir = self.root / "oem/modules/extended"
        self.pkg_share = self.root / "share/extended-pkg"
        self.pkg_over = self.root / "oem/modules/extended-pkg"
        self.pending = self.root / "run/pending-layer.json"
        self.active_status = self.root / "run/active.json"
        self.mount_root = self.root / "target"

        self.src.write_text("https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n")
        self.full.write_text("2.2.0-bloodf-1\n")
        self.base.write_text("2.2.0.262_20261207151246\n")
        self.prof.write_text("extended\n")
        self.cfg.write_text("[components]\n")
        self.ext_dir.mkdir(parents=True)
        self.pkg_share.mkdir(parents=True)
        self.pkg_over.mkdir(parents=True)
        self.pending.parent.mkdir(parents=True)
        self.mount_root.mkdir(parents=True)

        (self.pkg_share / "demo").write_text(
            'PKG_LABEL="Demo"\n'
            'PKG_VERSION=1.0.0\n'
            'PKG_URL="https://github.com/example/demo/releases/download/v${PKG_VERSION}/demo.zip"\n'
            f'PKG_SHA256={"0" * 64}\n'
            'PKG_STRIP_COMPONENTS=0\n'
        )

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_check_syncs_apps_manifest_and_writes_pending_layer(self):
        ver = "2.2.0-bloodf-2"
        app_manifest = {
            "schema": 1,
            "type": "apps-manifest",
            "version": ver,
            "packages": {
                "demo": {
                    "label": "Demo",
                    "version": "1.1.0",
                    "url": "https://github.com/example/demo/releases/download/v1.1.0/demo.zip",
                    "sha256": "a" * 64,
                    "strip_components": 0,
                },
                "unknown-app": {
                    "label": "Unknown",
                    "version": "9.9.9",
                    "url": "https://evil.example/app.zip",
                    "sha256": "b" * 64,
                    "strip_components": 1,
                },
            },
        }
        mbytes = json.dumps(app_manifest).encode("utf-8")
        layer_bytes = _make_layer_tar(
            self.root / "layer-tmp.tar.gz",
            {
                "schema": 1,
                "type": "extended-layer",
                "version": ver,
                "base_version": "2.2.0.262_20261207151246",
                "profile": "extended",
                "bind_dirs": [],
                "overlay_dirs": [],
                "bind_files": [],
            },
            [],
        )
        mname = f"U1_apps_manifest_{ver}.json"
        lname = f"U1_layer_extended_{ver}.tar.gz"
        rel = _make_release(ver, {mname: mbytes, lname: layer_bytes})

        def dl(url, dest):
            pathlib.Path(dest).write_bytes(mbytes if mname in url else layer_bytes)
            return 0

        rc = em.cmd_check(
            source_url_path=str(self.src),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            cfg_path=str(self.cfg),
            extended_dir=str(self.ext_dir),
            pkg_share_dir=str(self.pkg_share),
            pkg_override_dir=str(self.pkg_over),
            pending_path=str(self.pending),
            fetch_json=lambda u: rel,
            download_fn=dl,
            out=io.StringIO(),
        )
        self.assertEqual(rc, 0)
        self.assertTrue((self.pkg_over / "demo.override").is_file())
        self.assertFalse((self.pkg_over / "unknown-app.override").exists())
        pending = json.loads(self.pending.read_text())
        self.assertEqual(pending["asset_name"], lname)
        self.assertEqual(pending["version"], ver)

        # Verify legacy bloodf/SnapmakerU1-Extended-Firmware allows bloodf/ForgeU1 downloads only
        self.assertTrue(
            em.is_allowed_download_url(
                "https://github.com/bloodf/ForgeU1/releases/download/v2.2.0-forgeu1-1/U1_layer_extended_2.2.0-forgeu1-1.tar.gz",
                "bloodf",
                "SnapmakerU1-Extended-Firmware",
            )
        )
        self.assertFalse(
            em.is_allowed_download_url(
                "https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/releases/download/v2.2.0-paxx12-1/U1_layer_extended_2.2.0-paxx12-1.tar.gz",
                "bloodf",
                "SnapmakerU1-Extended-Firmware",
            )
        )

        # Foreign download host in manifest must be rejected.
        bad_manifest = dict(app_manifest, packages={
            "demo": dict(app_manifest["packages"]["demo"], url="https://evil.example/demo.zip")
        })
        with self.assertRaises(em.ModuleError):
            em.sync_apps_manifest(bad_manifest, str(self.pkg_share), str(self.pkg_over))

        # Reset override when manifest matches base version again.
        same_manifest = dict(app_manifest, packages={
            "demo": dict(app_manifest["packages"]["demo"], version="1.0.0")
        })
        em.sync_apps_manifest(same_manifest, str(self.pkg_share), str(self.pkg_over))
        self.assertFalse((self.pkg_over / "demo.override").exists())

    def test_install_validates_security_base_and_swaps_atomically(self):
        def stage_pending(ver, blob, profile="extended"):
            self.pending.write_text(json.dumps({
                "channel": "stable",
                "profile": profile,
                "version": ver,
                "asset_name": f"U1_layer_{profile}_{ver}.tar.gz",
                "download_url": (
                    "https://github.com/bloodf/SnapmakerU1-Extended-Firmware/"
                    f"releases/download/v{ver}/U1_layer_{profile}_{ver}.tar.gz"
                ),
                "sha256": _sha256_bytes(blob),
                "md5": _md5_bytes(blob),
                "size": len(blob),
            }))

        # Reject bad tar traversal / disallowed path / SUID / base mismatch
        base_m = {
            "schema": 1,
            "type": "extended-layer",
            "version": "2.2.0-bloodf-2",
            "base_version": "2.2.0.262_20261207151246",
            "profile": "extended",
            "bind_dirs": [],
            "overlay_dirs": [],
            "bind_files": [],
        }
        bad_cases = [
            (base_m, [("../evil", 0o644, b"x")]),
            (base_m, [("etc/passwd", 0o644, b"x")]),
            (base_m, [("usr/local/bin/firmware-config.py", 0o4755, b"x")]),
            (dict(base_m, base_version="2.3.0.100_20270101000000"), []),
        ]
        for idx, (m, extras) in enumerate(bad_cases):
            blob = _make_layer_tar(self.root / f"bad-{idx}.tar.gz", m, extras)
            stage_pending(m["version"], blob)
            with self.assertRaises(em.ModuleError):
                em.cmd_install(
                    source_url_path=str(self.src),
                    build_profile_path=str(self.prof),
                    base_version_path=str(self.base),
                    extended_dir=str(self.ext_dir),
                    pending_path=str(self.pending),
                    download_fn=lambda url, dest, b=blob: pathlib.Path(dest).write_bytes(b) and 0 or 0,
                    reboot=False,
                    out=io.StringIO(),
                )
            self.assertFalse((self.ext_dir / "active").exists())

        # Valid v2 and v3 installs swap active -> v3, previous -> v2
        for ver in ("2.2.0-bloodf-2", "2.2.0-bloodf-3", "2.2.0-bloodf-4"):
            m = dict(base_m, version=ver, bind_files=["usr/local/bin/firmware-config.py"])
            blob = _make_layer_tar(
                self.root / f"{ver}.tar.gz",
                m,
                [("usr/local/bin/firmware-config.py", 0o755, f"# {ver}\n".encode())],
            )
            stage_pending(ver, blob)
            rc = em.cmd_install(
                source_url_path=str(self.src),
                build_profile_path=str(self.prof),
                base_version_path=str(self.base),
                extended_dir=str(self.ext_dir),
                pending_path=str(self.pending),
                download_fn=lambda url, dest, b=blob: (pathlib.Path(dest).write_bytes(b) and 0) or 0,
                reboot=False,
                out=io.StringIO(),
            )
            self.assertEqual(rc, 0)

        self.assertEqual(os.readlink(self.ext_dir / "active"), "layer-2.2.0-bloodf-4")
        self.assertEqual(os.readlink(self.ext_dir / "previous"), "layer-2.2.0-bloodf-3")
        self.assertFalse((self.ext_dir / "layer-2.2.0-bloodf-2").exists())
        self.assertTrue((self.ext_dir / ".boot-pending").is_file())

    def test_boot_activate_fallback_rollback_and_confirm(self):
        # Prepare base target paths
        (self.mount_root / "usr/local/share/firmware-config").mkdir(parents=True)
        (self.mount_root / "home/lava/klipper/klippy/extras").mkdir(parents=True)
        (self.mount_root / "home/lava/klipper/klippy/extras/a.py").write_text("# base\n")
        (self.mount_root / "usr/local/bin").mkdir(parents=True)
        (self.mount_root / "usr/local/bin/firmware-config.py").write_text("# base\n")

        # Stage layer v2 with bind_dir, overlay_dir, and bind_file
        v2 = self.ext_dir / "layer-2.2.0-bloodf-2"
        (v2 / "usr/local/share/firmware-config").mkdir(parents=True)
        (v2 / "home/lava/klipper/klippy/extras").mkdir(parents=True)
        (v2 / "home/lava/klipper/klippy/extras/a.py").write_text("# v2\n")
        (v2 / "usr/local/bin").mkdir(parents=True)
        (v2 / "usr/local/bin/firmware-config.py").write_text("# v2\n")
        (v2 / "manifest.json").write_text(json.dumps({
            "schema": 1,
            "type": "extended-layer",
            "version": "2.2.0-bloodf-2",
            "base_version": "2.2.0.262_20261207151246",
            "profile": "extended",
            "bind_dirs": ["usr/local/share/firmware-config"],
            "overlay_dirs": ["home/lava/klipper/klippy"],
            "bind_files": ["usr/local/bin/firmware-config.py"],
        }))
        os.symlink("layer-2.2.0-bloodf-2", self.ext_dir / "active")
        (self.ext_dir / ".boot-pending").write_text("0\n")

        # overlayfs fails -> falls back to per-file ro bind mount
        calls = []

        def fake_mount(args):
            calls.append(args)
            if args[:3] == ["mount", "-t", "overlay"]:
                return subprocess.CompletedProcess(args, 1, "", "no overlayfs")
            return subprocess.CompletedProcess(args, 0, "", "")

        rc = em.cmd_boot_activate(
            extended_dir=str(self.ext_dir),
            root_prefix=str(self.mount_root),
            cfg_path=str(self.cfg),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            active_status_path=str(self.active_status),
            run_cmd=fake_mount,
            out=io.StringIO(),
        )
        self.assertEqual(rc, 0)
        self.assertEqual((self.ext_dir / ".boot-pending").read_text().strip(), "1")
        self.assertTrue(any(c[0] == "mount" and "a.py" in c[-1] for c in calls))
        self.assertTrue(self.active_status.is_file())

        # Confirm clears .boot-pending
        em.cmd_confirm_boot(extended_dir=str(self.ext_dir), out=io.StringIO())
        self.assertFalse((self.ext_dir / ".boot-pending").exists())

        # Boot-loop guard: 2 unconfirmed boots roll back to base when no previous exists
        (self.ext_dir / ".boot-pending").write_text("2\n")
        em.cmd_boot_activate(
            extended_dir=str(self.ext_dir),
            root_prefix=str(self.mount_root),
            cfg_path=str(self.cfg),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            active_status_path=str(self.active_status),
            run_cmd=fake_mount,
            out=io.StringIO(),
        )
        self.assertFalse((self.ext_dir / "active").exists())
        self.assertFalse((self.ext_dir / ".boot-pending").exists())

        # Base-version mismatch after full firmware upgrade disables stale layer
        os.symlink("layer-2.2.0-bloodf-2", self.ext_dir / "active")
        self.base.write_text("2.3.0.100_20270101000000\n")
        em.cmd_boot_activate(
            extended_dir=str(self.ext_dir),
            root_prefix=str(self.mount_root),
            cfg_path=str(self.cfg),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            active_status_path=str(self.active_status),
            run_cmd=fake_mount,
            out=io.StringIO(),
        )
        self.assertFalse((self.ext_dir / "active").exists())

    def test_multiple_notices_and_tab_bullets(self):
        body = "## Notice\nFirst\n## Features\n-\tChange\n## Notice\nSecond\n> -\tThird\n-\tFourth"
        self.assertEqual(em.extract_release_notes(body), ["First", "Second", "Third", "Fourth", "Change"])

    def test_notice_precedes_legacy_changes(self):
        for heading in ("New Features and Key Changes", "Changes Since Last Release"):
            body = f"## {heading}\n- Change\n## Notice\n- Warning\n## Features\n- Ignored"
            self.assertEqual(em.extract_release_notes(body), ["Warning", "Change"])

    def test_extract_release_notes_reads_categorized_semver_sections(self):
        body = "\n".join([
            "## Notice",
            "",
            "> **Fork notice**: ForgeU1 `v1.1.0`",
            "",
            "> **Warning**: Use at your own risk.",
            ">",
            "> Reproduce problems on stock firmware.",
            "",
            "**This release has not been tested on a physical Snapmaker U1.**",
            "See the hardware checklist.",
            "",
            "- Install the matching Base.",
            "- Split modular updates",
            "",
            "## Features",
            "",
            "- Split modular updates",
            "",
            "## Bug Fixes",
            "",
            "- Fix Moonraker ready race",
            "",
            "## Security & Reliability",
            "",
            "- Require HTTPS for mirror downloads",
            "",
            "## Improvements",
            "",
            "- Harden SSH key checks",
            "",
            "## Contributors",
            "",
            "- Alice",
            "",
            "## Checksums",
            "",
            "- Ignored",
        ])
        self.assertEqual(
            em.extract_release_notes(body),
            [
                "**Fork notice**: ForgeU1 `v1.1.0`",
                "**Warning**: Use at your own risk.",
                "Reproduce problems on stock firmware.",
                "**This release has not been tested on a physical Snapmaker U1.** See the hardware checklist.",
                "Install the matching Base.",
                "Split modular updates",
                "Fix Moonraker ready race",
                "Require HTTPS for mirror downloads",
                "Harden SSH key checks",
            ],
        )
        self.assertEqual(
            em.extract_release_version(
                {"tag_name": "v1.0.0", "name": "v1.0.0"},
                "U1_layer_extended_1.0.0.tar.gz",
                "U1_layer_extended_",
                ".tar.gz",
            ),
            "1.0.0",
        )

    def test_allowlist_sync_and_older_layer_cleared(self):
        self.assertEqual(em.ALLOWED_BIND_DIRS, bm.BIND_DIRS)
        self.assertEqual(em.ALLOWED_OVERLAY_DIRS, bm.OVERLAY_DIRS)
        self.assertTrue(set(bm.BIND_FILES) <= set(em.ALLOWED_BIND_FILES))
        self.assertIn("usr/local/bin/extended-diag", em.ALLOWED_BIND_FILES)
        self.assertIn("etc/init.d/S99firmware-config", em.ALLOWED_BIND_FILES)
        self.assertNotIn("usr/local/bin/extended-diag", bm.BIND_FILES)
        self.assertNotIn("etc/init.d/S99firmware-config", bm.BIND_FILES)

        # Older layer (1.0.0) must be cleared when FULLVERSION is newer (1.0.2).
        v_old = self.ext_dir / "layer-1.0.0"
        v_old.mkdir(parents=True)
        (v_old / "manifest.json").write_text(json.dumps({
            "schema": 1,
            "type": "extended-layer",
            "version": "1.0.0",
            "base_version": "2.2.0.262_20261207151246",
            "profile": "extended",
            "bind_dirs": [],
            "overlay_dirs": [],
            "bind_files": [],
        }))
        os.symlink("layer-1.0.0", self.ext_dir / "active")
        (self.ext_dir / ".boot-pending").write_text("0\n")
        self.full.write_text("1.0.2\n")
        em.cmd_boot_activate(
            extended_dir=str(self.ext_dir),
            root_prefix=str(self.mount_root),
            cfg_path=str(self.cfg),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            active_status_path=str(self.active_status),
            run_cmd=lambda args: subprocess.CompletedProcess(args, 0, "", ""),
            out=io.StringIO(),
        )
        self.assertFalse((self.ext_dir / "active").exists())
        self.assertFalse((self.ext_dir / ".boot-pending").exists())

        # Boot-loop rollback writes .last-rollback; reset clears it.
        v_bad = self.ext_dir / "layer-1.0.3"
        v_bad.mkdir(parents=True)
        (v_bad / "manifest.json").write_text(json.dumps({
            "schema": 1,
            "type": "extended-layer",
            "version": "1.0.3",
            "base_version": "2.2.0.262_20261207151246",
            "profile": "extended",
            "bind_dirs": [],
            "overlay_dirs": [],
            "bind_files": [],
        }))
        os.symlink("layer-1.0.3", self.ext_dir / "active")
        (self.ext_dir / ".boot-pending").write_text("2\n")
        em.cmd_boot_activate(
            extended_dir=str(self.ext_dir),
            root_prefix=str(self.mount_root),
            cfg_path=str(self.cfg),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            active_status_path=str(self.active_status),
            run_cmd=lambda args: subprocess.CompletedProcess(args, 0, "", ""),
            out=io.StringIO(),
        )
        last_rb = self.ext_dir / ".last-rollback"
        self.assertTrue(last_rb.is_file())
        self.assertIn("failed to confirm boot", last_rb.read_text())
        em.cmd_reset(
            extended_dir=str(self.ext_dir),
            pkg_override_dir=str(self.pkg_over),
            pending_path=str(self.pending),
            out=io.StringIO(),
        )
        self.assertFalse(last_rb.exists())

        # S99modular-confirm skips confirmation when ACTIVE_LAYER file is absent.
        confirm_script = OVERLAY_DIR / "root" / "etc" / "init.d" / "S99modular-confirm"
        confirm_text = confirm_script.read_text(encoding="utf-8")
        self.assertIn('ACTIVE_LAYER="${ACTIVE_LAYER:-/run/modular-layer/active.json}"', confirm_text)
        self.assertIn('[ -f "$BOOT_PENDING" ] && [ -f "$ACTIVE_LAYER" ] && [ -x "$MOD_BIN" ]', confirm_text)

        # Symlink parent directory escape in archive must be rejected.
        bad_tar = self.root / "sym-parent.tar.gz"
        with tarfile.open(bad_tar, "w:gz") as tar:
            mbytes = json.dumps({
                "schema": 1, "type": "extended-layer", "version": "1.0.3",
                "base_version": "2.2.0.262_20261207151246", "profile": "extended",
            }).encode()
            mi = tarfile.TarInfo("manifest.json"); mi.size = len(mbytes)
            tar.addfile(mi, io.BytesIO(mbytes))
            si = tarfile.TarInfo("home/lava/fluidd/sub")
            si.type = tarfile.SYMTYPE; si.linkname = "../../../../tmp"
            tar.addfile(si)
        with self.assertRaises(em.ModuleError):
            em._safe_extract_layer(str(bad_tar), str(self.root / "stage-bad"))

        # Check does not offer downgrade when remote version is older than current.
        old_rel = _make_release("1.0.0", {"U1_layer_extended_1.0.0.tar.gz": b"x"})
        self.full.write_text("1.0.2\n")
        rc = em.cmd_check(
            source_url_path=str(self.src),
            fullversion_path=str(self.full),
            base_version_path=str(self.base),
            build_profile_path=str(self.prof),
            cfg_path=str(self.cfg),
            extended_dir=str(self.ext_dir),
            pkg_share_dir=str(self.pkg_share),
            pkg_override_dir=str(self.pkg_over),
            pending_path=str(self.pending),
            fetch_json=lambda u: old_rel,
            download_fn=lambda u, d: 0,
            out=io.StringIO(),
        )
        self.assertEqual(rc, 0)
        self.assertFalse(self.pending.exists())

    def _layer(self, version, installed_base=None):
        layer = self.ext_dir / f"layer-{version}"
        layer.mkdir()
        (layer / "manifest.json").write_text(json.dumps({
            "schema": 1, "type": "extended-layer", "version": version, "profile": "extended",
            "base_version": "2.2.0.262_20261207151246", "bind_dirs": [], "overlay_dirs": [], "bind_files": [],
        }))
        if installed_base:
            (layer / em.INSTALLED_BASE_NAME).write_text(installed_base + "\n")
        active = self.ext_dir / "active"
        if active.is_symlink():
            active.unlink()
        active.symlink_to(layer.name)
        return layer

    def _boot(self):
        em.cmd_boot_activate(
            extended_dir=str(self.ext_dir), root_prefix=str(self.mount_root), cfg_path=str(self.cfg),
            fullversion_path=str(self.full), base_version_path=str(self.base), build_profile_path=str(self.prof),
            active_status_path=str(self.active_status), pkg_override_dir=str(self.pkg_over),
            run_cmd=lambda args: subprocess.CompletedProcess(args, 0, "", ""), out=io.StringIO(),
        )
        return (self.ext_dir / "active").is_symlink()

    def _check(self, release):
        out = io.StringIO()
        urls = []
        em.cmd_check(
            source_url_path=str(self.src), fullversion_path=str(self.full), base_version_path=str(self.base),
            build_profile_path=str(self.prof), cfg_path=str(self.cfg), extended_dir=str(self.ext_dir),
            pkg_share_dir=str(self.pkg_share), pkg_override_dir=str(self.pkg_over), pending_path=str(self.pending),
            fetch_json=lambda url: urls.append(url) or release, download_fn=lambda u, d: 0, out=out,
        )
        return out.getvalue(), urls[-1]

    def _install(self, blob, version):
        self.pending.write_text(json.dumps({
            "channel": "stable", "profile": "extended", "version": version,
            "download_url": f"https://github.com/bloodf/SnapmakerU1-Extended-Firmware/releases/download/v{version}/l.tar.gz",
            "sha256": _sha256_bytes(blob), "size": len(blob),
        }))
        return em.cmd_install(
            source_url_path=str(self.src), build_profile_path=str(self.prof), base_version_path=str(self.base),
            fullversion_path=str(self.full), cfg_path=str(self.cfg), extended_dir=str(self.ext_dir),
            pending_path=str(self.pending), reboot=False, out=io.StringIO(),
            download_fn=lambda _url, dest: pathlib.Path(dest).write_bytes(blob) * 0,
        )

    def test_version_order(self):
        for i, a in enumerate(VERSION_ORDER):
            for j, b in enumerate(VERSION_ORDER):
                self.assertEqual(em._compare_versions(a, "v" + b), (i > j) - (i < j), (a, b))
        for text in NOT_SEMVER:
            self.assertIsNone(em._compare_versions(text, "1.0.4"), text)

    def test_layer_does_not_survive_a_base_upgrade(self):
        override = self.pkg_over / "demo.override"
        for layer, installed_base, base, stays in (
            ("1.0.5", "1.0.3", "1.0.3", True),
            ("1.0.5", "1.0.3", "1.0.4", False),
            ("1.0.5", "1.0.3", "1.0.3-develop-abc", False),
            ("1.0.4-hotfix1", None, "1.0.4", False),
            ("1.0.4-develop-aaa", None, "1.0.4", False),
            # Rolling builds of one version have no order, unless the layer came after this Base.
            ("1.0.4-develop-aaa", "1.0.4-develop-bbb", "1.0.4-develop-bbb", True),
            ("1.0.4-develop-aaa", "1.0.4-develop-bbb", "1.0.4-develop-ccc", False),
            ("1.0.4-develop-aaa", None, "1.0.4-develop-bbb", False),
        ):
            with self.subTest(layer=layer, installed_base=installed_base, base=base):
                path = self._layer(layer, installed_base)
                self.full.write_text(base + "\n")
                (self.ext_dir / ".boot-pending").write_text("0\n")
                override.write_text("PKG_VERSION=1.1.0\n")
                self.assertEqual(self._boot(), stays)
                self.assertEqual((self.ext_dir / ".boot-pending").exists(), stays)
                self.assertEqual(override.exists(), stays)
                em.shutil.rmtree(path)

        # A layer from before the record existed gets one when it is activated.
        layer = self._layer("1.0.6")
        self.full.write_text("1.0.5\n")
        self.assertTrue(self._boot())
        self.assertEqual((layer / em.INSTALLED_BASE_NAME).read_text(), "1.0.5\n")

    def test_corrupt_layer_metadata_is_disabled_or_rolled_back(self):
        self.full.write_text("1.0.3\n")
        for name, data in (
            ("manifest.json", b"null"), ("manifest.json", b"[]"), ("manifest.json", b'"text"'),
            ("manifest.json", b'{"version": "\xff"}'), ("manifest.json", b"{"),
            (em.INSTALLED_BASE_NAME, b"1.0.3\xff\n"),
        ):
            for previous in (None, "layer-1.0.4"):
                with self.subTest(name=name, data=data, previous=previous):
                    good = self._layer("1.0.4", "1.0.3")
                    bad = self._layer("1.0.5", "1.0.3")
                    (bad / name).write_bytes(data)
                    if previous:
                        (self.ext_dir / "previous").symlink_to(previous)
                    out = io.StringIO()
                    for kwargs in ({}, {"short": True}, {"as_json": True}):
                        self.assertEqual(em.cmd_status(
                            extended_dir=str(self.ext_dir), pkg_override_dir=str(self.pkg_over),
                            fullversion_path=str(self.full), base_version_path=str(self.base),
                            build_profile_path=str(self.prof), out=out, **kwargs,
                        ), 0)
                    self.assertEqual(self._boot(), bool(previous))
                    if previous:
                        self.assertEqual(os.readlink(self.ext_dir / "active"), previous)
                    self.assertIn("version=1.0.5", (self.ext_dir / ".last-rollback").read_text())
                    self.assertFalse(self.active_status.exists())
                    em.shutil.rmtree(good)
                    em.shutil.rmtree(bad)

    def test_unreadable_config_uses_the_defaults(self):
        self.cfg.write_bytes(b"[components]\nfork_upgrade: none\nmodular_updates: false\n")
        self.assertEqual(em.read_channel(str(self.cfg)), "none")
        self.assertFalse(em.is_modular_enabled(str(self.cfg)))
        for tail in (b"no separator\n", b"# " + b"x" * 20000 + b"\n\xff\n"):
            with self.subTest(tail=tail[-20:]):
                self.cfg.write_bytes(b"[components]\nfork_upgrade: none\nmodular_updates: false\n" + tail)
                self.assertEqual(em.read_channel(str(self.cfg)), "auto")
                self.assertTrue(em.is_modular_enabled(str(self.cfg)))

    def test_install_ignores_umask_records_base_and_checks_channel(self):
        self.full.write_text("1.0.3\n")
        blob = _make_layer_tar(self.root / "l.tar.gz", {
            "schema": 1, "type": "extended-layer", "version": "1.0.4", "profile": "extended",
            "base_version": "2.2.0.262_20261207151246",
        }, [("home/lava/fluidd/a/b.js", 0o644, b"x"), ("home/lava/mainsail/c", 0o700, b"", tarfile.DIRTYPE)])

        self.cfg.write_text("[components]\nfork_upgrade: rolling\n")
        with self.assertRaisesRegex(em.ModuleError, "channel"):
            self._install(blob, "1.0.4")
        self.assertFalse((self.ext_dir / "active").is_symlink())

        self.cfg.write_text("[components]\nfork_upgrade: auto\n")
        old_umask = os.umask(0o077)
        try:
            self.assertEqual(self._install(blob, "1.0.4"), 0)
        finally:
            os.umask(old_umask)
        layer = self.ext_dir / "layer-1.0.4"
        self.assertEqual((layer / em.INSTALLED_BASE_NAME).read_text(), "1.0.3\n")
        for cur, _dirs, _files in os.walk(layer):
            self.assertEqual(os.stat(cur).st_mode & 0o777, 0o755, cur)

    def test_install_writes_boot_pending_before_the_swap(self):
        blob = _make_layer_tar(self.root / "l.tar.gz", {
            "schema": 1, "type": "extended-layer", "version": "1.0.4", "profile": "extended",
            "base_version": "2.2.0.262_20261207151246",
        }, [])
        with mock.patch.object(em, "_swap_symlink", side_effect=OSError("power loss")):
            with self.assertRaisesRegex(OSError, "power loss"):
                self._install(blob, "1.0.4")
        self.assertEqual((self.ext_dir / ".boot-pending").read_text(), "0\n")

    def test_check_uses_base_channel_and_warns_after_rollback(self):
        self.full.write_text("1.0.3\n")
        self._layer("1.0.4-develop-abc", "1.0.3")
        (self.ext_dir / ".boot-pending").write_text("2\n")
        self.assertFalse(self._boot())
        self._layer("1.0.3-develop-old", "1.0.3")
        for offered, warns in (("1.0.4-develop-abc", True), ("1.0.4", True), ("1.0.3", False)):
            with self.subTest(offered):
                out, url = self._check(_make_release(offered, {f"U1_layer_extended_{offered}.tar.gz": b"x"}))
                # `auto` follows the stable Base, not the active develop layer.
                self.assertTrue(url.endswith("/releases/latest"), url)
                self.assertEqual("WARNING: Layer 1.0.4-develop-abc was" in out, warns, out)

    def test_rolling_check_blocks_older_prerelease_for_stable_base(self):
        self.cfg.write_text("[components]\nfork_upgrade: rolling\n")
        for base_ver, offered, expects_pending in (
            ("1.0.4", "1.0.4-develop-abc", False),
            ("1.0.3", "1.0.4-develop-abc", True),
            ("1.0.4-develop-aaa", "1.0.4-develop-bbb", True),
        ):
            with self.subTest(base_ver=base_ver, offered=offered):
                self.full.write_text(base_ver + "\n")
                self.pending.unlink(missing_ok=True)
                rel = _make_release(offered, {f"U1_layer_extended_{offered}.tar.gz": b"x"}, rolling=True)
                out, url = self._check(rel)
                self.assertTrue(url.endswith("/releases/tags/rolling"), url)
                self.assertEqual(self.pending.exists(), expects_pending, out)

    def test_apps_manifest_never_downgrades(self):
        entry = {"url": "https://github.com/example/demo/d.zip", "sha256": "a" * 64, "strip_components": 0}
        override = self.pkg_over / "demo.override"
        for version, written in (("1.0.1", True), ("0.9.9", False), ("1.0.0-rc1", False), ("2024.1", True)):
            with self.subTest(version):
                em.sync_apps_manifest(
                    {"schema": 1, "packages": {"demo": dict(entry, version=version)}}, str(self.pkg_share), str(self.pkg_over)
                )
                self.assertEqual(override.exists(), written)

    def test_multiace_manifest_compares_two_and_three_part_versions(self):
        base = (self.pkg_share / "demo").read_text().replace("PKG_VERSION=1.0.0", "PKG_VERSION=2.02")
        (self.pkg_share / "multiace").write_text(base)
        override = self.pkg_over / "multiace.override"
        for version, written in (("2.03", True), ("2.01.1", False), ("2.02.1", True), ("2.01", False)):
            with self.subTest(version=version):
                entry = {"version": version, "url": "https://github.com/example/demo/d.zip", "sha256": "a" * 64}
                em.sync_apps_manifest(
                    {"schema": 1, "packages": {"multiace": entry}}, str(self.pkg_share), str(self.pkg_over)
                )
                self.assertEqual(override.exists(), written)

    def test_boot_confirmation_needs_all_three_services(self):
        script = OVERLAY_DIR / "root/etc/init.d/S99modular-confirm"
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        log = self.root / "confirmed"
        proc = self.root / "proc/1"
        proc.mkdir(parents=True)

        def stub(name, text):
            (bin_dir / name).write_text("#!/bin/sh\n" + text + "\n")
            (bin_dir / name).chmod(0o755)
            return str(bin_dir / name)

        stub("sleep", "exit 0")
        for path in (self.root / "pending", self.root / "active.json"):
            path.write_text("0\n")
        for moonraker, web, web_enabled, fluidd_marker, klipper, confirmed in (
            ("200", "200", "true", True, "pid", True),
            ("401", "200", "true", True, "cmdline", True),
            ("200", "000", "false", True, "pid", True),
            ("200", "000", "False", True, "pid", True),
            ("200", "000", "off", True, "pid", True),
            ("200", "000", "", True, "pid", True),
            ("200", "000", "__fail__", True, "pid", False),
            ("200", "000", "true", False, "pid", True),
            ("500", "200", "true", True, "pid", False),
            ("200", "404", "true", True, "pid", False),
            ("200", "000", "true", True, "pid", False),
            ("200", "200", "true", True, "none", False),
        ):
            with self.subTest(moonraker=moonraker, web=web, web_enabled=web_enabled, fluidd_marker=fluidd_marker, klipper=klipper):
                log.unlink(missing_ok=True)
                marker_path = self.root / ".fluidd"
                if fluidd_marker:
                    marker_path.write_text("")
                else:
                    marker_path.unlink(missing_ok=True)
                (proc / "cmdline").write_bytes(b"python3\0/x/klippy.py\0-a" if klipper == "cmdline" else b"init\0")
                pidfile = self.root / "klipper.pid"
                pidfile.write_text(f"{os.getpid()}\n" if klipper == "pid" else "99999999\n")
                env = dict(
                    os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", MAX_TRIES="2",
                    MOD_BIN=stub("module", f'echo "$1" >> "{log}"'),
                    CURL_BIN=stub("curl", f'for u; do :; done\ncase "$u" in *:7125/server/info) printf {moonraker} ;;'
                                          f' *:9091/api/enabled) printf {web} ;; esac'),
                    EXTENDED_CONFIG_PY=stub("cfg", "exit 1" if web_enabled == "__fail__" else f"echo '{web_enabled}'"),
                    FLUIDD_MARKER=str(marker_path),
                    BOOT_PENDING=str(self.root / "pending"), ACTIVE_LAYER=str(self.root / "active.json"),
                    KLIPPER_PIDFILE=str(pidfile), PROC_DIR=str(self.root / "proc"),
                )
                subprocess.run(["sh", str(script), "start"], env=env, check=True, timeout=30)
                # The script checks in the background.
                deadline = time.monotonic() + (10 if confirmed else 1)
                while not log.exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertEqual(log.read_text() if log.exists() else "", "confirm-boot\n" if confirmed else "")


if __name__ == "__main__":
    unittest.main()
