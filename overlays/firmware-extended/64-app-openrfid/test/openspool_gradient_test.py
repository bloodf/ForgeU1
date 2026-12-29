#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Check the colors and `color_mode` OpenRFID reads from an OpenSpool tag (#818).

    openspool_gradient_test.py <openrfid-tree-root>

<openrfid-tree-root> is the patched tree, as in snapmaker_subtype_test.py.
"""
import json
import sys
import types


def main():
    if len(sys.argv) != 2:
        print("Usage: openspool_gradient_test.py <openrfid-tree-root>")
        return 2
    sys.path.insert(0, sys.argv[1])
    from filament import GenericFilament
    from tag.openspool.processor import OpenspoolTagProcessor

    processor = OpenspoolTagProcessor({"__name": "openspool_tag_processor"})
    extra = ["#0000FF", "00FF00"]
    single_id = GenericFilament.generate_unique_id("OpenSpool", "Generic", "PLA", "", 0xFFFF0000)
    failures = 0
    for fields, want in (
            ({}, ([0xFF0000FF], "segment")),
            ({"additional_color_hexes": extra}, ([0xFF0000FF, 0x0000FFFF, 0x00FF00FF], "segment")),
            ({"additional_color_hexes": extra, "color_type": 0}, ([0xFF0000FF, 0x0000FFFF, 0x00FF00FF], "gradient")),
            ({"additional_color_hexes": extra[:1], "color_type": "0"}, ([0xFF0000FF, 0x0000FFFF], "gradient")),
            ({"additional_color_hexes": extra[:1], "color_type": 1}, ([0xFF0000FF, 0x0000FFFF], "segment")),
            ({"additional_color_hexes": "0000FF"}, ([0xFF0000FF], "segment")),
            ({"additional_color_hexes": 123}, ([0xFF0000FF], "segment")),
            ({"additional_color_hexes": None, "color_type": None}, ([0xFF0000FF], "segment")),
            ({"additional_color_hexes": extra * 3}, ([0xFF0000FF] + [0x0000FFFF, 0x00FF00FF] * 2, "segment"))):
        payload = {"protocol": "openspool", "type": "PLA", "color_hex": "FF0000", **fields}
        record = types.SimpleNamespace(mime_type="application/json", payload=json.dumps(payload).encode())
        filament = processor.process_ndef(None, [record])
        data = filament.to_dict() if filament else {}
        got = (data.get("colors_rgba"), data.get("color_mode"))
        uid = data.get("unique_id")
        if not uid or (uid == single_id) != (len(want[0]) == 1):
            print(f"FAIL {fields}: unexpected unique_id {uid!r}")
            failures += 1
        failures += got != want
        print(f"{'PASS' if got == want else 'FAIL'} {fields}: {got!r}")
    print("FAILED" if failures else "OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
