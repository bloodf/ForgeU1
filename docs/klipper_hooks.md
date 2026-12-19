---
title: Klipper Print Hooks
---

# Klipper Print Hooks

The extended firmware patches `fluidd.cfg` to add a hook system for `PRINT_START`, `PRINT_END`, and `CANCEL_PRINT`. Features and custom macros can react to print lifecycle events without modifying any stock macro.

## How It Works

At the end of `PRINT_START`, in `PRINT_END`, and in `CANCEL_PRINT`, the patched macro calls `RUN_PRINT_HOOKS` (provided by `klippy/extras/print_hooks.py`) when `print_hooks` is loaded. Each matching `gcode_macro` runs in isolation: a failing hook logs an error and emits a console message without aborting subsequent hooks, `TURN_OFF_HEATERS`, or `CANCEL_PRINT_BASE`.

| Event | Hook prefix | Called |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **after** the original |
| `PRINT_END` | `_PRINT_END_` | **before** the original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **after** `CANCEL_PRINT_BASE`, `M400`, and `TURN_OFF_HEATERS` |

`_PRINT_END_` runs before parking and turning off heaters so cleanup hooks can finish before shutdown. `_CANCEL_PRINT_` runs after `CANCEL_PRINT_BASE`, `M400`, and `TURN_OFF_HEATERS` so heaters are already off when cancel hooks execute.

The feature can be enabled or disabled in Firmware Config under **Tweaks > Klipper Lifecycle Hooks** (`[print_hooks] enabled` in `extended/klipper/01_print_hooks.cfg`).

## Registering a Hook

Create a `gcode_macro` with the matching prefix inside any `.cfg` file loaded by Klipper. Placing it in `extended/klipper/` is the recommended location.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

No existing macro needs to be modified. Hooks are discovered at runtime from the live config.

## Hook Ordering

Hooks are discovered through `printer.lookup_objects('gcode_macro')` and executed sorted alphabetically by macro name. If ordering between hooks matters, use a numeric prefix in the macro name (e.g. `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Passing Parameters

Hooks receive no parameters. If a hook needs slicer-supplied values (e.g. bed temperature), read them from `printer.configfile.settings` or via a shared `gcode_macro` variable.

## Example: Cavity LED

Turn the cavity LED on when a print starts and off when it ends or is cancelled.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
