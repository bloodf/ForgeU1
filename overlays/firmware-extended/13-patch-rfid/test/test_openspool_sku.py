#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Standalone test for UID-derived SKU in `filament_protocol_ndef.py`."""

import hashlib
import importlib.util
import json
import pathlib
import sys
import types
import unittest

MOD_PATH = (
    pathlib.Path(__file__).resolve().parents[1]
    / "root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py"
)


def load_ndef():
    pkg = types.ModuleType("rfid_sku_test")
    pkg.__path__ = []
    fp = types.ModuleType("rfid_sku_test.filament_protocol")
    fp.FILAMENT_PROTO_OK = 0
    fp.FILAMENT_PROTO_ERR = -1
    fp.FILAMENT_PROTO_COLOR_NUMS_MAX = 5
    fp.FILAMENT_INFO_STRUCT = {
        "VENDOR": "",
        "MAIN_TYPE": "",
        "SUB_TYPE": "",
        "COLOR_NUMS": 0,
        "RGB_1": 0,
        "MULTI_MODE": 0,
        "ALPHA": 0xFF,
        "ARGB_COLOR": 0,
        "DIAMETER": 175,
        "WEIGHT": 0,
        "LENGTH": 0,
        "DRYING_TEMP": 0,
        "DRYING_TIME": 0,
        "HOTEND_MIN_TEMP": 0,
        "HOTEND_MAX_TEMP": 0,
        "BED_TEMP": 0,
        "BED_TYPE": 0,
        "FIRST_LAYER_TEMP": 0,
        "OTHER_LAYER_TEMP": 0,
        "SKU": 0,
        "MF_DATE": "",
        "RSA_KEY_VERSION": 0,
        "OFFICIAL": False,
        "CARD_UID": [],
    }
    sys.modules["rfid_sku_test"] = pkg
    sys.modules["rfid_sku_test.filament_protocol"] = fp
    spec = importlib.util.spec_from_file_location("rfid_sku_test.filament_protocol_ndef", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, fp


class OpenSpoolSkuTest(unittest.TestCase):
    def test_sku_derived_from_uid_and_empty_uid_stays_zero(self):
        ndef, fp = load_ndef()
        payload = json.dumps({
            "protocol": "openspool",
            "version": "1.0",
            "type": "PLA",
            "color_hex": "FF0000",
            "min_temp": 190,
            "max_temp": 220,
        }).encode("utf-8")

        uid_a = [0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6]
        uid_b = [0x04, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66]
        uid_m1 = [0xDE, 0xAD, 0xBE, 0xEF]

        err_a, info_a = ndef.openspool_parse_payload(payload, uid_a)
        err_a2, info_a2 = ndef.openspool_parse_payload(payload, uid_a)
        err_b, info_b = ndef.openspool_parse_payload(payload, uid_b)
        err_m1, info_m1 = ndef.openspool_parse_payload(payload, uid_m1)
        err_none, info_none = ndef.openspool_parse_payload(payload)
        err_empty, info_empty = ndef.openspool_parse_payload(payload, [])

        self.assertEqual(err_a, fp.FILAMENT_PROTO_OK)
        self.assertEqual(err_a2, fp.FILAMENT_PROTO_OK)
        self.assertEqual(err_b, fp.FILAMENT_PROTO_OK)
        self.assertEqual(err_m1, fp.FILAMENT_PROTO_OK)
        self.assertEqual(err_none, fp.FILAMENT_PROTO_OK)
        self.assertEqual(err_empty, fp.FILAMENT_PROTO_OK)

        expected_a = int.from_bytes(hashlib.sha256(bytes(uid_a)).digest()[:4], "little") or 1
        self.assertEqual(info_a["SKU"], expected_a)
        self.assertEqual(info_a["SKU"], info_a2["SKU"])
        self.assertNotEqual(info_a["SKU"], info_b["SKU"])
        self.assertNotEqual(info_m1["SKU"], 0)
        self.assertNotEqual(info_m1["SKU"], info_a["SKU"])
        self.assertEqual(info_none["SKU"], 0)
        self.assertEqual(info_empty["SKU"], 0)
        self.assertTrue(info_a["OFFICIAL"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
