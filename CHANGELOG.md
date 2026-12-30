# Changelog

All notable changes to ForgeU1 are documented in this file.

Releases follow [Semantic Versioning](https://semver.org/): `vMAJOR.MINOR.PATCH` (`v1.0.0`, `v1.0.1`, `v1.1.0`, `v2.0.0`).
In `vars.mk`, `FIRMWARE_VERSION` identifies the Snapmaker U1 series (`2.2.0`) and `FIRMWARE_FILE` selects the exact build (`2.2.0.262`).

## [1.3.0] - 2026-12-30

### Before updating

- **Install the full Base `.bin` for your current profile to get every fix.** The modular layer updates OpenRFID, Firmware Config and the package installer. Only the Base image updates the manifest reader in `extended-module`.
- **This release has not been tested on a physical Snapmaker U1.** Follow the [hardware checklist](https://github.com/bloodf/ForgeU1/blob/v1.3.0/docs/fork_changes.md#printer-safety-verification-checklist) before printing.
- Coming from an earlier version than `v1.2.0`? Read the [SSH key migration and OctoEverywhere security notes](https://github.com/bloodf/ForgeU1/releases/tag/v1.2.0) first.

### Features

- OpenRFID recognizes 72 more TigerTag brands (210 total). Custom exporters should expect a new `unique_id` for tags from those brands. TigerTag MABS (10222) uses the ABS print profile with a distinct spool ID.
- Configure OpenRFID webhook headers as a JSON object of strings in `[webhook_exporter]`, for example `headers = {"X-Source": "OpenRFID"}`. Omit the option or use `{}` for no headers. Invalid headers disable only the affected webhook. Error logs omit the URL.
- The experimental `extended-multiace` profile pins [multiACE 2.02](https://github.com/decay71/multiACE/releases/tag/v2.02). It corrects the reported distance after interrupted feeds and calibration, and updates ACE2K encoder readings. The package downloads separately. Existing users can select **Upgrade pinned multiACE package** in Firmware Config while idle. This action reboots the printer.

### Bug Fixes

- Preserve gradients on Snapmaker M1 tags and report an empty subtype for code 0 without changing the spool ID.
- Confirm saved settings in Firmware Config as soon as the settings reload, even when status checks are slow.
- Ignore stale multiACE versions in the update manifest, package installer and Firmware Config. An old `2.01.1` override can no longer replace `2.02`.

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.2.0...v1.3.0

## [1.2.0] - 2026-12-30

### Features

- **Install the full Base `.bin` for your profile.** A modular update leaves the old SSH service, boot scripts, camera binaries, Prometheus exporter, HTTPS tools and `rsync` in place.
- **This release has not been tested on a physical Snapmaker U1.** See the [hardware checklist](https://github.com/bloodf/ForgeU1/blob/v1.2.0/docs/fork_changes.md#printer-safety-verification-checklist) before printing.
- SpoolLink records filament use in millimetres per spool in Moonraker job history under `spool_usage`.
- OpenRFID reads all 18 standard Snapmaker materials, OpenTag3D 2.004 and up to three TigerTag colors. The TigerTag database adds 17 materials and 20 brands.
- Update the standalone OctoEverywhere package to `5.5.2` and the Prometheus exporter to `0.19.0`.

### Security & Reliability

- The first time SSH starts, it moves the root login keys and host key to `/oem/dropbear/`. Check that `authorized_keys_root` lists only keys you recognize and [regenerate the migrated host key](https://forgeu1.vercel.app/docs/ssh_access#host-key). The old location allowed access by `lava`.
- Before reverting to `v1.1.0`, make sure you have another way to access the printer. That version looks for keys in the old location, so root login by key may fail and the SSH host key may change.
- If you used OctoEverywhere with Moonraker authentication, rotate your Moonraker API key after updating. ForgeU1 now keeps it out of startup arguments and logs.
- Protect configuration backups, restores, startup hooks, Wi-Fi settings and OpenRFID logs against unexpected file links. Keep pending firmware updates in a root-only directory.
- Update `rsync` to `3.2.9`, `acme.sh` to `3.1.8` and `dnspython` to `2.9.2`. HTTPS renewals migrate existing ACME keys to `ec-384`.

### Bug Fixes

- Retry empty RFID scans, keep requests received during a scan and correct bed temperatures for OpenTag3D and TigerTag.
- Limit memory use when loading Firmware Config. Report failed service starts and package removals. Wait for SSH and an IPv4 address before finishing USB diagnostics.
- Keep the requested internal camera frame rate and fix WebRTC connections in Fluidd. Report available extruder measurements even when temperature is missing, preserving zero values.
- Show release notices in the update clients and check the firmware source before the legacy updater downloads an image.

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.1.0...v1.2.0

## [1.1.0] - 2026-12-28

**This release has not been tested on a physical Snapmaker U1.** See the [hardware checklist](https://github.com/bloodf/ForgeU1/issues/11) before using it for a print.

### Features

- Install the matching Base `.bin` for the new services, camera and monitoring binaries. A modular update leaves older binaries in place. Physical tests are pending.
- Firmware Config, Filament Manager and the website support 15 languages. Hebrew uses a right-to-left layout. The printer keeps English offline guides.
- Upload, enable and remove custom touchscreen translations in Firmware Config.
- Enable HTTPS with self-signed, manual or ACME certificates and optional client authentication. Pair trusted devices with optional Syncthing.
- Ask AI shows a read-only printer snapshot and local guidance. An optional model runs in the browser.
- Opt into smart tool change priming, fast nozzle cooldown, driver fan boost on supported boards, manual camera exposure and persistent USB device rules.
- Track T0–T3 and the active tool in Prometheus. The optional `snapmaker_filament_feed` module reports whether each channel contains filament, even when the last spool is still saved.

### Bug Fixes

- Check that nginx serves the renewed certificate on consecutive connections before reporting success.
- Release the Firmware Config lock before sending app, plugin and touchscreen language results so the next request can start immediately.
- Fetch all Spoolman pages in SpoolLink and Filament Manager. Clear tool change timing after a failed switch and read the second color of Bambu tags correctly.
- Save Wi-Fi networks across reboots and redact pre-shared keys in diagnostics.
- Update Pushraker to `0.4.9` for large G-code files and security fixes.
- Queue H.264 frames separately for each RTSP client. After a queue overflow, resume at a keyframe with the decoder settings.
- Fix integer conversion and filename handling in the host resource tool. Build `extended-paxx12` in pull request checks. Use gzip for the QEMU kernel.

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.0.5...v1.1.0

## [1.0.5] - 2026-12-24

Fixes a login regression from `v1.0.4` with Web Authentication and Fluidd `v1.39.0`, and 20 smaller findings from four read-only audits of `v1.0.4` (`b6fbac92`).

### Bug Fixes

- **Fluidd login with Web Authentication (`02-firmware-config`, `62-app-fluidd`)**: read the token key and login state that Fluidd `v1.39.0` uses in `topbar.js`. In `v1.0.4`, Firmware Config, the remote screen, and protected cameras stayed locked after a successful Fluidd login. The build now fails if a Fluidd update renames that token key or auth state.
- **Firmware Config with Moonraker stopped (`02-firmware-config`)**: open Firmware Config for trusted LAN/VPN clients when Moonraker is down and Web Authentication is off, so Moonraker can be restarted from there. It returned `500` before. Access stays refused (`401`) when Web Authentication is on or from untrusted addresses.
- **SpoolLink capabilities (`02-firmware-config`)**: list `spoollink_status` and `spoollink_assign` in `/firmware-config/api/capabilities` only when `[spoolman] host` is set. The routes return `404` without it.
- **USB SSH recovery (`02-firmware-config`)**: check that SSH is really enabled before `enable-ssh.txt` is deleted. With a malformed `extended2.cfg`, the trigger file now stays, and the log points to `extended-recover.txt`.
- **Tool change duration (`46-feature-u1-apis`)**: time each successful switch in `u1_toolchange_stats` from `toolhead.set_grab_complete(False)` while `activating_move` is set until `extruder:activate_extruder`, instead of measuring the full interval (including printing) between switches.
- **Pressure advance on AFC lanes (`11-patch-klipper`)**: stop `SET_PRESSURE_ADVANCE` on an AFC lane from shutting down Klipper.
- **Spoolman tag migration (`38-feature-spoollink`)**: report a failure when Spoolman answers with an error, and migrate all spools, not only the first 1000.
- **AI detection stop (`mods/paxx12`)**: stop `S99detect-rknn` when the internal camera is set to `none`.
- **RFID writer status (`13-patch-rfid`)**: report a disabled RFID tag writer as `writer_disabled`, not as a failed request.
- **RFID holder mapping (`13-patch-rfid`)**: keep the saved mapping when `extended2.cfg` has a duplicate key. It was reset to the default order before.
- **Camera services (`60-app-camera`)**: stop only the camera's own processes and remove stale PID files in `S99v4l2-mpp-mipi` and `S99v4l2-mpp-usb`, and accept `?token=` on the camera player pages.
- **Service supervisor crash (`03-extended-runtime`)**: fix a crash in `fake-service` on log lines that start with a timestamp such as `[12:34:56.789]`.
- **Corrupt modular layer metadata (`04-modular-updates`)**: disable the layer, or roll back to the previous one, when `manifest.json` or `.installed-base` is corrupt. `extended-module` crashed on every boot before.
- **Update channel (`40-feature-upgrade-firmware`, `04-modular-updates`)**: ignore the legacy `[components] upgrade` value on fork builds, so the touchscreen follows the same channel as Firmware Config. When `extended2.cfg` cannot be parsed, the touchscreen, Firmware Config, and modular updates all use the default `auto` channel.

### Security & Reliability

- **Firmware image tools (`tools/`)**: make `img_unpack` stop with an error on truncated images, failed writes, and MD5 mismatches, fix a buffer overflow in `resource_tool --unpack`, and refuse entries that would be written outside the output directory.
- **Release versions (`scripts/next_version.sh`)**: refuse versions with `+` build metadata, such as `1.0.5+hotfix`, because update checks cannot handle them.

### Documentation

- Document the SpoolLink `404`, `POST /server/spoollink/assign`, the `/server/night_mode/toggle` parameters, Moonraker-down Firmware Config auth behavior, and `u1_toolchange_stats` timing semantics in [U1 APIs](https://forgeu1.vercel.app/docs/u1_apis); note USB SSH recovery error handling in [Firmware Configuration](https://forgeu1.vercel.app/docs/firmware_config) and [SSH Access](https://forgeu1.vercel.app/docs/ssh_access); and shorten [Fork Changes](https://forgeu1.vercel.app/docs/fork_changes) to keep the offline docs within their size limit.

### Contributors

- Heitor Ramon Ribeiro

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.0.4...v1.0.5

## [1.0.4] - 2026-12-24

Fixes for touchscreen OTA version comparison, Settings category tab wrapping, duplicate Moonraker webcam entries, and confirmed findings from a six-model read-only audit of `develop` (`85c25501`).

### Bug Fixes

- **Touchscreen OTA version comparison and stale cache (`web/`, `docs/functions/`, `04-modular-updates`, `40-feature-upgrade-firmware`)**: disable Next.js Data Cache (`cache: "no-store"`) in `web/src/lib/firmware-releases.ts`, return `cache-control: no-store` on `/api/device/firmware/latest`, and unify SemVer comparison across the Vercel API, Cloudflare Functions, `extended-module`, `fork-firmware-upgrade.py`, and `18_firmware_upgrade.yaml` so `-develop-*` and other pre-release suffixes never bypass downgrade prevention while pre-`v1.0.0` legacy fork builds (`2.2.0-bloodf-*`, `2.2.0-forgeu1-*`, `2.2.0-paxx12-*`) still receive `v1.0.x` upgrades.
- **OTA fallback channel, API parity, and rolling changelog link (`web/`, `docs/functions/`, `scripts/`, `.github/`)**: return the real fallback channel when `rolling` is absent so `develop` does not offer an older stable build, fix the `upToDate` URL to `/docs/firmware_upgrade`, resolve numeric release IDs from the cached release lists (skipping drafts), sync `docs/functions/` with `web/`, and add `--compare-head` to `scripts/generate_changelog.py` so Rolling Preview releases link to `rolling` instead of a missing tag.
- **Settings category tab bar wrapping and Firmware Config UI (`02-firmware-config`, `68-app-filament-ui`)**: wrap `.category-strip` across multiple rows (`flex-wrap: wrap`), unlock body scrolling when dismissing dialogs with `Escape`, retain deep-link targets until data loads, refresh search once the reference docs bundle arrives while preserving the selected item index, scope keyboard shortcuts away from the Close button and maintain `aria-activedescendant`, report HTTP `401`/`403`/`4xx` upload rejections explicitly, and fix Filament Manager JWT unwrapping, 8-digit RGBA swatch rendering, spool picker HTML escaping, keyboard access, and button contrast.
- **Single Moonraker webcam per physical camera and camera mode hooks (`60-app-camera`, `mods/paxx12`)**: add `/etc/hooks/moonraker.d/14-internal-camera.sh` (clearing `[webcam case]` on both `none` and `snapmaker`, with legacy `h264`/`mjpeg` migration), mirror legacy stream-mode migration in `15-usb-camera.sh` while reusing `[webcam usb]`, back up unmanaged `02_internal_camera.cfg` and `03_usb_camera.cfg` once to `.bak` before overwriting, align `20-camera-selection.sh` fallback to `paxx12`, widen `if_cmd` for `paxx12-ai`, restart `S61moonraker` when switching to `paxx12-ai`, regenerate `03-camera-settings-stop-rknn.patch`, and add an `extended-paxx12` patch-apply check in `.github/workflows/pull_request.yaml`.
- **AI defect detection status without `lmd` (`46-feature-u1-apis`)**: add `/etc/hooks/moonraker.d/25-ai-detection-guard.sh` so `defect_detection.json` initialization and camera-mode warnings run even when `lmd` is stopped.
- **Print schedule preheat shutoff (`46-feature-u1-apis`)**: send `M140 S0` and `M141 S0` before restoring `idle_timeout` when cancelling, missing the schedule window, or replacing a preheating job in `print_schedule.py`, while skipping heater shutoff whenever another print is active (`printing`, `paused`, or `unknown` on query error).
- **Klipper shutdown guards for OpenSpool, SpoolLink, and purifier (`13-patch-rfid`, `38-feature-spoollink`, `41-feature-generic-purifier`)**: coerce OpenSpool `brand`/`type`/`subtype` to strings and align hex string `alpha` parsing with OpenRFID, validate `spoollink/set` `info` is a dict and catch update errors with `web_request.error`, and initialize `need_save = False` before `try:` in `control/purifier`.
- **Panda Breath chamber heater setup (`37-feature-chamber-heater`)**: remove the redundant `panda_breath_heater.cfg` symlink in `manual` mode (and delete leftovers on `auto`, `disabled`, DragonBreath switch, and migration), fix printer IP detection on Wi-Fi-only printers when `eth0` has no IPv4 address, and label the `Chamber Heater` Quick Actions group.
- **Service and build tooling fixes (`61-app-remote-screen`, `66-app-vpn`, `60-app-camera`, `tools/upfile/`, `scripts/`)**: fix `S99fb-http` `HTML_DIR` to `/usr/local/share/fb-http/html`, wait for `tailscaled` exit before `--cleanup` in `S99vpn`, raise MIPI camera `fake-service` retries to `--retry 5 --max-retry 300` while capping USB camera retries at `--max-retry 30`, fix `v4l2-imposter/main.c` init/mmap/cleanup error paths, harden `tools/upfile/upfile.c` and `helpers.h` bounds/endian checks, guard empty `*.sh` globs in `scripts/create_firmware.sh`, and mark `fake-camera-agent.py` and `check_build_environment.sh` executable.

### Security & Reliability

- **Print protection (`block_while_printing: true`) across overlays (`13-patch-rfid`, `38-feature-spoollink`, `60-app-camera`, `63-app-mainsail`, `02-firmware-config`, `12-patch-moonraker`, `36-feature-print-preferences`, `61-app-remote-screen`, `mods/paxx12`)**: block `rfid_external_channel_mode` and settings/actions that stop or restart Klipper, Moonraker, `lmd`, or nginx during active prints, tighten Spoolman input regexes, and extend `test_firmware_config.py` to scan `overlays/mods/**` and helper scripts.
- **Web authentication, nginx precedence, and fail-closed camera protection (`02-firmware-config`, `60-app-camera`, `61-app-remote-screen`, `63-app-mainsail`, `70-app-fluidd-camera-mods`)**: make `S49nginx_conf` fail closed with protected cameras on unreadable or unknown `protect_cameras` values (case-insensitive booleans) and unlink unprotected sites only when it cannot protect all webcam locations, block switching to Mainsail while Web Authentication is enabled, refuse enabling `protect_cameras` without Web Authentication, restart `S99cloud` on auth toggle so OctoEverywhere refreshes its API key, prioritize `X-Api-Key` and `?token=` ahead of mirrored cookies (forwarding query strings in `camera-controls.conf`), scope JWT lookup to the active printer host while reusing cached Fluidd token keys on initial load, watching `apiUrl`/`authenticated` changes, retrying `401` in `camera-mods.js`, and scanning past logged-out same-host instances, prevent camera overlays from targeting another selected printer, add error feedback, per-control disabling, 10 s poll abort timeouts, and in-flight poll guards to `camera-overlay.js`, support H.264 iframe zoom in `camera-zoom.js`, narrow Mainsail `max_temp` clamping, and ship `u1-dark-default.css` in modular layers.
- **Firmware Config backend hardening and fast path (`02-firmware-config`)**: avoid bypassing `Protect Active Prints` after nginx consumes a one-shot `?token=` (falling back to Klippy UDS and local `moonraker.sock`), drain `stop_token` output in a background thread to avoid `SIGPIPE` before forced reset, restrict `Origin`/`Host` checks to local names (including `*.ts.net`), and expand `_try_fast_read_cmd()` coverage from 96 to 123 of 154 read commands.
- **Modular layer lifecycle and Bespok3d validation (`01-system-utils`, `04-modular-updates`, `40-feature-upgrade-firmware`, `47-feature-bespok3d`)**: record Base `FULLVERSION` on layer activation so rolling/stale layers and app overrides clear after a full Base upgrade, refuse offering older `-develop-*` layers on equal/newer stable Bases in `extended-module check`, enforce `0755` directory modes under `umask 077` in `extended-module` and `bespok3d-pkg` (including repairing `root` and `plugins/` on `relink`), prevent downgrade overrides in `sync_apps_manifest` and `extended-pkg`, validate pending layer channel and warn after rollback, clear both pending files on channel switch, gate `S99modular-confirm` on Moonraker, Firmware Config (when `[web] firmware_config` is `true` and `.fluidd` exists), and a running Klipper process, create `/var/log/nginx` and `/var/cache/nginx` before running `nginx -t` on Bespok3d install and `S49zbespok3d-relink` boot relink, recover `.old` directories, prevent shared `--purge-data` loss, skip activations when disabled, catch corrupt archive/zlib errors so `update --all` continues across failures, and clean dangling `bespok3d-*` links and layer state during USB recovery.
- **multiACE and BIQU PopStation mini mutual exclusion (`39-feature-filament-feeders`, `mods/multiace`)**: refuse enabling BIQU PopStation mini (`preload_length: 2000`) with `multiace`, and refuse enabling `multiace` when PopStation mini config is active.
- **Pre-release review hardening (`04-modular-updates`, `web/`, `docs/functions/`, `tools/`, `.github/`)**: leave absolute symlinks out of modular layers, because `extended-module` refuses the whole archive over them, never request a caller-supplied release ID from GitHub, show `Security & Reliability` notes on the printer, check part counts, file names and sizes in `afptool` and return an error when a part fails, report a failed final write in `upfile`, pin release workflow actions to commit SHAs, and run the SpoolLink and purifier tests in CI.

### Documentation

- Update [Camera Support](https://forgeu1.vercel.app/docs/camera_support), [Bespok3d Plugins](https://forgeu1.vercel.app/docs/bespok3d), [Split Modular Firmware Updates](https://forgeu1.vercel.app/docs/modular_updates), [U1 APIs](https://forgeu1.vercel.app/docs/u1_apis), [Firmware Upgrade](https://forgeu1.vercel.app/docs/firmware_upgrade), and `docs/functions/README.md`; add a description to `rfid_holder_mapping` and fix the `hostname_mode` comment and missing defaults in `extended2.cfg`.

### Contributors

- Heitor Ramon Ribeiro

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.0.3...v1.0.4

## [1.0.3] - 2026-12-24

Post-`v1.0.2` audit fixes, OpenRFID and OpenSpool correctness updates, and bundled application updates.

### Bug Fixes

- **Bespok3d plugin directory permissions (`47-feature-bespok3d`)**: ensure extracted plugin trees and subdirectories use mode `0755` with world-readable files so `lava` (Klipper and Moonraker) and `nginx` can follow placed symlinks, and repair existing `0700` plugin folders during `bespok3d-pkg relink`.
- **Modular layer compatibility with `v1.0.0`/`v1.0.1` Bases (`scripts/build_modular_artifacts.py`)**: omit `usr/local/bin/extended-diag` and `etc/init.d/S99firmware-config` from packaged layers while keeping them in `extended-module` `ALLOWED_BIND_FILES`, so older Bases accept newer layer archives.
- **Base firmware upgrade checks (`40-feature-upgrade-firmware`)**: compare full `.bin` releases against Base `/etc/FULLVERSION` in both `fork-firmware-upgrade.py` and `10-firmware-imposter.sh` so an active modular layer never hides Base updates, and preserve the active layer when `systemUpgrade.sh` fails instead of calling `extended-module reset` before flashing.
- **USB recovery disables Bespok3d plugins (`02-firmware-config`)**: remove `/oem/bespok3d` on `full-recover.txt` and move it to `/oem/bespok3d.backup.<N>` on `extended-recover.txt` in `S49extended-config` so `S49zbespok3d-relink` cannot restore a broken plugin after recovery.
- **Bespok3d disabled-plugin cleanup (`47-feature-bespok3d`)**: unlink recorded symlinks (never regular files) when `bespok3d_plugins` is `false` in `bespok3d-pkg relink`, and run `relink` when enabling or disabling the toggle in `25_settings_bespok3d.yaml`.
- **Bespok3d verification and rollback hardening (`47-feature-bespok3d`)**: refuse archive entries not listed in `manifest.json["files"]` (except `manifest.json` and `manifest.json.sig`), reject cross-plugin service name/file collisions, move directory copy/swap inside the rollback `try` block and restart previous autostart services on failure, and delete only symlinks during `uninstall`.
- **Print scheduler preheat backoff (`46-feature-u1-apis`)**: back off by `TICK_MAX_SECONDS` (`60 s`) in `print_schedule.py` when preheat is skipped or fails instead of polling at `10 Hz`, mark empty preheat jobs started, reject non-finite `start_at`/lead/temperature values, and restore `orig_idle_timeout` when replacing a preheating job.
- **USB-SATA enclosure auto-mounting (`07-usbmount-fixed`)**: match `ENV{ID_BUS}=="usb|ata"` in `99-usbmount.rules` so USB-SATA bridges tagged `ID_BUS=ata` by `ata_id` auto-mount.
- **Modular rollback telemetry and confirm guard (`04-modular-updates`)**: write `.last-rollback` in `extended-module` on automatic rollback (cleared on new `install` and `reset`) so `u1_health.py` reports `rolled_back`, unlink pre-existing symlinks before extracting regular files, and require `/run/modular-layer/active.json` in `S99modular-confirm` before clearing `.boot-pending`.
- **Firmware Config auth retry and Web Auth idempotency (`02-firmware-config`)**: pass `credentials: 'omit'` on the stale-JWT retry in `app.js` so `moonraker_token` cookies do not defeat the retry, and exit cleanly without removing `authorization.cfg` when re-applying **Web Authentication: Enabled** in `15_settings_security.yaml`.
- **Vercel OTA API error caching and quota guard (`web/`)**: return `cache-control: no-store` for `status >= 400`, cap cached GitHub API errors at `5 s`, and resolve numeric release IDs in `getReleaseByNumericId()` from cached releases instead of calling `/repos/<repo>/releases/<id>` directly.
- **OpenRFID read race and numeric alpha (`64-app-openrfid`)**: carry OpenRFID PR `#43` (`07-runtime-keep-read-request-during-export.patch`) to clear `read_retries_left` before notifying exporters, and PR `#38` (`08-openspool-numeric-alpha.patch`, rebased onto gradient patch `05`) to accept decimal numeric OpenSpool `alpha` values.
- **OpenSpool UID-derived SKU (`13-patch-rfid`, `#999` `6d5ae7e5`)**: derive a stable non-zero 32-bit `SKU` from `card_uid` in `filament_protocol_ndef.py` and `14-derive-sku-from-card-uid-on-filament-detect-set.patch` so swapping two OpenSpool spools is not dropped by `print_task_config`.
- **POSIX `sh` hook test portability (`46-feature-u1-apis`, `60-app-camera`)**: pass `start` via `set --` when sourcing init/lmd hooks under POSIX `sh`.

### Improvements

- **HelixScreen `v1.1.6` (`69-app-helixscreen`)**: update bundled HelixScreen from `1.1.5` to `1.1.6`, fixing Snapmaker U1 runout handling, home-screen tool switcher filament display, long bed-mesh timeouts, and reconnect retries.
- **DragonBreath `v1.1.22` (`32-feature-chamber-heater`)**: update bundled DragonBreath firmware from `v1.1.21` to `v1.1.22`.
- **CI test coverage**: add standalone `test_openspool_sku.py` to `.github/workflows/pull_request.yaml`.

### Documentation

- Add [Skew Correction Guide](docs/skew_correction.md) (`#1043`), linked from `docs/index.md` and registered in offline docs and `web/`.
- Update [Bespok3d Plugins](docs/bespok3d.md) verification wording, [Split Modular Firmware Updates](docs/modular_updates.md) `overlay_dirs` description, and [Fork Changes](docs/fork_changes.md).

### Contributors

- Heitor Ramon Ribeiro

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.0.2...v1.0.3

## [1.0.2] - 2026-12-23

Security, stability, and correctness fixes from the full `v1.0.1` audit.

### Bug Fixes

- **Bespok3d symlinks lost on reboot (`47-feature-bespok3d`)**: record `placed_links` in `installed/<name>.json`, add `bespok3d-pkg relink`, and restore symlinks at boot via `S49zbespok3d-relink` before nginx, Klipper, and Moonraker start.
- **Bespok3d verification and read-only safety**: enforce catalog `name` matching `manifest.json`, require `manifest.fingerprint` when the catalog specifies one, preflight destination writability before stopping services, restore old links/service files on install rollback, catch `OSError` cleanly, fix pre-release SemVer sorting (`1.0.0-beta` < `1.0.0`), and isolate/kill per-service cgroups in `S99bespok3d-plugins`.
- **Modular layer lifecycle (`04-modular-updates`)**: clear active layers equal to or older than `/etc/FULLVERSION` on boot, skip downgrade offers in `check`, decouple `confirm-boot` from `S99firmware-config` into `S99modular-confirm` polling Moonraker `/server/info` (`200`/`401`), sync `ALLOWED_BIND_FILES`/`BIND_FILES` (`usr/local/bin/extended-diag` and `etc/init.d/S99firmware-config`), reject symlinked parent escapes during extraction, try writable tmpfs overlays for `etc/nginx/fluidd.d` and `overlay_dirs` (with read-only fallbacks), and seed missing config defaults after activation.
- **Firmware upgrades (`40-feature-upgrade-firmware`)**: report effective active-layer version in `fork-firmware-upgrade.py` and `10-firmware-imposter.sh`, skip SemVer downgrades, catch `configparser.Error`, call `extended-module reset` before flashing a full `.bin`, delete `/userdata/firmware_upgrade.bin` on failure, and strip `Authorization` on follow-up requests to the rewrite origin in `libfirmware-imposter.so`.
- **Vercel OTA API and Cloudflare functions**: validate numeric `id`/`asset_id` and `build_profile`, split `getReleaseByNumericId`, cache non-200 GitHub API responses for `60 s` with `s-maxage=60`, use `PUBLIC_ORIGIN`/`siteUrl` instead of trusting `x-forwarded-host`/`x-forwarded-proto`, and derive versions from `tag_name` except on `rolling`.
- **Mainsail temperature chart and topbar (`topbar.js`)**: raise the sentinel `max_temp` clamp threshold from `1000` to `10000` to match Mainsail `v2.20.0` (`Zu = 1e4`), enforce `theme--dark`/`theme--light` exclusivity, guard `insertBefore` when `before === link`, debounce `pruneVirtualTools` with rAF, and restore hidden tool buttons if a multi-color addon appears late.
- **Web Authentication and camera mods**: poll Moonraker `/server/info` and roll back `authorization.cfg` on admin creation failure in `15_settings_security.yaml`, forward `moonraker_token` cookies and `?token=` in `_is_print_protected()`, send JWT with expired-token retry in `camera-mods.js`, `camera-overlay.js`, `app.js`, `auth.js`, and `filament-ui`, escape `'` and Spoolman/card fields in `filament-ui`, and remove broken `03_usb_camera.cfg` edits from `15_settings_camera.yaml`.
- **Wave 7 APIs (`46-feature-u1-apis`)**: cancel `u1_chamber_soak` safely when a print starts, switch timer calls to `run_script`, guard and restore `idle_timeout` across soak and `print_schedule` preheat, replace long monotonic sleeps in `print_schedule` with 60 s wall-clock ticks, register explicit notification names (`notify_print_schedule_changed`, `notify_night_mode_changed`, `notify_u1_health_alert`), read live `snapmaker/input_shaper.json` in `calibration_api`, skip 0 g slots and apply `extruder_map_table` in `print_preflight`, persist `_saved_backlight` and reconcile `u1_quiet_mode` on `klippy_ready` in `night_mode`, and validate numeric fields in `ai_detection`.
- **RFID, toolhead simulator, and hardware v2**: read `filament_detect.info` and narrow unregistered-endpoint matching in `rfid_api.py`, mask 8-digit OpenSpool hex colors with `& 0xFFFFFF` in `filament_protocol_ndef.py`, parse `overwrite` strictly in `filament_tag_writer.py`, add `PC4 digital 1` for `printer_v2.cfg` (`gd32h757`) in `pins.conf`, and match hook prefixes case-insensitively in `print_hooks.py`.
- **System, mods, and tooling**: fix `99-usbmount.rules` matching, switch `S59toolhead-sim` and `S98multiace-web` to `-c lava`, add `block_while_printing: true` to `26_enable_afc.yaml` and `27_settings_multiace.yaml`, add `auth_request /auth_check` to `detect-http.conf`, validate `date_index` and `/tmp/` paths in `fake-camera-agent.py`, use `mktemp -d` in `repack_firmware.sh`, and fix `%.*s`, NUL-termination, and write-error propagation in `tools/upfile/upfile.c`.

### Improvements

- **Security and input hardening**: add `--proto =https --proto-redir =https` to `extended-pkg`, `--proto '=http,https'` and URL scheme validation to Firmware Config URL upgrades, 64 KB JSON body caps and closing-boundary checks in `firmware-config.py`, `webhook` redaction and `argv[0]` logging in `extended-diag`, and exact tag matching via `git tag --points-at HEAD` in `01_store_version.sh`.
- **CI and changelog reliability**: add `test_bespok3d_pkg.py` and `test_u1_moonraker_fixes.py` to `pull_request.yaml` and fail on missing listed tests, support `workflow_dispatch` version generation, add `permissions: contents: read` to `web.yaml`, guard `makeLatest` against older tag rebuilds in `release.yaml`, and normalize `origin/`/`HEAD` compare links in `scripts/generate_changelog.py`.

### Documentation

- Update `docs/firmware_upgrade.md`, `docs/modular_updates.md`, `docs/u1_apis.md`, `docs/firmware_config.md`, `overlays/firmware-extended/04-modular-updates/README.md`, and `web/README.md` to match the updated OTA, auth, modular confirmation, and Wave 7 contracts.

### Contributors

- Heitor Ramon Ribeiro

**Full Changelog**: https://github.com/bloodf/ForgeU1/compare/v1.0.1...v1.0.2

## [1.0.1] - 2026-12-23

Bug-fix release addressing issues found during live printer verification of `v1.0.0`.

### Bug Fixes

- **Mainsail and Fluidd topbar menus broken (`data-app` collision)**: rename the injected `<script>` attribute from `data-app` to `data-u1-app` in `firmware-config.conf` and `topbar.js`. Vuetify 2 mounted dialogs and menus into the first `[data-app]` element (`<script>` in `<head>` at `0x0` px), which broke the Settings gear, Notification bell, and Power menus.
- **Mainsail virtual tool buttons (`T4-T31`)**: hide virtual toolchange buttons beyond the physical extruder count (`T0-T3` on U1) in Mainsail when no multi-color addon (`AFC`, `mmu`, `multiace`, `ace_`) is loaded, leaving Klipper macros untouched.
- **Mainsail temperature chart ceiling (`1,009 °C`)**: clamp sentinel `temperature_sensor` `max_temp` values (`390 < max_temp < 1000`, such as stock `[temperature_sensor cavity]` `999`) to `1000` in Mainsail browser state so Mainsail's built-in filter excludes them and scales the chart to `310 °C` without changing Klipper thermal limits.
- **Moonraker AI Detection and RFID API requests**: replace non-existent `klippy_apis.run_klippy_request(...)` calls with `klippy_apis._send_klippy_request(...)` in `ai_detection.py` and `rfid_api.py` (matching stock `2.2.0` Moonraker), fixing HTTP `500` errors when toggling AI defect detection and `klippy_error` in `/server/rfid/status`.
- **Touchscreen GUI firmware update checks**: add `/api/device/firmware/latest`, `/api/device/firmware/upgrade_desc`, and `/api/device/firmware/current` Next.js API routes in `web/`, sync categorized release-note parsing in `docs/functions/`, and update `10-firmware-imposter.sh` to default to `https://forgeu1.vercel.app/api/device/firmware/latest` and read `[components] fork_upgrade` (`auto`, `stable`, `testing`, `rolling`, `none`).
- **Clean `BUILD_VERSION` on tagged builds**: update `01_store_version.sh` to omit unrelated git tag prefixes (such as `wave-6.1-47-`) from `BUILD_VERSION`.

### Improvements

- **Faster Firmware Config `/api/settings`**: add a thread-safe mtime/size/inode INI cache and in-process fast paths in `firmware-config.py` for `extended-config.py get/has`, `web-theme get`, `ai-detection-ctl get`, and simple `if_cmd`/`bash -c` wrappers, reducing settings load time from spawning ~100 subprocesses per refresh, and raise the `S99firmware-config` cgroup memory limit from `64M` to `96M`.

### Contributors

- Heitor Ramon Ribeiro

## [1.0.0] - 2026-12-23

Initial versioned release of ForgeU1, built on stock Snapmaker U1 firmware `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`).

### Features

- **Split modular firmware updates (`04-modular-updates`)**: build and install `U1_layer_<profile>_<version>.tar.gz` and `U1_apps_manifest_<version>.json` via `extended-module`, `S49modular-layer`, and Firmware Config without reflashing the base `.bin`. Includes exact `BASE_VERSION` gating, read-only overlay/bind mounting, and 2-boot automatic rollback.
- **Redesigned Firmware Configurator (`02-firmware-config`)**: U1 Studio dark and light shell with responsive navigation rail, command palette (`/` or `Ctrl+K`/`Cmd+K`), telemetry cards (system, network, storage eMMC wear, RAM/swap), modified-only and category filters, 2x2 `T0-T3` RFID holder swap view, streaming execution drawer, and bundled offline Help & Docs (`docs-bundle.json` and lazy-loaded `docs-reference.json`).
- **Updates and Plugins Center**: four-tab center inside Firmware Config covering `Firmware & Layer`, `Managed Apps`, `Bespok3d (.b3)`, and `OrcaSlicer & Tools`, backed by `GET /api/updates/overview`, `POST /api/apps/<pkg>/<action>`, and `POST /api/bespok3d/{refresh,install,uninstall,update,service}`.
- **Bespok3d plugin support (`47-feature-bespok3d`)**: clean-room `GPL-3.0-or-later` `.b3` package manager (`bespok3d-pkg`), `S99bespok3d-plugins`, and `25_settings_bespok3d.yaml` with service lifecycle management and stale-service cleanup on updates.
- **Snapmaker U1 Studio web themes**: `u1-dark`, `u1-light`, and `stock` themes for Fluidd (`v1.39.0`) and Mainsail (`v2.20.0`), applied atomically through `web-theme` and nginx `sub_filter` rules while leaving `/firmware-config/` and user theme overrides intact.
- **Wave 7 `u1control` APIs (`46-feature-u1-apis`)**: `GET /firmware-config/api/capabilities`, unified `X-Api-Key`/JWT/cookie/`?token=` nginx auth checks, complete `block_while_printing` coverage, purifier exhaust and SpoolLink status, `/server/rfid`, persistent print scheduler, calibration summary, `u1_health`, camera controls and USB webcam registration, chamber soak, pause-at-layer, runtime quiet mode, scheduled night mode, screen-independent AI defect detection, pre-print preflight and quick reprint, and Remote Screen view-only mode.
- **Fork GitHub Releases updater (`40-feature-upgrade-firmware`)**: opt-in OTA updates from `bloodf/ForgeU1` (`auto`, `stable`, `testing`, `rolling`, `none`) with repository prefix checks, legacy `bloodf/SnapmakerU1-Extended-Firmware` download compatibility, build profile matching, size and SHA-256 verification, and HTTPS-only curl redirects.
- **Configurable device identity and system options**: device hostname (`44-feature-device-hostname`, `#979`, default `stock`), Moonraker mDNS alias (`#975`), optional skip of up-to-date MCU flashing (`45-feature-skip-current-mcu`, `#1024`), Tailscale `--login-server` (`#517`), opt-in camera authentication (`#653`), Fluidd host power shim with active-print and upgrade `409` guards (`17-feature-sudo-shim`, `#783`), and opt-in `pl-PL`/`it-IT`/`pt-PT` touchscreen translations (`43-feature-gui-i18n`, `#1007`).
- **RFID, OpenRFID, and SpoolLink capabilities**: NTAG213 reads (`#1033`), NTAG215/216 tag writer (`#1030`), OpenRFID gradient `MULTI_MODE` (`#818`), subtype codes `9`-`19`, Bambu Support mapping (`#762`), socket transport toggle, SpoolLink card cache cleanup (`#902`), missing-tag clearing (`#1034`), tag subtype preservation (`#366`), Fluidd spool assignment (`#617`), and direct Moonraker spool assignment (`#986`).
- **Klipper print and thermal controls**: per-extruder PA lockout (`#745`), percentage line-width resolution (`#824`), Smart Flow Calibration (`#906`, `#556`), purifier startup timeout on `printer.cfg` and `printer_v2.cfg` (`#989`), exhaust fan manual lock and minimum speed controls (`#851`, `#895`), Panda Breath cool-down wait (`#708`, `#552`), print-by-object safe pause (`#763`), and error-isolated `print_hooks`.
- **Three build profiles**: publishes full `.bin` upgrades, modular layers, and apps manifest for `extended`, `extended-afc`, and `extended-multiace`.

### Bug Fixes

- **Moonraker ready-state race**: set `_klippy_started` before `server:klippy_ready` listeners fire (`03-fix-klippy-ready-state.patch`), preventing premature `startup` responses during ready notifications (`#1012`, `#1021`).
- **Backported `Snapmaker/u1-klipper` fixes**: phase3 duty ramp (`#39`), keep flow-calibration file temperature (`#37`), `toolhead` Z limit status (`#36`), lift before travel after skipped object (`#28`), and keep measured flow factor after same-filament runout (`#27`).
- **Backported `Snapmaker/u1-moonraker` fixes**: copy initial `print_stats` in `job_state` (`#14`), missing `BaseSlicer` U1 metadata stubs (`#13`), and `X-Request-Id` CORS header (`#8`).
- **Moonraker thumbnails and quotes**: resolve subfolder relative thumbnail paths with containment checks (`#960`, `#971`) and unescaped quote handling (`#750`).
- **SpoolLink and RFID correctness**: cap `COLOR_NUMS` at 5 colors, strip Spoolman material strings, guard duplicate UIDs (`#694`), handle sentinel empty variants (`#897`), log dropped updates (`#1003`), split `SET_SPOOL_ID` for AFC compatibility (`#617`), and report tag writer timeouts to console instead of raising screen exceptions (`#1030`).
- **Klipper resonance and cancel safety**: fix `TEST_RESONANCES` `TypeError` under `debug: 1` (`14_resonance_tester_debug_shapers.patch`) and run `_CANCEL_PRINT_` hooks after `TURN_OFF_HEATERS`.
- **OctoEverywhere supervision and auth**: stop killing only the supervisor by killing the `ext/octoeverywhere` cgroup on `SIGKILL` fallback in `S99cloud`, add `128M` cgroup limit (`#977`), and fetch API keys over `moonraker.sock` when Web Authentication is enabled (`#752`).
- **OpenSSL 3 `rsync` build**: build `rsync 3.2.7` from source against OpenSSL 3 (`#970`, `#632`) with `--with-included-popt` and `--with-included-zlib`.
- **Camera and display fixes**: camera fallback (`#891`), backlight screen-blanking fix (`#896`), and hardware-accelerated `v4l2-mpp` settings label cleanup.
- **Versioned release parsing**: update OTA `extract_release_notes()` in `extended-module` and `fork-firmware-upgrade.py` to read categorized `Features`, `Bug Fixes`, and `Improvements` sections, and switch releases to strict Semantic Versioning.

### Improvements

- **Runtime hardening**: rewrote `extended-config.py` with dotfile advisory locks and atomic replacement; added Firmware Config CSRF checks, `ext/actions` cgroup escape, action lock, and backup/restore; moved `fake-service` to `03-extended-runtime` with `--max-retry` backoff; broadened `extended-diag` credential and URL redaction; rejected symlinked `$home/.ssh` directories and `$DROPBEAR_ED25519_KEY` host keys.
- **Bundled application updates**: Fluidd `v1.39.0`, Mainsail `v2.20.0`, HelixScreen `v1.1.5`, `multiACE v2.01.1`, `prometheus-klipper-exporter v0.18.0`, `pandabreath-klipper` (`28541550`), and `AFC-Klipper-Add-On` (`790e74d4`).
- **Build guards and repository hygiene**: added `.gitattributes`, CRLF shebang checks, atomic `cache_file.sh` checksum verification, `check_build_environment.sh`, `upfile.c` trailing metadata preservation (`#801`), `__pycache__` image cleanup (`#853`), and `jq` in the dev container.
- **USB recovery diagnostics**: added `enable-ssh.txt` recovery trigger (`#1028`) and diagnostic logging (`#1031`).
- **Semantic Versioning release pipeline**: replaced counter-based `v2.2.0-forgeu1-N` and push-triggered rolling builds with tag-triggered `.github/workflows/release.yaml`, `scripts/next_version.sh`, and `scripts/generate_changelog.py`.

### Documentation

- Launched the ForgeU1 Next.js and Tailwind documentation and marketing site (`web/`, `https://forgeu1.vercel.app`) using official Snapmaker U1 photography and real ForgeU1 Configurator screenshots.
- Added [Bespok3d Plugins](docs/bespok3d.md), [Companion Plugins and Tools](docs/plugins.md) (`u1control`, `spooler`, `orca_print_calculator`, `embedder`, `orca_organizer`, `spoolancer`, `peekforge`), [Split Modular Firmware Updates](docs/modular_updates.md), [Wave 7 APIs](docs/u1_apis.md), and [Touchscreen Translations](docs/touchscreen_translations.md).
- Updated [Fork Changes](docs/fork_changes.md), [Firmware Configuration](docs/firmware_config.md), [Installation Guide](docs/install.md) (flash recovery `#1037`, recovery files `#926`, Wi-Fi compatibility `#877`), [Monitoring](docs/monitoring.md) (`#1011`), [Panda Breath](docs/panda_breath.md), [Camera Support](docs/camera_support.md), and [multiACE](docs/multiace.md).

### Contributors

- Alan de Bortolo
- Alex Tacescu
- Ali-Jab
- alternativniy
- Argolein
- Borja
- creat3dworld
- Design Master Solutions, LLC
- Desterly
- Dragon2203
- Fibdorius
- Heitor Ramon Ribeiro
- intensivecarebear80
- Joerg-MUC
- Jordan Ruthe
- Justin Hayes
- Krzysztof Mazur
- Kuzuri
- Links2004
- LixNix
- Matthew Davis
- Max Känner
- Megarushing
- Michael Cristina
- MoistDreams
- Nelson Badía
- Nicola D'Addamio
- noon92
- paxx12
- Queen Vinyl Da.i'gyu-Kazotetsu
- Quinn Damerell
- RrrrobertB1992
- Ryan Cosner
- Simon-CR
- Tareku99
- Trentan Healey
- u1lab
- Xoma163
- xtronets

See [HEROES.md](https://github.com/bloodf/ForgeU1/blob/main/HEROES.md) for all-time contributors and upstream credits.
