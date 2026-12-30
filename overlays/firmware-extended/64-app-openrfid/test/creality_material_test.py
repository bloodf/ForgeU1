#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Check Creality material codes: creality_material_test.py <patched-openrfid-tree-root>.

The tag data is synthetic plaintext. The `cryptography` package is stubbed, as
nothing is authenticated or decrypted.
"""
import sys
import types
import unittest

for name in ("cryptography", "cryptography.hazmat", "cryptography.hazmat.primitives",
             "cryptography.hazmat.primitives.ciphers", "cryptography.hazmat.backends"):
    sys.modules[name] = types.ModuleType(name)
ciphers = sys.modules["cryptography.hazmat.primitives.ciphers"]
ciphers.Cipher = ciphers.algorithms = ciphers.modes = None
sys.modules["cryptography.hazmat.backends"].default_backend = None


def process(material):
    from reader.scan_result import ScanResult
    from tag.creality.processor import CrealityTagProcessor
    from tag.tag_types import TagType

    processor = CrealityTagProcessor({"__name": "creality_tag_processor"})
    processor.enabled = True
    scan = ScanResult(TagType.MifareClassic1k, bytes(4), bytes(2), bytes(1), bytes(1))
    # Batch, date, supplier, material, color, length, serial, reserve
    payload = "".join(("AB1", "24120", "0000", material, "0112233", "0330", "000001", "0" * 14))
    return processor.process_tag(scan, bytes(64) + payload.encode("ascii"))


class CrealityMaterialTest(unittest.TestCase):
    def test_known_materials(self):
        for material, modifiers, drying in (
                ("01001", ["Hyper"], (50, 8)),
                ("01004", ["Hyper", "Stardust"], (0, 0))):  # drying unknown
            with self.subTest(material=material):
                filament = process(material)
                self.assertIsNotNone(filament)
                self.assertEqual((filament.manufacturer, filament.type, filament.modifiers),
                                 ("Creality", "PLA", modifiers))
                self.assertEqual((filament.hotend_min_temp_c, filament.hotend_max_temp_c,
                                  filament.bed_temp_c), (190, 240, 50))
                self.assertEqual((filament.drying_temp_c, filament.drying_time_hours), drying)
                self.assertEqual(filament.colors, [0xFF112233])

    def test_unknown_material_is_rejected(self):
        with self.assertLogs(level="ERROR") as logs:
            self.assertIsNone(process("01999"))
        self.assertIn("Unknown Creality filament material code: 01999", logs.output[0])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: creality_material_test.py <openrfid-tree-root>")
    sys.path.insert(0, sys.argv.pop())
    unittest.main()
