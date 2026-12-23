<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1 -->

# Bespok3d plugins (`47-feature-bespok3d`)

Clean-room GPL-3.0 manager (`bespok3d-pkg`) that installs compatible community `.b3` plugins from the [Bespok3d](https://github.com/Bespok3d) plugin ecosystem on demand, without vendoring AGPL-3.0 code or replacing stock `S90lmd`.

## Safety boundaries

- **On-demand HTTPS downloads only**: reads the index at `https://raw.githubusercontent.com/Bespok3d/main-index/main/index.json` (or `BESPOK3D_INDEX_URL`) and fetches `.b3` archives with `/usr/local/bin/curl`.
- **Integrity checks**: enforces archive size (`<= 48 MB`), entry count (`<= 2000`), unpacked size (`<= 96 MB`), rejects absolute paths, `..`, and symlinks inside ZIP archives, verifies catalog `fingerprint` (when present) and every `sha256` entry listed in `manifest.json["files"]`.
- **Conflict guard**: refuses plugins already built into ForgeU1 (such as `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*`, and `rfid-*`).
- **Fail-closed placement**: refuses `install.instrument` diffs, `kernel-module` placements, and file collisions with existing files not owned by the same plugin.
- **Reversible lifecycle**: tracks every placed file and service descriptor under `/oem/bespok3d/installed/<name>.json` so `bespok3d-pkg uninstall <name>` removes them cleanly.

## Attribution

The `.b3` package format and plugin index are developed by the [Bespok3d contributors](https://github.com/Bespok3d) under `AGPL-3.0-or-later`. No Bespok3d source code or `.b3` packages are bundled in this firmware repository.
