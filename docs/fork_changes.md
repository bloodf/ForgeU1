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

## ForgeU1 develop

- In `64-app-openrfid`, OpenRFID recognizes Creality material code `01004` as Hyper Stardust PLA. It reports `0` for both drying temperature and drying time because the profile does not specify drying data.
- HelixScreen `1.1.7` replaces `1.1.6`, with U1 input shaper and bed screw screen fixes and no Motion screen jogging during prints. If installed, run **Upgrade HelixScreen** in Firmware Config after the firmware update. Not tested on a U1.
- Pushraker `0.4.10` caps template memory, alerts on odd G-code.

## ForgeU1 1.3.0

Install the full Base `.bin` for your profile to update the manifest reader in `extended-module`. This release has not been tested on a physical U1.

- The experimental `extended-multiace` profile now pins multiACE `2.02`. Firmware Config and the installer ignore older overrides such as `2.01.1`. Update the package separately while the printer is idle. The printer will reboot.
- In `64-app-openrfid`, OpenRFID now recognizes 72 more TigerTag brand IDs (210 in total), and the `vendor` template shows the matching names. The `unique_id` changes for these 72 previously unknown brands, which matters for custom exporters.
- TigerTag material ID 10222 (MABS) is now recognized and reported as `ABS`. The other material mappings are unchanged. Temperatures still come from the tag. MABS and ABS now have distinct `unique_id` values.
- In `64-app-openrfid`, `headers` in `[webhook_exporter]` in `openrfid_user.cfg` now accepts a JSON object with text names and values, such as `headers = {"X-Source": "OpenRFID"}`. Without headers, omit the option or use `{}`. An empty option, `null` or any other invalid value stops only that webhook, and the service keeps running. Send errors are logged without the URL.
- In `64-app-openrfid`, OpenRFID now keeps the color mode (`MULTI_MODE`) of Snapmaker M1 tags, so gradients are not shown as segmented colors.
- In `64-app-openrfid`, OpenRFID now reports an empty subtype for Snapmaker M1 tags with subtype code 0, as the stock firmware does, instead of `Reserved`. The `unique_id` does not change.
- In Firmware Config, a saved setting is confirmed as soon as the settings reload, without waiting for slower status or update checks.

## ForgeU1 1.2.0

Install the full Base `.bin` for your profile to update SSH, boot scripts, camera binaries, the Prometheus exporter, HTTPS tools and `rsync`. This version has not been tested on a physical U1.

- `64-app-openrfid` carries `OpenRFID#40` (the OpenTag3D 2.004 layout, so 2.004 tags no longer log a newer-version warning) and `OpenRFID#31` (a TigerTag database update that adds 17 materials and 20 brands).
- Root service hooks (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) and Wi-Fi persistence (`49-feature-wifi-persistence`) stage temporary files in the root-only `/oem/.hook-tmp` (`0700`), outside `lava`-owned directories. Camera hooks pin an existing config with a hard link before copying `.bak` backups.
- `S49extended-config` and `S49modular-layer` sync defaults with `sync-extended-config`, skipping symlinked `printer_data`, `config`, `extended` or subfolder paths, and recovery skips any existing `extended.backup.N` entry, including symlinks. Config restore in `firmware-config.py` stages in the root-only `/oem/.firmware-config-restore` (`0700`), uses `lchown`, and refuses symlinks at the staging or swap targets. When run as root, `extended-config.py` refuses symlinked configs and only calls `fchown` on lock files that it exclusively creates. It also rejects non-regular files such as FIFOs when reading or locking. Pull request CI runs `test_extended_config_sync.py`.
- `67-app-monitoring` updates `prometheus-klipper-exporter` to `v0.19.0`, which carries the U1 collectors upstream, and keeps ForgeU1’s filament color hex validation. It exports an extruder’s other readings when `temperature` is missing or `null`, omits missing fields and keeps reported zeroes.
- `60-app-camera` drops excess V4L2 frames before encoding, so internal camera streams hold the requested frame rate.
- The remote screen, OpenRFID, cloud, VPN and Prometheus exporter init scripts report `FAIL` when the daemon cannot be launched, and `extended-pkg` reports a failure when it cannot remove a package.
- `30-feature-ssh` stores `authorized_keys_root` and `dropbear_ed25519_host_key` in root-only `/oem/dropbear/` (`0700`), outside `lava`-owned `/oem/printer_data/`. It migrates existing files once and repoints legacy `/root/.ssh/authorized_keys` symlinks. `authorized_keys_lava` stays in `/oem/printer_data/dropbear/`. Key stores that are not regular files, such as FIFOs or directories, are refused so `S50dropbear` cannot hang at boot. [SSH Access](ssh_access.md) explains how to regenerate a migrated host key.
- Service hooks that run as root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` and `69-app-helixscreen`) check for symlinks along `printer_data` paths and write config files atomically through temporary files, avoiding symlink clobbering and recursive `chown` escapes.
- The legacy `18_firmware_upgrade.yaml` stores pending upgrade state in root-only `/run/firmware-upgrade` (`0700`) instead of `/tmp`. `export-extended-config` builds backups with Python `tarfile`, omitting cross-owner hard links and symlinks that point outside `extended/` and `/usr/local/share/`.
- Pull request CI runs `test_init_launch.py`, `test_dropbear_keys.py` (also against the stock `S50dropbear`), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` and the `#941` Moonraker subdirectory thumbnail suites (`test_metadata_thumbnails_941.py` and `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` carries `OpenRFID#28`, the bed temperature fix from `OpenRFID#32` and the multicolor hardening from `OpenRFID#37`: OpenTag3D falls back to `min_bed_temp` or `max_bed_temp` when `bed_temp` is unset, TigerTag reports its tag bed temperature instead of `0`, and OpenSpool ignores non-list `additional_color_hexes` values while hashing all decoded colors into `unique_id`.
- Pull request CI runs `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` and `test_multiace_config_sanitizer.sh`, and skips the standalone wrapper test in the installed OpenRFID package loop.
- `48-feature-https` updates `acme.sh` to `3.1.8` and `dnspython` to `2.9.2`. `forgeu1-https` requests `ec-384` keys and uses `acme.sh`’s staged key rotation during `--issue` so scheduled renewals migrate existing `ec-256` certificates without `--force`.
- `01-system-utils` builds `rsync` `3.2.9` (3.2 LTS) from source against OpenSSL 3, picking up the `3.2.8` and `3.2.9` security and data-safety fixes while keeping protocol 31.

- `octoeverywhered` reads the Moonraker API key in the daemon, keeping it out of startup JSON arguments, the environment, startup logs and `syslog`. It creates a missing `octoeverywhere.conf` with mode `0600`, rejects symlinks and stops startup if it cannot write the companion settings. If you ran OctoEverywhere with Moonraker authentication enabled, rotate your Moonraker API key after updating.
- `15_settings_security.yaml` sends the new Moonraker `admin` password to `curl` over standard input (`--data-binary @-`) instead of the command line. `extended-config.py` opens lock files with `O_NOFOLLOW` and closes the descriptor on error. `S49extended-config` removes broken symlinks before copying defaults, restoring `extended2.cfg` before USB SSH recovery.
- `30-helixscreen.sh` checks `/oem/printer_data/gui/wpa_supplicant.conf` and its parent directories for symlinks before access. It sets mode `0600` on the saved Wi-Fi settings and skips restarting `wpa_supplicant` if `chmod` or `chown` fails.
- `S99openrfid` passes `/var/run/openrfid.cfg` to `openrfid.py`, which writes the merged configuration with `O_NOFOLLOW` and enforces mode `0600`. It opens the log directory with `O_DIRECTORY | O_NOFOLLOW`, checks `openrfid.log` with `fstat` and rejects symlinks during midnight rotation and backup cleanup. If file logging fails, it still logs to `syslog` and `stderr`.
- `OpenRFID#47` OpenRFID retries empty UID reads within the existing limit. Requests received during a scan keep all their attempts.
- `#725` SpoolLink records millimetres per spool in the `spool_usage` job history field using Moonraker’s `basic` field tracker strategy.
- `#1031` USB SSH diagnostics wait in the background for up to 90 seconds for the Dropbear banner and a global-scope IPv4 address on `eth0` or `wlan0` (DHCP or static).
- `#1023` `#981` Firmware Config evaluates `if_config` in-process and limits concurrent reads to two workers.
- `stream-webrtc` includes `"iceServers": []` in offers so Fluidd `v1.39.0` forwards late ICE candidates.
- `#553` `#1029` The guides cover all five standalone packages, including Syncthing `v2.2.0`. They explain how the U1 records timelapses with the internal camera and how `fix_timelapse` can recover existing frames.
- All update clients preserve every `## Notice` section. The legacy OTA updater checks the firmware source URL before downloading.
- The standalone OctoEverywhere package moves from `5.4.1` to `5.5.2`.
- `OpenRFID#36` OpenRFID reads the second and third colors on TigerTag tags.
- `OpenRFID#42` OpenRFID recognizes all 18 standard Snapmaker material types, including `PEBA` and `TPE`.
- `#1034` SpoolLink tests enforce strict component lookup and verify that rescanning a card reloads the spool without Moonraker’s `spoolman` component.

## ForgeU1 1.1.0

- ForgeU1 includes changes through `upstream/develop` at `cf0fc0d8`. It keeps HelixScreen `1.1.6` and its own assistant in place of `#1026`.
- Base `1.1.0` adds RTSP recovery for each client and Prometheus metrics for all four hotends, the active tool and the feeder channels.
- Firmware Config and Filament Manager share a browser language setting. The web panels and website support 15 languages, including Hebrew. The [offline guides](firmware_config.md) stay in English. [Custom touchscreen translations](touchscreen_translations.md) follow upstream `#1032`.
- SpoolLink and Filament Manager page through Spoolman results beyond 1,000 spools. OpenRFID reads the second color of two-color Bambu tags in the correct byte order (`OpenRFID#50`).
- A failed tool change clears the timer. [Smart tool change priming](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), driver fan boost (`#932`) and fast nozzle cooldown (`#903`) are opt-in. Check board support and print behavior before use.
- [USB device rules](data_persistence.md#usb-device-rules) use a separate opt-in and a restricted rule format (`#1046`, `#1047`). Saved Wi-Fi networks persist across reboots (`#592`). Diagnostics redact `psk` values. Internal camera exposure defaults to automatic (`#862`).
- Install the new Base image for [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) and Pushraker `0.4.9` (`#1048`). HTTPS and Syncthing default to off. Pushraker limits memory use when reading large print files.
- Manual camera exposure, Wi-Fi persistence and Ask AI also require the `1.1.0` Base image. On older Bases, collect diagnostics in Firmware Config. The command line still uses the older filter.
- [Ask AI](assistant.md) is a separate read-only implementation. It uses local guides and an optional browser model. It runs no model on the printer and includes no code from `paxx12/ai-assistant`.
- The host resource packer handles high-bit integers and short filenames. Pull request checks also build `extended-paxx12`.

## Integrated upstream pull requests

These upstream pull requests are integrated into fork `develop`. All Klipper, `fluidd.cfg`, and Moonraker patches were dry-run verified against stock `2.2.0` sources. On-printer testing remains required before daily-driver use.

| PR | Title | Notes |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | In [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID retries its Moonraker subscription on startup. |
| `#827` | `Remote screen: proxy /screen/stream` | See [Remote Screen Access](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Compares hostnames without ports in `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | With unit tests. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Keeps action confirmations during refresh and times out stalled reads. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Extended to `printer_v2.cfg` (`gd32h757`), with unit tests. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | See [Spoolman Integration](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Better HTTP error handling, and channel recovery when Spoolman reconnects. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Replaces the location on load; clears only `<printer> T<n>` on unload. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Cherry-pick only: OpenRFID subtype codes 9–18 and unknown-subtype fallback, plus `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | A stable non-zero `SKU`, so `print_task_config` does not drop OpenSpool swaps. |
| `#942` | `Add configurable RFID holder mapping` | Holder mapping, swap preview locking, and restart-failure reporting. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`; keeps the unscaled speed across tool changes. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Moved to `11-patch-klipper` as `11_purifier_startup_detection.patch`; stock `2.2.0` still has the bug. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Moonraker patch only, without the Klipper `toolchange_guard.cfg` change. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Also refreshes the `extended-afc` thumbnail patch. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` keys and the host key are stored in `/oem/dropbear/` (migrated from `/oem/printer_data/dropbear/`); `lava` keys stay in `/oem/printer_data/dropbear/`. See [SSH Access](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Rebased onto the `libv4l2-imposter.so` context. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), which also disables DRM connector polling. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | See [Camera Support](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | See [Building from Source](development.md). |
| `#1010` | `Update multiACE to v2.01` | See [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Re-ported to stock `2.2.0` `fluidd.cfg`: `INNER_PAUSE` clears taller finished objects and `INNER_RESUME` moves `XY` first. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | See [Skew correction](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. The three settings are blocked during a print. See [Print start steps](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | New overlay `43-feature-switch-print-extruder`. The Pushraker pin commit of the PR was left out (the fork already ships `0.4.10`). See [Switch Print Toolhead](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | New overlay `44-feature-backup-toolhead`, disabled by default. The fork ignores the pause of `SWITCH_PRINT_EXTRUDER` and secures the restore file. See [Backup Toolhead](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, rebased onto gradient patch `05`. |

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

- **Firmware Config**: `extended-config.py` uses a tolerant parser, file locking, and atomic writes. The web backend adds same-origin CSRF checks, one action at a time (`409`), an active-print guard, optional inputs, and config backup and restore as `.tar.gz`. Actions run in their own cgroup and survive a client disconnect. `S49extended-config` no longer reboots in a loop with a read-only USB drive, and v1 tweak files are removed on `gd32h757`.
- **Runtime and diagnostics**: `fake-service` restarts services with exponential backoff and a 60 s stability reset. It supervises the VPN, cloud, remote screen, and Prometheus exporter services. Adds the redacted `extended-diag` tarball and a memory and cgroup status panel, makes `extended-pkg` atomic with download timeouts, and refuses symlinked SSH key stores.
- **Moonraker, OTA, and camera**: fixes the `notify_klippy_ready` / `_klippy_started` race and thumbnail lookups in subfolders (also for `extended-afc`), adds `fork-firmware-upgrade.py` (GitHub Releases with SHA-256 verification), and adds an internal camera stream mode and camera control links.
- **SpoolLink and RFID**: caps colors at 5, passes the tag `SKU`, serializes location mirroring per channel and replays it on reconnect, and no longer blocks Moonraker startup. Adds a duplicate-UID guard (`#694`), gradient and alpha colors (`#818`), spool-ID drop diagnostics (`#1003`), `variant` sentinel values (`#897`), and `CARD_UID` preservation (`#847`). Carries the OpenRFID PR `#45` Unix socket exporter. Filament Manager sanitizes G-code arguments and pauses polling in hidden tabs.
- **Klipper safety**: makes Print-by-Object Safe Pause configurable, adds error-isolated lifecycle hooks (`print_hooks.py`), runs `_CANCEL_PRINT_` after `TURN_OFF_HEATERS`, and removes unused TMC driver settings from `tmc_autotune.cfg`.
- **CI and build**: fixes changelog tag matching, rolling release notes, and cache keys, resolves PR comments by commit SHA, runs more unit tests on pull requests, pins `AFC-Klipper-Add-On`, and adds `scripts/check_patches.sh` and `upstream_sync_check.yaml`.

### New Firmware Config pages and toggles

| Section | Key / ID | Control | Default |
|---|---|---|---|
| Web | `protect_active_print` | Protect Active Prints (`true` / `false`) | `true` |
| Web | `config_restore` | Extended Config Restore (`true` / `false`) | `true` |
| Recovery (Action) | `export-extended-config` | Export Extended Config Backup (`tarfile`) | — |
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
| Status | `memory` | Memory & Cgroups panel (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Troubleshooting (Action) | `collect-extended-diag` | Collect Extended Diagnostics (redacted tarball) | — |

## Wave 7 `u1control` contracts, AI screen independence, and modular APIs

See [ForgeU1 APIs and contracts](u1_apis.md) for request and response schemas and Klipper status objects. All Wave 7 additions stay inside `04-modular-updates` paths (`U1_layer_*.tar.gz`).

- **Contracts**: nginx `auth_request` with `X-Api-Key`, JWT, cookie, or oneshot token; `block_while_printing: true` on every setting and action that restarts Klipper or reboots; purifier exhaust status; SpoolLink status; and `GET /firmware-config/api/capabilities`.
- **APIs**: RFID with NTAG213 read-only peeks, print scheduler, calibration summary and artifacts, health telemetry, camera controls, and print preflight.
- **Klipper objects and tweaks**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats`, and the opt-in `phase_stepping_unlocked` and `adaptive_pa_coil`.
- **AI defect detection**: works with either screen (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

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

Skipped from Snapmaker upstream: `u1-fluidd` (`1.36.2`, older than ForgeU1's `v1.39.0`), `u1-moonraker#12` (conflicts with `extended-afc`; `01_fix_unescaped_quotes.patch` already strips the quotes), `u1-moonraker#11` (already in stock `2.2.0`), `u1-klipper#19` and `u1-moonraker#16` (marked review-only), `u1-klipper#26` (198-file bulk PR), and `u1-klipper#16` (untested park retry with XY re-home).

Filament Manager's static pages have no nginx `auth_request`, because page loads do not send a Bearer token and would return `401` with `force_logins`. Its data still uses the authenticated Moonraker WebSocket.

## Wave 5 application updates and release readiness

| Component | Previous | Updated | Notes |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` accepts the new root-only navigation `allowlist`. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Hotfix pre-release from commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Sets `GOTOOLCHAIN=auto`, because `go.mod` needs `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatible with `v1.0.3` and `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | Docs-only PR `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) runs on Semantic Versioning tags or a manual dispatch. It builds `extended`, `extended-afc`, and `extended-multiace`, attaches the modular layers and apps manifest, and writes release notes from [CHANGELOG.md](../CHANGELOG.md) with checksums.
- `extended-config.py` keeps its lock files as dotfiles, hidden in Fluidd.
- `extended-diag` also redacts `auth` keys and credentials inside URLs.
- `S99cloud` kills the OctoEverywhere cgroup if it does not exit within 10 s.
- `01-check-ssh-config.patch` refuses symlinked `.ssh` directories.

Also addressed: `#981` (Firmware Config out of memory: read pool, `64M` cgroup limit, and `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (`#999` subtype codes), and `#792` (**RFID Reader Power (Slots 3 and 4)** toggle).

## Wave 6 upstream grabs, fixes, and Firmware Config toggles

- **Build and docs**: builds `rsync 3.2.7` from source against OpenSSL 3 (`#970`, `#632`), adds shebang, line-ending, and build environment checks and atomic download caching (`#801`), and documents AllMyPrinters (`#1011`), recovery files (`#926`), and Wi-Fi compatibility (`#877`).
- **Klipper**: per-extruder pressure advance lockout (`#745`), percentage line widths in flow calibration and print tasks (`#824`), purifier startup timeout (`#989`), exhaust fan manual lock and minimum speed (`#851`, `#895`), optional Panda Breath cool-down wait (`#708`, `#552`), and the tweaks from `#842`, `#766`, `#735`, and `#913`. `14_resonance_tester_debug_shapers.patch` fixes a `TEST_RESONANCES` `TypeError`. Smart Flow Calibration (`#906`, `#556`) is reworked and shares `[save_variables]` with `multiACE`.
- **Moonraker, auth, and camera**: `#824` metadata support, mDNS hostname alias (`#975`), and host reboot and shutdown from Fluidd through Desterly's `sudo` shim (`#783`), refused with `409` during a print. OctoEverywhere works with Web Authentication (`#752`). Camera streams can require a login (`#653`); RTSP on `:8554` and `:8555` stays open.
- **SpoolLink and RFID**: fixes the `SET_SPOOL_ID` collision on `extended-afc` and trims material and vendor names (`#617`), refreshes cached cards from Spoolman (`#902`), keeps the tag subtype (`#366`), can assign the spool selected in Fluidd (`#617`), and documents `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID gains OpenSpool gradient colors (`#818`), Bambu support materials (`#762`), and optional clearing of a spool without a tag (`#999`). An optional writer handles OpenSpool NTAG215 and NTAG216 tags (`#1030`).
- **System**: device hostname (`#979`), skipping up-to-date MCU flashes (`#1024`), a custom Tailscale control server such as Headscale (`#517`), and an SSH diagnostic log on USB (`#1031`).
- **Touchscreen languages**: Polish, Italian, and European Portuguese (`#1007`, `#917`), with the stock `gui` binary unchanged.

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

- **Power guard (`08-guard-power-during-print.patch`)**: `/machine/reboot` and `/machine/shutdown` return `409` while `systemUpgrade.sh` or `rk_ota` runs, also with Klipper unreachable or `protect_active_print` off.
- **mDNS alias (`07-mdns-hostname-alias.patch`)**: does not register `U1.local` in `stock` hostname mode, so several printers do not collide. In other modes, stock `U1` resolves to the system hostname. Custom `mdns_hostname` values always register.
- **Smart Flow Calibration (`15_flow_calibrator_end_result.patch`)**: skips calibration only when the target extruder has a `current_k`, and records the applied value.
- **NDEF parsing (`12-add-ntag-raw-tag-access.patch`)**: strict only with `[components] rfid_tag_writer` on, so legacy and cloned tags stay readable without it.
- **Verified against the stock `2.2.0.262` rootfs (Docker, no printer)**: hostname files, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` with all four camera locations protected, the `rsync 3.2.7` build under the stock loader, and the `41-feature-generic-purifier` patches on both `printer.cfg` and `printer_v2.cfg`.

## Upstream sync (`5f58921a`) and bundled app updates

- **Merged `upstream/develop` (`5f58921a`)**: includes `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (after `1.1.5`): adds U1 runout, home-screen tool switcher, long bed-mesh, and reconnect-retry fixes.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): adds the optional `snapmaker_purifier` module for top cover metrics.
- **Mainsail `v2.20.0` (`#1039`)**: cherry-picks `1f26f66b`.
- **DragonBreath `v1.1.22`**: restores the stock NTC temperature curve (fixing the ~2 °C offset) and filters isolated PTC ADC spikes with a 3-sample median.
- **RFID tag writer reporting (`#1030`)**: cherry-picks `01f49801`. `FILAMENT_TAG_PEEK` reports a missing tag and read failures in the console, not as exceptions on the U1 screen, and `FILAMENT_TAG_WRITE` waits up to `30 s` for tag checks.
- **NTAG213 read support (`#1033`)**: `13-read-ntag213.patch` stops at page 45 unless the tag reports NTAG215 or NTAG216. See [RFID Support](design/rfid.md).
- **SpoolLink missing-tag clearing (`#1034`)**: **Clear Spool When Tag Missing** (`[spoolman] clear_missing_card`, default `true`).
- **Flash recovery documentation (`#1037`)**: cherry-picks `37437566` into the [Installation Guide](install.md).
- **SSH host keys (`30-feature-ssh`)**: refuses a symlinked Ed25519 host key and enforces `root:root` and `0600`.
- **Fork-only firmware updates**: builds and the boot hook refuse upstream mirrors, and `fork_upgrade` defaults to `auto`. See [Firmware Upgrade](firmware_upgrade.md).
- **Split modular firmware updates (`04-modular-updates`)**: read-only layer mounts on an exact `BASE_VERSION`, data-only app overrides, rollback after 2 unconfirmed boots, and USB recovery cleanup. See [Split Modular Firmware Updates](modular_updates.md).

## Snapmaker U1 Studio UI, offline Help Docs, and Fluidd/Mainsail themes

- Redesigned [Firmware Configuration](firmware_config.md) with the U1 Studio Dark and Light palette, a responsive navigation rail, a command palette (`/` or `Ctrl+K`/`⌘K`), telemetry cards (System, Network, eMMC wear, Memory), modified-only and category filters, a `T0–T3` RFID holder swap diagram, and an execution drawer with a timer and live log.
- Added offline documentation, bundled by `scripts/build_docs_bundle.py` into `docs-bundle.json` (operator docs and the full index) and `docs-reference.json` (developer and design docs, loaded on demand). An XSS-safe, DOM-only Markdown renderer shows it in a **Help & Docs** view and a contextual Help Drawer.
- Added U1 Studio themes for Fluidd and Mainsail (`[web] theme`: `u1-dark`, `u1-light`, or `stock`, default `u1-dark`). Emergency Stop stays high-contrast crimson, user `.theme/` and `.fluidd-theme/` overrides still apply, and both apps get the 4-toolhead `u1.svg` logo.

## Known `2.2.0` upstream issues

- **HelixScreen connection loss (`#1012`, `#1021`)**: Open upstream issues report HelixScreen losing links (`disconnected`) or failing to connect and update on `2.2.0` rolling builds (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). Wave 4 adds `03-fix-klippy-ready-state.patch` in `12-patch-moonraker` to fix the `notify_klippy_ready` / `_klippy_started` race that exposed `startup` during ready notifications; verify HelixScreen on a printer before enabling `gui: helixscreen`.
- **Intermittent network drops (`#973` reports)**: Multiple users reported Wi-Fi/network disconnects every 2–3 minutes and ping spikes over `3000 ms` on `2.2.0.262` builds, while other users reported normal connectivity. Verify link stability on the target printer before long prints.
- **TMC tweaks vs. motor vibration compensation (untested)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` and `tmc_current.cfg`) overrides TMC2240/TMC2209 driver parameters on TMC-equipped mainboards (hidden on `gd32h757` mainboards; see [Klipper Tweaks](tweaks.md) and [Printer Versions](design/printer_versions.md)). Interaction between those overrides and `2.2.0` motor vibration compensation has not been verified on hardware.
- **Clumping detection with `[camera] internal: paxx12` (untested)**: When `[camera] internal` is `paxx12`, `60-app-camera` launches `lmd` with `libv4l2-imposter.so` (`1920x1080` NV12 via `/tmp/capture-mipi-raw.sock` and `/dev/video11`). Stock `2.2.0` clumping detection has not been verified under the `paxx12` camera imposter service.

## Printer-safety verification checklist

Complete these checks on a test printer before using a fork build as a daily driver.

### Pending 1.2.0 checks

- Check SSH key migration and login after reboot. Before reverting to `1.1.0`, arrange another way to log in because that version looks for keys in the old location.
- Measure the internal camera frame rate. After saving Wi-Fi settings, check that only `root` can access `/oem/.hook-tmp` and that Wi-Fi reconnects after reboot.

### Pending 1.1.0 checks

These checks require operator approval and a physical printer. Local tests and emulation cannot confirm them.

- Check Fluidd login, protected cameras, the remote screen and Firmware Config with Moonraker running and stopped. Confirm HTTPS recovery and client authentication.
- Install a modular update over an older Base. Check confirmation, failed-boot rollback, USB recovery, Wi-Fi reconnection and USB device permissions.
- Compare tool change timing after a failed switch. Check priming, precise Z homing temperature, wipe, purge, Smart Flow Calibration and fan restoration after completion and cancellation.
- Check driver cooling on supported boards, manual camera exposure, nozzle clumping detection, touchscreen languages and HelixScreen reconnection.
- Record idle and printing memory peaks during Syncthing transfers. Compare printer memory with Ask AI on and off. Measure browser memory separately.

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
