---
title: Klipper Tweaks
---

# Klipper Tweaks

Advanced experimental tweaks for Klipper configuration and printer features. These settings are configured via the [Firmware Configuration](firmware_config.md) web interface. **Heated Bed Type** is under **Settings → Snapmaker Components**, **Print-by-Object Safe Pause** and **Object Processing for Adaptive Mesh** are under **Settings → Print Preferences**, and the remaining settings on this page are under **Settings → Tweaks**. Settings that restart Klipper are blocked while a print is active.

> **Warning**: These are experimental features that can modify low-level printer settings. Use with caution and monitor your printer carefully after enabling.

## Mainboards with the `gd32h757` chip

Some printers have a mainboard with the `gd32h757` chip. They load `printer_v2.cfg` instead of `printer.cfg` and drive the
X, Y and Z motors without TMC drivers. To check, look for `Main MCU model:` in the system log.

On these mainboards **TMC AutoTune**, **TMC Reduced Current**, **Driver Fan Boost** and **Max Speed** are hidden, because they are made for the
TMC mainboard. The full AFC-Klipper-Add-On is hidden too. Other settings and your own files in `extended/klipper/` work
as usual.

Files in `extended/klipper/` must not use `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` or `[tmc2209 stepper_z]`, or
Klipper won't start. If `tmc_autotune.cfg`, `tmc_current.cfg` or `10_max_speed.cfg` is there from before, delete it.

See [Printer Versions](design/printer_versions.md) for details.

## TMC AutoTune

Adjusts SpreadCycle chopper and delay registers for the X and Y TMC2240 stepper drivers.

Stock `2.2.0` firmware runs the X and Y TMC2240 drivers in SpreadCycle mode (StealthChop and CoolStep thresholds are not enabled) and applies `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2`, and `SLOPE_CONTROL=2` via `SET_TMC_FIELDS` after homing. Because StealthChop (`driver_PWM_*`) and CoolStep (`driver_SE*`) registers have no effect in stock SpreadCycle mode, `tmc_autotune.cfg` omits them and keeps only the active SpreadCycle parameters (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY`, and `driver_IRUNDELAY`).

**What it does:**
- Raises `driver_HEND` from stock `8` to `9` on `stepper_x` and `stepper_y` (also picked up by the post-homing `SET_TMC_FIELDS` macro)
- Sets `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12`, and `driver_IRUNDELAY: 0`
- Keeps stock `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1`, and `driver_TPFD: 2`

**Risks:**
- May change motor resonance or cause motors to run warmer
- Could result in reduced torque or skipped steps under heavy load
- Changes low-level driver parameters that override stock defaults

**Recommendation:**
- Re-run motor vibration compensation (input shaper / `SHAPER_CALIBRATE`) after enabling or disabling this tweak
- Monitor motor temperatures during first use
- Test with simple prints before production work
- Revert to disabled if you experience issues

**Configuration:**
Configure under **Settings → Tweaks → TMC AutoTune** in the Firmware Configuration web interface. Blocked while a print is active.

## Driver Fan Boost

**Settings → Tweaks → Driver Fan Boost** is off by default. On TMC2240 mainboards, it lets the X and Y driver temperatures raise the power fan speed. The hotter driver sets a 40% floor at 55 °C that rises to 100% at 75 °C. The floor drops away below 52 °C or when both driver temperatures are unavailable. The stock nozzle rules can still request a higher speed.

Run `DRIVER_FAN_STATUS` in the Klipper console to see both temperatures, the boost, and the power fan speed. The fan can run louder while the drivers are hot.

## TMC Reduced Current

Lowers the stepper motor run current from 1.2A to 1.0A for X and Y axes.

**What it does:**
- Reduces X and Y axis motor current to 1.0A
- Lowers motor heat generation
- Results in quieter motor operation

**Risks:**
- May cause skipped steps under heavy load or fast movements
- Could result in layer shifts on demanding prints
- May reduce positioning accuracy under high acceleration

**Recommendation:**
- Re-run motor vibration compensation (input shaper / `SHAPER_CALIBRATE`) after enabling or disabling this tweak
- Monitor print quality after enabling
- Watch for layer shifts or positioning issues
- Disable if you experience motion problems

**Configuration:**
Configure under **Settings → Tweaks → TMC Reduced Current** in the Firmware Configuration web interface. Blocked while a print is active.

## Max Speed

Raises the XY motion limits and speeds up tool changes. Motion settings only — no
stepper driver registers are changed, so sensorless homing is unaffected.

Both tiers run the printer above the motion limits Snapmaker ships it with — the
`Stock` column below is the rated configuration, and every value to the right of it
is beyond what the machine is specified for. These numbers are community-tested,
not vendor-validated, and the extra speed is paid for in wear.

Values derived from [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Two tiers:**

| | Stock | Balanced | Aggressive |
|---|---|---|---|
| Max XY velocity | 500 mm/s | 600 mm/s | 750 mm/s |
| Max acceleration | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Tool change speed | 400 mm/s | 550 mm/s | 700 mm/s |
| Slow dock-entry speed | 60 mm/s | 40 mm/s | 60 mm/s |
| Dock grab speed | 10 mm/s | 30 mm/s | 50 mm/s |
| Tool change acceleration | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Which one:** start with `Balanced` and move to `Aggressive` only once tool changes
are reliable. `Balanced`'s dock-entry speed is deliberately below stock — that move
is short, so a slightly slower dock approach is expected, not a regression.

**Requirements:**
- Dock positions are calibrated correctly
- Belt tension is correct
- Input shaper is calibrated for your printer (run `SHAPER_CALIBRATE`)
- Tool changes are already reliable with the stock configuration

**Risks:**
- Accelerated wear from running the printer above its rated limits
- Crashes into the tool docks if dock positions are off
- Layer shifts and skipped steps under heavy load
- Higher driver and motor temperatures
- Ringing and other quality artifacts if input shaper is not calibrated

**Recommendation:**
- Calibrate the printer fully before enabling
- Start with `Balanced` and a small test print, and watch the first tool changes
- Disable if you see dock alignment problems or layer shifts

**Note:** This tweak cannot be combined with
[TMC Reduced Current](#tmc-reduced-current) — running the X/Y motors at 1.0A with
these raised speed limits is untested. Firmware Config refuses that combination
and tells you which tweak to disable first. [TMC AutoTune](#tmc-autotune) can be
used alongside Max Speed; the two no longer change any setting in common.

**Configuration:**
This feature can **only** be configured via Firmware Configuration web interface. Manual configuration is not supported.

## Heated Bed Type

Selects the configuration for the installed heated bed. The default is `Stock`;
select `R3men Graphite Bed` only if that bed is installed.

**What it does:**
- Applies the R3men thermistor definition and bed heater settings, including a maximum temperature of 120°C
- Sets the Z-axis endstop and maximum position to 265 mm, and limits parking moves to 260.5 mm
- Restarts Klipper after the selection changes

**Thermistor note:**
Both the stock and R3men beds use a standard 100K NTC thermistor. The R3men
configuration uses a different beta value (`4157.62`) to introduce an intentional temperature
measurement offset, so the bed runs hotter than the temperature shown. R3men added this offset to help bring
the bed corners to the target temperature, and publishes the value in its
[installation instructions](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1).
Calculated against the stock sensor table:

| Shown | Actual |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C (limit) | 123.9°C |

R3men rates the bed for up to 130°C. Selecting the R3men configuration is
optional, but it selects `sensor_type: R3men_bed`, which requires the R3men
thermistor definition. The R3men option also changes the heater and Z-axis
settings described above.

To opt out of the beta-value offset while retaining the other R3men settings:
1. Select `R3men Graphite Bed` in Firmware Configuration
2. Open `extended/klipper/r3men_bed.cfg` in Fluidd or Mainsail
3. Replace `sensor_type: R3men_bed` with `sensor_type: Generic 3950`
4. Save the file and restart Klipper

`Generic 3950` is a built-in Klipper thermistor type and does not require a
custom definition. Firmware Configuration cannot select the thermistor separately:
selecting `R3men Graphite Bed` again overwrites the file and restores
`sensor_type: R3men_bed`, so repeat the edit if needed.

**Risks:**
- Selecting the R3men configuration for a different bed changes heater and Z-axis settings for the wrong hardware
- Incorrect heater or Z-axis settings can cause unsafe heating or motion

**Recommendation:**
- Set **Printable height** to 260.5 mm in the slicer's printer settings. The R3men bed is thicker and leaves less Z travel
- Confirm the R3men graphite heated bed is installed before selecting it
- Monitor the printer carefully when first heating the bed and moving the Z-axis
- When refitting the stock bed, select `Stock` before heating or homing. Until then the 120°C limit, the temperature offset and the 265 mm Z height stay active

**Configuration:**
Select the installed bed under **Settings → Snapmaker Components → Heated Bed Type** in the Firmware Configuration web interface. Confirm the warning. Klipper restarts to apply the selection.

## Print-by-Object Safe Pause

Prevents the toolhead from colliding with taller completed objects when pausing or resuming a print-by-object job.

**What it does:**
- Resets `INNER_PAUSE.max_printed_z` to `0.0` in `PRINT_START`
- Updates `max_printed_z` monotonically in `SET_PRINT_STATS_INFO` whenever the current Z exceeds the stored value, so slicers that reset `CURRENT_LAYER` per object do not clear the tracked height
- On pause, lowers the bed by the larger of the stock 5 mm drop and the distance needed to clear `max_printed_z` plus the configured clearance (`2.0` mm default or `5.0` mm), capped at `move_z_max_heigh`
- On resume, passes `XY_FIRST=1` to `RESUME_BASE` so the toolhead moves horizontally over the active object before raising the bed
- When set to `Disabled`, skips both the extra Z clearance in `INNER_PAUSE` and `XY_FIRST=1` in `INNER_RESUME` to restore stock pause and resume behavior

**Options:**
- `Enabled — 2 mm clearance` (default): clears the tallest printed object by 2 mm
- `Enabled — 5 mm clearance`: clears the tallest printed object by 5 mm
- `Disabled`: uses stock pause drop and diagonal resume move

**Configuration:**
Configure under **Settings → Print Preferences → Print-by-Object Safe Pause** in the Firmware Configuration web interface. Blocked while a print is active.

## Klipper Lifecycle Hooks

Runs custom `gcode_macro` hooks registered with the `_PRINT_START_`, `_PRINT_END_`, and `_CANCEL_PRINT_` prefixes through the `print_hooks` Klipper extra (`RUN_PRINT_HOOKS`). See [Klipper Print Hooks](klipper_hooks.md) for macro examples.

**What it does:**
- Executes matching hooks in sorted alphabetical order by macro name
- Isolates each hook in its own error handler: if one hook fails, the error is logged and echoed to the console while remaining hooks and the calling macro continue
- Runs `_CANCEL_PRINT_` hooks after `TURN_OFF_HEATERS` in `CANCEL_PRINT` so heaters are turned off before any cancel hook executes
- Guards hook calls in `fluidd.cfg` with `{% if 'print_hooks' in printer %}` so missing config never raises an unknown command error

**Options:**
- `Enabled (Error-Isolated)` (default): sets `enabled: True` in `extended/klipper/01_print_hooks.cfg`
- `Disabled`: sets `enabled: False` in `extended/klipper/01_print_hooks.cfg` so all lifecycle hooks are skipped

**Configuration:**
Configure under **Settings → Tweaks → Klipper Lifecycle Hooks** in the Firmware Configuration web interface. Blocked while a print is active.

## Object Processing for Adaptive Mesh

Enables object processing in Moonraker's file manager to support adaptive mesh features.

**What it does:**
- Processes gcode files to extract object information
- Generates boundaries for adaptive mesh leveling
- Allows per-object print settings and controls

**Risks:**
- Can cause very long processing times for large gcode files (> 100MB)
- May result in extended delays when uploading files
- Snapmaker Orca may stay at 100% for a long time when sending prints
- High memory usage during file processing
- Can cause delays before prints can start

**Important:**
- Enabling this setting alone is not enough to use adaptive mesh
- You must also update your slicer start gcode to use: `BED_MESH_CALIBRATE ADAPTIVE=1`
- This tells Klipper to only mesh the area where objects will be printed

**Recommendation:**
- **Preferred approach:** Enable `Exclude Object` in your slicer settings instead of this option
- Slicer-generated object labels are more reliable and don't require server-side processing
- Only enable Moonraker object processing if your slicer doesn't support exclude object
- Disable if you frequently print large gcode files
- Monitor file upload times after enabling
- Consider splitting large models into smaller prints if processing is too slow

**Configuration:**
This feature can **only** be configured via Firmware Configuration web interface. Manual configuration is not supported.

## Force Auto Bed Leveling

Overrides the printer's bed mesh calibration preference so every print runs a bed mesh before starting.

- **Force Full Mesh**: runs a full bed mesh before every print (`extended/klipper/bed_leveling_force.cfg`).
- **Force Adaptive Mesh**: probes only the area covered by the printed objects (`extended/klipper/bed_leveling_adaptive_force.cfg`). Adaptive mesh requires **Exclude Object** to be enabled in your slicer so Klipper receives object boundary data; otherwise it falls back to a full mesh.
- **Disabled** (default): follows the normal Snapmaker print preference.

Configure under **Settings → Print Preferences → Force Bed Mesh Calibration**. Blocked while a print is active.

## Force Timelapse

Allows `TIMELAPSE_START` to bypass the Snapmaker timelapse preference and record a timelapse whenever your slicer invokes the timelapse macros (`extended/klipper/timelapse_force.cfg`).

If your slicer offers both methods, Traditional takes a frame at each layer change. Smooth parks the toolhead first. Forcing recording neither selects a method nor adds missing macros.

Your slicer G-code must call `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME`, and `TIMELAPSE_STOP`.

Configure under **Settings → Print Preferences → Force Timelapse** (`disabled` by default). Blocked while a print is active.

## Smart Flow Calibration

Skips pre-print flow calibration for toolheads whose loaded filament has not been unloaded, removed, edited, or reassigned since their last successful flow calibration.

**What it does:**
- Tracks lane state and filament signature (including `filament_spool_id` when defined on `print_task_config`, so SpoolLink direct assignments invalidate the lane)
- Runs lane validation from both `_PRINT_START_SMART_FLOW` and inside the calibration/preheat wrappers so it works even when Klipper Lifecycle Hooks are disabled
- Only records a lane as valid when flow calibration succeeds (`SUCCESS=1` from `flow_calibrator.py`), preventing fallback defaults from being cached
- Uses a separate `smart_flow_save_variables.cfg` symlink managed by `klipper.d/20-smart-flow-vars.sh`, which skips adding `[save_variables]` when another active config (for example `multiACE`) already defines one
- Provides `SMART_FLOW_RESET` and `SMART_FLOW_MARK_VALID` macros, each accepting an optional `EXTRUDER=0..3` parameter

**Configuration:**
Configure under **Settings → Print Preferences → Smart Flow Calibration** (`disabled` by default). Blocked while a print is active.

## Fast Nozzle Cooldown

Experimental part-cooling fan assist for the final nozzle cooldown before precise Z-homing. Enable it under **Settings → Print Preferences → Fast Nozzle Cooldown**. It is disabled by default, and the setting is blocked during a print.

In your slicer's start G-code, find the final active-nozzle `M109` after `FINELY_CLEAN_NOZZLE_STAGE_2` and before precise `G28 Z`. Replace only that wait with `FAST_NOZZLE_COOLDOWN S=<temperature>`, keeping the slicer's target. For example, replace `M109 S130` with `FAST_NOZZLE_COOLDOWN S=130`. Keep both nozzle-cleaning stages, the auxiliary fan commands, and all homing and probing steps.

The command runs the stock `M109` wait at the same temperature. With the setting enabled, it also runs the part-cooling fan during a cooldown and restores its prior speed about 5 °C above the target. The `[fast_nozzle_cooldown]` config option `settle_margin` sets that margin in °C. Leave other `M109` commands in place, including toolchange and flow calibration waits.

## Exhaust Fan Controls

Adds optional manual-override locking and minimum airflow floor controls for the purifier exhaust fan during heat-retention chamber modes.

**What it does:**
- **Exhaust Fan Manual Lock**: while a chamber mode is active, a manual speed command on `exhaust_fan` (including `0%`) or via `control/purifier` holds until the mode returns to idle, the print stops, or you run `SET_PURIFIER EXHAUST_LOCK=0`. If the chamber reaches critical temperature, the fan still ramps to full speed and the critical-temperature alarm pauses the print
- **Exhaust Fan Minimum Speed**: keeps the exhaust fan at `10%`, `20%`, or `30%` instead of `0%` in preheat and hot-chamber modes when manual lock is not active

**Configuration:**
Configure under **Settings → Print Preferences → Exhaust Fan Manual Lock** and **Exhaust Fan Minimum Speed** (`disabled` and `0%` by default). Blocked while a print is active.

## Print Start Steps

OrcaSlicer's U1 profiles call three commands of the stock firmware at the start of a print. They act on the toolheads that the print uses. The printer reads those from the file, so the commands work the same when you start the print from OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca or the touchscreen.

| Command | What it does |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Picks up each toolhead once, about 5 seconds each |
| `SM_PRINT_AUTO_FEED` | Loads filament that is in the feeder but not in the toolhead |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Purges 20 mm of filament at the first use of a toolhead, about 15 seconds each |

OrcaSlicer's mixed `0.4+0.6 nozzle` profile does not have these commands. Copy the start and change filament G-code from the 0.4 mm profile to use them.

Each command has a setting under **Settings → Print Preferences**, on by default. Blocked while a print is active.

| Setting | Off |
|---|---|
| Toolhead Check at Print Start | A toolhead that cannot be picked up shows up at its first use in the print |
| Load Filament at Print Start | The print pauses at the first use of a toolhead that is not loaded. Resuming after a runout still loads the new spool |
| Purge at First Use | The first lines of each toolhead can come out thin |

With the purge off, the nozzle also does not heat up to print temperature and cool down again for it before the print, which takes about a minute. A start G-code that extrudes before the first `G28 Z` is not changed.

## Mainboard Temperature Sensor

Adds a `[temperature_sensor Mainboard]` entry using Klipper's `temperature_host` sensor to display the main processor temperature on the dashboard.

- Limits: `0` to `100` °C (Klipper shuts down above `100` °C)
- Configure under **Settings → Tweaks → Mainboard Temperature Sensor** (`disabled` by default). Blocked while a print is active.

## Z Acceleration

Overrides `[printer] max_z_accel` from stock `500` mm/s² to `300`, `200`, or `100` mm/s² for quieter Z-hops.

- Configure under **Settings → Tweaks → Z Acceleration** (`stock` by default). Blocked while a print is active.

## Idle Timeout

Overrides `[idle_timeout] timeout` from stock `5` minutes (`300` s) to `10`, `20`, `30`, or `60` minutes (`600`, `1200`, `1800`, or `3600` s).

- Configure under **Settings → Tweaks → Idle Timeout** (`stock` by default). Blocked while a print is active.

## Arc Resolution

Overrides `[gcode_arcs] resolution` from stock `0.5` mm to `0.1` mm for finer arc segmentation (uses slightly more host CPU on dense arc moves).

- Configure under **Settings → Tweaks → Arc Resolution** (`stock` by default). Blocked while a print is active.

## Input Shaper Graphs

Enables `[resonance_tester] debug: 1` so `SHAPER_CALIBRATE` and `TEST_RESONANCES` write shaper CSV summaries, plus PNG graphs if `matplotlib` is installed in Python.

- Enabling the toggle probes `python3` for `matplotlib` and reports whether PNG output is available
- Includes Klipper patch `14_resonance_tester_debug_shapers.patch` so `debug: 1` no longer triggers a `TypeError` shutdown during `TEST_RESONANCES`
- Configure under **Settings → Tweaks → Input Shaper Graphs** (`disabled` by default). Blocked while a print is active.

## How to Configure

1. Open the printer's web interface (Fluidd or Mainsail)
2. Navigate to **Firmware Config** in the menu
3. Go to **Settings → Tweaks**
4. Select the desired option for each tweak
5. Confirm the warning dialog if prompted
6. Klipper will automatically restart to apply changes

Changes take effect immediately after Klipper restarts (no reboot required).

## Technical Details

These tweaks work by adding, updating, or removing configuration files in `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` - Klipper lifecycle hooks enable/disable setting (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - Print-by-Object Safe Pause override symlink (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, absent for the 2 mm default)
- `klipper/smart_flow_calibration.cfg` and `klipper/smart_flow_save_variables.cfg` - Smart Flow Calibration macros and guarded `[save_variables]` symlink
- `klipper/fast_nozzle_cooldown.cfg` - enables fan assist for `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` and `klipper/purifier_exhaust_min_*.cfg` - Exhaust fan lock and minimum speed overrides
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - Optional Klipper tweaks
- `klipper/tmc_autotune.cfg` - TMC AutoTune SpreadCycle parameters
- `klipper/tmc_current.cfg` - Reduced current settings
- `klipper/10_max_speed.cfg` - Max Speed motion limits and tool change speeds (either tier installs to this one file)
- `klipper/r3men_bed.cfg` - R3men graphite bed heater and Z-axis settings
- `moonraker/object_processing.cfg` - Moonraker object processing settings
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - print start steps that are turned off

These files are automatically included by the main printer configuration if present. Manual changes can be overwritten by the Firmware Configuration interface.

The R3men thermistor definition is provided separately by the firmware and included in Klipper's configuration.
