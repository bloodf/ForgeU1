#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Run opentag3d_v2004_test.py <patched-openrfid-tree-root>."""
import struct
import sys
import unittest


class OpenTag3DV2004Test(unittest.TestCase):
    def test_mfi_load_offset(self):
        from tag.opentag3d.schema import SCHEMAS, decode_payload

        self.assertEqual(SCHEMAS[2]["version"], "2.004")
        fields = {field["id"]: field for field in SCHEMAS[2]["core"]["fields"]}
        payload = bytearray(0xAD)
        payload[0xA9] = 216
        struct.pack_into(">H", payload, 0xAB, 2160)
        data = decode_payload(bytes(payload), SCHEMAS[2])
        self.assertEqual(data["mfi_load"], 2160 * fields["mfi_load"]["scaling"])
        self.assertEqual(data["deprecated_mfi_load"], 216 * fields["deprecated_mfi_load"]["scaling"])

    def test_old_and_new_tags(self):
        from reader.scan_result import ScanResult
        from tag.ndef_tag_processor import NdefRecord
        from tag.opentag3d import OpenTag3DTagProcessor
        from tag.tag_types import TagType

        processor = OpenTag3DTagProcessor({"__name": "opentag3d_tag_processor"})
        scan = ScanResult(TagType.MifareUltralight, bytes(7), bytes(2), bytes(1), bytes(1))
        # A 2.000 tag ends before 0xAB. Both versions fall back to the minimum bed temperature.
        for version, length in ((2000, 0x97), (2004, 0xAD)):
            with self.subTest(version=version):
                payload = bytearray(length)
                struct.pack_into(">H5s", payload, 0, version, b"PLA")
                payload[0x94:0x97] = bytes((0, 12, 14))
                record = NdefRecord(bytes(payload), 2, mime_type="application/opentag3d")
                with self.assertNoLogs(level="WARNING"):
                    filament = processor.process_ndef(scan, [record])
                self.assertEqual(filament.type, "PLA")
                self.assertEqual(filament.bed_temp_c, 60)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: opentag3d_v2004_test.py <openrfid-tree-root>")
    sys.path.insert(0, sys.argv.pop())
    unittest.main()
