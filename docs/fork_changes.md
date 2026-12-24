---
title: Fork Changes
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Fork changes

[ForgeU1](https://github.com/bloodf/ForgeU1) is a `GPL-3.0-or-later` fork of [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). It combines stock Snapmaker U1 firmware `2.2.0.262` with community patches and backports from `Snapmaker/u1-klipper` and `Snapmaker/u1-moonraker`. ForgeU1 is not affiliated with Snapmaker.

## Fork identity and build configuration

- **Repository**: `bloodf/ForgeU1` (renamed from `bloodf/SnapmakerU1-Extended-Firmware`; notices in [README.md](../README.md), [RELEASE.md](../RELEASE.md), and [RELEASE.dev.md](../RELEASE.dev.md)).
- **Stock baseline**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configured in [vars.mk](../vars.mk)).
- **Version scheme**: Releases follow Semantic Versioning (`vMAJOR.MINOR.PATCH`, starting at `v1.0.0`, default in `FORGEU1_VERSION` in [vars.mk](../vars.mk)) via [`scripts/next_version.sh`](../scripts/next_version.sh) and [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), ignoring legacy upstream `*-paxx12-*` tags. Manual rolling previews use `v<next>-develop-<sha>`, and pull requests use `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` keeps `"fork": "bloodf"` and `"codename": "bloodf"` for `u1control` compatibility.
- **OTA updates**: Every build embeds `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` in [vars.mk](../vars.mk)) into `/etc/FIRMWARE_SOURCE_URL` and refuses upstream `paxx12` upgrade mirrors at build time and boot. Existing printers flashed with `bloodf/SnapmakerU1-Extended-Firmware` remain allowed to download `bloodf/ForgeU1` release assets. **Firmware Upgrade Channel** in Firmware Config defaults to `auto` (`stable` on release builds, `rolling` on rolling builds), supports `testing` and `none`, verifies repository prefix, build profile, size, and SHA-256 checksum before flashing, and uses `/usr/local/bin/curl` with HTTPS-only redirects. USB Local Update in [Installation Guide](install.md) remains available.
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
| `#1043` | `Add a skew correction guide for extended/klipper/` | Adds `docs/skew_correction.md`, links it in `docs/index.md`, and registers `skew_correction` in `build_docs_bundle.py` and `web/src/lib/docs.ts`. | Integrated |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Derives a stable non-zero 32-bit `SKU` from `card_uid` in `filament_protocol_ndef.py` and `14-derive-sku-from-card-uid-on-filament-detect-set.patch` so OpenSpool swaps are not dropped by `print_task_config`. | Integrated |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | Carries `07-runtime-keep-read-request-during-export.patch` in `64-app-openrfid` to clear `read_retries_left[i]` before `_notify_exporters()`. | Integrated |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | Carries `08-openspool-numeric-alpha.patch` in `64-app-openrfid`, rebased onto gradient patch `05`. | Integrated |

## Upstream-targeted fixes (`wave-3`)

These branches are based directly on `upstream/develop` (`7a94b56a`) and integrated into fork `develop`:

| Issue / Branch | Summary | Integration notes |
|---|---|---|
| `chore/helixscreen-1.1.4` | Update bundled HelixScreen from `1.1.3` to `1.1.4` | Verified archive SHA-256 and layout in `69-app-helixscreen` `extended-pkg/helixscreen` (related to `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Raise OctoEverywhere cgroup limit to `128M` and supervise with `fake-service --retry 5` | Guards log rotation, drops broken `-u lava` match filter in `S99cloud`, and fixes `$DIR`/`$STATE_DIR` handling in `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Support `enable-ssh.txt` and `enable-ssh.txt.txt` USB trigger in `S49extended-config` | Re-enables `[remote_access] ssh = true` before `S50dropbear` starts and documents recovery behavior in [Firmware Configuration](firmware_config.md) and [SSH Access](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Add `POST /server/spoollink/assign` (`server.spoollink.assign`) and Klipper `status: "clear"` | Bypasses the G-code queue from Filament Manager (falls back to `SET_SPOOL_ID` only on `-32601`). Does not run `FLOW_RESET_K` on clear. |

Resolved in `wave-4`: SpoolLink now supports sentinel values `-` and `none` in Spoolman's `variant` field to mean an explicit empty subtype while preserving the Snapmaker `Basic` fallback when the form leaves `variant` blank or `'""'`.

## Wave 4 hardening, fixes, and Firmware Config toggles

Wave 4 integrates six parallel tracks on top of `develop` (`c3b01c94`):

- **`wave4/firmware-config`**: rewrote `extended-config.py` section scanning with `RawConfigParser(strict=False)`, file locking, and atomic temp-file replacement; added same-origin CSRF checks (`Host` via `$http_host`), child cgroup escape (`ext/actions`), disconnect drain, action serialization lock (`409`), `re.fullmatch`, `optional: true` inputs, `block_while_printing` active-print guard (forwarding auth), and safe `.tar.gz` config backup and restore; guarded `S49extended-config` against read-only USB reboot loops; cleaned v1 tweak files on `gd32h757` in `S99firmware-config`; added `extended2.cfg` comments for new keys.
- **`wave4/runtime-diag`**: moved `fake-service` to `03-extended-runtime` with `--max-retry` exponential backoff and 60 s stability reset; added `service_supervisor_enabled()` supervision for `S99vpn`, `S99cloud`, `S99fb-http`, and `S99prometheus-klipper-exporter` (plus `S99cloud` exit wait and `octoeverywhered` redundant-write guard); added `extended-diag` redacted diagnostics tarball and memory/cgroup status panel; made `extended-pkg` atomic with curl timeouts and preserved `PKG_CLEAN_PATHS` on `download` (per-version OctoEverywhere venv); hardened `wlan-powersave-disable` (`set -u`), `S50dropbear` (reject symlinked key store, `chown -h`), and `restore-mac` (`|| true`); prevented `61_settings_monitoring.yaml` from commenting out all of `[monitoring]`.
- **`wave4/moonraker-ota-camera`**: fixed Moonraker's `notify_klippy_ready` / `_klippy_started` race (`03-fix-klippy-ready-state.patch`); fixed subfolder thumbnail lookups (`04-fix-list-thumbs-relpath.patch`) and `mods/afc` per-subdirectory thumbnail mirroring; guarded `os.remove(tmp_file)` and added `fork-firmware-upgrade.py` (GitHub Releases OTA with SHA-256 verification); fixed `camera-internal` `S90lmd` lifecycle, added stream mode and control links, validated hex colors in `camera-overlay.js`, and guarded `wpa_supplicant` restart in `30-helixscreen.sh`.
- **`wave4/spoollink-rfid-ui`**: capped SpoolLink colors at 5, passed tag `SKU` instead of `0`, serialized location mirroring with reconnect replay and per-channel locks, made `spool_id` handling strict, made `component_init` non-blocking, reduced startup console noise, and implemented `#897` sentinel variant handling; added duplicate-UID guard (`#694`), extended gradient/alpha color parsing (`#818`), and spool-ID drop diagnostics (`#1003`); preserved `CARD_UID` on empty `filament_detect/set` (`#847`); carried OpenRFID PR `#45` Unix socket exporter with `socket`/`http` transport toggle, supervision, and `INFO` log level; sanitized G-code arguments in Filament Manager (`script.js`), subscribed to `notify_spoolman_status_changed`, and paused hidden-tab polling.
- **`wave4/klipper-safety`**: made Print-by-Object Safe Pause configurable via `_PBO_SAFE_PAUSE_CONFIG` (`2 mm`, `5 mm`, disabled) and reset `max_printed_z` in `PRINT_START` with monotonic updates; added error-isolated `print_hooks.py` (`RUN_PRINT_HOOKS`) and moved `_CANCEL_PRINT_` after `TURN_OFF_HEATERS`; removed dead `driver_PWM_*` and `driver_SE*` lines from `tmc_autotune.cfg` and added vibration-compensation recalibration notices and `block_while_printing: true`.
- **`wave4/ci-build`**: fixed `Makefile` changelog tag matching (`--match 'v[0-9]*'`, `--first-parent`, drop `@`), added commit-log fallback for fork rolling notes, ignored `docs/**` on rolling builds, fixed immutable CI cache keys, hardened `pull_request_comment.yaml` to resolve PRs via `head_sha`, expanded `pull_request.yaml` unit tests, added fail-fast output check and unconditional `/cache` and `.omc`/`.DS_Store` cleanup in `create_firmware.sh`, pinned `AFC-Klipper-Add-On` to `9d18ca2b17d2ec36f10be54f2382569df551c6ba`, added `scripts/check_patches.sh` and `upstream_sync_check.yaml`, fixed three `scripts/dev/` scripts, and updated `docs/development.md`.

### New Firmware Config pages and toggles

| Section | Key / ID | Control | Default |
|---|---|---|---|
| Web | `protect_active_print` | Protect Active Prints (`true` / `false`) | `true` |
| Web | `config_restore` | Extended Config Restore (`true` / `false`) | `true` |
| Recovery (Action) | `export-extended-config` | Export Extended Config Backup (`tar -czhf`) | — |
| Camera | `camera-internal-stream-mode` | Internal Camera Stream Mode (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Camera (Links) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Services (Action) | `restart-cameras` | Restart Camera Streams | — |
| Integrations | `fork-firmware-upgrade` | Fork Firmware Updates (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Upgrades (Actions) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Check and install GitHub release update | — |
| Integrations | `spoolman_mirror_location` | Mirror Spoolman Location (now visible, optional `PRINTER_NAME`) | `disabled` |
| Integrations | `spoolman_duplicate_uid_guard` | Duplicate-UID Guard (`#694`) | `true` |
| Integrations | `spoolman_extended_colors` | Extended Color Metadata (`#818`) | `true` |
| Integrations | `spoolman_drop_logging` | Spool-ID Drop Diagnostics (`#1003`) | `false` |
| Snapmaker Components | `openrfid_transport` | OpenRFID Moonraker Transport (`socket` / `http`) | `socket` |
| Print Preferences | `pbo_safe_pause` | Print-by-Object Safe Pause (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Tweaks | `klipper_hooks` | Klipper Lifecycle Hooks (`enabled` / `disabled`) | `enabled` |
| Tweaks | `wlan_powersave_disable` | Disable Wi-Fi Power Save (`true` / `false`) | `true` |
| Monitoring & Debugging | `service_supervisor` | Service Auto-Restart Supervisor (`true` / `false`) | `true` |
| Monitoring & Debugging | `memory_status` | Extended Memory Status Panel (`true` / `false`) | `true` |

## Wave 7 `u1control` contracts, AI screen independence, and modular APIs

See [ForgeU1 APIs and contracts](u1_apis.md) for exact request/response schemas and Klipper status objects. All Wave 7 additions stay inside `04-modular-updates` paths (`U1_layer_*.tar.gz`).

## Backported fixes from Snapmaker `u1-klipper` and `u1-moonraker`

| Upstream PR | Patch | Summary |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Change `max(1.0, duty + 0.05)` to `min(1.0, duty + 0.05)` so phase 3 loading retries ramp `0.85` to `1.0` instead of jumping to `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Keep the G-code file's validated nozzle temperature in `FLOW_CALIBRATE` even if another speed field is rejected. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Report `max_z_velocity` and `max_z_accel` in `toolhead` status when defined on `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Lift in Z before the first XY travel after leaving a skipped object (stacked on `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Keep the measured flow factor when the same filament is fed back during a runout pause. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copy `result.get("print_stats", {})` with `dict(...)` so pause/cancel events fire with no WebSocket client connected. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Add the five missing `BaseSlicer` U1 parser stubs so non-Orca slicers (such as Cura) do not raise `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Add `X-Request-Id` to `Access-Control-Allow-Headers` in Moonraker CORS responses. |

Skipped from Snapmaker upstream: `u1-fluidd` (`1.36.2`, older than ForgeU1's `v1.39.0`), `u1-moonraker#12` (conflicts with `extended-afc` JSON-array `parse_filament_type`; `01_fix_unescaped_quotes.patch` already strips per-entry quotes in `klippy_apis.py`), `u1-moonraker#11` (`192.168.0.0/16` already in stock `2.2.0` `moonraker.conf`), `u1-klipper#19` and `u1-moonraker#16` (marked review-only), `u1-klipper#26` (198-file bulk PR), and `u1-klipper#16` (untested park retry with XY re-home).

- **C1–C4 and F1**: `X-Api-Key`/JWT/cookie/oneshot nginx `auth_request` against `GET /server/info`, complete `block_while_printing: true` across Klipper-restarting/rebooting settings and actions, extended `purifier.get_status()` (`exhaust_manual_lock`, `exhaust_manual_override`, `exhaust_min_speed`), `GET /server/spoollink/status`, and `GET /firmware-config/api/capabilities`.
- **F2–F10**: Structured RFID API (`/server/rfid/*` with NTAG213 read-only peek decoding), persistent print scheduler (`/server/print_schedule/*`), calibration summary & artifact API (`/server/calibration/*` plus opt-in `phase_stepping_unlocked` and `adaptive_pa_coil`), health telemetry (`/server/u1_health` and `u1_health:alert`), normalized camera controls (`/webcam/api/controls`, `/webcam2/api/controls`, consistent `03_usb_camera.cfg` sync), `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats`, clean-room `GET /server/print_preflight`, and screen-independent AI defect detection (`/server/ai_detection/*` + `25-ai-detection-guard.sh` + `17_defect_detection_webhooks_reply.patch`).
| Status | `memory` | Memory & Cgroups panel (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Troubleshooting (Action) | `collect-extended-diag` | Collect Extended Diagnostics (redacted tarball) | — |

Integration adjustments:
- Removed `auth_request /firmware-config/auth_check;` from `68-app-filament-ui/root/etc/nginx/fluidd.d/filament.conf` because static page loads do not send a Bearer token and would return `401` when `force_logins` is enabled; Filament Manager data continues to use the authenticated Moonraker WebSocket.
- Updated `overlays/mods/paxx12/60-camera-ai-mpp/patches/03-camera-settings-stop-rknn.patch` to match the updated `S90lmd` lines in `15_settings_camera.yaml`.

## Wave 5 application updates and release readiness

Updated bundled applications and closed remaining non-blocking P2 review items on `develop`:

| Component | Previous | Updated | Notes |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` accepts Fluidd `v1.39.0`'s root-only navigation `allowlist` (fails if neither `denylist` nor root-only `allowlist` matches once). |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Hotfix pre-release from commit `ce7017c` (`test_multiace_config_sanitizer.sh` and [multiace.md](multiace.md) updated). |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Explicitly sets `GOTOOLCHAIN=auto` so `go.mod` (`go 1.25`) fetches `go 1.25.0` cleanly regardless of host `GOTOOLCHAIN` defaults. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Updated `panda_breath.py` for `v1.0.3`/`v1.0.4` compatibility. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | Docs-only PR `#992` (coding standards). |

Note on `rsync`: Wave 5 left `01-system-utils` at the prebuilt CentOS 8 `3.2.7` binary; Wave 6 replaces it with an OpenSSL 3 source build (`#970`, `#632`).

Hardening and release workflow updates:
- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml): triggers on Semantic Versioning tags (`vX.Y.Z` and `vX.Y.Z-*`) or manual `workflow_dispatch`, builds and attaches all three profiles from `.github/rolling-profiles.txt` (`extended`, `extended-afc`, `extended-multiace`) plus modular layers and apps manifest, generates categorized release notes from [CHANGELOG.md](../CHANGELOG.md) (or git history) via `scripts/generate_changelog.py`, appends checksums for all assets, and publishes with `makeLatest: true` for final releases.
- `extended-config.py`: stores sibling advisory lockfiles as dotfiles (`.<name>.lock`) so they stay hidden in Fluidd.
- `extended-diag`: redacts `auth` keys in addition to `pass`/`token`/`key`/`secret`, and masks embedded `scheme://user:pass@host` credentials via `sed -E`.
- `S99cloud`: kills the `ext/octoeverywhere` cgroup via `cgroup.kill` (falling back to `start-stop-daemon -s KILL`) and waits 1 s if OctoEverywhere stays alive after the 10 s `TERM` wait.
- `01-check-ssh-config.patch`: refuses symlinked `$home/.ssh` directories before `chmod 700`.
- `overlays/mods/paxx12/60-camera-ai-mpp/patches/02-extended2-cfg-comment.patch`: refreshed against the current `extended2.cfg`.

Previously addressed upstream issues not listed separately in Wave 4/5 notes: `#981` (Firmware Config OOM mitigated via `#993` read pool, `64M` cgroup limit, and `fake-service`), `#883` (`02-subscription-cache-exclusions.patch` in `12-patch-moonraker`), `#835` (`#999` subtype codes and fallback), and `#792` (`02-per-slot-transmitter-drive.patch` and **RFID Reader Power (Slots 3 and 4)** toggle).

## Wave 6 upstream grabs, fixes, and Firmware Config toggles

Wave 6 merges six parallel tracks on top of `wave-5` (`dee93790`), plus a central integration commit adding `16_print_task_config_line_width_percent.patch` (`#824`), wiring the **Network** section in `05_settings.yaml`, and deduplicating `protect_active_print`:

- **`wave6/rsync-build-guards-docs`**: carries `#970` (`#632`, builds `rsync 3.2.7` from source against OpenSSL 3 with distinct cache path `rsync-src-3.2.7.tar.gz` and `--with-included-popt --with-included-zlib`), carries `#801` (`.gitattributes`, `check_shebangs.py` CRLF guard, atomic `cache_file.sh` with GNU/BSD `sha256sum`, `check_build_environment.sh`, `upfile.c` reserved/trailing metadata preservation, and `overlays/mods/afc/docs/canbus.md` LF normalization; keeps `#891` `20-camera-selection.sh`), adds `jq` to `.github/dev/Dockerfile`, and updates `docs/monitoring.md` (`#1011` AllMyPrinters) and `docs/install.md` (`#926` recovery files, `#877` Wi-Fi Maximum Compatibility).
- **`wave6/klipper-flow-purifier-tweaks`**: carries `#745` (`12_per_extruder_pa_lockout.patch`), `#824` (`13_flow_calibrator_line_width_percent.patch`, paired with `16_print_task_config_line_width_percent.patch` and Track 3's Moonraker patches), `#989` (`power_det_startup_timeout` config hunks in `41-feature-generic-purifier` for `printer.cfg` and `printer_v2.cfg`), `#851`/`#895` (`02-purifier-exhaust-controls.patch` with manual lock and heat-retention minimum speed toggles), `#708`/`#552` (optional Panda Breath cool-down wait and start G-code docs in `docs/panda_breath.md`), `#842`/`#766`/`#735`/`#913` Klipper tweaks (with `14_resonance_tester_debug_shapers.patch` fixing `TEST_RESONANCES` `TypeError` under `debug: 1`), and reworked `#906`/`#556` Smart Flow Calibration (`15_flow_calibrator_end_result.patch`, `20-smart-flow-vars.sh` guarding `[save_variables]` against active `multiACE`, `rename_existing` wrappers, `klipper_hooks`-independent checks, and `filament_spool_id` signature invalidation).
- **`wave6/moonraker-auth-power-camera`**: carries `#824` Moonraker metadata/klippy_apis patches (`05`, `06`) and refreshes both `overlays/mods/afc/02-patch-moonraker` patches; adds `#975` (`07-mdns-hostname-alias.patch` advertising `<mdns_hostname>.local` as `_http._tcp`); adds `#783` (`17-feature-sudo-shim` from Desterly's hardened `03b4a132` with `lstat` root-owned `/run/host-power-actions.enabled` gate, `S50host-power-actions`, and `08-guard-power-during-print.patch` returning HTTP `409` while printing/paused); carries `#752` (removes OctoEverywhere vs. Web Authentication mutual exclusion and fetches API key over `moonraker.sock` with 60 s retry); adds `#653` opt-in camera auth (`protect_cameras`, `webcam-auth.conf`, `S49nginx_conf` injection, `topbar.js` `moonraker_token` cookie sync; RTSP `:8554`/`:8555` stays open).
- **`wave6/spoollink-rfid-openrfid`**: fixes `#617` `SET_SPOOL_ID` collision on `extended-afc` by splitting `klipper_set_spool_id.cfg` and linking it only when `AFC_utils.py` is absent; ports `#999` `7923a589` (`#902` `_refresh_cache` with `resp.text` fix), `.strip()` on material/vendor (`#617`), `#366` `keep_tag_subtype`, `#617` `fluidd_assign`, and `#703` `SPOOLMAN_CORS_ORIGIN` docs; carries `#818` OpenSpool `color_type` gradient `MULTI_MODE` across all four OpenRFID templates (`05-openspool-gradient-color-mode.patch` reading `additional_color_hexes` too) and changes `spoollink.py` `MULTI_MODES["longitudinal"]` from `2` to `0`; adds `#762` `06-bambu-support-material-mapping.patch`; unifies `#999` `603dfcca` (explicit `clear` on official slots), `1b0c3855` (`clear_if_empty` stale-spool clearing gated by `rfid_clear_stale`), and `#1030` OpenSpool NTAG215/216 tag writer (`12-add-ntag-raw-tag-access.patch`, gated by `rfid_tag_writer`).
- **`wave6/system-hostname-mcu-vpn`**: carries `#979` as `44-feature-device-hostname` (renamed from `43-` to avoid prefix clash with `43-feature-gui-i18n`, defaulting to `Stock (U1)` with no watcher running); carries `#1024` as `45-feature-skip-current-mcu` (gated in `systemUpgrade.sh` by pure `awk` on `[components] skip_current_mcu_flash`); adds `#517` optional Tailscale `--login-server` input (Headscale) in `16_settings_vpn.yaml`; adds `#1031`-style `/mnt/udisk/enable-ssh-log.txt` diagnostic logging in `S49extended-config` without unmounting the drive.
- **`wave6/touchscreen-i18n-1007`**: carries `#1007`/`#917` as `43-feature-gui-i18n` (`pl-PL`, `it-IT`, `pt-PT`, stock `gui` untouched) with `block_while_printing: true` and literal `grep -Fq` mount matching in `35-gui-i18n.sh`.

### New Wave 6 Firmware Config settings

| Section | Key / ID | Control | Default |
|---|---|---|---|
| Web | `host_power_actions` | Host Reboot and Shutdown from Fluidd (`true` / `false`) | `true` |
| Remote Access | `protect_cameras` | Protect Camera Streams (`true` / `false`) | `false` |
| Remote Access | `vpn_login_server` | Optional Tailscale Control Server URL (`LOGIN_SERVER`) | — |
| Network | `hostname_mode` / `hostname` | Hostname (`stock` / `auto` / `override`) | `stock` |
| Network | `mdns_hostname_alias` | mDNS Hostname Alias (`true` / `false`) | `true` |
| Filament Detection | `rfid_tag_writer` | RFID Tag Writer (`true` / `false`) | `false` |
| Filament Detection | `rfid_clear_stale` | Clear Spool Without Tag (`true` / `false`) | `false` |
| Snapmaker Components | `gui_language` | Touchscreen Language (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integrations | `skip_current_mcu_flash` | Skip Up-to-Date MCU Flash (`true` / `false`) | `false` |
| Integrations | `spoolman_cache_reconcile` | Spoolman Card Cache Cleanup (`true` / `false`) | `true` |
| Integrations | `spoolman_keep_tag_subtype` | Keep Tag Subtype (`true` / `false`) | `true` |
| Integrations | `spoolman_fluidd_assign` | Assign Spool Selected in Fluidd (`true` / `false`) | `false` |
| Integrations | `panda_wait_cooldown` | Panda Breath Cool-Down Wait (`enabled` / `disabled`) | `enabled` |
| Print Preferences | `smart_flow_calibration` | Smart Flow Calibration (`disabled` / `enabled`) | `disabled` |
| Print Preferences | `exhaust_manual_lock` | Exhaust Fan Manual Lock (`disabled` / `enabled`) | `disabled` |
| Print Preferences | `exhaust_min_speed` | Exhaust Fan Minimum Speed (`0` / `10` / `20` / `30`) | `0` |
| Tweaks | `host_temperature_sensor` | Mainboard Temperature Sensor (`disabled` / `enabled`) | `disabled` |
| Tweaks | `z_accel` | Z Acceleration (`stock` / `300` / `200` / `100`) | `stock` |
| Tweaks | `idle_timeout` | Idle Timeout (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Tweaks | `gcode_arcs` | Arc Resolution (`stock` / `fine`) | `stock` |
| Tweaks | `shaper_graphs` | Input Shaper Graphs (`disabled` / `enabled`) | `disabled` |

### Wave 6.1 polish and stock `2.2.0.262` verification

- **`08-guard-power-during-print.patch`**: returns HTTP `409` on `/machine/reboot` and `/machine/shutdown` whenever `systemUpgrade.sh` or `rk_ota` appears in `/proc/*/cmdline`, regardless of Klippy reachability or `[web] protect_active_print`.
- **`07-mdns-hostname-alias.patch`**: skips registering `U1.local` when `mdns_hostname` is `U1` and `[network] hostname_mode` is `stock` (avoiding collisions across multiple printers); in `auto` or `custom` mode, stock `U1` resolves to the system hostname instead. Custom `mdns_hostname` values continue to register in `stock` mode.
- **Smart Flow Calibration (`15_flow_calibrator_end_result.patch`, `smart_flow_calibration.cfg`)**: exposes `current_k` from `FlowCalibrator.get_status`, requires `current_k` for the target extruder before skipping in `_SMART_FLOW_PREHEAT` and `_SMART_FLOW_CALIBRATE`, and calls `record_pl_print_pressure_advance` in `_apply_calibrate_k`.
- **NDEF parsing (`filament_protocol_ndef.py`, `12-add-ntag-raw-tag-access.patch`)**: adds `strict=True` parameter (default `True` for `filament_tag_writer` and when `[components] rfid_tag_writer` is enabled); `filament_detect.py` passes `strict=self._rfid_tag_writer_enabled` so legacy/cloned tags (such as an NTAG213 CC size byte on an NTAG215 or a reserved TLV before the NDEF TLV) remain readable when the tag writer is disabled.
- **Verified against pristine stock `2.2.0.262` rootfs (Docker, no printer)**:
  - Stock `/etc/hostname` is `lava`, `/etc/hosts` is `127.0.1.1 lava`, `/etc/dhcpcd.conf:22` is `hostname U1`, `moonraker.conf:33` is `mdns_hostname: U1`, and `/run` is `drwxr-xr-x root:root` (`0755`).
  - Stock `2.2.0.262` ships `matplotlib 3.8.2` (`/usr/lib/python3.11/site-packages/matplotlib`).
  - Stock `systemUpgrade.sh` has 0 CR bytes, uses `/tmp/.system_upgrade.lock`, and reads `head_mcu_version` at line 530 before the skip check.
  - `S49nginx_conf` protects all four stock `/webcam/`–`/webcam4/` locations and passes stock `2.2.0.262` `/usr/sbin/nginx -t`.
  - `rsync 3.2.7` built by `rsync_install.sh` executes under pristine stock `2.2.0.262` `ld-linux-aarch64.so.1` and `lib64:/usr/lib64`, reports `openssl-crypto`, and passes `-a --checksum` sync (contents, symlink, `sha256sum`, rerun).
  - All six `41-feature-generic-purifier` config patches apply with GNU `patch -F 0` to real stock `printer.cfg` and `printer_v2.cfg` (`[fan] aux_cool_fan_id: 2`, no `exhaust_fan_id`, `[purifier] power_det_startup_timeout: 3.0`); `test_exhaust_fan_706.py --stock` (30 checks) and `test_exhaust_controls.py --stock` (8 tests) pass.
  - `10-spoollink.sh` AFC guard requires no change: `overlays/mods/afc/03-AFC-Klipper-Add-On/pre-scripts/01-clone-afc.sh` only clones into `/home/lava/AFC-Klipper-Add-On` and does not install `/home/lava/klipper/klippy/extras/AFC_utils.py` until AFC is enabled via `26_enable_afc.yaml`.

## Upstream sync (`5f58921a`) and bundled app updates

- **Merged `upstream/develop` (`5f58921a`)**: aligns the fork merge base with upstream `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.5`**: bumps `69-app-helixscreen` `PKG_VERSION` to `1.1.5` (`PKG_SHA256` `f1e07762ee6d4a176c18ec7fe4f940faa666fd3e4c7ccb424de4addb2562ca98`).
- **HelixScreen `1.1.6`**: bumps `69-app-helixscreen` `PKG_VERSION` to `1.1.6` (`PKG_SHA256` `589737aee77e1ecb5bb788b67b920abaf03a4f3ccf78a49af3535ff3f39f128f`), adding U1 runout, home-screen tool switcher, long bed-mesh, and reconnect-retry fixes.
- **`prometheus-klipper-exporter` `v0.18.0`**: bumps `67-app-monitoring` `GIT_SHA` from `7c0c8206` to `61658f12`, adding the optional `snapmaker_purifier` module for Snapmaker U1 top cover metrics (`purifier` Klipper object).
- **Mainsail `v2.20.0` (`#1039`)**: cherry-picks `1f26f66b` in `63-app-mainsail/scripts/01-install-mainsail.sh` (`SHA256` `d221290d60ccc4dc7e9de95588c853d9488f5c4534d688e628c4ee41ee1247db`); `sw.js` retains one `denylist:[` and one `url:"index.html",revision:"..."` match for `02-sw-extended-pages.sh`.
- **DragonBreath `v1.1.22`**: bumps `37-feature-chamber-heater` bundled ESP32-C3 migration image in `scripts/03-bundle-dragonbreath-firmware.sh` from `v1.1.21` to `v1.1.22` (`BIN_SHA256` `eb51e2e8c0534ad61e835b5ee8cbcf9673af5f3632cfe0c11e4d0772a181e75f`, `1181056` bytes), restoring the stock NTC temperature lookup curve (fixing the ~2 °C offset) and filtering isolated PTC ADC spikes with a 3-sample median.
- **RFID tag writer console reporting (`#1030`)**: cherry-picks `01f49801` so `FILAMENT_TAG_PEEK` reports no tag and read/timeout failures in the console instead of raising machine exceptions on the U1 screen, and `FILAMENT_TAG_WRITE` waits up to `30 s` for tag checks before printing `writing tag`.
- **NTAG213 read support (`#1033`)**: ports `13-read-ntag213.patch` rebased onto `12-add-ntag-raw-tag-access.patch` so `fm175xx_reader.py` stops cleanly at page 45 for NTAG213 tags and zero-pads the rest unless the capability container advertises NTAG215 or NTAG216. Updates `docs/design/rfid.md` and `13-patch-rfid/README.md`.
- **SpoolLink missing-tag clearing (`#1034`)**: ports `_card_spools` tracking and no-tag clearing to `38-feature-spoollink` `spoollink.py`, serialized on `_channel_lock`, gated by `[spoolman] clear_missing_card` (default `true`) with **Clear Spool When Tag Missing** in Firmware Config (`24_settings_integrations_spoolman.yaml`), `10-spoollink.sh`, `extended2.cfg`, docs, and unit tests in `spoollink_assign_test.py`.
- **Flash recovery documentation (`#1037`)**: cherry-picks `37437566` adding `## Flash Recovery` to `docs/install.md`.
- **SSH host key hardening (`30-feature-ssh`)**: updates `01-check-ssh-config.patch` to refuse symlinked `$DROPBEAR_ED25519_KEY` during migration, generation, and launch, and to enforce `chown root:root` and `chmod 600` on existing host keys.
- **Fork-only firmware updates**: sets `FORK_SOURCE_URL` in `vars.mk`, defaults `/etc/FIRMWARE_SOURCE_URL` in `01_store_version.sh` (and passes it in `pull_request.yaml`), rejects upstream `paxx12` / `snapmakeru1-extended-firmware.pages.dev` mirrors in `01_store_version.sh` and `10-firmware-imposter.sh`, adds `Source` to `01_status_system.yaml`, defaults `fork_upgrade` to `auto` (with `testing` channel, `/usr/local/bin/curl` HTTPS-only redirects, check-time repository prefix validation, and install-time profile matching) in `fork-firmware-upgrade.py` and `19_fork_firmware_upgrade.yaml`, updates `DEFAULT_REPO` in `docs/functions/_lib/github-releases.js`, and points `README.md`, `RELEASE.md`, `RELEASE.dev.md`, `docs/install.md`, and `docs/firmware_upgrade.md` at `bloodf/SnapmakerU1-Extended-Firmware`.
- **Split modular firmware updates (`04-modular-updates`)**: adds `scripts/build_modular_artifacts.py` and `scripts/build_apps_manifest.py` (wired into `create_firmware.sh`, `dev.sh`, `develop.yaml`, `release.yaml`, and `pull_request.yaml`), safe data-only `.override` parsing in `extended-pkg`, `extended-module` + `S49modular-layer` + `19_modular_updates.yaml` (`[components] modular_updates`, default `true`) with read-only bind/overlay mounts, exact `BASE_VERSION` gating, 2-boot auto-rollback confirmed by `S99firmware-config`, USB recovery cleanup in `S49extended-config`, `Active Layer` status, isolated tests, and [Split Modular Firmware Updates](modular_updates.md).

## Snapmaker U1 Studio UI, offline Help Docs, and Fluidd/Mainsail themes

- Redesigned [Firmware Configuration](firmware_config.md) around the U1 Studio Dark and Light palette with a responsive navigation rail (248 px desktop, 72 px tablet icon rail, mobile bottom bar), sticky command bar, unified `<dialog>` command palette (`/` or `Ctrl+K`/`⌘K`), telemetry bento cards (System, Network, Storage eMMC Pre-EOL + wear meters, Memory RAM/Swap meters), modified-only and category filters, physical 2×2 `T0–T3` RFID holder swap diagram, risk-tiered actions, and a streaming execution drawer with elapsed timer, follow-output toggle, and bounded 256 KiB live tail + 4 MiB copy log.
- Added built-in offline documentation bundled by `scripts/build_docs_bundle.py` (invoked by `02-bundle-docs.sh`, with `--docs-root` dev fallback in `firmware-config.py`) into `docs-bundle.json` (27 operator docs + complete index/headings, ~248 KB raw / ~74 KB gz) and lazy-loaded `docs-reference.json` (10 developer/design docs, ~96 KB raw / ~35 KB gz), rendered through an XSS-safe DOM-only Markdown renderer in `docs.js` with a dedicated **Help & Docs** view and contextual slide-over `<dialog>` Help Drawer.
- Fixed missing `tweaks.md` headings (`Force Auto Bed Leveling`, `Force Timelapse`), stale internal links in `index.md` and `klipper_includes.md`, and `13_settings_rfid_reader.yaml` `help_url`; verified all 50 YAML `help_url` entries resolve locally in `test_docs_bundle.py`.
- Added Snapmaker U1 Studio themes for Fluidd (`v1.39.0`) and Mainsail (`v2.20.0`) controlled by `[web] theme` (`u1-dark`, `u1-light`, `stock`, default `u1-dark`), published atomically by `web-theme` to `/run/u1-web-theme.css`, injected through exact manifest `sub_filter` rules in `firmware-config.conf` (keeping `/firmware-config/` untouched), synced on boot via `S49nginx_conf` and modular hook `05-web-theme.sh`, keeping Emergency Stop high-contrast crimson and user `.theme/` / `.fluidd-theme/` overrides intact, and installing original 4-toolhead emblem `u1.svg` into Fluidd and Mainsail presets.

## Known `2.2.0` upstream issues

- **HelixScreen connection loss (`#1012`, `#1021`)**: Open upstream issues report HelixScreen losing links (`disconnected`) or failing to connect and update on `2.2.0` rolling builds (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). Wave 4 adds `03-fix-klippy-ready-state.patch` in `12-patch-moonraker` to fix the `notify_klippy_ready` / `_klippy_started` race that exposed `startup` during ready notifications; verify HelixScreen on a printer before enabling `gui: helixscreen`.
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
