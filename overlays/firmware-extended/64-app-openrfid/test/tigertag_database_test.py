#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Run tigertag_database_test.py <patched-openrfid-tree-root>."""
import struct
import sys
import unittest


def process(brand_id, material_id):
    from reader.scan_result import ScanResult
    from tag.tag_types import TagType
    from tag.tigertag import TigerTagProcessor

    processor = TigerTagProcessor({"__name": "tigertag_tag_processor"})
    scan = ScanResult(TagType.MifareUltralight, bytes(7), bytes(2), bytes(1), bytes(1))
    # User data starts at byte 16. Bicolor aspect, two colors and temperatures
    # that differ from the ones the database recommends for MABS.
    tag = bytearray(16 + 44)
    struct.pack_into(">IIHBB", tag, 16, 0xBC0FCB97, 12345, material_id, 252, 0)
    struct.pack_into(">HBBBB", tag, 30, brand_id, 0x11, 0x22, 0x33, 255)
    struct.pack_into(">HHBBBB", tag, 40, 235, 255, 65, 6, 80, 100)
    tag[52:55] = bytes.fromhex("445566")
    return processor.process_tag(scan, bytes(tag))


class TigerTagDatabaseTest(unittest.TestCase):
    def test_brands_and_materials(self):
        # New IDs from the updates, then IDs that existed before them.
        for brand_id, brand, material_id, material in (
                (2049, "Inslogic", 6605, "PA-GF"),
                (51978, "Inland", 18451, "PA11-CF"),
                (47930, "eSun", 10222, "ABS"),  # MABS
                (500, "Hobby Lobby", 38219, "PLA"),
                (16433, "3DKordo (Everfil)", 38219, "PLA"),
                (64457, "YXPOLYER", 38219, "PLA"),
                (1, "Atome3D", 38219, "PLA"),
                (47930, "eSun", 38219, "PLA"),
                (47930, "eSun", 56527, "PEI-1010")):
            with self.subTest(brand=brand, material=material):
                filament = process(brand_id, material_id)
                self.assertEqual((filament.manufacturer, filament.type), (brand, material))
                self.assertEqual(filament.colors, [0xFF112233, 0xFF445566])
                self.assertEqual((filament.hotend_min_temp_c, filament.hotend_max_temp_c), (235, 255))
                self.assertEqual((filament.drying_temp_c, filament.drying_time_hours), (65, 6))
                self.assertEqual(filament.bed_temp_c, 80)

    def test_mabs_does_not_reuse_the_abs_id(self):
        from filament import GenericFilament

        regular = process(47930, 20562)
        mabs = process(47930, 10222)
        self.assertEqual((regular.type, mabs.type), ("ABS", "ABS"))
        self.assertEqual(regular.unique_id, GenericFilament.generate_unique_id(
            "TigerTag", "eSun", "ABS", 0xFF112233, 12345, 0))
        self.assertNotEqual(mabs.unique_id, regular.unique_id)

    def test_unknown_brand_keeps_the_filament(self):
        filament = process(2, 38219)
        self.assertEqual((filament.manufacturer, filament.type), ("Unknown(2)", "PLA"))

    def test_unsupported_materials_are_rejected(self):
        # PEI-9085, PEI-1010-GF, PEI-9085-GF and PEI-9085-CF resolve to PEI types
        # that are not valid materials. The processor logs and returns no filament.
        for material_id in (14508, 38250, 35377, 41134):
            with self.subTest(material_id=material_id):
                with self.assertLogs(level="ERROR") as logs:
                    self.assertIsNone(process(47930, material_id))
                self.assertIn("Invalid filament type: PEI", logs.output[0])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: tigertag_database_test.py <openrfid-tree-root>")
    sys.path.insert(0, sys.argv.pop())
    unittest.main()
