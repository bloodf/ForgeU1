# ForgeU1

[![Latest release](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest)
[![Pre-release](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) is open-source modular custom firmware for the Snapmaker U1 4-toolhead 3D printer, based on stock `2.2.0.262`. Documentation and release overview are live at [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 is a fork of [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) licensed under `GPL-3.0-or-later`. ForgeU1 is independent and is not affiliated with Snapmaker.

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.

## Highlights

- **Modular split updates**: After flashing the ~260 MB base `.bin`, install ~8–15 MB `U1_layer_<profile>_<version>.tar.gz` layers and standalone app overrides with 2-boot automatic rollback.
- **Firmware Config Studio**: Redesigned web interface at `/firmware-config/` with unified search, modified-only filters, and bundled offline **Help & Docs**.
- **U1 Studio themes**: Dark and light Snapmaker U1 themes for Fluidd (`v1.39.0`) and Mainsail (`v2.20.0`).
- **Wave 7 `u1control` APIs**: Capability discovery, `X-Api-Key`/JWT/cookie/`?token=` auth, RFID API, persistent print scheduler, calibration summary, `u1_health`, camera controls, chamber soak, pause-at-layer, quiet mode, night schedule, pre-print preflight, quick reprint, and Remote Screen view-only mode.
- **Screen-independent AI**: Keep defect detection active with either `snapmaker` or `helixscreen` selected for `[components] gui`.
- **Snapmaker U1 upstream fixes**: Stock `2.2.0.262` plus backported fixes from `Snapmaker/u1-klipper` and `Snapmaker/u1-moonraker` (`filament_feed`, `flow_calibrator`, `toolhead`, `exclude_object`, `print_task_config`, `job_state`, `metadata`, CORS).

## Companion plugins and tools

- [U1 Control (`u1control`)](https://github.com/bloodf/u1control) — OrcaSlicer 2.5+ plugin for print setup with toolhead mapping, live cameras, RFID filament profiles, Spoolman sync, file manager, and ForgeU1 settings
- [Spooler](https://github.com/bloodf/spooler) — Spoolman inventory for OrcaSlicer with auto-synced filament profiles and live printer slots
- [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) — Build-plate pricing with Spoolman filament cost, energy, labor, fees, batch pricing, and quotes
- [Embedder](https://github.com/bloodf/embedder) — Magnet and NFC pockets with automatic print pauses for OrcaSlicer 2.5+
- [Orca Organizer](https://github.com/bloodf/orca_organizer) — True-shape plate arrangement so concave parts interlock
- [Spoolancer](https://github.com/bloodf/spoolancer) — Open-source ESP32-S3 filament scale with NFC, local web inventory, optional Spoolman, and printable CAD
- [PeekForge](https://github.com/bloodf/peekforge) — macOS Quick Look for 3D printing / CAD files (STL, multi-color 3MF, STEP, IGES, GLB, OBJ) and Markdown

See [Companion Plugins and Tools](docs/plugins.md) for setup details and how `u1control` discovers ForgeU1 APIs.

## Download

Download the firmware from [ForgeU1 releases](https://github.com/bloodf/ForgeU1/releases) and follow the [installation guide](docs/install.md).

To update ForgeU1, open **Firmware Config** and select **Check for Modular Update** (layer updates) or **Check for Firmware Upgrade** (full `.bin` images). ForgeU1 blocks OTA checks against Snapmaker and `paxx12` servers.

## Documentation

Browse the guides online at [forgeu1.vercel.app/docs](https://forgeu1.vercel.app/docs), in [docs/index.md](docs/index.md), or open **Help & Docs** in Firmware Config to read them offline on the printer. The Next.js site for Vercel uses `web/`.

## Building from source

Follow the [build guide](docs/development.md) to build ForgeU1 with Docker.

## Dependent projects

- [v4l2-mpp](https://github.com/paxx12/v4l2-mpp) - Hardware-accelerated camera stack with WebRTC streaming, V4L2 controls, and settings persistence
- [screen-apps](https://github.com/paxx12/screen-apps) - U1 touchscreen applications and UI components
- [prometheus-klipper-exporter](https://github.com/scross01/prometheus-klipper-exporter) - Prometheus metrics exporter for Klipper
- [snapmaker-u1-timelapse-recovery](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Tool to recover corrupted timelapse videos
- [rockchip-linux/kernel](https://github.com/rockchip-linux/kernel) - Rockchip kernel source for building additional kernel modules

## Community

Join the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) and visit the **#u1-printer** channel to connect with other users using ForgeU1, share experiences, and get help.

## Issues

Check whether the issue also occurs on stock firmware. Report ForgeU1 bugs in the [ForgeU1 issue tracker](https://github.com/bloodf/ForgeU1/issues).

Pull requests are the preferred way to propose changes and are reviewed before merging.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for information about contributing to this project.

See [HEROES.md](HEROES.md) for contributors who made significant contributions to each release.

## License

ForgeU1 uses the [GNU General Public License](LICENSE), version 3 or later (`GPL-3.0-or-later`). Individual tools and dependencies list their licenses in their own directories.
