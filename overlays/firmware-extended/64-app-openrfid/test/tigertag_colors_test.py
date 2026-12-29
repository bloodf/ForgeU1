#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Run tigertag_colors_test.py <patched-openrfid-tree-root> with Jinja2 installed."""
import configparser
import json
from pathlib import Path
import struct
import sys
import unittest

import jinja2

from exporter_config_test import CONFIG_DIR, TEMPLATES


def exporters():
    for transport, (kind, key) in TEMPLATES.items():
        for mode in ("generic", "vendor"):
            config = configparser.ConfigParser(interpolation=None)
            config.read(Path(CONFIG_DIR) / f"openrfid_u1_{mode}_{transport}.cfg")
            yield (transport, mode), jinja2.Template(config[f"{kind} success_exporter"][key])


class TigerTagColorsTest(unittest.TestCase):
    def test_colors(self):
        for minimum, maximum, expected in ((60, 70, 60), (0, 65, 65), (0, 0, 0)):
            with self.subTest(minimum=minimum, maximum=maximum):
                self.check_tag(minimum, maximum, expected)

    def check_tag(self, minimum, maximum, bed_temp):
        from filament import GenericFilament
        from reader.scan_result import ScanResult
        from tag.tag_types import TagType
        from tag.tigertag import TigerTagProcessor

        processor = TigerTagProcessor({"__name": "tigertag_tag_processor"})
        uid = bytes.fromhex("04A100C3D4E5F6")
        scan = ScanResult(TagType.MifareUltralight, uid, bytes(2), bytes(1), bytes(1))
        templates = dict(exporters())
        labels = {104: "Basic", 252: "Bicolor", 24: "Tricolor", 145: "Rainbow"}
        # The fourth byte of each extra color is padding, even when nonzero.
        extra = bytes.fromhex("445566AB 778899CD")
        for label, aspects, alpha, tail, expected in (
                ("single", (104, 0), 255, extra, [0x112233]),
                ("bicolor first", (252, 104), 128, extra, [0x112233, 0x445566]),
                ("bicolor second", (104, 252), 0, extra, [0x112233, 0x445566]),
                ("tricolor", (104, 24), 70, extra, [0x112233, 0x445566, 0x778899]),
                ("rainbow", (145, 0), 255, extra[:7], [0x112233, 0x445566, 0x778899]),
                ("rainbow second", (0, 145), 50, bytes(7), [0x112233, 0, 0]),
                ("larger first", (24, 252), 128, extra, [0x112233, 0x445566, 0x778899]),
                ("larger second", (252, 24), 128, extra, [0x112233, 0x445566, 0x778899]),
                ("missing both", (24, 0), 255, b"", [0x112233]),
                ("partial second", (252, 0), 255, extra[:2], [0x112233]),
                ("partial third", (24, 0), 255, extra[:6], [0x112233, 0x445566])):
            with self.subTest(tag=label):
                # TigerTag+ user data starts at byte 16. Use the eSun PLA registry IDs.
                tag = bytearray(16 + 36)
                struct.pack_into(">IIHBB", tag, 16, 0xBC0FCB97, 12345, 0x954B, *aspects)
                struct.pack_into(">HBBBB", tag, 30, 0xBB3A, 0x11, 0x22, 0x33, alpha)
                struct.pack_into(">BBI", tag, 46, minimum, maximum, 67890)
                filament = processor.process_tag(scan, bytes(tag) + tail).to_dict()
                self.assertEqual(filament["bed_temp_c"], bed_temp)
                self.assertEqual(filament["modifiers"], [labels[i] for i in aspects if i])
                self.assertEqual(filament["colors_rgba"], [(rgb << 8) | alpha for rgb in expected])
                self.assertEqual(filament["unique_id"], GenericFilament.generate_unique_id(
                    "TigerTag", "eSun", "PLA", (alpha << 24) | 0x112233, 12345, 67890))
                for name, template in templates.items():
                    with self.subTest(exporter=name):
                        body = template.render(reader={"slot": 2}, scan=scan.to_dict(), filament=filament)
                        info = json.loads(body)["info"]
                        self.assertEqual({k: v for k, v in info.items() if k.startswith("RGB_")},
                                         {f"RGB_{i}": rgb for i, rgb in enumerate(expected, 1)})
                        self.assertEqual(info["BED_TEMP"], bed_temp)
                        self.assertEqual(info["ALPHA"], alpha)
                        self.assertEqual(info["MULTI_MODE"], 0)
                        self.assertEqual(info["CARD_UID"], list(uid))
                        self.assertNotIn("SKU", info)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: tigertag_colors_test.py <openrfid-tree-root>")
    sys.path.insert(0, sys.argv.pop())
    unittest.main()
