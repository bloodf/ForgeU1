#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Run opentag3d_bed_temp_test.py <patched-openrfid-tree-root> with Jinja2 installed."""
import json
import struct
import sys
import unittest

from tigertag_colors_test import exporters


class OpenTag3DBedTempTest(unittest.TestCase):
    def test_bed_temp(self):
        from reader.scan_result import ScanResult
        from tag.ndef_tag_processor import NdefRecord
        from tag.opentag3d import OpenTag3DTagProcessor
        from tag.tag_types import TagType

        processor = OpenTag3DTagProcessor({"__name": "opentag3d_tag_processor"})
        scan = ScanResult(TagType.MifareUltralight, bytes(7), bytes(2), bytes(1), bytes(1))
        templates = dict(exporters())
        payload = bytearray(0x97)
        struct.pack_into(">H5s", payload, 0, 2001, b"PLA")
        # OpenTag3D 2.001 stores target, minimum and maximum in steps of 5 °C.
        for temps, expected in (((13, 12, 14), 65), ((0, 12, 14), 60),
                                ((0, 0, 14), 70), ((0, 0, 0), 0)):
            with self.subTest(temps=temps):
                payload[0x94:0x97] = bytes(temps)
                record = NdefRecord(bytes(payload), 2, mime_type="application/opentag3d")
                filament = processor.process_ndef(scan, [record]).to_dict()
                self.assertEqual(filament["bed_temp_c"], expected)
                for name, template in templates.items():
                    with self.subTest(exporter=name):
                        body = template.render(reader={"slot": 2}, scan=scan.to_dict(), filament=filament)
                        self.assertEqual(json.loads(body)["info"]["BED_TEMP"], expected)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: opentag3d_bed_temp_test.py <openrfid-tree-root>")
    sys.path.insert(0, sys.argv.pop())
    unittest.main()
