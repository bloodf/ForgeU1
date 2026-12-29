---
title: Split Modular Firmware Updates
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Split modular firmware updates

ForgeU1 splits updates into three layers. After flashing the base `.bin`, you can update extended features and bundled apps separately from [ForgeU1 releases](https://github.com/bloodf/ForgeU1/releases).

## Layers

| Layer | Release artifact | Typical size | When it updates |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Stock Snapmaker OS bumps, kernel/module updates, MCU flashes, or changes to early boot/recovery scripts |
| Extended layer | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Firmware Config UI/backend, SpoolLink, Filament Manager, OpenRFID configs, Fluidd/Mainsail, nginx snippets, hooks, and patched Klipper/Moonraker Python files |
| Standalone apps | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB each | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

The manifest only updates apps defined in the installed Base image. [Syncthing](syncthing.md) requires ForgeU1 Base `v1.1.0` or later. MultiACE requires the `extended-multiace` profile.

Core boot, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh`, and recovery scripts always remain in the read-only SquashFS Base image and cannot be overwritten by a modular layer.

## How it works

1. In Firmware Config (**Overview** or **Updates & backup**), click **Check for Modular Update** (uses `[components] fork_upgrade`, default `auto`).
   - If the release includes `U1_apps_manifest_<version>.json`, `extended-module` verifies its repository URL prefix, byte size, and SHA256 digest, validates each entry's HTTPS hostname against the base package definition, and writes data-only overrides to `/oem/modules/extended-pkg/<name>.override`.
   - If the release includes `U1_layer_<profile>_<version>.tar.gz` matching `/etc/BUILD_PROFILE` and a newer version, `extended-module` writes `/run/modular-upgrade/pending-layer.json`.
2. Click **Install Modular Extended Layer** to download, verify size and SHA256, safely extract into `/oem/modules/extended/layer-<version>`, verify `manifest.json` (`profile` and `base_version`), atomically update `active`/`previous` symlinks, and reboot.
3. On boot, `S49modular-layer` runs `extended-module boot-activate` after `S49extended-config` and before `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker`, and `S90lmd`.
   - Read-only bind mounts replace `bind_dirs` and `bind_files`, except `etc/nginx/fluidd.d`, which tries a writable tmpfs-backed `overlayfs` first (so `bespok3d-pkg` can place `web-location` symlinks) and falls back to a read-only bind mount if `overlayfs` is unavailable.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) try writable tmpfs-backed `overlayfs` first, then read-only `overlayfs`, and fall back to per-file read-only bind mounts if `overlayfs` is unavailable.
4. `S99modular-confirm` polls in the background (30 attempts, 3 s apart, ~90 s total) and runs `extended-module confirm-boot` once Moonraker answers HTTP `200` or `401` on `http://127.0.0.1:7125/server/info`, Firmware Config answers HTTP `200` on `http://127.0.0.1:9091/api/enabled` (when `[web] firmware_config` is `true` and `/oem/printer_data/.fluidd` exists), and Klipper (`klippy.py`) is running. It does not require Klipper `ready` or check `S50nginx` or `S90lmd`; if another service fails while those checks pass, use **Rollback Modular Layer** or `extended-module rollback` manually.

## Safety and recovery

- **Base-version lock:** Layers require an exact match on `/etc/BASE_VERSION`. If you flash a newer full `.bin` with a different base version, `boot-activate` disables the stale layer and boots cleanly on Base.
- **Boot-loop protection:** If two consecutive boots fail to reach `confirm-boot`, `S49modular-layer` automatically rolls back `active` to `previous` (or disables the layer to boot Base when no `previous` exists).
- **Manual rollback:** Click **Rollback Modular Layer** in Firmware Config, or run `extended-module rollback` over SSH.
- **USB recovery:** `extended-recover.txt` clears `active`, `.boot-pending`, and `/oem/modules/extended-pkg/*.override`. `full-recover.txt` removes `/oem/modules` completely.
- **Override security:** `extended-pkg` never `source`s `.override` files; it parses only `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64-hex), and `PKG_STRIP_COMPONENTS` (`0` or `1`).

## Building modular artifacts locally

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Disabling modular updates

Set **Integrations → Modular Updates (Layer & Apps)** to **Disabled** (`[components] modular_updates: false` in `extended2.cfg`).
