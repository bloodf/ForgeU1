---
title: Companion Plugins and Tools
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Companion plugins and tools

These open-source plugins and hardware tools are designed to pair with **ForgeU1** and the Snapmaker U1.

## OrcaSlicer plugins

| Project | Purpose | How it pairs with ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | OrcaSlicer 2.5+ plugin for print setup with toolhead mapping, live cameras, RFID filament profiles, Spoolman sync, file manager, and firmware settings | Reads `GET /firmware-config/api/capabilities` and uses the [Wave 7 APIs](u1_apis.md) (`X-Api-Key`, Bearer, cookie, or `?token=` auth) |
| [Spooler](https://github.com/bloodf/spooler) | Spoolman inventory for OrcaSlicer with auto-synced filament profiles and live printer slots | Works alongside [SpoolLink](spoolman.md) so slicer presets match loaded spools |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Prices every build plate using Spoolman filament cost, energy, labor, fees, batch pricing, and quotes | Reads filament cost data from the same Spoolman instance used by ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Creates magnet and NFC pockets with automatic print pauses for OrcaSlicer 2.5+ | Works with Klipper `PAUSE`/`RESUME` and ForgeU1 print-by-object safe pause |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Arranges build plates by real part geometry so concave shapes interlock | Pure slicer-side layout tool compatible with ForgeU1 print jobs |

## Companion hardware and desktop tools

| Project | Purpose | How it pairs with ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Open-source ESP32-S3 filament scale with NFC, local web inventory, optional Spoolman, and printable CAD | Tracks remaining spool weight and tags alongside ForgeU1 [OpenRFID](design/rfid.md#enabling-openrfid) and [Spoolman](spoolman.md) |
| [PeekForge](https://github.com/bloodf/peekforge) | macOS Quick Look extension for 3D printing / CAD files (STL, multi-color 3MF, STEP, IGES, GLB, OBJ) and Markdown | Previews exported U1 plates and repository guides locally on macOS |

## Using U1 Control with ForgeU1

1. Install [U1 Control](https://github.com/bloodf/u1control) in OrcaSlicer 2.5+.
2. Point it at your printer address (`http://<printer-ip>`).
3. If **Require Login** (`force_logins: true`) is enabled in [Firmware Config](firmware_config.md), provide your Moonraker API key (`X-Api-Key`) or sign in so nginx auth checks pass across `/firmware-config/`, `/screen/`, and `/webcam*/`.
4. `u1control` calls `GET /firmware-config/api/capabilities` to detect `brand: "ForgeU1"`, the active layer version, cameras, screen GUI, view-only mode, and available endpoints.

See [ForgeU1 APIs and contracts](u1_apis.md) for the complete endpoint reference.
