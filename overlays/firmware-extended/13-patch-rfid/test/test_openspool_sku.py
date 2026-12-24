#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Standalone test for `openspool_parse_payload` in `filament_protocol_ndef.py`:
the UID-derived SKU, and tags whose fields are not the documented type."""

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
AFC_LANE_PATH = (
    pathlib.Path(__file__).resolve().parents[2]
    / "31-feature-afc-lite/root/home/lava/klipper/klippy/extras/AFC_lane.py"
)
UID = [0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6]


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


def load_afc_lane():
    spec = importlib.util.spec_from_file_location("rfid_sku_test_afc_lane", AFC_LANE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse(ndef, **fields):
    payload = json.dumps({"protocol": "openspool", "color_hex": "FF0000", **fields})
    return ndef.openspool_parse_payload(payload.encode("utf-8"), UID)


class LaneConfig:
    """The config and the printer of an `AFCLane`, with no other object."""

    def get_printer(self):
        return self

    def lookup_object(self, name):
        return None

    def register_event_handler(self, event, callback):
        pass

    def get_name(self):
        return "AFC_lane lane0"

    def get(self, key, default=None):
        return default

    def getint(self, key, default=0):
        return default


class TaskConfig:
    """`print_task_config` status holding what the RFID callback stores."""

    def __init__(self, info):
        self.status = {
            "filament_exist": [True],
            "filament_vendor": [info["VENDOR"]],
            "filament_type": [info["MAIN_TYPE"]],
            "filament_sub_type": [info["SUB_TYPE"]],
        }

    def get_status(self, eventtime=None):
        return self.status


class OpenSpoolFieldTypeTest(unittest.TestCase):
    def test_text_fields_of_any_json_type_become_strings(self):
        ndef, fp = load_ndef()
        afc_lane = load_afc_lane()
        cases = (
            ({"brand": 123, "type": 4.5, "subtype": 7}, ("123", "4.5", "7")),
            ({"brand": None, "type": None, "subtype": None}, ("Generic", "PLA", "Basic")),
            ({"brand": True, "type": ["PLA"], "subtype": {"a": 1}}, ("Generic", "PLA", "Basic")),
            ({"brand": " Acme ", "type": "petg", "subtype": ""}, ("Acme", "PETG", "Basic")),
            ({}, ("Generic", "PLA", "Basic")),
        )
        for fields, want in cases:
            with self.subTest(fields=fields):
                err, info = parse(ndef, **fields)
                self.assertEqual(err, fp.FILAMENT_PROTO_OK)
                self.assertEqual((info["VENDOR"], info["MAIN_TYPE"], info["SUB_TYPE"]), want)
                self.assertEqual(info["MANUFACTURER"], info["VENDOR"])
                # filament_parameters.py calls startswith() on the type
                self.assertFalse(info["MAIN_TYPE"].startswith("PC"))
                # AFCLane.get_status() joins the three outside any try, so a
                # value that is not a string would shut Klipper down
                lane = afc_lane.AFCLane(LaneConfig())
                lane.print_task_config = TaskConfig(info)
                self.assertEqual(lane.get_status()["filament_name"], " ".join(want))

    def test_alpha_number_is_decimal_and_string_is_hex(self):
        ndef, fp = load_ndef()
        cases = (
            (128, 128), (128.9, 128), (0, 0), (300, 255), (-1, 0),
            ("80", 0x80), ("#80", 0x80), (" 0f ", 0x0F), ("128", 0xFF),
            ("zz", 0xFF), ("", 0xFF), (True, 0xFF), (None, 0xFF), ([128], 0xFF),
        )
        for alpha, want in cases:
            with self.subTest(alpha=alpha):
                err, info = parse(ndef, alpha=alpha)
                self.assertEqual(err, fp.FILAMENT_PROTO_OK)
                self.assertEqual(info["ALPHA"], want)
                self.assertEqual(info["ARGB_COLOR"], want << 24 | 0xFF0000)
        err, info = parse(ndef)
        self.assertEqual((err, info["ALPHA"]), (fp.FILAMENT_PROTO_OK, 0xFF))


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

        uid_a = UID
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
