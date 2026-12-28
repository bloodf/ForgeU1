# [![ForgeU1 — Modular firmware for Snapmaker U1](.github/assets/forgeu1.svg)](https://forgeu1.vercel.app)

<p align="center">
  <strong><a href="https://github.com/bloodf/ForgeU1/releases/latest" title="Latest stable release">Download</a></strong> ·
  <a href="#install-forgeu1">Install</a> ·
  <a href="docs/install.md#troubleshooting">Recovery</a> ·
  <a href="https://forgeu1.vercel.app/docs">Guides</a>
</p>

**ForgeU1** is open-source firmware for the Snapmaker U1, based on stock `2.2.0.262`.
Open **Firmware Config** in your browser to track spools across all four toolheads, check cameras and manage apps.
A typical [modular update](docs/modular_updates.md) downloads **8–15 MB** and leaves the Base firmware in place.

[![Firmware Config overview with the installed Base and layer versions, update controls and shortcuts to cameras and Filament Manager](docs/screenshots/firmware-config.png)](docs/screenshots/firmware-config.png)

| [Settings](docs/firmware_config.md) | [Plugins](docs/bespok3d.md) |
| --- | --- |
| [![Settings for Fluidd, Mainsail, Remote Screen and cameras](docs/screenshots/firmware-config-settings.png)](docs/screenshots/firmware-config-settings.png) | [![Bespok3d catalog with plugin compatibility and install controls](docs/screenshots/firmware-config-updates.png)](docs/screenshots/firmware-config-updates.png) |
| Use **Modified only** to see which settings differ from the defaults. | Check compatibility and install plugins from the Bespok3d catalog. |

## Install ForgeU1

> [!WARNING]
> Installing custom firmware does not automatically void your warranty. Snapmaker excludes damage caused by custom firmware from warranty coverage.
> Read the [warranty terms](https://www.snapmaker.com/terms-of-use) and make sure you know how to [restore stock firmware](docs/install.md#reverting-to-stock-firmware) before proceeding. Install at your own risk.

Download the **Base `.bin`** from the [latest stable release](https://github.com/bloodf/ForgeU1/releases/latest).
Choose the file that matches your hardware. For a standard U1, use `U1_extended_<version>_upgrade.bin`.

| Your setup | Build profile |
| --- | --- |
| Standard Snapmaker U1 | **`extended`** |
| [Full AFC hardware over CAN](docs/development.md#experimental-afc-mod) | `extended-afc` (experimental) |
| [Anycubic ACE via multiACE](docs/multiace.md) | `extended-multiace` (experimental) |

1. Copy the `.bin` file to the root of a FAT32 USB drive and insert it into the printer.
2. On the touchscreen, go to **Settings > About > Firmware Version > Local Update**. Select the file, confirm and wait for the printer to restart.
3. Enable **Settings > Maintenance > Advanced Mode** and restart once more.
4. Open **Firmware Config** from the top bar of Fluidd or Mainsail, or go to `/firmware-config/` on your printer.

[Full installation guide](docs/install.md) · [Troubleshooting](docs/install.md#troubleshooting) · [Restore stock firmware](docs/install.md#reverting-to-stock-firmware)

## Update an existing installation

Check the [changelog](CHANGELOG.md) for Base requirements, then open **Firmware Config**.

| Choose | When to use it |
| --- | --- |
| [Check for Modular Update](docs/modular_updates.md) | Install a layer for the same Base version and build profile. If two consecutive boots go unconfirmed, ForgeU1 restores the previous layer or starts from the Base. |
| [Check for Firmware Upgrade](docs/firmware_upgrade.md) | Install a full Base image (about 260 MB) when the operating system, kernel or early boot files change. |

The updater checks [ForgeU1 releases](https://github.com/bloodf/ForgeU1/releases) and verifies the file size and SHA-256 before installation. It blocks OTA checks against Snapmaker and `paxx12` servers.

## Set up your printer

- **Web interface** — Choose Fluidd or Mainsail and switch between light and dark [U1 Studio themes](docs/firmware_config.md).
- **Filament** — [Read NFC tags](docs/nfc_spoolman_setup.md) and [sync loaded spools with Spoolman](docs/spoolman.md).
- **Monitoring** — [Stream your cameras](docs/camera_support.md), [view the touchscreen remotely](docs/remote_screen.md) or [set up print notifications](docs/notifications.md).
- **Touchscreen** — Keep the stock interface or try [HelixScreen](docs/helixscreen.md). [AI defect detection](docs/u1_apis.md#screen-independent-ai-defect-detection) works with either screen.
- **Automation** — Use the [ForgeU1 APIs](docs/u1_apis.md) to schedule a print, check calibration, read RFID tags or review tool changes.

Browse the [online guides](https://forgeu1.vercel.app/docs) or the [documentation in this repository](docs/index.md).
For offline help in English, open **Help & Docs** in Firmware Config.

## Companion tools

[U1 Control](https://github.com/bloodf/u1control) brings ForgeU1 into OrcaSlicer 2.5+. Map toolheads, check live cameras and match RFID profiles to the filament loaded on the printer. [Connect OrcaSlicer to your U1](docs/plugins.md#using-u1-control-with-forgeu1).

| Tool | What it does |
| --- | --- |
| [Spooler](https://github.com/bloodf/spooler) | Syncs Spoolman inventory and filament profiles with OrcaSlicer. |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Estimates the cost of a plate from filament, energy, labor and fees. |
| [Embedder](https://github.com/bloodf/embedder) | Adds magnet or NFC pockets and pauses the print for insertion. |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Arranges parts on a plate using their actual outlines. |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Weighs spools and reads NFC tags with an ESP32-S3 scale. |
| [PeekForge](https://github.com/bloodf/peekforge) | Previews 3MF, STL and CAD files in macOS Quick Look. |

## Development and support

[Build with Docker](docs/development.md) · [Changes from upstream](docs/fork_changes.md) · [Contribute](CONTRIBUTING.md) · [Contributors](HEROES.md)

For help, visit **#u1-printer** on the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536).
When [reporting a bug](https://github.com/bloodf/ForgeU1/issues), include your firmware version, build profile and whether you have seen the same behavior on stock firmware.

<details>
<summary>Projects ForgeU1 builds on</summary>

- [v4l2-mpp](https://github.com/paxx12/v4l2-mpp) provides hardware-accelerated video streaming and camera controls.
- [screen-apps](https://github.com/paxx12/screen-apps) provides touchscreen apps and UI components.
- [prometheus-klipper-exporter](https://github.com/scross01/prometheus-klipper-exporter) exports Klipper metrics to Prometheus.
- [snapmaker-u1-timelapse-recovery](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) recovers damaged timelapse videos.
- [rockchip-linux/kernel](https://github.com/rockchip-linux/kernel) supplies the source for additional kernel modules.

</details>

## License and credits

ForgeU1 is an independent, open-source fork of [Snapmaker U1 Extended Firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) by [@paxx12](https://github.com/paxx12).
It includes fixes from Snapmaker’s [Klipper](https://github.com/Snapmaker/u1-klipper) and [Moonraker](https://github.com/Snapmaker/u1-moonraker) repositories. ForgeU1 is not affiliated with Snapmaker.

ForgeU1 uses the [GNU General Public License, version 3 or later](LICENSE) (`GPL-3.0-or-later`). Individual tools and dependencies retain their own licenses.
