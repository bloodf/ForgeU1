#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Exercise SpoolLink with Moonraker's job and status callbacks, offline."""

import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, call, patch

from spoolman_test import Common, load_spoollink


class HistoryFieldData:
    """Stock Moonraker's basic tracker keeps a reference to each snapshot."""

    def __init__(self, name, provider, desc, strategy, units, reset_callback, exclude_paused):
        if strategy != "basic":
            raise ValueError(strategy)
        self.name, self.provider, self.units = name, provider, units
        self.reset_callback = reset_callback
        self.exclude_paused = exclude_paused
        self.tracker = self
        self.value = None
        self.active = self.paused = False

    def reset(self):
        self.active = True
        self.value = self.reset_callback()

    def get_tracked_value(self):
        return self.value

    def update(self, value):
        if self.active and not (self.paused and self.exclude_paused):
            self.value = value


class SpoolHistoryTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.history = Mock()
        with patch.object(Common, "HistoryFieldData", HistoryFieldData, create=True):
            self.link = load_spoollink(history=self.history, cache_reconcile=False)
        register = self.history.register_auxiliary_field
        register.assert_called_once()
        self.field = register.call_args.args[0]
        self.assertEqual((self.field.provider, self.field.name, self.field.units),
                         ("spoollink", "spool_usage", "mm"))
        self.spoolman = self.link.server.components["spoolman"] = Mock(spool_id=None)
        self.link.http_client = AsyncMock()
        self.history.tracking_enabled.side_effect = lambda paused: (
            self.field.active and not (paused and self.field.paused))
        await self.ready()
        self.field.reset()

    async def ready(self, used=0.):
        subscribe = self.link.klippy_apis.subscribe_objects = AsyncMock(return_value={
            "toolhead": {"extruder": "extruder"},
            "print_task_config": {"filament_spool_id": [11, 22, 33, 44]},
            "print_stats": {"state": "printing", "filament_used": used}})
        await self.link._handle_klippy_ready()
        await asyncio.sleep(0)
        objects, self.update, _ = subscribe.call_args.args
        self.assertIn("filament_used", objects["print_stats"])
        self.assertIn("state", objects["print_stats"])

    def sample(self, used, **changes):
        self.update({"print_stats": {"filament_used": used}, **changes}, 0.)

    async def test_tool_changes_and_no_second_deduction(self):
        initial = self.field.value
        self.sample(10., toolhead={"extruder": "extruder1"})
        first = self.field.value
        await asyncio.sleep(0)
        self.sample(16.5, toolhead={"extruder": "extruder"})
        # The next sample arrives before the asynchronous active spool sync.
        self.sample(20.)
        await asyncio.sleep(0)
        self.assertEqual(initial, {})
        self.assertEqual(first, {11: 10.})
        self.assertEqual(self.field.value, {11: 13.5, 22: 6.5})
        self.assertEqual(self.spoolman.mock_calls, [
            call.set_active_spool(11), call.set_active_spool(22), call.set_active_spool(11)])
        self.assertEqual(self.link.http_client.mock_calls, [])

    async def test_unassigned_intervals_do_not_carry_over(self):
        self.sample(4., print_task_config={"filament_spool_id": [0]})
        self.sample(9., toolhead={"extruder": "extruder2"})
        self.sample(15., print_task_config={"filament_spool_id": [0, 0, 33]})
        self.sample(17.)
        self.assertEqual(self.field.value, {11: 4., 33: 2.})

    async def test_pause_resume(self):
        self.sample(8.)
        self.update({"print_stats": {"state": "paused"}}, 0.)
        self.field.paused = True
        self.update({"print_stats": {"state": "printing", "filament_used": 8.}}, 0.)
        self.field.paused = False
        self.sample(11.)
        self.assertEqual(self.field.value, {11: 11.})

    async def test_finish_and_next_job(self):
        for state in ("cancelled", "complete", "error"):
            with self.subTest(state=state):
                self.sample(8.)
                # Stock stops refreshing filament_used before reporting the final state.
                self.update({"print_stats": {"state": state}}, 0.)
                self.field.active = False
                finished = self.field.value
                self.update({"print_stats": {"state": "standby", "filament_used": 0.}}, 0.)
                self.update({"print_stats": {"state": "printing", "filament_used": 0.}}, 0.)
                self.field.reset()
                self.sample(5.)
                self.assertEqual(self.field.value, {11: 5.})
                self.assertEqual(finished, {11: 8.})

    async def test_new_job_from_zero(self):
        self.sample(12.)
        self.update({"print_stats": {"state": "standby", "filament_used": 0.}}, 0.)
        self.update({"print_stats": {"state": "printing"}}, 0.)
        self.field.reset()
        self.sample(5.)
        self.assertEqual(self.field.value, {11: 5.})

    async def test_retract_to_zero_and_unretract(self):
        self.sample(2.)
        self.sample(0.)
        self.assertEqual(self.field.value, {11: 0.})
        self.sample(2.)
        self.assertEqual(self.field.value, {11: 2.})

    async def test_retraction_below_zero(self):
        self.sample(-2.)
        self.assertEqual(self.field.value, {11: 0.})
        self.sample(3.)
        self.assertEqual(self.field.value, {11: 3.})

    async def test_power_loss_recovery(self):
        self.update({"print_stats": {"state": "standby", "filament_used": 0.}}, 0.)
        self.update({"print_stats": {"state": "printing", "filament_used": 90.}}, 0.)
        self.field.reset()
        self.sample(91.)
        self.assertEqual(self.field.value, {11: 1.})

    async def test_reconnect_mid_print(self):
        self.link._handle_klippy_disconnect()
        await self.ready(90.)
        self.field.reset()
        self.sample(91.)
        self.assertEqual(self.field.value, {11: 1.})

    async def test_klippy_restart_with_all_slots(self):
        self.sample(7.)
        self.link._card_spools = dict(enumerate(self.link._ptc_spool_ids))
        self.link._handle_klippy_disconnect()
        self.field.active = False
        await self.ready(90.)
        self.update({"filament_detect": {"info": [
            {"CARD_EVENT_TIME": 1., "CARD_UID": 0} for _ in range(4)]}}, 0.)
        await asyncio.sleep(0)
        self.history.register_auxiliary_field.assert_called_once()
        self.assertEqual(self.field.value, {11: 7.})
        self.field.reset()
        for i, extruder in enumerate(("extruder", "extruder1", "extruder2", "extruder3")):
            self.update({"toolhead": {"extruder": extruder},
                         "print_task_config": {"other_field": i}}, 0.)
            await asyncio.sleep(0)
            self.sample(91. + i)
        self.assertEqual(self.field.value, {11: 1., 22: 1., 33: 1., 44: 1.})
        self.assertEqual(self.link._ptc_spool_ids, [11, 22, 33, 44])
        self.assertEqual(self.link.klippy_apis.sets, [])

    async def test_without_history(self):
        link = load_spoollink()
        link._handle_status_update({"print_stats": {"filament_used": 5.}}, 0.)


if __name__ == "__main__":
    unittest.main(verbosity=2)
