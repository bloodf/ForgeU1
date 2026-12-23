# ForgeU1

[![Latest release](https://img.shields.io/github/v/release/bloodf/SnapmakerU1-Extended-Firmware)](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/releases/latest)
[![Pre-release](https://img.shields.io/github/v/release/bloodf/SnapmakerU1-Extended-Firmware?include_prereleases&label=pre-release)](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/releases)

[ForgeU1](https://github.com/bloodf/SnapmakerU1-Extended-Firmware) is custom firmware for the Snapmaker U1 3D printer. It adds SSH access, a web interface for printer settings and offline help.

ForgeU1 is a fork of [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) licensed under `GPL-3.0-or-later`. ForgeU1 is independent and is not affiliated with Snapmaker.

> **Warning**: While installing custom firmware does not automatically void the product warranty, any damage caused by or attributable to the installation or use of custom firmware is not covered under warranty. Use at your own risk. See [Snapmaker Terms of Use](https://www.snapmaker.com/terms-of-use) for details.
>
> Custom firmware is intended for users with appropriate technical knowledge. Ensure you understand the implications before proceeding.

## Download

Download the firmware from [ForgeU1 releases](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/releases) and follow the [installation guide](docs/install.md).

To update ForgeU1, open **Firmware Config** and select **Check for Firmware Upgrade**, then **Install Firmware Upgrade**. ForgeU1 blocks OTA checks against Snapmaker and `paxx12` servers.

## Documentation

Browse the [user guides](docs/index.md) or open **Help & Docs** in Firmware Config to read them offline on the printer. The Next.js documentation site for Vercel uses `web/`.

## Building from source

Follow the [build guide](docs/development.md) to build ForgeU1 with Docker.

## Dependent projects

- [v4l2-mpp](https://github.com/paxx12/v4l2-mpp) - Hardware-accelerated camera stack with WebRTC streaming, V4L2 controls, and settings persistence
- [screen-apps](https://github.com/paxx12/screen-apps) - U1 touchscreen applications and UI components
- [prometheus-klipper-exporter](https://github.com/scross01/prometheus-klipper-exporter) - Prometheus metrics exporter for Klipper
- [snapmaker-u1-timelapse-recovery](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Tool to recover corrupted timelapse videos
- [rockchip-linux/kernel](https://github.com/rockchip-linux/kernel) - Rockchip kernel source for building additional kernel modules

## Community

Join the [Snapmaker Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) and visit the **#u1-printer** channel to connect with other users using the custom firmware, share experiences, and get help.

## Issues

Check whether the issue also occurs on stock firmware. Report ForgeU1 bugs in the [fork issue tracker](https://github.com/bloodf/SnapmakerU1-Extended-Firmware/issues).

This repository does not accept feature requests or support issues in general. Pull Requests are the desired way to propose new changes and may be accepted after review.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for information about contributing to this project.

See [HEROES.md](HEROES.md) for contributors who made significant contributions to each release.

## License

ForgeU1 uses the [GNU General Public License](LICENSE), version 3 or later (`GPL-3.0-or-later`). Individual tools and dependencies list their licenses in their own directories.
