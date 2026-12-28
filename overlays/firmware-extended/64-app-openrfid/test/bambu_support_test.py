#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Check Bambu Lab support material and block 16 colour decoding.

    bambu_support_test.py <openrfid-tree-root>

<openrfid-tree-root> is the patched tree, as in snapmaker_subtype_test.py. The
`cryptography` package is stubbed, as no tag is authenticated.
"""
import struct
import sys
import types

for name in ("cryptography", "cryptography.hazmat", "cryptography.hazmat.primitives",
             "cryptography.hazmat.primitives.kdf", "cryptography.hazmat.primitives.kdf.hkdf"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["cryptography.hazmat.primitives"].hashes = None
sys.modules["cryptography.hazmat.primitives.kdf.hkdf"].HKDF = None

CASES = (
    # filament type, detailed type, decoded type, modifiers
    ("Support", "Support W", "PLA", ["Support", "W"]),
    ("Support", "Support G", "PLA", ["Support", "G"]),
    ("Support", "Support", "PLA", ["Support"]),
    ("Support", "", "PLA", ["Support"]),
    ("SUPPORT", "Support for PLA", "PLA", ["Support"]),
    ("Support", "Support for PETG", "PETG", ["Support"]),
    ("Support", "Support PLA/PETG", "PETG", ["Support"]),
    ("Support", "Support for ABS", "ABS", ["Support"]),
    ("Support", "Support PA/PET", "PA", ["Support"]),
    ("Support", "Support Nylon", "PA", ["Support"]),
    # Other types are decoded as before
    ("PLA", "PLA Basic", "PLA", ["Basic"]),
    ("PETG", "PETG", "PETG", []),
)


def main():
    if len(sys.argv) != 2:
        print("Usage: bambu_support_test.py <openrfid-tree-root>")
        return 2
    sys.path.insert(0, sys.argv[1])
    from reader.scan_result import ScanResult
    from tag.bambu import constants as C
    from tag.bambu.processor import BambuTagProcessor
    from tag.tag_types import TagType

    processor = BambuTagProcessor({"__name": "bambu_lab_tag_processor"})
    processor.enabled = True
    scan = ScanResult(TagType.MifareClassic1k, bytes(4), bytes(2), bytes(1), bytes(1))
    failures = 0
    for filament_type, detailed_type, want_type, want_modifiers in CASES:
        data = bytearray(C.TAG_TOTAL_SIZE)
        for pos, text in ((C.FILAMENT_TYPE_POS, filament_type), (C.DETAILED_FILAMENT_TYPE_POS, detailed_type)):
            data[pos:pos + len(text)] = text.encode()
        struct.pack_into("<f", data, C.FILAMENT_DIAMETER_POS, 1.75)
        try:
            filament = processor.process_tag(scan, bytes(data))
            got = (filament.type, filament.modifiers)
        except ValueError as e:
            got = str(e)
        ok = got == (want_type, want_modifiers)
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'} {filament_type!r}, {detailed_type!r}: {got!r}")
    # PLA Silk Blue Hawaii. Block 5 is RGBA, block 16 is ABGR.
    data = bytearray(C.TAG_TOTAL_SIZE)
    data[C.FILAMENT_TYPE_POS:C.FILAMENT_TYPE_POS + 3] = b"PLA"
    struct.pack_into("<f", data, C.FILAMENT_DIAMETER_POS, 1.75)
    struct.pack_into("4s", data, C.COLOR_RGBA_POS, bytes.fromhex("418fdeff"))
    struct.pack_into("4s", data, C.SECOND_COLOR_POS, bytes.fromhex("ff84c870"))
    struct.pack_into("<H", data, C.FORMAT_IDENTIFIER_POS, C.FORMAT_COLOR_INFO)
    for count, expected in ((1, [0xFF418FDE]), (2, [0xFF418FDE, 0xFF70C884])):
        struct.pack_into("<H", data, C.COLOR_COUNT_POS, count)
        got = processor.process_tag(scan, bytes(data)).colors
        failures += got != expected
        print(f"{'PASS' if got == expected else 'FAIL'} {count} colour(s): {list(map(hex, got))}")
    print("FAILED" if failures else "OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
