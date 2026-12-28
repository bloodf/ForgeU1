---
title: Syncthing
---

# Syncthing

Syncthing shares files such as G-code across trusted devices. It is experimental, is off by default, and requires the ForgeU1 v1.1.0 Base firmware. ForgeU1 downloads the pinned stable Linux arm64 release when you enable it.

## Set up Syncthing

1. Enable Web Authentication in [Firmware Config](firmware_config.md) and sign in to Fluidd or Mainsail. Use a trusted network.
2. While the printer is idle, open **Integrations** in Firmware Config and enable **Syncthing**. The download needs an internet connection.
3. Open the **Syncthing** link or visit `/syncthing/` on the same printer address. In **Actions → Settings → GUI**, set a GUI username and password immediately. Syncthing starts without its own GUI credentials. When Web Authentication is off, clients trusted by Moonraker can reach the GUI before you set a password.
4. Add each device by its device ID and choose a dedicated folder to share. Keep printer configuration, credentials, and files needed by an active print outside shared folders. Only pair with devices you trust.

The GUI listens on `127.0.0.1:8384`. Fluidd and Mainsail proxy `/syncthing/` and check Moonraker authorization. With Web Authentication on, a browser needs a valid Moonraker login in addition to any Syncthing GUI login you configure. Service changes in Firmware Config follow **Protect Active Prints**.

## Resource use and recovery

Syncthing runs as `lava`, with a single-CPU affinity, `nice 10`, and a `192 MiB` cgroup memory limit on the printer. ForgeU1 manages upgrades. Large scans and transfers still use CPU, storage, and network bandwidth.

State lives in `/oem/printer_data/syncthing/`, including device keys, config, database, and logs. Disabling Syncthing removes the downloaded program and retains the state and shared files. If Syncthing is enabled and the program is missing at boot, ForgeU1 tries to restore it in the background. Check `/run/syncthing-download.log` for download errors.

Both USB recovery triggers return Syncthing to its default disabled setting. `extended-recover.txt` also keeps Syncthing state and shared files. Back up your data before using `full-recover.txt`.

## Release security

ForgeU1 currently pins `2.2.0`. The Syncthing filesystem sandbox fix tracked in [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) is absent from this release. ForgeU1 uses stable releases. Limit sync to dedicated folders and trusted devices while the fix is pending in a stable release.
