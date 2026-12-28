# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

from pathlib import Path
import sys
import tempfile
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from check_web_i18n import LOCALES, check, load_catalog, validate_catalog
from extract_web_i18n import SURFACES, extract, render


class WebI18nTest(unittest.TestCase):
    def test_reports_invalid_translation_without_losing_valid_reordered_tokens(self):
        source = {"status": "{name}: {count} of {count}", "absent": "Missing"}
        valid = {"status": "{count} von {count}: {name}", "absent": "Fehlt"}
        self.assertEqual(list(validate_catalog(source, valid)), [])
        invalid = {"status": "<img src=x> {name}: {count}", "unexpected": "Extra"}
        self.assertEqual(list(validate_catalog(source, invalid)), [
            "missing key absent", "extra key unexpected",
            "status: raw HTML", "status: placeholders differ",
        ])

    def test_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "de-DE.json"
            path.write_text('{"label": "one", "label": "two"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate key"):
                load_catalog(path)

    def test_checks_filenames_and_extraction_freshness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for surface in SURFACES:
                path = root / surface
                (path / "i18n").mkdir(parents=True)
                (path / "index.html").write_text(
                    '<h1 data-i18n="page">Page</h1>', encoding="utf-8")
                catalog = extract(root, surface)
                for locale in LOCALES:
                    (path / "i18n" / f"{locale}.json").write_text(
                        render(catalog), encoding="utf-8")
            self.assertEqual(list(check(root)), [])

            translations = root / next(iter(SURFACES)) / "i18n"
            source = translations / "en-GB.json"
            source.write_text(source.read_text(encoding="utf-8").replace('"Page"', '"Old"'), encoding="utf-8")
            (translations / "de-DE.json").rename(translations / "de.json")
            errors = list(check(root))
            self.assertEqual(len(errors), 3)
            self.assertTrue(any(error.endswith("de-DE.json: missing catalog") for error in errors))
            self.assertTrue(any(error.endswith("de.json: unexpected catalog") for error in errors))
            self.assertTrue(any(error.endswith("run scripts/extract_web_i18n.py") for error in errors))


if __name__ == "__main__":
    unittest.main()
