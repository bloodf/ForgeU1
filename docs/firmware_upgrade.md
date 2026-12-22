---
title: Firmware Upgrade Channels
---

# Firmware Upgrade Channels

Controls how the stock `unisrv` firmware-update check behaves. Configure the channel via **Integrations → Firmware Upgrade** in Firmware Config, or via the
`components.upgrade` setting in `extended/extended2.cfg`.

Stock firmware periodically asks `https://id.snapmaker.com/api/device/firmware/latest`
whether a new build is available. This project can redirect that check to a
community-run mirror, or disable it outright.

> **Note:** This only has an effect if the printer is connected to Snapmaker
> Cloud. `unisrv` only performs the firmware-update check while signed in, so
> `components.upgrade` is a no-op on a printer that doesn't use Snapmaker Cloud.

## Channels

```ini
[components]
upgrade: none   # or: stable, testing, develop
```

- **none** (default) — the update check fails immediately without making
  any network request at all, so the device never contacts any update host.
- **stable** — redirects the check to a Cloudflare Pages mirror tracking the
  latest tagged [GitHub release](https://github.com/paxx12/SnapmakerU1/releases)
  of this project.
- **testing** — same mirror, but tracks whichever of a release or pre-release
  is newest.
- **develop** — same mirror, but tracks the latest build off the `develop`
  branch — whatever is queued for the next release, ahead of any tag.

## Upstream builds only

Upgrades are only available on release builds of
[`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware).
Each image stores one mirror endpoint in `/etc/FIRMWARE_UPGRADE_URL` and asks
it for every channel. The release workflow that builds the image sets it from a
repository variable:

| Build | Repository variable |
|-------|---------------------|
| release (`pre_release.yaml`) | `FIRMWARE_UPGRADE_URL` |
| rolling `develop` (`develop.yaml`) | `FIRMWARE_UPGRADE_DEVELOP_URL` |

An image without `/etc/FIRMWARE_UPGRADE_URL` (a fork's release, a pull request build or a local
`make build`) hides the Snapmaker Cloud mirror setting (`components.upgrade`) and keeps
`unisrv`'s update check blocked as if `none` were selected. Release builds that do not ship
`/etc/FIRMWARE_UPGRADE_URL` and instead ship `/etc/FIRMWARE_SOURCE_URL` expose the direct
GitHub Releases updater described in [Fork GitHub Releases updates](#fork-github-releases-updates)
below.

To test upgrades in a local build, set `FIRMWARE_UPGRADE_URL`:

```bash
FIRMWARE_UPGRADE_URL=https://snapmakeru1-extended-firmware.pages.dev/api/device/firmware/latest \
  ./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

If the mirror is asked about a build profile it never publishes, it returns an
error. It can be configured to answer that the printer is already up to date
instead.

## What is being sent

When `stable`, `testing`, or `develop` is selected, `unisrv`'s update-check
request is rewritten to the mirror with the following query parameters:

| Parameter | Source | Example |
|-----------|--------|---------|
| `channel` | the selected value (`stable`/`testing`/`develop`) | `stable` |
| `version` | `/etc/VERSION` — stock firmware version | `1.5.1` |
| `build_version` | `/etc/BUILD_VERSION` — this project's `git describe` string | `0.9.0-paxx12-1-gabcdef0` |
| `build_profile` | `/etc/BUILD_PROFILE` — the build profile used | `extended` |

The updater always keeps the current build profile when selecting a firmware
asset. If the selected channel has no image for that profile, it falls back to
the next less-stable channel that has one, in the order `stable` → `testing` →
`develop`. For example, the rolling `extended-multiace` and `extended-afc`
profiles are only published on `develop`, so a printer running one of them is
offered the `develop` build even on `stable` or `testing`. "Check for Firmware
Upgrade" prints a note when this happens. Once a profile is published on the
selected channel, that channel's build is offered again.

The device's own `Authorization: Bearer` token is stripped before the
request is sent, so no Snapmaker account credentials reach the mirror.
Nothing else from the request is forwarded — no printer serial number,
network info, or usage data.

When `none` is selected, no request is made at all: the check is failed
locally before any network I/O happens.

Both `firmware-upgrade-install` and `fork-firmware-upgrade-install` set
`block_while_printing: true` so Firmware Config refuses to start an upgrade
while a print is active.

## Fork GitHub Releases updates

Every build of `bloodf/SnapmakerU1-Extended-Firmware` (local, pull request, rolling, and release) embeds `https://github.com/bloodf/SnapmakerU1-Extended-Firmware` in `/etc/FIRMWARE_SOURCE_URL`, omits `/etc/FIRMWARE_UPGRADE_URL`, and refuses upstream `paxx12` mirror URLs at build time (`01_store_version.sh`) and at boot (`10-firmware-imposter.sh`).

Configure the channel under **Integrations → Firmware Upgrade Channel** in Firmware Config, stored in `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (default) — checks `rolling` when `/etc/FULLVERSION` contains `-develop-`, and `stable` on release builds.
- **stable** — queries `https://api.github.com/repos/<owner>/<repo>/releases/latest` for the latest non-prerelease build.
- **testing** — queries `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` and picks the newest non-draft release other than `rolling`.
- **rolling** — queries `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` for the rolling `develop` build.
- **none** — disables fork update checks and hides **Check for Firmware Upgrade**.

This updater runs from Firmware Config (`fork-firmware-upgrade.py`) using `/usr/local/bin/curl` (when installed) with `--proto =https --proto-redir =https`, and does not require Snapmaker Cloud or a reboot when changing channels:

1. **Check for Firmware Upgrade** reads `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (for example `extended`, `extended-afc`, or `extended-multiace`), and `/etc/FULLVERSION`, matches the `U1_<profile>_*_upgrade.bin` asset for the current profile, verifies the download URL matches `https://github.com/<owner>/<repo>/releases/download/`, parses its byte size and SHA256 digest from the `## Checksums` table in the release notes, compares the release version against `/etc/FULLVERSION`, and writes `/run/fork-upgrade/pending.json` (in a mode `0700` directory) when an update is available.
2. **Install Firmware Upgrade** appears when `/run/fork-upgrade/pending.json` is present, verifies `pending.json` matches `/etc/BUILD_PROFILE` and the configured repository's `releases/download/` prefix on `github.com`, downloads the matched `.bin` asset over HTTPS only, verifies the exact byte size and SHA256 digest against the checked release metadata (removing the temporary file and aborting on any mismatch), and runs `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

See [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware)
for the implementation.

For lighter updates without reflashing the full `.bin` image, see [Split Modular Firmware Updates](modular_updates.md).

## MCU Firmware

Stock firmware flashes the main MCU and every print head MCU on each
upgrade. When **Integrations → Skip Up-to-Date MCU Flash** is enabled
(`[components] skip_current_mcu_flash: true` in `extended/extended2.cfg`),
`systemUpgrade.sh` reads each MCU's running version first and skips any MCU
that already runs the version in the upgrade file. This makes upgrades
between builds of the same stock base faster while still flashing MCUs that
differ or cannot be read.

By default (`skip_current_mcu_flash: false`), `systemUpgrade.sh` flashes all
MCUs identically to stock.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

The upgrade is performed by the firmware being upgraded from, so enabling the
option takes effect starting with the next firmware upgrade.

See [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu)
for the implementation.
