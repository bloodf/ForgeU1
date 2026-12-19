# 14-patch-pbo-safe-pause

Stops a paused print-by-object job from parking the toolhead through taller objects that were finished earlier in the print.

Stock `INNER_PAUSE` lowers the bed a fixed 5 mm before parking. In a print-by-object job, an object finished earlier can be much taller than the one being printed, and parking drives straight through it. This affects the Pause button and spaghetti detection, which pauses through the same macro.

## What changed

`patches/home/lava/origin_printer_data/config/01-pbo-safe-pause.patch` (`fluidd.cfg`):

- Adds `[gcode_macro _PBO_SAFE_PAUSE_CONFIG]` with defaults `variable_enabled: 1` and `variable_park_clearance: 2.0`.
- `PRINT_START` resets `INNER_PAUSE.max_printed_z` to `0.0` at the start of each print.
- `SET_PRINT_STATS_INFO` raises `INNER_PAUSE.max_printed_z` monotonically whenever the current Z is greater than `max_printed_z`, so slicers that reset `CURRENT_LAYER` per object do not wipe the tracked height.
- When `_PBO_SAFE_PAUSE_CONFIG.enabled` is non-zero, `INNER_PAUSE` lowers the bed by the larger of the stock 5 mm and enough to clear `max_printed_z` by `park_clearance`, capped at the bed's travel, and logs when it goes further than stock.
- When `_PBO_SAFE_PAUSE_CONFIG.enabled` is non-zero, `INNER_RESUME` passes `XY_FIRST=1` to `RESUME_BASE`, so the toolhead crosses back at the lowered height before the bed rises.

Firmware Config setting (`Settings -> Print Preferences -> Print-by-Object Safe Pause`):

- `enabled_2mm` (default): removes `/oem/printer_data/config/extended/klipper/pbo_safe_pause.cfg` so the 2 mm default applies.
- `enabled_5mm`: symlinks `pbo_safe_pause_5mm.cfg` for 5 mm clearance.
- `disabled`: symlinks `pbo_safe_pause_disabled.cfg` to restore stock pause and resume behavior.

Print-by-layer pauses still lower the bed 5 mm when enabled with 2 mm clearance.

## Upstream

This builds on [Snapmaker/u1-klipper#17](https://github.com/Snapmaker/u1-klipper/pull/17).
