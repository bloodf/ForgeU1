# This overlay integrates upstream klipper changes

## Upstream commits:

1. [resonance_tester: Fix chips selection, add accel_per_hz selection](https://github.com/Klipper3d/klipper/commit/6d1256ddc)
2. [toolhead: Use delta_v2 when calculating centripetal force](https://github.com/Klipper3d/klipper/commit/8291788f4)
3. [toolhead: Remove arbitrary constants controlling junction deviation](https://github.com/Klipper3d/klipper/commit/847331260)
4. [resonance_tester: Added a new sweeping_vibrations resonance test method](https://github.com/Klipper3d/klipper/commit/16b4b6b30)
5. [toolhead: Reduce LOOKAHEAD_FLUSH_TIME to 0.150 seconds](https://github.com/Klipper3d/klipper/commit/16fc46fe5)
6. snapmaker: Fix self.test references after upstream refactor
7. snapmaker: Wait for the park detector to settle before the post-park and pre-pick checks

## U1 fixes (not in Snapmaker/u1-klipper yet)

9. filament_parameters: on a 0.2 mm nozzle, `startswith('PC')` also matches PCTG, so a copolyester is refused with the polycarbonates (u1-klipper#14, print start code 25). PCTG is allowed; PC, PC-ABS, PC-CF and the rest of the 0.2 list stay refused. PCTG-CF and PCTG-GF stay refused because of the -CF/-GF rule. Regression: `tests/test_issue14pc.py` in github.com/DesignMaster-Solutions/u1-fixpack. Not run on a physical U1.
9. print_task_config: compare each used file tool with the head `extruder_map_table` gives it, instead of comparing every used head with `nozzle_diameter[0]`. Fixes Snapmaker/u1-klipper#30 and the touchscreen refusal in #35. This is not #774: that patch still reads the file list by physical head number, so a tool remapped onto another head is checked against the wrong entry. Regression: `tests/test_issue30.py` in github.com/DesignMaster-Solutions/u1-fixpack (stock refuses a matching mixed-nozzle file; patched prints; a real mismatch and a remap onto the wrong size are still refused). Not run on a physical U1.
11. purifier: after a Klipper `RESTART`, the touchscreen could read the initial `power_detected=False` before the ADC confirmed the Top Cover, and show a false disconnect warning. During `klippy:connect`, Klipper now waits until `power_det_debounce_threshold` consecutive readings agree. This can delay `ready` even without a cover. The optional `power_det_startup_timeout` in `[purifier]` limits the wait in seconds (`0` to `10`, default `3`, `0` skips the wait). On timeout, Klipper logs a warning and continues.
12. extruder: when Flow Calibration is on, `SET_PRESSURE_ADVANCE` was ignored during a print for every toolhead. It is now ignored only for the toolheads that are being calibrated, so slicer pressure advance values work on the others (#745, by @nuclearmistake).
13. flow_calibrator: resolve a line width given as a percentage of the nozzle diameter (from #824, by @LixNix). Works with `16_print_task_config_line_width_percent.patch` and the Moonraker metadata/klippy_apis patches in `12-patch-moonraker`.
14. resonance_tester: with `debug: 1`, `TEST_RESONANCES` raised a `TypeError` and shut Klipper down. The "Input Shaper Graphs" setting turns `debug` on.
15. flow_calibrator: pass `SUCCESS=1` or `SUCCESS=0` to `INNER_FLOW_CALIB_END_BASE_DISCARD`, which also runs when the result is out of range and the default value is used. Smart Flow Calibration needs the difference; the stock macro ignores the parameter. Also expose `current_k` in `get_status` so Smart Flow Calibration does not skip an extruder without a saved value, and call `record_pl_print_pressure_advance` from `_apply_calibrate_k`.
16. print_task_config: accept `LINE_WIDTH_PERCENT` from Moonraker and store `line_width_percent` in `print_task_config_2` so `flow_calibrator` can resolve percentage line widths (#824, by @LixNix).

## U1 fixes (offered to Snapmaker/u1-klipper, not merged there yet)

10. [exclude_object: drop the skipped-object offset after a park outside the transform](https://github.com/Snapmaker/u1-klipper/pull/24) (fixes [u1-klipper#22](https://github.com/Snapmaker/u1-klipper/issues/22): skip an object, pause, and Resume fails with "Move out of range")
18. [filament_feed: ramp the phase3 retry duty up to 1.0 instead of jumping past it](https://github.com/Snapmaker/u1-klipper/pull/39) (`max(1.0, duty + 0.05)` -> `min(1.0, duty + 0.05)` so phase 3 retries ramp `0.85` to `1.0` instead of `1.0` to `1.20`).
19. [flow_calibrator: keep the file's nozzle temperature when another print-file field is rejected](https://github.com/Snapmaker/u1-klipper/pull/37) (refs [u1-klipper#14](https://github.com/Snapmaker/u1-klipper/issues/14)).
20. [toolhead: report `max_z_velocity` and `max_z_accel` in status](https://github.com/Snapmaker/u1-klipper/pull/36) when defined on `self.kin`.
21. [exclude_object: lift before the first travel after a skipped object](https://github.com/Snapmaker/u1-klipper/pull/28) (stacked on `#24` / `10_exclude_object_manual_move.patch`).
22. [print_task_config: keep the measured flow factor when the same filament is fed back after a runout](https://github.com/Snapmaker/u1-klipper/pull/27) (fixes [u1-klipper#8](https://github.com/Snapmaker/u1-klipper/issues/8)).

The part-fan fix for [u1-klipper#18](https://github.com/Snapmaker/u1-klipper/issues/18) (M106/M107 switch the fan
seconds early) is #787, by @alternativniy (`09_fan_gcode_sync.patch`).

It comes with a printer-free regression test in
[u1-fixpack](https://github.com/DesignMaster-Solutions/u1-fixpack) (`tests/extended/`).

## How patches were generated

These patches were generated from the `snapmaker-lava/snapmaker-klipper` repository
on the `patches-v1.1.0` branch. The commit order and details follow the cherry-pick
sequence documented in `snapmaker-lava/snapmaker-klipper/SUMMARY.md`.

To regenerate patches, use `git format-patch` on each commit from snapmaker-klipper,
excluding docs/ directory changes to keep patches minimal and focused on code changes.

## Formatting of patches

Patches are ordered per SUMMARY.md, stripped of docs/ changes, and minimal amount of
amendments are done to make them as close to upstream as possible.
