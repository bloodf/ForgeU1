# 41-feature-generic-purifier

Moves the purifier's exhaust and inner (circulation) fans off their hand-rolled
PWM/tachometer plumbing in `klippy/extras/purifier.py` and onto stock Klipper
`[fan_generic]` objects — `exhaust_fan` and `circulation_fan` — so they show up
like any other fan (`SET_FAN_SPEED FAN=exhaust_fan`, `printer.fan_generic
circulation_fan` in the object query API, Fluidd/Mainsail fan panels, etc.)
instead of being opaque to everything except the purifier's own
`SET_PURIFIER`/webhook API.

## How purifier presence is detected

Unrelated to the fan change, and left untouched here: `[purifier]` reads an ADC
pin (`power_det_pin`, `PA7` on U1) that senses a voltage divider on the
purifier's connector. When a purifier is plugged in the sensed value drops
below `power_det_threshold` (`0.88`, in the `0..1` ADC-fraction units Klipper
uses); when unplugged it floats/reads high. The raw ADC callback
(`_adc_callback`) requires `power_det_debounce_threshold` (default `3`)
consecutive samples to agree before flipping `self._power_detected`, to ignore
noise. Losing presence forces both fans off and resets the chamber mode to
`MODE_IDLE`; every speed-setting entry point (`SET_PURIFIER`, `SET_PURIFIER_MODE`,
the `control/purifier` webhook) rejects a nonzero speed while
`_power_detected` is `False`.

## What changed

- `patches/home/lava/origin_printer_data/config/01-purifier-fan-generic.patch` (`printer.cfg`):
  - Splits the pin/PWM config out of `[purifier]` into `[fan_generic exhaust_fan]`
    and `[fan_generic circulation_fan]`.
  - `[purifier]` now only references them by name: `exhaust_fan_name: exhaust_fan`,
    `inner_fan_name: circulation_fan`. The `power_enable_pin`/`power_det_pin`/
    `external_temp_sensor`/chamber-mode config is unchanged.
- `patches/home/lava/origin_printer_data/config/01-purifier-fan-generic-printer-v2.patch` (`printer_v2.cfg`):
  - The same change for mainboards with the `gd32h757` chip, with their pins. Without it
    Klipper doesn't start there, because `purifier.py` requires both fan names.
- `patches/home/lava/klipper/01-purifier-fan-generic.patch` (`purifier.py`):
  - Removes the `PurifierFan`/`PurifierFanTachometer` classes (their PWM pin
    setup, kick-start, and tachometer handling are exactly what `fan_generic`'s
    underlying `fan.Fan` already does).
  - `Purifier.__init__` now does
    `self.printer.load_object(config, 'fan_generic ' + name)` for
    `exhaust_fan_name`/`inner_fan_name` instead of building a `PurifierFan`
    from raw pins. Both keys are required (`config.get(...)` with no
    default) — a `[purifier]` section without both is a config error, since
    the U1's purifier always has both fans.
  - All internal speed/status access goes through the looked-up object's
    `.fan` attribute (`fan_generic`'s `fan.Fan` instance): `.fan.set_speed(...)`,
    `.fan.get_mcu()`, `.fan.last_fan_value`, `.fan.max_power`. `.get_status()`
    is unchanged since `PrinterFanGeneric.get_status()` already returns the
    same `{'speed', 'rpm'}` shape the old `PurifierFan.get_status()` did.
  - `PrinterFanGeneric.cmd_SET_FAN_SPEED()`, its `control/generic_fan`
    webhook, and the `M106`/`M107` fan-id mapping in `extras/fan.py` all
    drive a fan through `fan.set_speed_from_command()` — a second write path
    `set_exhaust_fan_speed()`/`set_inner_fan_speed()` (and everything they
    gate: `power_enable_pin`, presence detection, the delay-off timers)
    can't see. A new `PurifierFanRouter` wraps the `fan.Fan` instance each
    `[fan_generic]` object holds and overrides only `set_speed_from_command()`
    — delegating everything else through `__getattr__` — so every one of
    those entry points lands in `Purifier.set_exhaust_fan_speed()`/
    `set_inner_fan_speed()` alongside `SET_PURIFIER`. `Purifier` itself calls
    the real fan's `set_speed()` directly, which the router doesn't
    intercept, so there's no recursion. `Purifier.__init__` swaps each
    `[fan_generic]` object's `.fan` attribute for the router once, right
    after registering its own event handlers.
  - Since every write now goes through one place, the `_exhaust_fan_state`/
    `_inner_fan_state` bookkeeping `set_exhaust_fan_delay_turn_off()` and the
    filter work-time accrual used to depend on is gone — they read the fans'
    live `.fan.last_fan_value` instead, which can no longer disagree with
    reality.

Behavior (delay-off timers, dynamic exhaust-fan speed ramping, RPM fault
detection, `SET_PURIFIER`/`SET_PURIFIER_MODE`/`GET_PURIFIER`, the
`control/purifier` webhook) is unchanged — only how the fans are configured
and addressed changes.

## Why the `M106` mapping for the exhaust fan was removed (#706)

Patch 01 also gave the exhaust fan a raw `M106` fan number
(`exhaust_fan: exhaust_fan` / `exhaust_fan_id: 3` in `[fan]`), so it could
be addressed like any other fan. That turned out to change the meaning of a
G-code command the slicer already emits: Snapmaker Orca appends
`M106 P3 S178` (exhaust fan, 70%) right after `PRINT_END`. On stock that
command is ignored — the stock `[fan]` defines no `exhaust_fan_id`, so
Klipper only answers "M106: Unsupported fan ID: 3". With the mapping, the
trailing `M106 P3 S178` switched the exhaust fan on at 70% the moment the
print ended and cancelled its switch-off timer, while the circulation fan
was still on its 10-minute post-print filtration run — venting fumes
before they were fully filtered.

Patch 02
(`patches/home/lava/origin_printer_data/config/02-remove-exhaust-fan-m106-mapping.patch`)
removes those two lines, restoring the stock behaviour: `M106 P3` is
ignored again, and the exhaust fan is driven only by the purifier's own
controls (`SET_PURIFIER` / `SET_PURIFIER_MODE` / `SET_FAN_SPEED
FAN=exhaust_fan`). Nothing else changes: both `[fan_generic]` sections,
the `PurifierFanRouter`, the fan panels, and all purifier mode/delay-off
behaviour are untouched, and `M106 P2` (cavity/aux fan) still works as
before.

`02-remove-exhaust-fan-m106-mapping-printer-v2.patch` does the same for
`printer_v2.cfg`.

## Exhaust fan controls (#851, #895)

`patches/home/lava/klipper/02-purifier-exhaust-controls.patch` adds two
options to `[purifier]`. The defaults keep the stock behaviour. Firmware Config
sets them under Print Preferences.

- `exhaust_manual_lock` (default `False`): a speed set by hand while a chamber
  mode is active, including 0, stays until the mode returns to idle, the print
  stops or `SET_PURIFIER EXHAUST_LOCK=0` runs. By hand means `SET_PURIFIER`,
  `SET_FAN_SPEED` and the `control/purifier` and `control/generic_fan` webhooks.
  A speed set in idle mode is not locked, so it can't carry over into the next
  print. In cool chamber mode the fan no longer speeds up while locked, but the
  high temperature alarm still pauses the print.
- `exhaust_min_speed` (default `0.0`, range `0.0` to `1.0`): the speed kept in
  the preheat and hot chamber modes, where stock turns the fan off.

`patches/home/lava/origin_printer_data/config/03-purifier-startup-timeout.patch`
and `03-purifier-startup-timeout-printer-v2.patch` set
`power_det_startup_timeout: 3.0`, the default, so that it is easy to find and
change (#989, by @Xoma163). They are here and not in `11-patch-klipper` because
they need the `[purifier]` lines left by patch 01.

`test/test_exhaust_controls.py` and `test/test_exhaust_fan_706.py` need stock
files, so pass `--stock <dir>` with the directory that holds `rootfs.original`.

## Provenance

This is the complete implementation from [justinh-rahb/u1-klipper PR #6](https://github.com/justinh-rahb/u1-klipper/pull/6), adapted to the Extended Firmware overlay layout and verified against the stock U1 1.6.0 root filesystem used by PAXX PR #663. It supersedes the incomplete/incorrectly laid-out implementation in PAXX PR #670.
