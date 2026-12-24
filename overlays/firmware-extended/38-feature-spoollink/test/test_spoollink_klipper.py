#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Test that Klipper's `spoollink/set` answers a bad `info` with a request
error. Any other exception type in a webhook handler shuts Klipper down.

Loads the real Klipper `spoollink` module with the fakes of
`spoollink_assign_test.py`. Stdlib only:

    test_spoollink_klipper.py
"""
import importlib.util
import sys
import types
import unittest

from spoollink_assign_test import KLIPPER_MODULE, KlipperRequest, Printer, ServerError

STRUCT = {"VENDOR": "", "RGB_1": 0, "SKU": 0}


class PrintTaskConfig:
    def __init__(self, fail=False):
        self.fail, self.calls = fail, []

    def _rfid_filament_info_update_cb(self, channel, info, is_clear=False):
        if self.fail:
            raise RuntimeError("boom")
        self.calls.append((channel, info, is_clear))


class SpoolLinkSetTest(unittest.TestCase):
    def setUp(self):
        saved = sys.modules.get("extras")
        self.addCleanup(lambda: sys.modules.pop("extras", None) if saved is None
                        else sys.modules.__setitem__("extras", saved))
        sys.modules["extras"] = types.SimpleNamespace(
            filament_protocol=types.SimpleNamespace(FILAMENT_INFO_STRUCT=STRUCT),
            print_task_config=None)
        spec = importlib.util.spec_from_file_location("extras.spoollink", KLIPPER_MODULE)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def set(self, ptc, **params):
        printer = Printer(ptc)
        link = self.module.SpoolLink(types.SimpleNamespace(get_printer=lambda: printer))
        request = KlipperRequest({"channel": 1, "message": "set", **params})
        link._handle_set(request)
        return request.response

    def test_info_that_is_not_a_dict_is_a_request_error(self):
        for info in ([1, 2], "PLA", 7, None):
            with self.subTest(info=info):
                ptc = PrintTaskConfig()
                with self.assertRaisesRegex(ServerError, "info must be a dict"):
                    self.set(ptc, info=info)
                self.assertEqual(ptc.calls, [])

    def test_failed_update_is_a_request_error(self):
        with self.assertRaisesRegex(ServerError, "spoollink set failed: boom"):
            self.set(PrintTaskConfig(fail=True), info={"VENDOR": "Acme"})

    def test_info_is_merged_into_the_filament_struct(self):
        ptc = PrintTaskConfig()
        self.assertEqual(self.set(ptc, info={"VENDOR": "Acme", "SKU": 9}), {})
        self.assertEqual(self.set(ptc), {})
        self.assertEqual(ptc.calls, [(1, {"VENDOR": "Acme", "RGB_1": 0, "SKU": 9}, True),
                                     (1, STRUCT, True)])
        self.assertEqual(STRUCT, {"VENDOR": "", "RGB_1": 0, "SKU": 0})


if __name__ == "__main__":
    unittest.main(verbosity=2)
