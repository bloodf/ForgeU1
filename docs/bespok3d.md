---
title: Bespok3d Plugins
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d plugins

ForgeU1 includes `bespok3d-pkg`, a clean-room GPL-3.0 package manager that lets you browse and install compatible community `.b3` plugins from the [Bespok3d](https://github.com/Bespok3d) catalog without leaving Firmware Config.

The `.b3` format and index are maintained by the Bespok3d contributors under `AGPL-3.0-or-later`. No Bespok3d source code or `.b3` archives are bundled inside ForgeU1; packages are downloaded on demand over HTTPS from the printer.

## How it works on ForgeU1

Open **Updates & Plugins** in [Firmware Config](firmware_config.md) and select the **Bespok3d** section:

1. Click **Refresh catalog** to fetch `index.json` from `Bespok3d/main-index`.
2. Browse entries marked **Compatible**, such as `panda-pwr`, `u1-audio`, or `layer-intervalometer`.
3. Install, update, control services (`start`, `stop`, `restart`), or uninstall directly from the web UI.

ForgeU1 keeps stock `S90lmd` untouched and runs plugin background services under `S99bespok3d-plugins` with a `96M` cgroup memory limit and optional `fake-service` supervision.

## Conflict guards and verification

Before installing any `.b3` archive, `bespok3d-pkg`:

- Refuses plugins already built into ForgeU1 (including `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*`, and `rfid-*`).
- Refuses `install.instrument` diffs, `kernel-module` placements, and file collisions with unowned paths.
- Rejects non-HTTPS URLs, oversized archives (`> 48 MB`), absolute paths, `..` traversal, ZIP symlinks, and files not listed in `manifest.json["files"]` (except `manifest.json` and `manifest.json.sig`).
- Checks the catalog `fingerprint` change-detection digest (when present) and verifies every `sha256` entry listed in `manifest.json["files"]`. Detached GPG signatures (`manifest.json.sig`) are not verified yet.

Every installed file and service descriptor is recorded in `/oem/bespok3d/installed/<name>.json` so uninstalling removes all placed symlinks and descriptors cleanly.

## Active modular layer requirement and nginx checks

- **Writable rootfs overlays:** Placements targeting `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`), or `/home/lava/moonraker/moonraker/components` (`moonraker-component`) require an active [modular extended layer](modular_updates.md) so `extended-module boot-activate` mounts those directories with a writable tmpfs-backed `overlayfs`. On a base SquashFS boot with no active modular layer, those directories stay read-only and `bespok3d-pkg` refuses the install during its writeability preflight.
- **Nginx validation:** `bespok3d-pkg` validates the nginx configuration with `nginx -t` on install and update (rolling back on error) and during `S49zbespok3d-relink` at boot (creating `/var/log/nginx` and `/var/cache/nginx` if missing and unlinking `bespok3d-*` snippets if validation fails so `S50nginx` can start). It does not reload a running `nginx` automatically after install or uninstall; reload `S50nginx` or reboot to activate new or removed routes.

## Configuration

Toggle Bespok3d plugin support under **Settings → Integrations → Bespok3d Plugins (.b3)** or in `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

CLI commands on the printer:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
