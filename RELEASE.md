## Notice

> **Fork notice**: This is a release of **ForgeU1** (`https://forgeu1.vercel.app`), a `GPL-3.0-or-later` fork of `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` hosted at `https://github.com/bloodf/ForgeU1` for stock `2.2.0.262` with curated open pull requests and fork hardening. Updates pull directly from `bloodf/ForgeU1` GitHub Releases via Firmware Config (default `auto`: tracks `stable` on release builds and `rolling` on rolling builds; USB Local Update also remains available). Printers flashed with the legacy `bloodf/SnapmakerU1-Extended-Firmware` source URL remain compatible with `bloodf/ForgeU1` release downloads. Upstream Snapmaker and `paxx12` OTA checks remain blocked. Report ForgeU1 issues to `bloodf/ForgeU1`, not upstream.

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> If you notice a problem, always reproduce it on stock firmware before contacting Snapmaker support. Despite our best efforts, bugs can occur. Only contact support if the issue also occurs on stock firmware.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.

## New Features and Key Changes

- Based on stock Snapmaker U1 `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`) from upstream `develop` (`#973`, `#1005`, `#1016`, `#1018`, `#1017`, `#1020`, `#1014`).
- Integrated 28 curated open upstream PRs (`wave-2`), including OpenRFID restart retry (`#1025`), OpenRFID subtype codes `9`–`18` plus `2.2.0` `Gradient` (`19`, cherry-pick from `#999`), SpoolLink cache expiry/recovery/location mirroring (`#1013`, `#748`, `#987`), RFID holder mapping (`#942`, with malformed `extended2.cfg` fallback fix), Firmware Config pool/refresh/topbar fixes (`#993`, `#950`, `#1027`), Fluidd camera mods (`#933`), Klipper/purifier fixes (`#963` including `printer_v2.cfg`, `#930`, `#869`, `#938`, `#787`, `#929`, `#989`), Moonraker quote/thumbnail fixes (`#750` patch only, `#960`, `#971` with refreshed `mods/afc` patch), SSH `pubkey_only` and persistent keys (`#937`), camera fallback (`#891`), backlight screen-blanking fix (`#896`), remote screen stream proxy (`#827`), `__pycache__` build cleanup (`#853`), AFC mutual exclusion (`#962`), `multiACE` `v2.01` (`#1010`), and print-by-object safe pause re-ported to `2.2.0` (`#763`).
- Added 4 upstream-targeted fixes (`wave-3`): direct Moonraker spool assignment (`#986`), `enable-ssh.txt` USB recovery trigger (`#1028`), OctoEverywhere `128M` cgroup limit and `fake-service` supervision (`#977`), and HelixScreen `1.1.4`.
- Hardened core runtime, security, and configurability (`wave-4`): rewrote `extended-config.py` with locking and atomic replacement; added Firmware Config CSRF checks, cgroup escape (`ext/actions`), disconnect drain, action lock, active-print protection (`block_while_printing`), and config backup/restore; moved `fake-service` to `03-extended-runtime` with `--max-retry` backoff (default `0`) and added service supervision, `extended-diag` redacted diagnostics, and memory status panel; fixed Moonraker `notify_klippy_ready` / `_klippy_started` race and subfolder/AFC thumbnails; added opt-in GitHub Releases fork updater (`/run/fork-upgrade/pending.json`, SHA-256 and repo-prefix verified); hardened SpoolLink (5-color cap, tag `SKU`, locks, `#897` sentinel variant, `#694` duplicate-UID guard, `#818` extended colors, `#1003` drop logging), RFID `#847`, OpenRFID PR `#45` socket transport toggle, and Filament Manager G-code sanitization; made Print-by-Object Safe Pause and error-isolated `print_hooks` configurable (with `_CANCEL_PRINT_` after `TURN_OFF_HEATERS`) and cleaned `tmc_autotune.cfg`.
- Updated bundled applications and release packaging (`wave-5`): Fluidd `v1.39.0` (with root-only service-worker check), `multiACE` `v2.01.1`, `prometheus-klipper-exporter` `7c0c8206` (Go `1.25` via `GOTOOLCHAIN=auto`), `pandabreath-klipper` `28541550`, and `AFC-Klipper-Add-On` `790e74d4`; updated `pre_release.yaml` to build and publish all three profiles (`extended`, `extended-afc`, `extended-multiace`); hid `extended-config.py` lockfiles as dotfiles; broadened `extended-diag` URL-credential and `auth` key redaction; added `SIGKILL` fallback to `S99cloud stop`; rejected symlinked `$home/.ssh` in `S50dropbear`; and refreshed `mods/paxx12` `02-extended2-cfg-comment.patch`.
- Added Wave 6 upstream grabs, fixes, and polish (`wave-6`, `wave-6.1`): `rsync 3.2.7` built from source against OpenSSL 3 (`#970`, `#632`; verified executing on stock `2.2.0.262` libraries with `--checksum`); build CRLF/checksum/upfile guards (`#801`); `jq` in the dev container and updated monitoring/install docs (`#1011`, `#926`, `#877`); Klipper per-extruder PA lockout (`#745`), percentage line-width resolution (`#824`), purifier startup timeout on `printer.cfg` and `printer_v2.cfg` (`#989`), exhaust fan manual lock and minimum speed controls (`#851`, `#895`), Panda Breath cool-down wait (`#708`, `#552`), optional mainboard temperature/Z accel/idle timeout/arc resolution/input-shaper graph tweaks (`#842`, `#766`, `#735`, `#913`, with `TEST_RESONANCES` `debug: 1` fix), and Smart Flow Calibration (`#906`, `#556`, requiring `current_k` before skipping and recording PA for power-loss resume); Moonraker mDNS alias (`#975`, skipping stock `U1` in `stock` mode and using the system hostname in `auto`/`custom` modes), Fluidd host reboot/shutdown shim with active-print and `systemUpgrade.sh`/`rk_ota` upgrade `409` guards (`#783`), OctoEverywhere compatibility with Web Authentication (`#752`), and opt-in camera authentication (`#653`, verified with stock `2.2.0.262` `nginx -t`); SpoolLink cache cleanup (`#902`), material stripping and Fluidd assignment (`#617`), tag subtype preservation (`#366`), AFC `SET_SPOOL_ID` split (`#617`), OpenRFID gradient `MULTI_MODE` (`#818`) and Bambu Support mapping (`#762`), RFID explicit clear/stale-spool clearing (`#999`) and NTAG215/216 tag writer (`#1030`, with strict NDEF parsing active only when `rfid_tag_writer` is enabled); configurable device hostname (`#979`, default `stock`), optional skip of up-to-date MCU flashing (`#1024`), Tailscale `--login-server` (`#517`), USB SSH enable diagnostic log (`#1031`), and opt-in `pl-PL`/`it-IT`/`pt-PT` touchscreen translations (`#1007`).
- Added modular split firmware (`04-modular-updates`, `U1_layer_<profile>_<version>.tar.gz`, `U1_apps_manifest_<version>.json`) to update extended layers and app pins without reflashing the base `.bin`.
- Redesigned the Firmware Config UI (`U1 Studio` shell) with bundled offline Help & Docs and a help drawer, plus Snapmaker U1 Studio themes for Fluidd and Mainsail.
- Added Wave 7 `u1control` APIs and contracts (`46-feature-u1-apis`, [docs/u1_apis.md](docs/u1_apis.md)): `GET /firmware-config/api/capabilities`, `X-Api-Key`/JWT/cookie/`?token=` auth across nginx checks, complete `block_while_printing`, purifier exhaust and SpoolLink status, `/server/rfid`, persistent print scheduler, calibration summary, `u1_health`, camera controls and USB webcam registration, chamber soak, pause-at-layer, runtime quiet mode, scheduled night mode, screen-independent AI defect detection, pre-print preflight and quick reprint, and Remote Screen view-only mode.
- Updated bundled apps and RFID/SSH handling: Mainsail `v2.20.0`, HelixScreen `v1.1.5`, `prometheus-klipper-exporter v0.18.0`, NTAG213 tag reads (`#1033`), SpoolLink card clear on missing tag (`#1034`), and SSH host-key symlink hardening.
- Added ForgeU1 branding and the Next.js documentation site (`https://forgeu1.vercel.app`, `web/`).
- Backported fixes from `Snapmaker/u1-klipper` (`#39` phase3 duty ramp, `#37` keep flow-calibration file temperature, `#36` `toolhead` Z limit status, `#28` lift before travel after skipped object, `#27` keep measured flow factor after same-filament runout) and `Snapmaker/u1-moonraker` (`#14` copy initial `print_stats` in `job_state`, `#13` missing `BaseSlicer` U1 metadata stubs, `#8` `X-Request-Id` CORS header).
- Migrated repository references and OTA defaults from `bloodf/SnapmakerU1-Extended-Firmware` to `bloodf/ForgeU1` with legacy download-prefix compatibility for existing installations, and added the [Companion Plugins and Tools](docs/plugins.md) guide (`u1control`, `spooler`, `orca_print_calculator`, `embedder`, `orca_organizer`, `spoolancer`, `peekforge`).
- See [docs/fork_changes.md](docs/fork_changes.md) for the full table, Firmware Config toggles, known `2.2.0` issues, and printer-safety checklist.

## Heroes of this release

- Upstream and community PR authors listed in [docs/fork_changes.md](docs/fork_changes.md) and [HEROES.md](HEROES.md).

See [HEROES.md](HEROES.md) for all-time contributors.

## Install

For detailed installation instructions, see the [Installation Guide](docs/install.md).

Quick steps:

1. Download the `.bin` matching your setup and put it on a FAT32-formatted USB device:
   - `U1_extended_<version>_upgrade.bin` for standard builds
   - `U1_extended-afc_<version>_upgrade.bin` for the full AFC add-on
   - `U1_extended-multiace_<version>_upgrade.bin` for multiACE
2. On the printer go to `Settings` > `About` > `Firmware Version` > `Local Update`
3. Select `.bin` and confirm.

Once the base `.bin` is installed, future extended-layer updates can also be applied with the matching `U1_layer_<profile>_<version>.tar.gz` bundle without reflashing the full image. See [docs/modular_updates.md](docs/modular_updates.md).

## Troubleshooting

- **Custom extensions installed via SSH**: Installing third-party extensions or modifications over SSH (for example [helixscreen](https://github.com/prestonbrown/helixscreen)) can break the system. Because such changes are made outside the supported extended configuration, the built-in recovery may not undo them, and in some cases the system becomes very hard to recover. Do this only if you understand the risks and know how to restore the printer. If something breaks, try recovery in order: first `extended-recover.txt` (resets extended configuration), then `full-recover.txt` (also clears persisted changes, printer data and the debug flag), and only if neither works, reflash stock firmware via the [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes).

## Revert

1. Download `.bin` from the [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes).
2. Follow the same as for install.

## Community

Join the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) and visit the **#u1-printer** channel to connect with other users using the custom firmware, share experiences, and get help.

## Support and attribution

ForgeU1 is forked from [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) and retains upstream credit under `GPL-3.0-or-later`. See [HEROES.md](HEROES.md) for upstream and community contributors.

- Documentation: [https://forgeu1.vercel.app/docs](https://forgeu1.vercel.app/docs)
- Releases and issues: [https://github.com/bloodf/ForgeU1](https://github.com/bloodf/ForgeU1)
- Companion plugins: [docs/plugins.md](docs/plugins.md) (`u1control`, `spooler`, `orca_print_calculator`, `embedder`, `orca_organizer`, `spoolancer`, `peekforge`)

## Checksums

<!-- CHECKSUMS_PLACEHOLDER -->
