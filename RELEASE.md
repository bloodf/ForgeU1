<!-- CHANGELOG_PLACEHOLDER -->

## Install

For detailed installation instructions, see the [Installation Guide](https://forgeu1.vercel.app/docs/install).

Quick steps:

1. Download the `.bin` matching your setup and put it on a FAT32-formatted USB device:
   - `U1_extended_{{VERSION}}_upgrade.bin` for standard builds
   - `U1_extended-afc_{{VERSION}}_upgrade.bin` for the full AFC add-on
   - `U1_extended-multiace_{{VERSION}}_upgrade.bin` for multiACE
2. On the printer go to `Settings` > `About` > `Firmware Version` > `Local Update`
3. Select `.bin` and confirm.

Once the base `.bin` is installed, future extended-layer updates can also be applied with the matching `U1_layer_<profile>_{{VERSION}}.tar.gz` bundle without reflashing the full image. See [Split Modular Firmware Updates](https://forgeu1.vercel.app/docs/modular_updates).

## Troubleshooting

- **Custom extensions installed via SSH**: Installing third-party extensions or modifications over SSH (for example [helixscreen](https://github.com/prestonbrown/helixscreen)) can break the system. Because such changes are made outside the supported extended configuration, the built-in recovery may not undo them, and in some cases the system becomes very hard to recover. Do this only if you understand the risks and know how to restore the printer. If something breaks, try recovery in order: first `extended-recover.txt` (resets extended configuration), then `full-recover.txt` (also clears persisted changes, printer data and the debug flag), and only if neither works, reflash stock firmware via the [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes).

## Revert

1. Download `.bin` from the [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes).
2. Follow the same as for install.

## Community

Join the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) and visit the **#u1-printer** channel to connect with other users using the custom firmware, share experiences, and get help.

## Support and attribution

ForgeU1 is forked from [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) and retains upstream credit under `GPL-3.0-or-later`. See [HEROES.md](https://github.com/bloodf/ForgeU1/blob/main/HEROES.md) for upstream and community contributors.

- Documentation: [https://forgeu1.vercel.app/docs](https://forgeu1.vercel.app/docs)
- Releases and issues: [https://github.com/bloodf/ForgeU1](https://github.com/bloodf/ForgeU1)
- Companion plugins: [Companion Plugins and Tools](https://forgeu1.vercel.app/docs/plugins) (`u1control`, `spooler`, `orca_print_calculator`, `embedder`, `orca_organizer`, `spoolancer`, `peekforge`)

## Checksums

<!-- CHECKSUMS_PLACEHOLDER -->

## Notice

<!-- CHANGELOG_NOTICE_PLACEHOLDER -->

> **Fork notice**: ForgeU1 `v{{VERSION}}` (`https://forgeu1.vercel.app`) is a `GPL-3.0-or-later` fork of `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` hosted at `https://github.com/bloodf/ForgeU1`, based on stock Snapmaker U1 firmware `{{BASE_VERSION}}`. Updates pull from `bloodf/ForgeU1` GitHub Releases via Firmware Config (default `auto`: tracks `stable` on release builds and `rolling` on rolling builds; USB Local Update also remains available). Printers flashed with the legacy `bloodf/SnapmakerU1-Extended-Firmware` source URL remain compatible with `bloodf/ForgeU1` release downloads. Upstream Snapmaker and `paxx12` OTA checks remain blocked. Report ForgeU1 issues to `bloodf/ForgeU1`, not upstream.

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> If you notice a problem, always reproduce it on stock firmware before contacting Snapmaker support. Only contact support if the issue also occurs on stock firmware.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.
