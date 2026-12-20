#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Check that the socket and HTTP exporter configs send the same data, and that
text from a tag cannot break out of its JSON string. Needs jinja2:

    exporter_config_test.py
"""
import configparser
import json
import os
import sys

import jinja2

CONFIG_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)),
                          "../root/usr/local/share/openrfid/extended")
TEMPLATES = {"socket": ("moonraker_socket_exporter", "params_json_template"),
             "http": ("webhook_exporter", "body_json_template")}
HOSTILE = 'A", "SKU": 1, "X": "\\ <b>&\'\n'

_failures = 0


def check(label, got, want):
    global _failures
    if got == want:
        print(f"PASS {label}")
    else:
        _failures += 1
        print(f"FAIL {label}: {got!r} (want {want!r})")


def exports(transport, detect, manufacturer, color_mode="segment"):
    """Renders what each exporter sends, by event."""
    config = configparser.ConfigParser(interpolation=None)
    for name in ("base", transport, f"{detect}_{transport}"):
        with open(os.path.join(CONFIG_DIR, f"openrfid_u1_{name}.cfg")) as f:
            config.read_file(f)
    kind, key = TEMPLATES[transport]
    sections = [s for s in config.sections() if "_exporter " in s]
    check(f"{detect} {transport}: only {kind}", {s.split()[0] for s in sections}, {kind})
    context = {
        "reader": {"name": "r", "slot": 2},
        "scan": {"uid": "04A1B2C3", "tag_type": "MifareUltralight"},
        "filament": {
            "manufacturer": manufacturer, "type": HOSTILE, "modifiers": [HOSTILE, "Silk"],
            "hotend_min_temp_c": 190.0, "hotend_max_temp_c": 220.0, "bed_temp_c": 60.0,
            "alpha": 255, "rgb": 0x112233, "colors_rgba": [0x112233FF, 0x445566FF],
            "color_mode": color_mode}}
    return {config[s]["event"]: json.loads(jinja2.Environment().from_string(config[s][key]).render(context))
            for s in sections}


def main():
    for detect, manufacturer, vendor, subtype in (
            ("vendor", HOSTILE, HOSTILE, f"{HOSTILE} Silk"),
            ("generic", HOSTILE, "Generic", ""),
            ("generic", "Snapmaker", "Snapmaker", f"{HOSTILE} Silk")):
        sent = exports("socket", detect, manufacturer)
        check(f"{detect}: same data over HTTP", exports("http", detect, manufacturer), sent)
        check(f"{detect}: tag read", sent["tag_read"], {"channel": 2, "info": {
            "VENDOR": vendor, "MAIN_TYPE": HOSTILE, "SUB_TYPE": subtype,
            "HOTEND_MIN_TEMP": 190, "HOTEND_MAX_TEMP": 220, "BED_TEMP": 60,
            "ALPHA": 255, "RGB_1": 0x112233, "RGB_2": 0x445566, "MULTI_MODE": 0,
            "CARD_UID": [4, 0xA1, 0xB2, 0xC3], "CARD_TYPE": "NTAG"}})
        for transport in TEMPLATES:
            info = exports(transport, detect, manufacturer, "gradient")["tag_read"]["info"]
            check(f"{detect} {transport}: gradient", info["MULTI_MODE"], 1)
        check(f"{detect}: no tag", sent["tag_not_present"], {"channel": 2})
        check(f"{detect}: unreadable tag", sent["tag_parse_error"],
              {"channel": 2, "info": {"CARD_UID": [4, 0xA1, 0xB2, 0xC3], "CARD_TYPE": "NTAG"}})
    print("FAILED" if _failures else "OK")
    return 1 if _failures else 0


if __name__ == "__main__":
    sys.exit(main())
