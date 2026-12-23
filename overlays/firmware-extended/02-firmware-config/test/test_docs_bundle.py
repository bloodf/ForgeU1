#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

"""Isolated tests for the offline Help & Docs bundler and YAML help_url coverage."""

import glob
import gzip
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

import yaml

TEST_DIR = os.path.dirname(os.path.realpath(__file__))
OVERLAY_DIR = os.path.dirname(TEST_DIR)
REPO_ROOT = os.path.abspath(os.path.join(OVERLAY_DIR, "..", "..", ".."))
BUNDLER_PATH = os.path.join(REPO_ROOT, "scripts", "build_docs_bundle.py")
MODULAR_PACKAGER = os.path.join(REPO_ROOT, "scripts", "build_modular_artifacts.py")
BUNDLE_SCRIPT = os.path.join(OVERLAY_DIR, "scripts", "02-bundle-docs.sh")


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bundler = _load_module("build_docs_bundle", BUNDLER_PATH)


def _iter_yaml_help_urls(obj, path=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "help_url" and isinstance(v, str):
                yield ".".join(str(p) for p in path), v
            else:
                yield from _iter_yaml_help_urls(v, path + (k,))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _iter_yaml_help_urls(item, path + (i,))


class DocsBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary_bytes, cls.ref_bytes, cls.stats = bundler.build_bundles(REPO_ROOT)
        cls.primary = json.loads(cls.primary_bytes.decode("utf-8"))
        cls.ref = json.loads(cls.ref_bytes.decode("utf-8"))
        cls.doc_headings = {
            d["slug"]: {h["id"] for h in d["headings"]}
            for d in cls.primary["docs"]
        }

    def test_all_documents_are_classified(self):
        discovered = {slug for slug, _, _ in bundler.discover_markdown_files(REPO_ROOT)}
        bundled = {d["slug"] for d in self.primary["docs"]}
        self.assertGreaterEqual(len(bundled), 37)
        self.assertEqual(discovered, bundled)

    def test_frontmatter_and_titles(self):
        for d in self.primary["docs"]:
            body = d["markdown"] if d["markdown"] is not None else self.ref["markdown"][d["slug"]]
            self.assertFalse(body.startswith("---\n"), f"Frontmatter leaked in {d['slug']}")
            self.assertTrue(d["title"].strip())

    def test_heading_ids(self):
        seen = {}
        self.assertEqual(bundler.slugify_heading("Recovery & Reset", seen), "recovery--reset")
        self.assertEqual(bundler.slugify_heading("[web]", seen), "web")
        self.assertEqual(bundler.slugify_heading("RFID Reader Power (Slots 3 and 4)", seen), "rfid-reader-power-slots-3-and-4")
        self.assertEqual(bundler.slugify_heading("1. ForgeU1", seen), "1-forgeu1")
        self.assertEqual(bundler.slugify_heading("Prerequisites", seen), "prerequisites")
        self.assertEqual(bundler.slugify_heading("Prerequisites", seen), "prerequisites-1")
        self.assertEqual(bundler.slugify_heading("Prerequisites", seen), "prerequisites-2")
        self.assertEqual(bundler.slugify_heading("!!!", seen), "section")

    def test_fences_exclude_fake_headings(self):
        md = "# Real\n```bash\n# Not a heading\n## Also not\n```\n## Real Two\n"
        hs = bundler.extract_headings(md)
        self.assertEqual([h["id"] for h in hs], ["real", "real-two"])

    def test_every_yaml_help_url_resolves(self):
        pattern = os.path.join(REPO_ROOT, "overlays", "**", "firmware-config", "functions", "*.yaml")
        yaml_files = sorted(glob.glob(pattern, recursive=True))
        self.assertTrue(yaml_files)
        found = 0
        failures = []
        for yf in yaml_files:
            rel = os.path.relpath(yf, REPO_ROOT)
            with open(yf, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            for ctx, url in _iter_yaml_help_urls(data):
                found += 1
                res = bundler.resolve_link(url, "index", self.doc_headings)
                if res["kind"] != "doc" or res.get("missing_anchor"):
                    failures.append(f"{rel} -> {ctx} -> {url} -> {res}")
        self.assertGreaterEqual(found, 50)
        self.assertEqual(failures, [], "\n".join(failures))

    def test_legacy_help_aliases(self):
        cases = [
            ("https://snapmakeru1-extended-firmware.pages.dev/rfid_support#alternative-detection-systems", "design/rfid", "enabling-openrfid"),
            ("https://forgeu1.vercel.app/docs/firmware_upgrade#fork-github-releases-updates", "firmware_upgrade", "forgeu1-github-releases-updates"),
            ("https://forgeu1.vercel.app/docs/nfc_spoolman_setup#1-extended-firmware", "nfc_spoolman_setup", "1-forgeu1"),
            ("https://forgeu1.vercel.app/docs/plugins", "plugins", None),
            ("https://afcproject.dev/initial-startup/01-overview.html#snapmaker-u1", "development", "experimental-afc-mod"),
            ("firmware_config.md#heated-bed-type", "tweaks", "heated-bed-type"),
            ("camera_support.md#moonraker-camera-configuration", "camera_support", "configuration"),
        ]
        for raw, slug, anchor in cases:
            with self.subTest(raw=raw):
                res = bundler.resolve_link(raw, "index", self.doc_headings)
                self.assertEqual(res["kind"], "doc")
                self.assertEqual(res["slug"], slug)
                self.assertEqual(res["anchor"], anchor)
                self.assertIsNone(res.get("missing_anchor"))

    def test_document_path_resolution(self):
        self.assertEqual(bundler.resolve_link("./tweaks.md#tmc-autotune", "firmware_config", self.doc_headings)["slug"], "tweaks")
        self.assertEqual(bundler.resolve_link("../spoolman.md#apps", "design/rfid", self.doc_headings)["slug"], "spoolman")
        self.assertEqual(bundler.resolve_link("openspool.md", "design/rfid", self.doc_headings)["slug"], "design/openspool")
        self.assertEqual(bundler.resolve_link("/", "tweaks", self.doc_headings)["slug"], "index")
        self.assertEqual(bundler.resolve_link("javascript:alert(1)", "index", self.doc_headings)["kind"], "unavailable")
        self.assertEqual(bundler.resolve_link("//evil.example/x", "index", self.doc_headings)["kind"], "unavailable")

    def test_reference_digest_and_split(self):
        self.assertEqual(self.primary["generated"]["source_sha256"], self.ref["source_sha256"])
        for d in self.primary["docs"]:
            in_ref = d["slug"] in self.ref["markdown"]
            self.assertNotEqual(d["markdown"] is not None, in_ref, f"Split mismatch for {d['slug']}")

    def test_output_size_budgets(self):
        self.assertLessEqual(self.stats["primary_bytes"], bundler.PRIMARY_MAX_BYTES)
        self.assertLessEqual(self.stats["primary_gzip_bytes"], bundler.PRIMARY_MAX_GZIP_BYTES)
        self.assertLessEqual(self.stats["reference_bytes"], bundler.REFERENCE_MAX_BYTES)
        self.assertLessEqual(self.stats["reference_gzip_bytes"], bundler.REFERENCE_MAX_GZIP_BYTES)

    def test_image_references_are_inert(self):
        for blob in (self.primary_bytes, self.ref_bytes):
            self.assertNotIn(b"data:image/", blob)

    def test_deterministic_and_0644_under_strict_umask(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            old_umask = os.umask(0o077)
            try:
                bundler.main(["--repo-root", REPO_ROOT, "--output-dir", d1])
                bundler.main(["--repo-root", REPO_ROOT, "--output-dir", d2])
            finally:
                os.umask(old_umask)
            for name in ("docs-bundle.json", "docs-reference.json"):
                p1, p2 = os.path.join(d1, name), os.path.join(d2, name)
                self.assertEqual(stat.S_IMODE(os.stat(p1).st_mode), 0o644)
                with open(p1, "rb") as f1, open(p2, "rb") as f2:
                    self.assertEqual(f1.read(), f2.read())

    def test_overlay_install_and_modular_layer(self):
        with tempfile.TemporaryDirectory() as tmp:
            rootfs = os.path.join(tmp, "rootfs")
            html_dir = os.path.join(rootfs, "usr/local/share/firmware-config/html")
            os.makedirs(html_dir)
            os.makedirs(os.path.join(rootfs, "etc"))
            for k, v in (("FULLVERSION", "2.2.0-test"), ("BUILD_VERSION", "test"), ("BASE_VERSION", "2.2.0"), ("BUILD_PROFILE", "extended")):
                with open(os.path.join(rootfs, "etc", k), "w") as f:
                    f.write(v + "\n")
            env = {**os.environ, "CREATE_FIRMWARE": "1", "ROOT_DIR": REPO_ROOT, "ROOTFS_DIR": rootfs}
            res = subprocess.run(["bash", BUNDLE_SCRIPT], env=env, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            for name in ("docs-bundle.json", "docs-reference.json"):
                self.assertEqual(stat.S_IMODE(os.stat(os.path.join(html_dir, name)).st_mode), 0o644)

            snap = os.path.join(tmp, "snap.json")
            layer = os.path.join(tmp, "layer.tar.gz")
            subprocess.run([sys.executable, "-B", MODULAR_PACKAGER, "snapshot", "--rootfs", rootfs, "--output", snap], check=True)
            subprocess.run([sys.executable, "-B", MODULAR_PACKAGER, "package", "--rootfs", rootfs, "--snapshot", snap, "--output", layer], check=True)
            with tarfile.open(layer, "r:gz") as tf:
                names = set(tf.getnames())
            self.assertIn("usr/local/share/firmware-config/html/docs-bundle.json", names)
            self.assertIn("usr/local/share/firmware-config/html/docs-reference.json", names)


if __name__ == "__main__":
    unittest.main(verbosity=2)
