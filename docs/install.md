---
title: Installation Guide
---

# Installation Guide

Install ForgeU1 on your Snapmaker U1 from a USB drive.

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.

## Prerequisites

- USB drive formatted as FAT32
- Downloaded firmware `.bin` file from [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases)

## Installation Steps

1. **Download Firmware**
   - Get the latest `.bin` file matching your profile from [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` for standard installations
     - `U1_extended-afc_<version>_upgrade.bin` for full AFC hardware over CAN (experimental)
     - `U1_extended-multiace_<version>_upgrade.bin` for Anycubic ACE via multiACE (experimental)

2. **Prepare USB Drive**
   - Format a USB drive as FAT32
   - Copy the downloaded `.bin` file to the root of the USB drive

3. **Install on Printer**
   - Insert the USB drive into the printer
   - On the printer touchscreen, navigate to: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Select the `.bin` file from the USB drive
   - Confirm the installation
   - Wait for the update to complete (printer will reboot)

## Post-Installation

After installation, the printer will automatically reboot.

**Next Steps:**
- [SSH Access](ssh_access.md) - Access the printer via SSH
- [Firmware Configuration](firmware_config.md) - Customize ForgeU1 in U1 Studio or `extended2.cfg`
- [Split Modular Updates](modular_updates.md) - Apply smaller layer updates after the initial base `.bin` flash
- [Camera Support](camera_support.md) - Configure WebRTC camera streaming
- [Remote Screen](remote_screen.md) - Enable remote screen access and view-only mode
- [NFC Tags & Spoolman Setup Guide](nfc_spoolman_setup.md) - Tag your spools and track them in Spoolman
- [Companion Plugins and Tools](plugins.md) - Set up `u1control`, `spooler`, and other companion tools

## Updating Existing Installations

ForgeU1 builds embed `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL` and block upstream Snapmaker and `paxx12` OTA checks. Existing printers flashed with the legacy `bloodf/SnapmakerU1-Extended-Firmware` URL can also download `bloodf/ForgeU1` release assets. To update from Firmware Config:

1. Open `http://<printer-ip>/firmware-config/` and go to **Overview** or **Updates & backup**.
2. Click **Check for Modular Update** for ~8–15 MB layer updates on the same base OS, or **Check for Firmware Upgrade** for a full `.bin` image (uses `auto` by default: `stable` on release builds, `rolling` on rolling builds).
3. If an update is listed for your build profile, click **Install Modular Extended Layer** or **Install Firmware Upgrade**. The updater verifies the repository prefix, file size, and SHA256 before flashing.

USB Local Update also remains available using the matching `.bin` from [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases).

## Reverting to Stock Firmware

If you need to revert to the original Snapmaker firmware:

1. Download the official `.bin` file from the [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Follow the same installation steps as above

## Flash Recovery

In the event that none of the recovery options mentioned above worked and the printer is stuck in a non-working state due to a bug (e.g. getting stuck on the printer setup screen, as mentioned in [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), you can flash the firmware directly onto the printer's mainboard by following the [U1 Flash Recovery](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery) procedure. This should only be done after exhausting all other potential solutions, including working with Snapmaker's customer support team.

**Note**: Flash recovery carries a higher risk of damaging the printer, either through physical damage to the mainboard or through incorrect handling during the process. Users who flash a `.bin` directly onto the mainboard are acting outside of Snapmaker's documented procedures and troubleshooting guides. Use at your own risk.

## Troubleshooting

- **Update fails**: Ensure the USB drive is formatted as FAT32
- **File not found**: Make sure the `.bin` file is in the root directory of the USB drive
- **Printer won't boot**: Try reverting to stock firmware
- **Klipper failed to start**: Open Firmware Config at `http://IP/firmware-config`, go to **Actions** / **Recovery**, and select **Reset Extended to Defaults**. This resets extended settings and reboots the printer.
- **Locked out of the web UI or stuck in setup**: Place an empty trigger file on a FAT32 USB drive and restart the printer (see [Recovery & Reset](firmware_config.md#recovery--reset) in [Firmware Configuration](firmware_config.md)):
  - `extended-recover.txt` — resets the extended configuration to defaults
  - `full-recover.txt` — also clears `/oem/.printer_data` and `/oem/.debug` and reboots when `extended-recover.txt` is not enough
  - `enable-ssh.txt` — re-enables `[remote_access]` `ssh` on boot (can be combined with `extended-recover.txt` or `full-recover.txt`)
- **Web interface or Wi-Fi connection issues**: In the stock printer Wi-Fi settings on the touchscreen, enable **Enable Maximum Compatibility** and reconnect
- For additional help, open an issue on the [ForgeU1 GitHub repository](https://github.com/bloodf/ForgeU1/issues)
