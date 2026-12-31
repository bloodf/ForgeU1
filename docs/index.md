---
title: ForgeU1
---

# ForgeU1

[![Latest release](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest)
[![Pre-release](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) is open-source modular custom firmware for the Snapmaker U1 4-toolhead 3D printer, based on stock `2.2.0.262`. Documentation is live at [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 is a fork of [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) licensed under `GPL-3.0-or-later`. ForgeU1 is independent and is not affiliated with Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.

## Getting started

### Installation

Download the firmware from [ForgeU1 releases](https://github.com/bloodf/ForgeU1/releases). Read the [release notes](https://github.com/bloodf/ForgeU1/releases/latest) and follow the [installation guide](install.md).

Open **Help & Docs** in [Firmware Config](firmware_config.md) to read the English guides offline. The website, Firmware Config and Filament Manager support 15 languages.

### Companion plugins

Pair ForgeU1 with [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer), and [PeekForge](https://github.com/bloodf/peekforge). See [Companion Plugins and Tools](plugins.md).

### Building from source

See the [build guide](development.md) for Docker instructions. The Next.js documentation site for Vercel uses `web/`.

## Community

Join the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) and visit the **#u1-printer** channel to connect with other users running ForgeU1, share experiences, and get help.

## Features

**Web, APIs & Configuration:**

- [Firmware Configuration](firmware_config.md) - Customize ForgeU1 via the U1 Studio web interface, offline docs, or `extended2.cfg`
- [ForgeU1 APIs and contracts](u1_apis.md) - Capabilities handshake, RFID/camera/health/AI APIs, print scheduler, heat-soak, quiet mode, and preflight checks
- [Split Modular Updates](modular_updates.md) - Update extended layers (~8–15 MB) and standalone apps without reflashing the base `.bin`
- [Fluidd or Mainsail](firmware_config.md#web) (selectable) - Choose your preferred web interface with Snapmaker U1 Studio themes
- [Firmware Upgrade Channels](firmware_upgrade.md) - Update directly from ForgeU1 GitHub Releases with SHA-256 verification
- [Printer Hostname](hostname.md) - Set the DHCP and local DNS hostname from the printer name or a custom value
- [Companion Plugins and Tools](plugins.md) - OrcaSlicer plugins and companion hardware/desktop tools for ForgeU1

**Camera & Media:**

- [Camera Support](camera_support.md) - Hardware-accelerated camera stack with WebRTC streaming for internal and USB cameras
- [Remote Screen](remote_screen.md) - View and control the printer screen remotely, with optional view-only mode
- [HelixScreen Touchscreen GUI](helixscreen.md) - Replace the stock touchscreen interface with the third-party HelixScreen Klipper UI
- [Touchscreen Translations](touchscreen_translations.md) - Choose Polish, Italian or Portuguese, or upload a custom translation
- [HTTPS](https.md) - Set up server certificates and optional client authentication
- [Syncthing](syncthing.md) - Synchronize selected folders with trusted devices
- [Ask AI](assistant.md) - Check printer status and find local guides with an optional browser model
- Timelapse Support - Record print timelapses with automatic cleanup
- [Timelapse Recovery Tool](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Recover unplayable timelapse videos

**Klipper Customization:**

- [Klipper and Moonraker Custom Includes](klipper_includes.md) - Add custom configuration files via Fluidd/Mainsail
- [Klipper Print Hooks](klipper_hooks.md) - React to `PRINT_START`, `PRINT_END`, and `CANCEL_PRINT` without modifying stock macros
- [Skew Correction](skew_correction.md) - Correct an out-of-square XY frame with Klipper's `skew_correction` and a print hook
- [Klipper Tweaks](tweaks.md) - Experimental [TMC driver optimizations](tweaks.md#tmc-autotune), [reduced current](tweaks.md#tmc-reduced-current), [heated bed selection](tweaks.md#heated-bed-type), and [object processing for adaptive mesh](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite Stub](afc-lite.md) - Experimental AFC UI compatibility layer for Fluidd/Mainsail
- [Anycubic ACE via multiACE](multiace.md) - Experimental Anycubic ACE support in the `extended-multiace` release profile
- [Panda Breath Chamber Heater](panda_breath.md) - BIQU Panda Breath 300 W chamber heater and air filter integration via Klipper `heater_generic`
- [Filament Feeders](filament_feeders.md) - Feeder setup selection, including longer filament preload for the [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) without hand-editing `filament_feed.py` or `printer.cfg`
- [Backup Toolhead](backup_toolhead.md) - Continue a print on another toolhead when a spool gets stuck or runs out
- [Faulty Toolhead Bypass](faulty_toolhead.md) - Temporary bypass for one failed toolhead thermistor so the other toolheads can still be used
- [Switch Print Toolhead](switch_print_extruder.md) - Move a running print to another toolhead by hand with `SWITCH_PRINT_EXTRUDER`
- [RFID Filament Tag Support](design/rfid.md) - NTAG213/215/216 support for [OpenSpool format](design/openspool.md)
- [Alternative Filament Detection](design/rfid.md#enabling-openrfid) - Alternative detection implementations with extended spool/tag support from Bambu, Creality, Anycubic, and others
- [Spoolman Integration](spoolman.md) - Automatic filament metadata sync and spool tracking via Spoolman, resolving spools by ID or RFID card UID, with [community companion apps](spoolman.md#apps) for tagging and linking spools
- [NFC Tags & Spoolman Setup Guide](nfc_spoolman_setup.md) - Step-by-step guide to tagging spools and tracking them in Spoolman

**Monitoring & Notifications:**

- [Monitoring](monitoring.md) - Integration with Prometheus, Home Assistant, DataDog, and other monitoring systems
- [Push Notifications](notifications.md) - Print, progress and error notifications with camera snapshots and error codes via [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, email or a webhook, configured in Firmware Config
- Moonraker Apprise Notifications - Send print notifications to Discord, Telegram, Slack, and 90+ services ([custom notifiers](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Remote Access:**

- [VPN Remote Access](vpn.md) - Secure remote access via Tailscale
- [Cloud Remote Access](cloud.md) - Cloud-based remote access service for 3D printers

## Support

Report [ForgeU1 issues](https://github.com/bloodf/ForgeU1/issues) on GitHub. See [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) for release contributors.
