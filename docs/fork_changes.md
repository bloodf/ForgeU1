---
title: Fork Changes
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Fork changes

`bloodf/SnapmakerU1-Extended-Firmware` is an unofficial fork of `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`. It packages stock Snapmaker U1 firmware `2.2.0.262` with a curated set of open upstream community pull requests. Report fork-specific issues to the fork repository rather than upstream.

## Fork identity and build configuration

- **Repository**: `bloodf/SnapmakerU1-Extended-Firmware` (notices in [README.md](../README.md), [RELEASE.md](../RELEASE.md), and [RELEASE.dev.md](../RELEASE.dev.md)).
- **Stock baseline**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configured in [vars.mk](../vars.mk)).
- **Version tag codename**: Workflow builds invoke [`scripts/next_version.sh`](../scripts/next_version.sh) with codename `bloodf`, producing release tags starting at `v2.2.0-bloodf-1` (and `v2.2.0-bloodf-develop-<sha>` for rolling builds, `v2.2.0-bloodf-pr<num>` for pull requests).
- **OTA updates disabled**: `FIRMWARE_UPGRADE_URL` is unset in fork builds, so `/etc/FIRMWARE_UPGRADE_URL` is omitted from the image and the firmware-upgrade check stays disabled. Install and update fork images via USB Local Update as described in [Installation Guide](install.md).
- **Cloudflare Pages guard**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) is restricted to `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` so fork pushes do not run upstream docs deployments.
- **Upstream sync model**: Upstream changes are integrated via `git merge upstream/develop`, keeping fork identity files and carried PR branches layered on top of upstream commits.

## Integrated upstream pull requests

The table below lists the upstream pull requests integrated into fork `develop`. All Klipper, `fluidd.cfg`, and Moonraker patches were dry-run verified against stock `2.2.0` sources; full firmware image builds run in GitHub Actions and on-printer testing remains required before daily-driver use.

| PR | Scope / Title | Integration notes | Status |
|---|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | Removes stray `__pycache__` directories from overlay `root/` trees before copying in [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). | Integrated |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | Adds `03-moonraker-subscription-retry.patch` in `64-app-openrfid` so OpenRFID retries Moonraker subscription on startup. | Integrated |
| `#827` | `Remote screen: proxy /screen/stream` | Adds an nginx proxy location for `/screen/stream` in `61-app-remote-screen` (see [Remote Screen Access](remote_screen.md)). | Integrated |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Updates `topbar.js` in `02-firmware-config` to compare hostnames without ports and open `/firmware-config/` in a new tab. | Integrated |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Runs Firmware Config read commands concurrently in `firmware-config.py` with unit tests. | Integrated |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Keeps action confirmations intact during refresh, times out stalled reads, and waits for settings refresh after save in `index.html`. | Integrated |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Drops `exhaust_fan` / `exhaust_fan_id` from both `printer.cfg` and `printer_v2.cfg` (`gd32h757`) in `41-feature-generic-purifier`, with unit tests. | Integrated (extended to `printer_v2.cfg`) |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | Adds `09_pctg_allowed_on_02_nozzle.patch` in `11-patch-klipper`. | Integrated |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | Adds `10_exclude_object_manual_move.patch` in `11-patch-klipper` to handle manual moves when resuming after a skipped object. | Integrated |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Expires stale local card cache entries in `38-feature-spoollink` `spoollink.py` after 14 days (see [Spoolman Integration](spoolman.md)). | Integrated |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Improves HTTP error handling (`resp.text` property fixes) and channel recovery on Spoolman reconnect in `38-feature-spoollink`. | Integrated |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Mirrors loaded spool slots to Spoolman location fields via `38-feature-spoollink` and Firmware Config (replaces location on load; clears only `<printer> T<n>` on unload). | Integrated |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | **Cherry-pick only**: carries OpenRFID subtype codes 9–18 and unknown-subtype fallback (`01-snapmaker-subtype-codes-9-18-and-unknown-subtype-fallback.patch`), extended with `2.2.0` `Gradient` (`19`). | Integrated (cherry-pick) |
| `#942` | `Add configurable RFID holder mapping` | Adds physical holder mapping, swap preview locking, and restart-failure reporting across `13-patch-rfid`, `64-app-openrfid`, and `02-firmware-config`. | Integrated |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | Adds `09_park_detector_settle.patch` in `11-patch-klipper` so Klipper waits for park detector settling during tool changes. | Integrated |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | Adds `09_fan_gcode_sync.patch` in `11-patch-klipper` to sync `M106`/`M107` with motion and retain unscaled speed across tool changes. | Integrated |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | Adds `09_nozzle_diameter_per_tool.patch` in `11-patch-klipper`. | Integrated |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Confirmed bug still present in stock `2.2.0` `purifier.py`; moved patch to `11-patch-klipper/patches/home/lava/klipper/11_purifier_startup_detection.patch`. | Integrated (moved to `11-patch-klipper`) |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | **Moonraker patch only**: carries `01_fix_unescaped_quotes.patch` in `12-patch-moonraker`; excludes the Klipper `toolchange_guard.cfg` change. | Integrated (partial) |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Adds `02-metadata-thumbnail-subdir-path.patch` in `12-patch-moonraker` and refreshes `overlays/mods/afc/02-patch-moonraker/patches/home/lava/moonraker/02-metadata-thumbnail-fix.patch` for `extended-afc`. | Integrated (with AFC patch refresh) |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | Adds `03-metadata-thumbnail-subdir-path-cura.patch` in `12-patch-moonraker`. | Integrated |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Adds `pubkey_only` SSH mode and persistent authorized keys under `/oem/printer_data/dropbear/` (outside Moonraker config root) in `30-feature-ssh` and Firmware Config (see [SSH Access](ssh_access.md)). | Integrated |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Manually rebased onto `libv4l2-imposter.so` context in `60-app-camera` `20-camera-selection.sh` so `lmd` falls back to `snapmaker` when `[camera] internal` is unknown. | Integrated (rebased) |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | Adds `14-patch-gui-screen` (`libgui-screen-fix.so`) to redirect `/usr/bin/gui` DRM blanking writes to `/sys/class/backlight/backlight/bl_power` and disable DRM connector polling. | Integrated |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Adds `70-app-fluidd-camera-mods` with configurable zoom/pan and status overlay scripts in Fluidd (see [Camera Support](camera_support.md)). | Integrated |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Refuses enabling `afc-lite` alongside the full `afc` mod in Firmware Config (see [Building from Source](development.md)). | Integrated |
| `#1010` | `Update multiACE to v2.01` | Updates `multiace` package version to `v2.01` in `overlays/mods/multiace/70-app-multiace` (see [multiACE](multiace.md)). | Integrated |
| `#763` | `Park safely when pausing a print-by-object job` | Re-ported `14-patch-pbo-safe-pause` to stock `2.2.0` `fluidd.cfg` (preserving the `params.WRAPHEAD` branch) to clear taller finished objects in `INNER_PAUSE` and pass `XY_FIRST=1` in `INNER_RESUME`. | Integrated (re-ported to `2.2.0`) |

## Upstream-targeted fixes (`wave-3`)

These branches are based directly on `upstream/develop` (`7a94b56a`) and integrated into fork `develop`:

| Issue / Branch | Summary | Integration notes |
|---|---|---|
| `chore/helixscreen-1.1.4` | Update bundled HelixScreen from `1.1.3` to `1.1.4` | Verified archive SHA-256 and layout in `69-app-helixscreen` `extended-pkg/helixscreen` (related to `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Raise OctoEverywhere cgroup limit to `128M` and supervise with `fake-service --retry 5` | Guards log rotation, drops broken `-u lava` match filter in `S99cloud`, and fixes `$DIR`/`$STATE_DIR` handling in `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Support `enable-ssh.txt` and `enable-ssh.txt.txt` USB trigger in `S49extended-config` | Re-enables `[remote_access] ssh = true` before `S50dropbear` starts and documents recovery behavior in [Firmware Configuration](firmware_config.md) and [SSH Access](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Add `POST /server/spoollink/assign` (`server.spoollink.assign`) and Klipper `status: "clear"` | Bypasses the G-code queue from Filament Manager (falls back to `SET_SPOOL_ID` only on `-32601`). Does not run `FLOW_RESET_K` on clear. |

Held back: `#897` (`fix/spoollink-empty-variant-897`) is not integrated because SpoolLink currently creates the `variant` extra field with `default_value: '""'`, which causes Spoolman's create form to submit `'""'` even when left blank and would drop Snapmaker's `Basic` fallback for form-created filaments.

## Known `2.2.0` upstream issues

- **HelixScreen connection loss (`#1012`, `#1021`)**: Open upstream issues report HelixScreen losing links (`disconnected`) or failing to connect and update on `2.2.0` rolling builds (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). See [HelixScreen](helixscreen.md) before enabling `gui: helixscreen`.
- **Intermittent network drops (`#973` reports)**: Multiple users reported Wi-Fi/network disconnects every 2–3 minutes and ping spikes over `3000 ms` on `2.2.0.262` builds, while other users reported normal connectivity. Verify link stability on the target printer before long prints.
- **TMC tweaks vs. motor vibration compensation (untested)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` and `tmc_current.cfg`) overrides TMC2240/TMC2209 driver parameters on TMC-equipped mainboards (hidden on `gd32h757` mainboards; see [Klipper Tweaks](tweaks.md) and [Printer Versions](design/printer_versions.md)). Interaction between those overrides and `2.2.0` motor vibration compensation has not been verified on hardware.
- **Clumping detection with `[camera] internal: paxx12` (untested)**: When `[camera] internal` is `paxx12`, `60-app-camera` launches `lmd` with `libv4l2-imposter.so` (`1920x1080` NV12 via `/tmp/capture-mipi-raw.sock` and `/dev/video11`). Stock `2.2.0` clumping detection has not been verified under the `paxx12` camera imposter service.

## Printer-safety verification checklist

Complete these checks on a test printer before using a fork build as a daily driver.

### MCU flashing

- Confirm the target profile builds cleanly with no patch fuzz or rejects (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`, plus any mod profile).
- Keep a known-good stock or previous `.bin` image on a FAT32 USB drive for recovery.
- After USB Local Update, verify `mcu0` and all connected toolhead MCUs (`head0`–`head3`) report expected versions and Klipper reaches `ready` without boot-time `check-restore` failures.

### Motion

- Verify `G28` homing and all four toolhead dock/undock transitions, checking for false park-detector faults (`#938`).
- Run a skipped-object pause/resume test (`#869`) and a print-by-object pause/resume clearance test with a tall object already printed (`#763`).
- On TMC mainboards, if enabling `tmc_autotune.cfg` or `tmc_current.cfg`, test short prints for skipped steps, layer shifts, and abnormal motor noise or heating against `2.2.0` vibration compensation. Confirm `gd32h757` mainboards do not load TMC configs.

### Thermal and fans

- Verify bed and hotend temperatures read accurately at ambient and setpoint, and confirm `Heated Bed Type` (`Stock` vs. `R3men Graphite Bed`) matches the installed hardware.
- Verify part cooling fan speed transitions and `M106`/`M107` timing across tool changes (`#787`).
- Verify `[fan_generic exhaust_fan]` and `[fan_generic circulation_fan]` (`#963`) and Top Cover presence detection across Klipper restarts (`#989`).

### Print-start gating

- Upload G-code files in subdirectories (including files with quotes in slicer filament metadata and UFP thumbnails) and verify thumbnails and print-start parameters parse cleanly (`#750`, `#960`, `#971`).
- Verify mixed-nozzle checks (`#929`) and `0.2 mm` PCTG allowance (`#930`) against expected tool mappings.
- Confirm `afc-lite` and the full `afc` mod cannot be enabled together (`#962`) and verify [Klipper Print Hooks](klipper_hooks.md) fire on `PRINT_START`, `PRINT_END`, and `CANCEL_PRINT`.

### SSH lockout

- Verify existing root SSH login works and public keys are stored persistently before switching to `pubkey_only` mode (`#937`).
- Test key-based login in a new terminal session before closing an active root session.
- Confirm [Firmware Configuration](firmware_config.md) remains reachable over HTTP in case `Reset Extended to Defaults` is needed.

### Display

- Let the stock touchscreen enter sleep and wake across multiple cycles to confirm the physical LCD recovers without black-screen DRM/IOMMU errors (`#896`).
- Verify [Remote Screen Access](remote_screen.md) (`/screen/stream`, `#827`) displays and updates frames while the physical backlight is on and off.
- If testing HelixScreen, monitor Moonraker and Klipper link status across restarts and idle periods (`#1012`, `#1021`), and keep `[camera] internal` set to `paxx12` or `snapmaker` so `lmd` starts.

### Filament identity

- Verify all four feeder slots detect stock Snapmaker tags and OpenRFID tags after boot and Klipper restart (`#1025`), and check physical holder ordering and swap behavior (`#942`).
- Verify Snapmaker subtype decoding (`#999` codes 9–18, `Gradient` = 19, and unknown-subtype fallback to `Basic`).
- If using Spoolman, verify 14-day card cache expiration (`#1013`), recovery after a Spoolman restart (`#748`), and loaded-spool location mirroring (`#987`).
