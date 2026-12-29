#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Isolated unit tests for fork-firmware-upgrade.py."""

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import re
import stat
import tempfile
import textwrap
import unittest
from unittest import mock


OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
SCRIPT_PATH = (
    OVERLAY_DIR / "root" / "usr" / "local" / "bin" / "fork-firmware-upgrade.py"
)


def _load_fork_upgrade():
    spec = importlib.util.spec_from_file_location("fork_firmware_upgrade", str(SCRIPT_PATH))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fu = _load_fork_upgrade()


# Oldest to newest. The same order applies in `web/src/lib/firmware-releases.ts`.
VERSION_ORDER = (
    "1.0.3", "1.0.4-develop-aaa", "1.0.4-develop-abc1234", "1.0.4-hotfix1", "1.0.4-hotfix10", "1.0.4-alpha1",
    "1.0.4-beta2", "1.0.4-rc1", "1.0.4-rc2", "1.0.4-rc10", "1.0.4", "1.0.5",
)
NOT_SEMVER = ("vv1.0.4", "2.2.0.262", "unknown", "", "1.0.4-", "1.0", "1.0.4 beta", "1.0.4-rc1\n2")


def _make_release_payload(ver: str = "2.2.0-bloodf-4", rolling: bool = False):
    blobs = {}
    rows = []
    assets = []
    for idx, profile in enumerate(("extended", "extended-afc", "extended-multiace")):
        payload = f"firmware-{profile}-{ver}-{idx}".encode("utf-8") * 16
        md5 = hashlib.md5(payload).hexdigest()
        sha256 = hashlib.sha256(payload).hexdigest()
        size = len(payload)
        fname = f"U1_{profile}_{ver}_upgrade.bin"
        blobs[fname] = payload
        # Exact table row format produced by .github/scripts/append_checksums.js
        rows.append(f"| {fname} | {md5} | {sha256} | {size} |")
        assets.append({
            "id": 100 + idx,
            "name": fname,
            "size": size,
            "browser_download_url": (
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware/"
                f"releases/download/{'rolling' if rolling else 'v' + ver}/{fname}"
            ),
        })

    body = "\n".join([
        "## Notice",
        "",
        "> Rolling build notice.",
        "",
        "## New Features and Key Changes",
        "",
        "- #42: Fix Moonraker ready race (@bloodf)",
        "- #43: Add fork OTA updater (@bloodf)",
        "",
        "## Checksums",
        "",
        "| File | MD5 | SHA256 | Size |",
        "| --- | --- | --- | --- |",
        *rows,
    ])
    release = {
        "tag_name": "rolling" if rolling else f"v{ver}",
        "name": f"Rolling: v{ver}" if rolling else f"v{ver}",
        "body": body,
        "assets": assets,
    }
    return release, blobs


class ForkUpgradeTests(unittest.TestCase):
    def test_repo_url_and_api_url_validation(self) -> None:
        # Accept ForgeU1 releases when device stores legacy bloodf/SnapmakerU1-Extended-Firmware
        self.assertTrue(
            fu.is_allowed_download_url(
                "https://github.com/bloodf/ForgeU1/releases/download/v2.2.0-forgeu1-1/U1_extended_2.2.0-forgeu1-1_upgrade.bin",
                "bloodf",
                "SnapmakerU1-Extended-Firmware",
            )
        )
        self.assertFalse(
            fu.is_allowed_download_url(
                "https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/releases/download/v2.2.0-paxx12-1/U1_extended_upgrade.bin",
                "bloodf",
                "SnapmakerU1-Extended-Firmware",
            )
        )
        self.assertFalse(
            fu.is_allowed_download_url(
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware/releases/download/v2.2.0-bloodf-1/U1_extended_upgrade.bin",
                "bloodf",
                "ForgeU1",
            )
        )
        self.assertEqual(
            fu.build_release_api_url(
                "https://github.com/bloodf/ForgeU1\n",
                "stable",
            ),
            "https://api.github.com/repos/bloodf/ForgeU1/releases/latest",
        )
        self.assertEqual(
            fu.build_release_api_url(
                "https://github.com/bloodf/ForgeU1.git/",
                "testing",
            ),
            "https://api.github.com/repos/bloodf/ForgeU1/releases?per_page=10",
        )
        self.assertEqual(
            fu.build_release_api_url(
                "https://github.com/bloodf/ForgeU1.git/",
                "rolling",
            ),
            "https://api.github.com/repos/bloodf/ForgeU1/releases/tags/rolling",
        )
        self.assertEqual(fu.resolve_effective_channel("auto", "2.2.0-bloodf-1"), "stable")
        self.assertEqual(
            fu.resolve_effective_channel("auto", "2.2.0-bloodf-develop-wave-6.1-10-g7574446"),
            "rolling",
        )
        self.assertEqual(fu.resolve_effective_channel("testing", "2.2.0-bloodf-1"), "testing")
        self.assertTrue(fu.is_allowed_download_url(
            "https://github.com/bloodf/ForgeU1/releases/download/v2.2.0-forgeu1-1/U1_extended_2.2.0-forgeu1-1_upgrade.bin",
            "bloodf", "ForgeU1"
        ))
        with self.assertRaises(fu.UpgradeError):
            fu.build_release_api_url("http://github.com/bloodf/repo", "stable")
        with self.assertRaises(fu.UpgradeError):
            fu.build_release_api_url("https://evil.example.com/bloodf/repo", "stable")

    def test_default_auto_channel_and_disabled_none(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = os.path.join(tmp, "extended2.cfg")
            pathlib.Path(cfg).write_text("[components]\n", encoding="utf-8")
            self.assertEqual(fu.read_fork_upgrade_channel(cfg), "auto")
            pathlib.Path(cfg).write_text("[components]\nfork_upgrade: none\n", encoding="utf-8")
            with self.assertRaises(fu.UpgradeError):
                fu.check_upgrade(cfg_path=cfg, pending_path=os.path.join(tmp, "pending.json"))

    def test_testing_channel_skips_draft_and_rolling(self) -> None:
        rolling_rel, _ = _make_release_payload(ver="2.2.0-bloodf-develop-g1111111", rolling=True)
        draft_rel, _ = _make_release_payload(ver="2.2.0-bloodf-9", rolling=False)
        draft_rel["draft"] = True
        testing_rel, _ = _make_release_payload(ver="2.2.0-bloodf-2-rc1", rolling=False)
        picked = fu.select_release_for_channel([rolling_rel, draft_rel, testing_rel], "testing")
        self.assertEqual(picked["tag_name"], "v2.2.0-bloodf-2-rc1")
        with self.assertRaises(fu.UpgradeError):
            fu.select_release_for_channel([rolling_rel, draft_rel], "testing")

    def test_auto_selects_expected_endpoint_and_rejects_foreign_asset_url(self) -> None:
        stable_rel, _ = _make_release_payload(ver="2.2.0-bloodf-2", rolling=False)
        rolling_rel, _ = _make_release_payload(ver="2.2.0-bloodf-develop-gabc1234", rolling=True)
        with tempfile.TemporaryDirectory() as tmp:
            src_path = os.path.join(tmp, "FIRMWARE_SOURCE_URL")
            ver_path = os.path.join(tmp, "FULLVERSION")
            prof_path = os.path.join(tmp, "BUILD_PROFILE")
            cfg_path = os.path.join(tmp, "extended2.cfg")
            pending_path = os.path.join(tmp, "pending.json")
            pathlib.Path(src_path).write_text(
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n", encoding="utf-8"
            )
            pathlib.Path(prof_path).write_text("extended\n", encoding="utf-8")
            pathlib.Path(cfg_path).write_text("[components]\n", encoding="utf-8")

            seen = []
            pathlib.Path(ver_path).write_text("2.2.0-bloodf-1\n", encoding="utf-8")
            fu.check_upgrade(
                source_url_path=src_path,
                fullversion_path=ver_path,
                build_profile_path=prof_path,
                cfg_path=cfg_path,
                pending_path=pending_path,
                fetch_json=lambda url: seen.append(url) or stable_rel,
                out=io.StringIO(),
            )
            self.assertTrue(seen[-1].endswith("/releases/latest"))
            self.assertEqual(
                json.loads(pathlib.Path(pending_path).read_text(encoding="utf-8"))["channel"],
                "stable",
            )

            pathlib.Path(ver_path).write_text(
                "2.2.0-bloodf-develop-wave-6.1-10-g7574446\n", encoding="utf-8"
            )
            fu.check_upgrade(
                source_url_path=src_path,
                fullversion_path=ver_path,
                build_profile_path=prof_path,
                cfg_path=cfg_path,
                pending_path=pending_path,
                fetch_json=lambda url: seen.append(url) or rolling_rel,
                out=io.StringIO(),
            )
            self.assertTrue(seen[-1].endswith("/releases/tags/rolling"))
            self.assertEqual(
                json.loads(pathlib.Path(pending_path).read_text(encoding="utf-8"))["channel"],
                "rolling",
            )

            # Reject upstream paxx12 download URL during check before writing pending.json
            foreign_rel, _ = _make_release_payload(ver="2.2.0-bloodf-3", rolling=False)
            foreign_rel["assets"][0]["browser_download_url"] = (
                "https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/"
                "releases/download/v2.2.0-paxx12-1/U1_extended_2.2.0-bloodf-3_upgrade.bin"
            )
            pathlib.Path(ver_path).write_text("2.2.0-bloodf-1\n", encoding="utf-8")
            with self.assertRaises(fu.UpgradeError) as ctx:
                fu.check_upgrade(
                    source_url_path=src_path,
                    fullversion_path=ver_path,
                    build_profile_path=prof_path,
                    cfg_path=cfg_path,
                    pending_path=pending_path,
                    fetch_json=lambda url: foreign_rel,
                    out=io.StringIO(),
                )
            self.assertIn("outside configured repository prefix", str(ctx.exception))
            self.assertFalse(os.path.exists(pending_path))

    def test_raw_config_parser_handles_duplicate_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = os.path.join(tmp, "extended2.cfg")
            with open(cfg, "w", encoding="utf-8") as f:
                f.write(
                    "[components]\n"
                    "fork_upgrade: stable\n"
                    "fork_upgrade: rolling\n"
                    "percent_val: 50%\n"
                )
            self.assertEqual(fu.read_fork_upgrade_channel(cfg), "rolling")

    def test_asset_matching_and_checksums_across_profiles(self) -> None:
        ver = "2.2.0-bloodf-develop-gabc1234"
        release, blobs = _make_release_payload(ver=ver, rolling=True)
        for profile in ("extended", "extended-afc", "extended-multiace"):
            asset = fu.match_release_asset(release, profile)
            expected_name = f"U1_{profile}_{ver}_upgrade.bin"
            self.assertEqual(asset["name"], expected_name)
            checksums = fu.parse_checksums_table(release["body"], expected_name)
            self.assertEqual(
                checksums["sha256"],
                hashlib.sha256(blobs[expected_name]).hexdigest(),
            )
            self.assertEqual(checksums["size"], len(blobs[expected_name]))

        with self.assertRaises(fu.UpgradeError):
            fu.match_release_asset(release, "extended-nonexistent")

    def test_check_writes_pending_json_and_up_to_date_skips(self) -> None:
        ver = "2.2.0-bloodf-5"
        release, blobs = _make_release_payload(ver=ver, rolling=False)
        with tempfile.TemporaryDirectory() as tmp:
            src_path = os.path.join(tmp, "FIRMWARE_SOURCE_URL")
            ver_path = os.path.join(tmp, "FULLVERSION")
            prof_path = os.path.join(tmp, "BUILD_PROFILE")
            cfg_path = os.path.join(tmp, "extended2.cfg")
            pending_path = os.path.join(tmp, "pending.json")

            pathlib.Path(src_path).write_text(
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n",
                encoding="utf-8",
            )
            pathlib.Path(ver_path).write_text("2.2.0-bloodf-4\n", encoding="utf-8")
            pathlib.Path(prof_path).write_text("extended-afc\n", encoding="utf-8")
            pathlib.Path(cfg_path).write_text(
                "[components]\nfork_upgrade: stable\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            rc = fu.check_upgrade(
                source_url_path=src_path,
                fullversion_path=ver_path,
                build_profile_path=prof_path,
                cfg_path=cfg_path,
                pending_path=pending_path,
                fetch_json=lambda url: release,
                out=buf,
            )
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.isfile(pending_path))
            pending = json.loads(pathlib.Path(pending_path).read_text(encoding="utf-8"))
            want_asset = f"U1_extended-afc_{ver}_upgrade.bin"
            self.assertEqual(pending["asset_name"], want_asset)
            self.assertEqual(pending["version"], ver)
            self.assertEqual(
                pending["sha256"],
                hashlib.sha256(blobs[want_asset]).hexdigest(),
            )
            self.assertIn("Fix Moonraker ready race", buf.getvalue())

            # Already up to date clears any stale pending metadata and returns 0.
            pathlib.Path(ver_path).write_text(f"{ver}\n", encoding="utf-8")
            buf_up = io.StringIO()
            rc_up = fu.check_upgrade(
                source_url_path=src_path,
                fullversion_path=ver_path,
                build_profile_path=prof_path,
                cfg_path=cfg_path,
                pending_path=pending_path,
                fetch_json=lambda url: release,
                out=buf_up,
            )
            self.assertEqual(rc_up, 0)
            self.assertFalse(os.path.exists(pending_path))
            self.assertIn("Already up to date", buf_up.getvalue())

    def test_install_checksum_pass_and_mismatch_rejection(self) -> None:
        ver = "2.2.0-bloodf-6"
        release, blobs = _make_release_payload(ver=ver, rolling=True)
        asset_name = f"U1_extended_{ver}_upgrade.bin"
        good_bytes = blobs[asset_name]

        with tempfile.TemporaryDirectory() as tmp:
            src_path = os.path.join(tmp, "FIRMWARE_SOURCE_URL")
            pathlib.Path(src_path).write_text(
                "https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n",
                encoding="utf-8",
            )
            pending_path = os.path.join(tmp, "pending.json")
            bin_path = os.path.join(tmp, "userdata", "firmware_upgrade.bin")
            pending_meta = {
                "channel": "rolling",
                "profile": "extended",
                "name": f"Rolling: v{ver}",
                "tag_name": "rolling",
                "version": ver,
                "current_version": "2.2.0-bloodf-5",
                "asset_name": asset_name,
                "download_url": release["assets"][0]["browser_download_url"],
                "sha256": hashlib.sha256(good_bytes).hexdigest(),
                "md5": hashlib.md5(good_bytes).hexdigest(),
                "size": len(good_bytes),
            }

            # 0. Foreign GitHub repository URL must be refused before download.
            foreign_meta = dict(
                pending_meta,
                download_url=(
                    "https://github.com/attacker/other-repo/releases/download/"
                    f"rolling/{asset_name}"
                ),
            )
            pathlib.Path(pending_path).write_text(
                json.dumps(foreign_meta), encoding="utf-8"
            )
            upgraded = []
            with self.assertRaises(fu.UpgradeError) as ctx:
                fu.install_upgrade(
                    source_url_path=src_path,
                    pending_path=pending_path,
                    bin_path=bin_path,
                    download_fn=lambda url, dest: upgraded.append(url) or 0,
                    upgrade_fn=lambda path, out=None: upgraded.append(path) or 0,
                    out=io.StringIO(),
                )
            self.assertIn("outside configured repository prefix", str(ctx.exception))
            self.assertEqual(upgraded, [])

            # 0b. Cross-profile pending.json must be refused before download.
            prof_path = os.path.join(tmp, "BUILD_PROFILE")
            pathlib.Path(prof_path).write_text("extended-afc\n", encoding="utf-8")
            pathlib.Path(pending_path).write_text(
                json.dumps(pending_meta), encoding="utf-8"
            )
            with self.assertRaises(fu.UpgradeError) as ctx:
                fu.install_upgrade(
                    source_url_path=src_path,
                    pending_path=pending_path,
                    bin_path=bin_path,
                    build_profile_path=prof_path,
                    download_fn=lambda url, dest: upgraded.append(url) or 0,
                    upgrade_fn=lambda path, out=None: upgraded.append(path) or 0,
                    out=io.StringIO(),
                )
            self.assertIn("profile 'extended' on 'extended-afc'", str(ctx.exception))
            self.assertEqual(upgraded, [])
            pathlib.Path(prof_path).write_text("extended\n", encoding="utf-8")

            # 1. Corrupt bytes (same size, wrong SHA256) must abort and remove .tmp.
            pathlib.Path(pending_path).write_text(
                json.dumps(pending_meta), encoding="utf-8"
            )

            def bad_download(url, dest):
                bad = bytearray(good_bytes)
                bad[0] ^= 0xFF
                pathlib.Path(dest).write_bytes(bytes(bad))
                return 0

            with self.assertRaises(fu.UpgradeError) as ctx:
                fu.install_upgrade(
                    source_url_path=src_path,
                    pending_path=pending_path,
                    bin_path=bin_path,
                    build_profile_path=prof_path,
                    download_fn=bad_download,
                    upgrade_fn=lambda path, out=None: upgraded.append(path) or 0,
                    out=io.StringIO(),
                )
            self.assertIn("SHA256 mismatch", str(ctx.exception))
            self.assertFalse(os.path.exists(f"{bin_path}.tmp"))
            self.assertFalse(os.path.exists(bin_path))
            self.assertEqual(upgraded, [])

            # 2. Failed download before file creation must not raise FileNotFoundError.
            with self.assertRaises(fu.UpgradeError):
                fu.install_upgrade(
                    source_url_path=src_path,
                    pending_path=pending_path,
                    bin_path=bin_path,
                    build_profile_path=prof_path,
                    download_fn=lambda url, dest: 22,
                    upgrade_fn=lambda path, out=None: upgraded.append(path) or 0,
                    out=io.StringIO(),
                )
            self.assertFalse(os.path.exists(f"{bin_path}.tmp"))

            # 3. Valid bytes pass verification, move to bin_path, and invoke upgrade.
            def good_download(url, dest):
                pathlib.Path(dest).write_bytes(good_bytes)
                return 0

            rc = fu.install_upgrade(
                source_url_path=src_path,
                pending_path=pending_path,
                bin_path=bin_path,
                build_profile_path=prof_path,
                download_fn=good_download,
                upgrade_fn=lambda path, out=None: upgraded.append(path) or 0,
                out=io.StringIO(),
            )
            self.assertEqual(rc, 0)
            self.assertEqual(upgraded, [bin_path])
            self.assertEqual(pathlib.Path(bin_path).read_bytes(), good_bytes)
            self.assertFalse(os.path.exists(pending_path))

    def test_multiple_notices_and_tab_bullets(self):
        body = "## Notice\nFirst\n## Features\n-\tChange\n## Notice\nSecond\n> -\tThird\n-\tFourth"
        self.assertEqual(fu.extract_release_notes(body), ["First", "Second", "Third", "Fourth", "Change"])

    def test_notice_precedes_legacy_changes(self):
        for heading in ("New Features and Key Changes", "Changes Since Last Release"):
            body = f"## {heading}\n- Change\n## Notice\n- Warning\n## Features\n- Ignored"
            self.assertEqual(fu.extract_release_notes(body), ["Warning", "Change"])

    def test_extract_release_notes_reads_categorized_semver_sections(self) -> None:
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
            "## Install",
            "",
            "- Download the .bin",
        ])
        self.assertEqual(
            fu.extract_release_notes(body),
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
            fu.extract_release_version(
                {"tag_name": "v1.0.0", "name": "v1.0.0"},
                "U1_extended_1.0.0_upgrade.bin",
                "extended",
            ),
            "1.0.0",
        )

    def test_lmd_imposter_hook_resolves_channels_and_default_url(self) -> None:
        import subprocess
        hook = OVERLAY_DIR / "root" / "etc" / "hooks" / "lmd.d" / "10-firmware-imposter.sh"
        repo_root = OVERLAY_DIR.parents[2]
        ext_cfg_py = repo_root / "overlays" / "firmware-extended" / "02-firmware-config" / "root" / "usr" / "local" / "bin" / "extended-config.py"

        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)
            cfg = p / "extended2.cfg"
            src = p / "SOURCE_URL"
            ver = p / "VERSION"
            full = p / "FULLVERSION"
            bver = p / "BUILD_VERSION"
            prof = p / "BUILD_PROFILE"
            missing_url = p / "NO_UPGRADE_URL"
            bad_url = p / "BAD_UPGRADE_URL"

            src.write_text("https://github.com/bloodf/ForgeU1\n", encoding="utf-8")
            ver.write_text("2.2.0\n", encoding="utf-8")
            full.write_text("1.0.0\n", encoding="utf-8")
            bver.write_text("1.0.0\n", encoding="utf-8")
            prof.write_text("extended\n", encoding="utf-8")
            bad_url.write_text("https://snapmakeru1-extended-firmware.pages.dev/api/device/firmware/latest\n", encoding="utf-8")

            def run_hook(cfg_text: str, full_text: str = "1.0.0\n", url_file=missing_url):
                cfg.write_text(cfg_text, encoding="utf-8")
                full.write_text(full_text, encoding="utf-8")
                env = {
                    **os.environ,
                    "EXTENDED_CFG": str(cfg),
                    "EXTENDED_CONFIG_PY": str(ext_cfg_py),
                    "FIRMWARE_UPGRADE_URL_FILE": str(url_file),
                    "FIRMWARE_SOURCE_URL_FILE": str(src),
                    "VERSION_FILE": str(ver),
                    "FULLVERSION_FILE": str(full),
                    "BUILD_VERSION_FILE": str(bver),
                    "BUILD_PROFILE_FILE": str(prof),
                }
                proc = subprocess.run(
                    [
                        "sh",
                        "-c",
                        f'set -- start; . "{hook}"; printf "%s|%s" "${{FW_UPDATE_REWRITE_URL:-}}" "${{FW_UPDATE_BLOCK:-}}"',
                    ],
                    env=env,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                return proc.stdout.splitlines()[-1]

            # auto on stable build -> stable channel with ForgeU1 Vercel API
            out = run_hook("[components]\n")
            self.assertTrue(out.startswith("https://forgeu1.vercel.app/api/device/firmware/latest?channel=stable&"))
            self.assertTrue(out.endswith("|"))

            # auto on develop build -> develop channel
            out = run_hook("[components]\nfork_upgrade: auto\n", full_text="1.0.1-develop-abc1234\n")
            self.assertIn("channel=develop&", out)

            # rolling maps to develop
            out = run_hook("[components]\nfork_upgrade: rolling\n")
            self.assertIn("channel=develop&", out)

            # none blocks checks
            out = run_hook("[components]\nfork_upgrade: none\n")
            self.assertEqual(out, "|1")

            # the legacy channel counts only on builds with an upgrade URL
            url = p / "UPGRADE_URL"
            url.write_text("https://example.com/latest\n", encoding="utf-8")
            for legacy, with_url in (("none", "|1"), ("testing", "https://example.com/latest?channel=testing&")):
                cfg_text = f"[components]\nupgrade: {legacy}\n"
                self.assertIn("channel=stable&", run_hook(cfg_text))
                self.assertTrue(run_hook(cfg_text, url_file=url).startswith(with_url))
                self.assertIn("channel=develop&", run_hook(cfg_text + "fork_upgrade: rolling\n", url_file=url))

            # an unreadable config means `auto`, as in fork-firmware-upgrade.py and extended-module
            out = run_hook("[components]\nfork_upgrade: none\nno separator\n")
            self.assertIn("channel=stable&", out)
            self.assertEqual(fu.read_fork_upgrade_channel(str(cfg)), "auto")

            # upstream paxx12 mirror is refused on fork build
            out = run_hook("[components]\nfork_upgrade: stable\n", url_file=bad_url)
            self.assertEqual(out, "|1")

    def test_semver_downgrade_skipped_and_failed_upgrade_cleans_bin(self) -> None:
        rel, blobs = _make_release_payload(ver="1.0.0", rolling=False)
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)
            src = p / "SRC"
            ver = p / "FULL"
            prof = p / "PROF"
            cfg = p / "cfg"
            pend = p / "pending.json"
            active = p / "active.json"
            bin_path = p / "firmware_upgrade.bin"
            mod_log = p / "mod.log"
            mod_stub = p / "extended-module"
            src.write_text("https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n", encoding="utf-8")
            ver.write_text("1.0.2\n", encoding="utf-8")
            prof.write_text("extended\n", encoding="utf-8")
            cfg.write_text("[components]\nfork_upgrade: stable\n", encoding="utf-8")
            mod_stub.write_text(f"#!/bin/sh\necho \"$@\" >> \"{mod_log}\"\n", encoding="utf-8")
            os.chmod(mod_stub, 0o755)

            # Older release 1.0.0 is not offered when running 1.0.2.
            buf = io.StringIO()
            rc = fu.check_upgrade(
                source_url_path=str(src),
                fullversion_path=str(ver),
                build_profile_path=str(prof),
                cfg_path=str(cfg),
                pending_path=str(pend),
                active_layer_path=str(active),
                fetch_json=lambda u: rel,
                out=buf,
            )
            self.assertEqual(rc, 0)
            self.assertFalse(pend.exists())
            self.assertIn("Already up to date", buf.getvalue())

            # Base 1.0.2 with active layer 1.0.3 STILL offers Base .bin release 1.0.3.
            rel_103, _ = _make_release_payload(ver="1.0.3", rolling=False)
            ver.write_text("1.0.2\n", encoding="utf-8")
            active.write_text(json.dumps({"version": "1.0.3"}), encoding="utf-8")
            buf_base = io.StringIO()
            rc_base = fu.check_upgrade(
                source_url_path=str(src),
                fullversion_path=str(ver),
                build_profile_path=str(prof),
                cfg_path=str(cfg),
                pending_path=str(pend),
                active_layer_path=str(active),
                fetch_json=lambda u: rel_103,
                out=buf_base,
            )
            self.assertEqual(rc_base, 0)
            self.assertTrue(pend.exists())
            self.assertIn("Update available:", buf_base.getvalue())
            self.assertIn("Active modular layer: 1.0.3 (Base: 1.0.2)", buf_base.getvalue())
            pend.unlink()

            # Failed install preserves active layer (does not call reset) and removes bin_path.
            asset_name = "U1_extended_1.0.0_upgrade.bin"
            good_bytes = blobs[asset_name]
            pend_payload = {
                "channel": "stable",
                "profile": "extended",
                "version": "1.0.0",
                "asset_name": asset_name,
                "download_url": rel["assets"][0]["browser_download_url"],
                "sha256": hashlib.sha256(good_bytes).hexdigest(),
                "md5": hashlib.md5(good_bytes).hexdigest(),
                "size": len(good_bytes),
            }
            pend.write_text(json.dumps(pend_payload), encoding="utf-8")
            rc_fail = fu.install_upgrade(
                source_url_path=str(src),
                pending_path=str(pend),
                bin_path=str(bin_path),
                build_profile_path=str(prof),
                module_bin=str(mod_stub),
                download_fn=lambda url, dest: (pathlib.Path(dest).write_bytes(good_bytes) and 0) or 0,
                upgrade_fn=lambda path, out=None: 1,
                out=io.StringIO(),
            )
            self.assertEqual(rc_fail, 1)
            self.assertFalse(mod_log.exists())
            self.assertFalse(bin_path.exists())

            # Successful install calls extended-module reset after upgrade_fn returns 0.
            pend.write_text(json.dumps(pend_payload), encoding="utf-8")
            rc_ok = fu.install_upgrade(
                source_url_path=str(src),
                pending_path=str(pend),
                bin_path=str(bin_path),
                build_profile_path=str(prof),
                module_bin=str(mod_stub),
                download_fn=lambda url, dest: (pathlib.Path(dest).write_bytes(good_bytes) and 0) or 0,
                upgrade_fn=lambda path, out=None: 0,
                out=io.StringIO(),
            )
            self.assertEqual(rc_ok, 0)
            self.assertEqual(mod_log.read_text(encoding="utf-8").strip(), "reset")

    def test_legacy_install_checks_staged_url_before_curl(self):
        yaml_text = (OVERLAY_DIR / "root/usr/local/share/firmware-config/functions/18_firmware_upgrade.yaml").read_text()
        action = yaml_text.split("      firmware-upgrade-install:", 1)[1]
        code = textwrap.dedent(action.split("          - |\n", 1)[1].split("            sys.exit(main())", 1)[0])
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            source = root / "FIRMWARE_SOURCE_URL"
            code = code.replace("/usr/local/bin/fork-firmware-upgrade.py", str(SCRIPT_PATH))
            code = code.replace("/etc/FIRMWARE_SOURCE_URL", str(source))
            inline = {}
            state = root / "state"
            state.mkdir(mode=0o700)
            with mock.patch.dict(os.environ, FIRMWARE_UPGRADE_STATE_DIR=str(state)):
                exec(code, inline)
            latest = state / "latest.json"
            desc = state / "desc.json"
            inline.update(BIN_FILE=str(root / "upgrade.bin"))
            desc.write_text(json.dumps({"size": 1, "sha256": "a" * 64}))
            forge = "https://github.com/bloodf/ForgeU1"
            custom = "https://github.com/example/firmware"
            asset = "/releases/download/v1.1.0/U1_extended_1.1.0_upgrade.bin"
            for repo, url, allowed in (
                (None, forge + asset, True),
                (forge, forge + asset, True),
                ("https://github.com/bloodf/SnapmakerU1-Extended-Firmware", forge + asset, True),
                (custom, custom + asset, True),
                (custom, forge + asset, False),
                ("https://example.com/bloodf/ForgeU1", forge + asset, False),
                (forge, forge + "-other" + asset, False),
                (forge, "https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware" + asset, False),
                (forge, "https://example.com/bloodf/ForgeU1" + asset, False),
                (forge, "http://github.com/bloodf/ForgeU1" + asset, False),
                (forge, forge + "/archive/firmware.bin", False),
                (forge, forge + "/releases/download/../../other/asset.bin", False),
                (forge, forge + "/releases/download/%2e%2e/asset.bin", False),
            ):
                with self.subTest(repo=repo, url=url):
                    if repo is None:
                        source.unlink(missing_ok=True)
                    else:
                        source.write_text(repo + "\n")
                    latest.write_text(json.dumps({"data": {"url": url}}))
                    with mock.patch("subprocess.run") as curl, contextlib.redirect_stdout(io.StringIO()):
                        curl.return_value.returncode = 1  # Stop at the download boundary.
                        self.assertEqual(inline["main"](), 1)
                    if allowed:
                        curl.assert_called_once()
                        command = curl.call_args[0][0]
                        self.assertEqual((command[0], command[-1]), ("curl", url))
                    else:
                        curl.assert_not_called()

    def _quick_action(self, name, state):
        """Load the inline script of a quick action with its state in `state`."""
        yaml_text = (OVERLAY_DIR / "root/usr/local/share/firmware-config/functions/18_firmware_upgrade.yaml").read_text()
        action = yaml_text.split(f"      {name}:", 1)[1]
        code = textwrap.dedent(action.split("          - |\n", 1)[1].split("            sys.exit(main())", 1)[0])
        inline = {}
        with mock.patch.dict(os.environ, FIRMWARE_UPGRADE_STATE_DIR=str(state)):
            exec(code, inline)
        return inline

    def _run_check(self, state):
        inline = self._quick_action("firmware-upgrade-check", state)
        latest = {"code": 200, "data": {"note": "https://example.com/note", "url": "https://example.com/fw"}}
        desc = {"fullversion": "999.0.0", "name": "fw", "size": 1}
        inline["curl_json"] = mock.Mock(side_effect=[latest, desc])
        with mock.patch("subprocess.run") as hook, contextlib.redirect_stdout(io.StringIO()) as out:
            hook.return_value.stdout = "https://example.com/latest"
            return inline["main"](), out.getvalue()

    def _run_install(self, state):
        inline = self._quick_action("firmware-upgrade-install", state)
        with mock.patch("subprocess.run") as curl, contextlib.redirect_stdout(io.StringIO()) as out:
            rc = inline["main"]()
        curl.assert_not_called()
        return rc, out.getvalue()

    def test_check_keeps_state_private(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state = pathlib.Path(tmp) / "state"
            for existing_mode in (None, 0o755):
                if existing_mode is not None:
                    state.chmod(existing_mode)
                rc, out = self._run_check(state)
                self.assertEqual(rc, 0, out)
                self.assertEqual(stat.S_IMODE(state.stat().st_mode), 0o700)
                self.assertEqual(sorted(os.listdir(state)), ["desc.json", "latest.json"])
                for path in state.iterdir():
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_failed_state_write_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state = pathlib.Path(tmp) / "state"
            with mock.patch("os.replace", side_effect=OSError("disk full")):
                rc, out = self._run_check(state)
            self.assertEqual(rc, 1)
            self.assertIn("ERROR: Failed to save pending upgrade state: disk full", out)
            self.assertNotIn("Install Firmware Upgrade", out)
            self.assertEqual(os.listdir(state), [])

    def test_symlinked_state_dir_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            target, state = root / "target", root / "state"
            target.mkdir(mode=0o755)
            for name in ("latest.json", "desc.json"):
                (target / name).write_text("{}")
            state.symlink_to(target)
            rc, out = self._run_check(state)
            self.assertEqual(rc, 1)
            self.assertIn("Cannot use the firmware upgrade state directory", out)
            rc, out = self._run_install(state)
            self.assertEqual(rc, 1)
            self.assertIn("No pending firmware upgrade", out)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o755)
            self.assertEqual({p.name: p.read_text() for p in target.iterdir()}, {"latest.json": "{}", "desc.json": "{}"})

    def test_state_dir_of_another_user_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state = pathlib.Path(tmp) / "state"
            state.mkdir(mode=0o755)
            for name in ("latest.json", "desc.json"):
                (state / name).write_text("{}")
            with mock.patch("os.geteuid", return_value=os.geteuid() + 1):
                self.assertEqual(self._run_check(state)[0], 1)
                rc, out = self._run_install(state)
            self.assertEqual(rc, 1)
            self.assertIn("No pending firmware upgrade", out)
            self.assertEqual(stat.S_IMODE(state.stat().st_mode), 0o755)
            self.assertEqual((state / "latest.json").read_text(), "{}")

    def test_symlinked_state_file_is_not_followed(self) -> None:
        for name in ("latest.json", "desc.json"):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                state, target = root / "state", root / "target"
                state.mkdir(mode=0o700)
                for other in ("latest.json", "desc.json"):
                    (state / other).write_text("{}")
                target.write_text("{}")
                (state / name).unlink()
                (state / name).symlink_to(target)
                rc, out = self._run_install(state)
                self.assertEqual(rc, 1)
                self.assertIn("No pending firmware upgrade", out)
                # The check replaces the link itself.
                self.assertEqual(self._run_check(state)[0], 0)
                self.assertFalse((state / name).is_symlink())
                self.assertEqual(target.read_text(), "{}")

    def test_version_order(self) -> None:
        # The quick action of `18_firmware_upgrade.yaml` has its own copy of the parser.
        yaml_text = (OVERLAY_DIR / "root/usr/local/share/firmware-config/functions/18_firmware_upgrade.yaml").read_text()
        source = re.search(r"^ +def parse_semver_key.*?(?=^ +STATE_DIR)", yaml_text, re.M | re.S).group(0)
        inline = {"re": re}
        exec(textwrap.dedent(source), inline)
        for text in VERSION_ORDER + NOT_SEMVER:
            self.assertEqual(inline["parse_semver_key"](text), fu.parse_semver_key(text), text)
        for i, a in enumerate(VERSION_ORDER):
            for j, b in enumerate(VERSION_ORDER):
                self.assertEqual(fu.compare_versions(a, "v" + b), (i > j) - (i < j), (a, b))
        for text in NOT_SEMVER:
            self.assertIsNone(fu.compare_versions(text, "1.0.4"), text)

    def test_check_never_offers_a_downgrade(self) -> None:
        release, _ = _make_release_payload(ver="1.0.3")
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)
            (p / "SRC").write_text("https://github.com/bloodf/SnapmakerU1-Extended-Firmware\n")
            (p / "PROF").write_text("extended\n")
            (p / "cfg").write_text("[components]\nfork_upgrade: stable\n")
            for current, offered in (
                ("1.0.4-develop-abc1234", False), ("1.0.4-hotfix1", False), ("1.0.5", False), ("1.0.3", False),
                ("1.0.3-develop-abc1234", True), ("1.0.3-rc1", True), ("2.2.0.262", True),
                ("2.2.0-bloodf-wave6-123", True), ("2.2.0-forgeu1-1", True), ("2.2.0-paxx12-1", True),
                ("", True), ("my-branch", True),
            ):
                with self.subTest(current):
                    (p / "FULL").write_text(current + "\n")
                    fu.check_upgrade(
                        source_url_path=str(p / "SRC"), fullversion_path=str(p / "FULL"), build_profile_path=str(p / "PROF"),
                        cfg_path=str(p / "cfg"), pending_path=str(p / "pending.json"), active_layer_path=str(p / "active.json"),
                        fetch_json=lambda _url: release, out=io.StringIO(),
                    )
                    self.assertEqual((p / "pending.json").exists(), offered)


if __name__ == "__main__":
    unittest.main()
