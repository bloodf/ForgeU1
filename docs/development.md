---
title: Building from Source
---

# Building from Source

## Understanding Overlays

ForgeU1 modifies stock Snapmaker firmware through overlays. Each overlay can perform one or more of these tasks.

- Add patches to modify existing firmware files
- Copy additional files to the firmware root filesystem
- Run build-time scripts to install components
- Enable features without changing the base firmware source

Each overlay is self-contained and numbered to control application order. This modular approach makes it easy to:
- Enable/disable features by including/excluding overlays
- Add custom modifications without conflicts

For external third-party components, see [Third-Party Integrations](design/third_party.md).

For external RFID API and mapping details, see [External RFID Support](design/filament_detect.md).

For features that depend on the mainboard, see [Printer Versions](design/printer_versions.md).

## Prerequisites

- Git with submodule support
- Docker with its daemon running

The `./dev.sh` script builds and runs a Debian Trixie container with the native build tools and ARM64 cross-compilers used by the firmware build. It does not run an ARM64 Debian system.

On Windows, use WSL2 with Docker Desktop integration and keep the checkout in the WSL Linux filesystem, such as `~/src`. The `./dev.sh` launcher checks the checkout's filesystem type and stops before starting Docker when WSL is using a Windows-mounted filesystem (`drvfs` or `9p`). Move the repository into the WSL Linux filesystem and rerun the command. Git checks out text files with LF line endings, including extensionless scripts. Before creating the squashfs image, the builder stops if a staged script has a CRLF shebang or if it cannot finish scanning the filesystem.

## Source Repository

Build from the [ForgeU1 repository](https://github.com/bloodf/ForgeU1). The Next.js site for Vercel uses `web/` and deploys to [forgeu1.vercel.app](https://forgeu1.vercel.app). The printer's offline **Help & Docs** bundles come from `docs/` via `scripts/build_docs_bundle.py`.

### Using Codeberg Mirror

To fetch third-party `paxx12` camera and screen dependencies from [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configure Git to rewrite the `paxx12` URL prefix.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

This global setting affects all repositories that use the specified prefix.

## Quick Start

Build tools and download firmware:

```bash
./dev.sh make tools
./dev.sh make firmware
```

The build verifies downloads against pinned SHA256 values. It replaces a cached download only after the replacement passes verification.

Build the ForgeU1 `extended` profile.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

The release workflows set `FIRMWARE_SOURCE_URL` to the URL of the repository
they run in, and the image stores it in `/etc/FIRMWARE_SOURCE_URL`. Other
builds do not have this file.

Open a shell in the development environment:

```bash
./dev.sh bash
```

## Tests

Run the download and cache tests without downloading stock firmware:

```bash
./dev.sh make test-downloads
```

Run the full test suite:

```bash
./dev.sh make test
```

The full target runs the download/cache and build-guard regression tests, builds the firmware tools, and verifies that the pinned stock image survives unpack and repack byte-for-byte. It downloads the stock image if it is not already cached. The build-guard tests cover WSL filesystem rejection and staged CRLF shebang detection.

Pull-request CI runs this suite before building the current rolling profiles. A newer run for the same pull request cancels its superseded run; separate pull requests run independently.

## Mods

The `PROFILE` argument is parsed as `<firmware>[-<mod>]*`: a single required
firmware name, followed by zero or more optional mod names, each joined
with a `-`. The firmware name selects overlays from `overlays/firmware-<firmware>/`,
and each mod name adds overlays from `overlays/mods/<mod>/`. Mods
can be freely combined, e.g. `extended-devel`, `extended-qemu`, or
`extended-devel-qemu`.

Run `make mods` to list the firmwares and mods currently available.

See [Mods](mods.md) for naming conventions and the rules around
contributing your own mod.

## Overlays

Overlays are organized into categories based on their scope and build mods. Each overlay is numbered to indicate its application order within its category.

### Overlay Categories

- **common/** - Core modifications applied to all firmware builds
- **firmware-\<name\>/** - Modifications specific to a firmware, e.g. `firmware-extended/`
- **mods/\<name\>/** - Optional, composable overlays enabled by adding `-<name>` to `PROFILE`, e.g. `mods/devel/`

## Build Options

- `extended-devel` - Add the `devel` mod overlays from `overlays/mods/devel/`
  - e.g. `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - Add the `qemu` mod overlays from `overlays/mods/qemu/` (eth0 hotplug and virtio-touch hwdb mapping for the QEMU dev environment)
  - e.g. `./dev.sh make build PROFILE=extended-qemu`
  - QEMU profiles use gzip for SquashFS because the pinned emulator kernel cannot mount Zstandard images. Printer profiles still use Zstandard.
  - QEMU keeps the host time from its virtual clock so the browser accepts new login sessions.
- `extended-afc` - **Experimental; included in ForgeU1 releases.** Add the `afc` mod overlays from `overlays/mods/afc/`, integrating the full [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) for physical AFC hardware (hubs, buffers, lane control) over CAN bus. See [Experimental AFC Mod](#experimental-afc-mod) below.
  - e.g. `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Experimental; included in ForgeU1 releases.** Add the maintained `multiace` mod from `overlays/mods/multiace/` for Anycubic ACE support. This is a separate profile from `extended-afc`.
  - e.g. `./dev.sh make build PROFILE=extended-multiace`

### Devel Mod Features

When running firmware built with the `devel` mod, additional development tools are available:

**Entware Package Manager**

> The Entware is considered highly untrusted component,
> and might be removed at any point in the future without notice.

The devel mod includes Entware support for installing additional packages. After booting the devel firmware, initialize Entware:

```bash
entware-ctrl init
```

This sets up the Entware environment in `/userdata/extended/entware` and installs the bootstrap packages.

Other entware-ctrl commands:

- `entware-ctrl start` - Activate Entware (mount /opt)
- `entware-ctrl stop` - Deactivate Entware (unmount /opt)
- `entware-ctrl nuke` - Remove Entware installation completely

Once initialized, use `opkg` to install packages from the Entware repository.

### Experimental AFC Mod

> **Experimental**: The `afc` mod is not maintained by ForgeU1 (see
> [Mods](mods.md#rules)) and may break or be removed at any point without
> notice. It ships in ForgeU1 releases as an optional profile and remains
> disabled in Firmware Config until explicitly enabled.

Unlike the [AFC-Lite Stub](afc-lite.md), which is a status-reporting-only
compatibility shim included in the regular `extended` build, the `afc` mod
adds the **real** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)
for people with actual AFC hardware (hubs, buffers, lane control) connected
over CAN bus. It:

- Clones `AFC-Klipper-Add-On` from upstream at build time into
  `/home/lava/AFC-Klipper-Add-On`.
- Adds udev rules bringing up the onboard CAN bus chip at 1 Mbps so external
  AFC MCUs can be reached — see
  [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md)
  for wiring and MCU flashing instructions.
- Patches Moonraker's gcode metadata parser and Klipper's extruder handling
  for compatibility with AFC's virtual lane extruders.
- Exposes an **Enable AFC-Klipper-Add-On Plugin** toggle under
  **Integrations** in Fluidd/Mainsail firmware config, which runs
  AFC-Klipper-Add-On's own installer to wire it into Klipper. It is disabled
  by default even on `extended-afc` builds. AFC Lite and the full add-on
  are mutually exclusive: enabling the full add-on removes AFC Lite's
  config, and enabling AFC Lite while the full add-on is active is
  refused — disable the full add-on first.

### Directory Structure

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Overlay Structure

Each overlay directory can contain:

- `patches/` - Patch files applied to extracted firmware
- `root/` - Files copied to firmware root filesystem
- `scripts/` - Build-time scripts executed during firmware build
- `pre-scripts/` - Scripts executed before main build process

### Application Order

Overlays are applied in the following order:

1. All overlays from `common/` (in numeric order)
1. Firmware-specific overlays from `firmware-${firmware}/` (in numeric order)
1. Mod-specific overlays from `mods/${mod}/` (in numeric order), for each `-${mod}` in `PROFILE`, in the order given

**Firmware Config functions**

Overlays add YAML files to `/usr/local/share/firmware-config/functions/`.
Use an argument list for a setting that reads a value directly. Firmware Config
reads the file in-process with the same parser and defaults as `extended-config.py get`.
The final argument is optional.

```yaml
get_cmd: [/usr/local/bin/extended-config.py, get, /home/lava/printer_data/config/extended/extended2.cfg, camera, internal, paxx12]
```

Use `if_config` to show a setting, action, quick action, status section or link
when a value matches. Choose either `is` or `not` with a single value or a list.
The file defaults to `extended2.cfg` and the fallback to an empty string.

```yaml
if_config: {section: camera, key: internal, default: paxx12, is: [paxx12, paxx12-ai]}
```

Keep `if_cmd` for checks such as whether a helper exists on the installed Base.
When both conditions are present, both must pass. Firmware Config rechecks them
before running a setting or action. A link can also require a setting through
its existing `condition` field.

### Integrating Upstream Klipper Patches

The `11-patch-klipper` overlay in `firmware-extended/` backports upstream Klipper commits. To add new patches:

1. **Download the commit as a patch from GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub serves any commit as a patch by appending `.patch` to the commit URL.

2. **Name with order prefix and commit hash:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Place in the target path within the overlay:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   The `patches/` directory maps to the firmware root, so `patches/home/lava/klipper/` applies patches to `/home/lava/klipper/` where Klipper is installed.

4. **Edit the patch to remove irrelevant hunks:**
   Upstream commits often include `docs/` and config changes that don't apply. Remove those hunks, keeping only the Python code changes in `klippy/`.

5. **Document in the overlay README:**
   Update `11-patch-klipper/README.md` with links to the upstream commits.

## Project Structure

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Configuration

Edit `vars.mk` to configure base firmware and kernel.

## Extract Firmware

To extract and examine the base firmware:

```bash
./dev.sh make extract
```

Output: `tmp/extracted-<version>/` (the `FIRMWARE_VERSION` from `vars.mk`)

## Upgrade Firmware

To build and deploy firmware directly to a connected printer:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Example:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

By default, the script uses `snapmaker` as the SSH password. To use a different password:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Release Process

The project uses GitHub Actions and Semantic Versioning (`vMAJOR.MINOR.PATCH`) for releases:

1. Add a section for the release in [CHANGELOG.md](../CHANGELOG.md) (or let `scripts/generate_changelog.py` classify commits since the previous SemVer tag)
2. Push a version tag such as `v1.0.0` on `main` (or dispatch `.github/workflows/release.yaml` manually)
3. ForgeU1 profiles (`extended`, `extended-afc`, `extended-multiace`), modular layers, and the apps manifest are built
4. Categorized release notes and checksums are generated and published to GitHub Releases

## Tools

### rk2918_tools

- `afptool` - Android firmware package tool
- `img_maker` - Create Rockchip images
- `img_unpack` - Unpack Rockchip images
- `mkkrnlimg` - Create kernel images

### upfile

Firmware unpacking utility for Snapmaker update files.
