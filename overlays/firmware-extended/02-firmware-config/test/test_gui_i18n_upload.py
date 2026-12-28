#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise touchscreen uploads through HTTP with temporary stock files."""

import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import yaml

import test_firmware_config as firmware_tests

fc = firmware_tests.fc


OVERLAYS = Path(__file__).resolve().parents[2]
FEATURE = OVERLAYS / "43-feature-gui-i18n" / "root/usr/local/share"
HELPER = FEATURE / "gui-i18n/bin/gui-i18n.py"
FUNCTIONS = FEATURE / "firmware-config/functions/31_uploads_gui_language.yaml"
CONFIG_TOOL = OVERLAYS / "02-firmware-config/root/usr/local/bin/extended-config.py"
ENDPOINT = "/api/gui-language"
UI = {"language_name": "English", "greeting": "Hello #", "nested": {"hint": "Value %"}}
ERRORS = {"1": "Failed # %", "2": "Retry"}


class GuiLanguageUploadTest(firmware_tests.ServerTestCase):
    fake_moonraker = firmware_tests.RequestGuardTest.fake_moonraker

    def setUp(self):
        super().setUp()
        temp = Path(self.tmp).resolve()
        self.store = temp / "uploads"
        self.share = temp / "share"
        helper_file = self.share / "bin/gui-i18n.py"
        helper_file.parent.mkdir(parents=True)
        shutil.copyfile(HELPER, helper_file)
        self.restart = helper_file.with_name("gui-restart.sh")
        self.restart_log = temp / "restart.log"
        self.restart.write_text('#!/bin/sh\n'
                                f'printf "%s\\n" restart >> "{self.restart_log}"\n')
        self.restart.chmod(0o755)
        self.patch("GUI_LANGUAGE_HELPER", str(helper_file))
        self.helper = fc.load_gui_languages(str(helper_file))
        self.addCleanup(fc.load_gui_languages.cache_clear)
        self.files = self.helper.Languages(
            root=self.store, share=self.share, config=Path(self.cfg), extended_config=CONFIG_TOOL,
        )
        constructor = patch.object(self.helper, "Languages", return_value=self.files)
        constructor.start()
        self.addCleanup(constructor.stop)
        Path(self.cfg).write_text("[components]\ngui_language: stock\n")
        for rel, data in zip(self.helper.SOURCES, (UI, ERRORS)):
            dest = self.share / "stock" / rel
            dest.parent.mkdir(parents=True)
            dest.write_text(json.dumps(data), encoding="utf-8")
        self.serve(**yaml.safe_load(FUNCTIONS.read_text(encoding="utf-8")))

    def change(self, action, **fields):
        return json.loads(self.post(ENDPOINT, json.dumps({"action": action, **fields}).encode(),
                                    {"Content-Type": "application/json"}))

    def upload(self, **fields):
        return self.change("upload", **{
            "uiName": "cs-CZ.json",
            "errorsName": "exception_cs-CZ.json",
            "ui": json.dumps({"language_name": "Čeština", "greeting": "Ahoj #"}),
            "errors": json.dumps({"1": "Chyba # %"}),
            **fields,
        })

    def rejected(self, status, error, call, *args, **kwargs):
        with self.assertRaises(HTTPError) as caught:
            call(*args, **kwargs)
        with caught.exception as response:
            self.assertEqual(response.code, status)
            self.assertIn(error, response.read().decode())

    def test_upload_switch_and_delete(self):
        self.assertEqual(self.get(ENDPOINT)["selected"], "stock")
        uploaded = self.upload()
        self.assertEqual(uploaded["languages"], [{"code": "cs-CZ", "name": "Čeština"}])
        self.assertFalse(self.restart_log.exists())
        self.assertEqual(self.change("select", code="cs-CZ")["selected"], "cs-CZ")
        self.rejected(409, "activeUpload", self.upload)
        self.assertEqual(self.change("select", code="stock")["selected"], "stock")
        self.assertEqual(self.change("delete", code="cs-CZ")["languages"], [])
        self.assertEqual(len(self.restart_log.read_text().splitlines()), 2)
        self.upload()
        self.change("select", code="cs-CZ")
        self.assertEqual(self.change("delete", code="cs-CZ")["selected"], "stock")
        self.assertFalse((self.store / "cs-CZ.json").exists())
        self.assertEqual(len(self.restart_log.read_text().splitlines()), 4)

    def test_validation(self):
        for error, fields in (
            ("invalidCode", {"uiName": "../cs-CZ.json"}),
            ("mismatchedFiles", {"errorsName": "exception_cs.json"}),
            ("invalidJson", {"ui": '{"language_name":"A","language_name":"B"}'}),
            ("invalidJson", {"errors": "[]"}),
            ("invalidValue", {"errors": '{"1":"Missing placeholder #"}'}),
            ("invalidValue", {"errors": '{"1":12}'}),
            ("invalidValue", {"errors": '{"3":"Unknown"}'}),
            ("insufficientCoverage", {"errors": "{}"}),
            ("fileTooLarge", {"ui": " " * (self.helper.MAX_FILE_BYTES + 1)}),
        ):
            with self.subTest(error=error, fields=list(fields)):
                self.rejected(400, error, self.upload, **fields)
        self.rejected(413, "fileTooLarge", self.post, ENDPOINT, b"", {
            "Content-Type": "application/json",
            "Content-Length": str(self.helper.MAX_REQUEST_BYTES + 1),
        })
        self.assertFalse(self.store.exists())

    def test_symlinks_and_failed_replace(self):
        target = self.store.with_name("outside")
        target.mkdir()
        self.store.symlink_to(target, target_is_directory=True)
        self.rejected(400, "unsafeStorage", self.upload)
        self.assertEqual(list(target.iterdir()), [])
        self.store.unlink()
        self.store.mkdir()
        pair = self.store / "cs-CZ.json"
        outside = target / "cs-CZ.json"
        outside.write_text("untouched")
        pair.symlink_to(outside)
        self.rejected(400, "unsafeStorage", self.upload)
        self.rejected(400, "unsafeStorage", self.change, "delete", code="cs-CZ")
        self.assertEqual(outside.read_text(), "untouched")
        pair.unlink()
        self.upload()
        original = pair.read_bytes()
        with patch.object(self.helper.os, "replace", side_effect=OSError("disk failure")):
            self.rejected(500, "backendError", self.upload, errors='{"1":"New # %"}')
        self.assertEqual(pair.read_bytes(), original)
        self.assertEqual(list(self.store.iterdir()), [pair])

    def test_print_protection_and_request_guards(self):
        payload = b'{"action":"select","code":"cs-CZ"}'
        for header in (
            {"Origin": "http://other.example"},
            {"Sec-Fetch-Site": "cross-site"},
            {"Host": "unknown.example"},
        ):
            with self.subTest(header=header):
                self.rejected(403, "refused", self.post, ENDPOINT, payload,
                              {"Content-Type": "application/json", **header})
        self.rejected(403, "refused", urlopen,
                      Request(self.url + ENDPOINT, headers={"Host": "unknown.example"}))
        self.upload()
        self.change("select", code="cs-CZ")
        for state in ("printing", "paused"):
            self.fake_moonraker(state)
            for action, code in (("select", "stock"), ("delete", "cs-CZ")):
                with self.subTest(state=state, action=action):
                    self.rejected(409, state, self.change, action, code=code)
        self.assertEqual(len(self.restart_log.read_text().splitlines()), 1)
        self.assertEqual(self.get(ENDPOINT)["selected"], "cs-CZ")
        self.assertTrue((self.store / "cs-CZ.json").is_file())

    def test_restart_failure_preserves_selection_and_upload(self):
        self.upload()
        self.restart.write_text(self.restart.read_text() + "exit 1\n")
        self.rejected(500, "restartFailed", self.change, "select", code="cs-CZ")
        self.assertEqual(self.get(ENDPOINT)["selected"], "stock")
        self.assertTrue((self.store / "cs-CZ.json").is_file())
        self.assertEqual(len(self.restart_log.read_text().splitlines()), 2)

    def test_prepare_uses_updated_stock_files(self):
        self.upload()
        stock = self.share / "stock"
        updated = {**UI, "new": "New text"}
        (stock / self.helper.SOURCES[0]).write_text(json.dumps(updated))
        (stock / self.helper.SOURCES[1]).write_text(json.dumps({"1": "Failed # % #", "2": "Retry"}))
        out = self.store.with_name("prepared")
        out.mkdir()
        self.files.prepare("cs-CZ", stock, out)
        self.assertEqual(json.loads((out / "ui.json").read_text()), {
            **updated, "language_name": "Čeština", "greeting": "Ahoj #",
        })
        self.assertEqual(json.loads((out / "errors.json").read_text()), {"1": "Failed # % #", "2": "Retry"})


if __name__ == "__main__":
    unittest.main()
