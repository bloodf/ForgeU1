---
title: Firmware Upgrade Channels
---

# Firmware Upgrade Channels

ForgeU1 updates directly from [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) GitHub Releases through Firmware Config and blocks upstream Snapmaker and `paxx12` OTA checks.

## ForgeU1 GitHub Releases updates

Every build of `bloodf/ForgeU1` (local, pull request, rolling, and release) embeds `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL`, omits `/etc/FIRMWARE_UPGRADE_URL`, and refuses upstream `paxx12` mirror URLs at build time (`01_store_version.sh`) and at boot (`10-firmware-imposter.sh`). Existing printers flashed with the legacy `bloodf/SnapmakerU1-Extended-Firmware` source URL can still download verified release assets from `bloodf/ForgeU1`.

Configure the channel under **Integrations → Firmware Upgrade Channel** in Firmware Config, stored in `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (default) — checks `rolling` when `/etc/FULLVERSION` contains `-develop-`, and `stable` on release builds.
- **stable** — queries `https://api.github.com/repos/<owner>/<repo>/releases/latest` for the latest non-prerelease build.
- **testing** — queries `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` and picks the newest non-draft release other than `rolling`.
- **rolling** — queries `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` for the rolling `develop` build.
- **none** — disables ForgeU1 update checks and hides **Check for Firmware Upgrade**.

This updater runs from Firmware Config (`fork-firmware-upgrade.py`) using `/usr/local/bin/curl` (when installed) with `--proto =https --proto-redir =https`, and does not require Snapmaker Cloud or a reboot when changing channels:

1. **Check for Firmware Upgrade** reads `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc`, or `extended-multiace`), and `/etc/FULLVERSION`, matches the `U1_<profile>_*_upgrade.bin` asset for the current profile, verifies the download URL matches the allowed `bloodf/ForgeU1` prefix (or the device's configured GitHub repository prefix), parses its byte size and SHA256 digest from the `## Checksums` table in the release notes, compares the release version against `/etc/FULLVERSION`, and writes `/run/fork-upgrade/pending.json` (in a mode `0700` directory) when an update is available.
2. **Install Firmware Upgrade** appears when `/run/fork-upgrade/pending.json` is present, verifies `pending.json` matches `/etc/BUILD_PROFILE` and the allowed repository `releases/download/` prefix on `github.com`, downloads the matched `.bin` asset over HTTPS only, verifies the exact byte size and SHA256 digest against the checked release metadata (removing the temporary file and aborting on any mismatch), and runs `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

Firmware Config and the touchscreen update API list paragraphs and bullets from `## Notice` before the release changes. Check these warnings before installing a base image or modular layer.

On builds with the legacy **Install Firmware Upgrade** action, the printer checks the staged download URL before running `curl`. It accepts only HTTPS release assets from the GitHub repository in `/etc/FIRMWARE_SOURCE_URL`. If the file is missing, the repository defaults to `bloodf/ForgeU1`.

Both `firmware-upgrade-install` and `fork-firmware-upgrade-install` set `block_while_printing: true` so Firmware Config refuses to start an upgrade while a print is active.

See [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) for the implementation.

For lighter ~8–15 MB updates without reflashing the full `.bin` image, see [Split Modular Firmware Updates](modular_updates.md).

## MCU Firmware

Stock firmware flashes the main MCU and every print head MCU on each upgrade. When **Integrations → Skip Up-to-Date MCU Flash** is enabled (`[components] skip_current_mcu_flash: true` in `extended/extended2.cfg`), `systemUpgrade.sh` reads each MCU's running version first and skips any MCU that already runs the version in the upgrade file. This makes upgrades between builds of the same stock base faster while still flashing MCUs that differ or cannot be read.

By default (`skip_current_mcu_flash: false`), `systemUpgrade.sh` flashes all MCUs identically to stock.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

The upgrade is performed by the firmware being upgraded from, so enabling the option takes effect starting with the next firmware upgrade.

See [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) for the implementation.

## Touchscreen GUI OTA endpoint

Stock firmware periodically asks `https://id.snapmaker.com/api/device/firmware/latest` whether a new build is available while signed in to Snapmaker Cloud.

ForgeU1 redirects `unisrv` update checks through `libfirmware-imposter.so` (`10-firmware-imposter.sh`) to `https://forgeu1.vercel.app/api/device/firmware/latest` (unless `[components] fork_upgrade` is `none`), sending only non-personal build parameters: `channel`, `version`, `fullversion` (Base `/etc/FULLVERSION`), `build_version`, and `build_profile`. `libfirmware-imposter.so` strips the `Authorization` header on both the rewritten `/latest` request and follow-up requests to the same origin (such as `/api/device/firmware/upgrade_desc` and `/api/device/firmware/current`).

ForgeU1 omits `/etc/FIRMWARE_UPGRADE_URL`, hides legacy `components.upgrade` in Firmware Config, and rejects `paxx12` / `snapmakeru1-extended-firmware.pages.dev` mirror URLs at both build time and boot.
