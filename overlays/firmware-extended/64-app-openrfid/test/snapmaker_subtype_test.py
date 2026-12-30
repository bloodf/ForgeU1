#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
#
# Offline check for the OpenRFID Snapmaker decoder (issues #948, #835).
#
# Verifies, against a patched OpenRFID tree, that Snapmaker M1 tags with
# subtype codes 9-19 decode (they were rejected as "Unknown sub type
# code" before the fix) and that a still-unknown subtype code falls back
# to the base material ("Basic") instead of rejecting the whole tag.
# Subtype 0 must reach every exporter as an empty SUB_TYPE, as in stock,
# without changing the unique ID.
#
# Usage:
#   python3 snapmaker_subtype_test.py <openrfid-tree-root>
#
# <openrfid-tree-root> is either an OpenRFID checkout's src/ directory or
# the installed tree (/usr/local/share/openrfid on the printer, or the
# build's $ROOTFS_DIR/usr/local/share/openrfid). The tree must contain
# the patched tag/snapmaker/ files.
#
# The test stubs the RSA signature check (real tag signatures cannot be
# forged for a test) and the `cryptography` package (not needed once the
# signature check is stubbed). It exercises material, subtype and color
# mode decoding in processor.process_tag(), then renders the exporter
# configs with the real exporters. Needs jinja2.

import configparser
import hashlib
import logging
import os
import sys
import types

CONFIG_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)),
                          "../root/usr/local/share/openrfid/extended")

# --- Stub out `cryptography`: only needed for signature verification,
# --- which this test stubs. The stubs are never called.
for _name in (
    "cryptography",
    "cryptography.hazmat",
    "cryptography.hazmat.primitives",
    "cryptography.hazmat.primitives.hashes",
    "cryptography.hazmat.primitives.serialization",
    "cryptography.hazmat.primitives.asymmetric",
    "cryptography.hazmat.primitives.asymmetric.padding",
    "cryptography.hazmat.backends",
    "cryptography.exceptions",
):
    sys.modules[_name] = types.ModuleType(_name)
sys.modules["cryptography.hazmat.primitives.hashes"].SHA256 = object
sys.modules["cryptography.hazmat.primitives.serialization"].load_pem_public_key = lambda *a, **k: None
sys.modules["cryptography.hazmat.primitives.asymmetric.padding"].PKCS1v15 = object
sys.modules["cryptography.hazmat.backends"].default_backend = lambda: None

class _InvalidSignature(Exception):
    pass
sys.modules["cryptography.exceptions"].InvalidSignature = _InvalidSignature


# Stock Klipper material and subtype tables (U1 2.2.0.262,
# klippy/extras/filament_protocol.py) — the oracle this decoder must match.
STOCK_MAIN_TYPES = {
    1: "PLA", 2: "PETG", 3: "ABS", 4: "TPU", 5: "PVA", 6: "ASA",
    9: "PA", 10: "PA-CF", 11: "PA-GF", 12: "PC", 17: "PETG-CF",
    20: "PLA-CF", 22: "PEBA", 23: "TPE", 24: "PAHT-CF", 25: "PA6-CF",
    26: "PA6-GF", 27: "ASA-CF",
}

STOCK_SUB_TYPES = {
    0: "", 1: "Basic", 2: "Matte", 3: "SnapSpeed", 4: "Silk",
    5: "Support", 6: "HF", 7: "95A", 8: "95A HF", 9: "90A", 10: "85A",
    11: "Wood", 12: "Translucent", 13: "Full Spectrum", 14: "Glow",
    15: "Rainbow", 16: "Marble", 17: "Starlight", 18: "Aero",
    19: "Gradient",
}

_passes = 0
_failures = 0


def check(desc, actual, expected):
    global _passes, _failures
    if actual == expected:
        print(f"  PASS  {desc}")
        _passes += 1
    else:
        print(f"  FAIL  {desc}  (expected {expected!r}, got {actual!r})")
        _failures += 1


def put_le16(buf, pos, value):
    buf[pos] = value & 0xFF
    buf[pos + 1] = (value >> 8) & 0xFF


def put_le32(buf, pos, value):
    for i in range(4):
        buf[pos + i] = (value >> (8 * i)) & 0xFF


def make_m1_tag(C, main_type_code, sub_type_code):
    """Synthetic 1024-byte M1 tag image (signature bytes left zeroed;
    the test stubs signature verification)."""
    buf = bytearray(1024)
    put_le16(buf, C.M1_PROTO_VERSION_POS, 1)
    buf[C.M1_PROTO_VENDOR_POS:C.M1_PROTO_VENDOR_POS + 16] = b"Snapmaker\x00\x00\x00\x00\x00\x00\x00"
    buf[C.M1_PROTO_MANUFACTURER_POS:C.M1_PROTO_MANUFACTURER_POS + 16] = b"Polymaker\x00\x00\x00\x00\x00\x00\x00"
    put_le16(buf, C.M1_PROTO_MAIN_TYPE_POS, main_type_code)
    put_le16(buf, C.M1_PROTO_SUB_TYPE_POS, sub_type_code)
    put_le16(buf, C.M1_PROTO_TRAY_POS, 0)
    buf[C.M1_PROTO_COLOR_NUMS_POS] = 1
    buf[C.M1_PROTO_ALPHA_POS] = 0  # alpha = 0xFF - 0
    buf[C.M1_PROTO_RGB_1_POS:C.M1_PROTO_RGB_1_POS + 3] = bytes((0xFF, 0x00, 0x00))
    put_le16(buf, C.M1_PROTO_DIAMETER_POS, 175)
    put_le16(buf, C.M1_PROTO_WEIGHT_POS, 1000)
    put_le16(buf, C.M1_PROTO_LENGTH_POS, 0)
    put_le16(buf, C.M1_PROTO_DRY_TEMP_POS, 0)
    put_le16(buf, C.M1_PROTO_DRY_TIME_POS, 0)
    put_le16(buf, C.M1_PROTO_HOTEND_MAX_TEMP_POS, 220)
    put_le16(buf, C.M1_PROTO_HOTEND_MIN_TEMP_POS, 200)
    put_le16(buf, C.M1_PROTO_BED_TYPE_POS, 0)
    put_le16(buf, C.M1_PROTO_BED_TEMP_POS, 60)
    put_le16(buf, C.M1_PROTO_FIRST_LAYER_TEMP_POS, 200)
    put_le16(buf, C.M1_PROTO_OTHER_LAYER_TEMP_POS, 200)
    put_le32(buf, C.M1_PROTO_SKU_POS, 12345)
    buf[C.M1_PROTO_UID_POS:C.M1_PROTO_UID_POS + 4] = bytes((0xD0, 0x4C, 0x71, 0x6A))
    return bytes(buf)


def exported_info(detect, transport, scan, filament):
    """The `info` that the exporter of a shipped config sends for a tag."""
    from exporters.moonraker_socket import MoonrakerSocketExporter
    from exporters.webhook import WebhookExporter

    config = configparser.ConfigParser(interpolation=None)
    with open(os.path.join(CONFIG_DIR, f"openrfid_u1_{detect}_{transport}.cfg")) as f:
        config.read_file(f)
    (section,) = config.sections()
    options = {"__name": section, **config[section]}
    sent = []
    if transport == "http":
        def request(json, **_):
            sent.append(json)
            return types.SimpleNamespace(raise_for_status=lambda: None)
        sys.modules["requests"].request = request
        exporter = WebhookExporter(options)
    else:
        async def call(params):
            sent.append(params)
        exporter = MoonrakerSocketExporter(options)
        exporter._call = call
    exporter.export_data(scan, filament, types.SimpleNamespace(name="r", slot=0))
    return sent[0]["info"] if sent else {}


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 snapmaker_subtype_test.py <openrfid-tree-root>")
        sys.exit(2)
    sys.path.insert(0, sys.argv[1])
    sys.modules["requests"] = types.ModuleType("requests")  # replaced in exported_info()

    from reader.scan_result import ScanResult
    from tag.tag_types import TagType
    from tag.snapmaker import constants as C
    from tag.snapmaker.processor import SnapmakerTagProcessor

    logging.basicConfig(level=logging.WARNING)

    proc = SnapmakerTagProcessor({"__name": "snapmaker_tag_processor"})
    # No real Snapmaker auth key is available to a test; enable the
    # processor directly and stub the RSA signature check.
    proc.enabled = True
    proc._SnapmakerTagProcessor__verify_signature = lambda data: (True, 0)

    scan = ScanResult(TagType.MifareClassic1k, bytes((0xD0, 0x4C, 0x71, 0x6A)),
                      bytes((0x04, 0x00)), bytes((0x87,)), bytes((0x08,)))

    print("\n=== Main types decode to the stock Klipper names ===")
    for code, name in STOCK_MAIN_TYPES.items():
        result = proc.process_tag(scan, make_m1_tag(C, code, 1))
        check(f"main type {code} decodes as {name}",
              (result.type, result.modifiers) if result else None, (name, ["Basic"]))

    for code in (0, 7, 21, 28, 0xFFFF):
        check(f"reserved or unknown main type {code} is rejected",
              proc.process_tag(scan, make_m1_tag(C, code, 1)), None)

    for subtype, modifier in ((19, "Gradient"), (99, "Basic")):
        tag = bytearray(make_m1_tag(C, 22, subtype))
        tag[C.M1_PROTO_COLOR_NUMS_POS] = 2
        tag[C.M1_PROTO_RGB_2_POS:C.M1_PROTO_RGB_2_POS + 3] = bytes((0x11, 0x22, 0x33))
        result = proc.process_tag(scan, bytes(tag))
        check(f"PEBA subtype {subtype} keeps both colors",
              (result.type, result.modifiers, result.colors) if result else None,
              ("PEBA", [modifier], [0xFFFF0000, 0xFF112233]))
        put_le32(tag, C.M1_PROTO_SKU_POS, 12346)
        other = proc.process_tag(scan, bytes(tag))
        check(f"PEBA subtype {subtype} distinguishes SKUs",
              result and other and result.unique_id != other.unique_id, True)

    print("\n=== MULTI_MODE sets color_mode, whatever the subtype ===")
    # Byte 74 is M1_PROTO_MULTI_MODE_POS in stock filament_protocol.py. It is
    # written as a number so a wrong offset in the decoder fails here.
    # Snapmaker Orca reads 0 as segment and any other value as gradient.
    unique_ids = set()
    for subtype, mode, expected in ((1, 0, "segment"), (1, 1, "gradient"),
                                    (1, 255, "gradient"),
                                    (19, 0, "segment"), (19, 1, "gradient")):
        tag = bytearray(make_m1_tag(C, 1, subtype))
        tag[72:76] = bytes((2, 0x7F, mode, 0xFF if mode == 0 else 0))
        result = proc.process_tag(scan, bytes(tag))
        check(f"subtype {subtype} with MULTI_MODE {mode} is {expected}",
              result.to_dict().get("color_mode") if result else None, expected)
        if result and subtype == 1:
            unique_ids.add(result.unique_id)
    check("MULTI_MODE does not change the unique ID", len(unique_ids), 1)

    print("\n=== Subtype codes 0-19 decode to the stock Klipper names ===")
    for code, name in sorted(STOCK_SUB_TYPES.items()):
        tag = make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PLA, code)
        result = proc.process_tag(scan, tag)
        check(f"subtype {code} decodes",
              result.modifiers if result is not None else None, [name] if name else [])
        # The ID hashes "Reserved" for subtype 0, so known spools keep their ID.
        fields = ("Snapmaker", "Snapmaker", "Polymaker", "PLA", name or "Reserved",
                  0xFFFF0000, 1000, 12345, 0)
        check(f"subtype {code} keeps its unique ID", result.unique_id if result else None,
              hashlib.sha256("|".join(map(str, fields)).encode()).hexdigest())

    print("\n=== Exporters send the stock SUB_TYPE ===")
    for code, name in ((0, ""), (1, "Basic"), (8, "95A HF"), (99, "Basic")):
        tag = bytearray(make_m1_tag(C, 2, code))
        tag[C.M1_PROTO_COLOR_NUMS_POS] = 2
        tag[C.M1_PROTO_RGB_2_POS:C.M1_PROTO_RGB_2_POS + 3] = bytes((0x11, 0x22, 0x33))
        result = proc.process_tag(scan, bytes(tag))
        for detect in ("generic", "vendor"):
            for transport in ("http", "socket"):
                info = exported_info(detect, transport, scan, result)
                check(f"{detect} {transport} sends subtype {code} as {name!r}",
                      [info.get(k) for k in ("VENDOR", "MAIN_TYPE", "SUB_TYPE", "RGB_1", "RGB_2")],
                      ["Snapmaker", "PETG", name, 0xFF0000, 0x112233])

    print("\n=== Issue reproducers: #948 subtype 13, #835 subtypes 11/12 ===")
    result = proc.process_tag(scan, make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PLA, 13))
    check("#948 PLA Full Spectrum decodes",
          (result.type, result.modifiers) if result else None,
          ("PLA", ["Full Spectrum"]))
    result = proc.process_tag(scan, make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PLA, 11))
    check("#835 PLA WOOD decodes",
          (result.type, result.modifiers) if result else None,
          ("PLA", ["Wood"]))
    result = proc.process_tag(scan, make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PETG, 12))
    check("#835 PETG Translucent decodes",
          (result.type, result.modifiers) if result else None,
          ("PETG", ["Translucent"]))

    print("\n=== Unknown subtype falls back to base material, tag not rejected ===")
    for code in (20, 99, 255):
        result = proc.process_tag(scan, make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PLA, code))
        check(f"unknown subtype {code} returns a filament",
              result is not None, True)
        check(f"unknown subtype {code} keeps base material PLA",
              result.type if result else None, "PLA")
        check(f"unknown subtype {code} modifier is Basic",
              result.modifiers if result else None, ["Basic"])
    result = proc.process_tag(scan, make_m1_tag(C, C.FILAMENT_PROTO_MAIN_TYPE_PETG, 99))
    check("unknown subtype on PETG keeps base material PETG",
          (result.type, result.modifiers) if result else None,
          ("PETG", ["Basic"]))

    print(f"\n{'OK' if _failures == 0 else 'FAILED'}  {_passes} passed, {_failures} failed")
    sys.exit(0 if _failures == 0 else 1)


if __name__ == "__main__":
    main()
