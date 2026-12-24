# Changelog

All notable changes to ForgeU1 are documented in this file.

Releases follow [Semantic Versioning](https://semver.org/): `vMAJOR.MINOR.PATCH` (`v1.0.0`, `v1.0.1`, `v1.1.0`, `v2.0.0`).
Upstream Snapmaker U1 base firmware version (`2.2.0.262`) is tracked in `vars.mk` as `FIRMWARE_VERSION`.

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
