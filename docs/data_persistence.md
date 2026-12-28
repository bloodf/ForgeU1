---
title: Data Persistence
---

# Data Persistence

By default, Snapmaker firmware resets all system changes on reboot for stability.

## USB device rules

For a USB hub or serial adapter, leave system persistence and touchscreen debug mode off.
Create `/oem/printer_data/config/extended/udev.d/` and save a plain text file ending in
`.rules` there. Use either or both lines below. Replace `2148` and `7022` with your
hub's four-digit lowercase hexadecimal vendor and product IDs.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

The first line disables autosuspend for matching USB devices. The second grants
the `lava` group read and write access to USB serial ports. Keep the exact spacing,
field order and quotes. Blank lines and comments starting with `#` are allowed.
Use up to 16 regular files of 4096 bytes each and 16 distinct rules in total.
Links, executable commands and other rules cause the entire set to be skipped.

Enable **Settings > Tweaks > USB device rules** in Firmware Config while idle,
then reboot. The setting starts disabled. Enabling it checks the files and sets
`/oem/.persist_udev`. Each boot checks them again before Klipper starts and writes
the rules to `/run/udev/rules.d/`. Changes and disabling take effect on reboot.
USB recovery and the troubleshooting reset actions remove the flag.

## Enable System Persistence

To persist system-level changes to `/etc` (SSH passwords, authorized keys, etc.):

```bash
touch /oem/.debug
```

To restore pristine system state:

```bash
rm /oem/.debug
reboot
```

## Printer Data

The `/home/lava/printer_data` directory always persists, regardless of `/oem/.debug`.

SSH authorized keys and the ed25519 host key are stored in `/oem/printer_data/dropbear/`, so they persist across reboots and firmware upgrades. See [SSH Access](ssh_access.md#authorized-keys).

## Firmware Upgrades

**Firmware upgrades clear the system overlay and delete `/oem/.debug`.**

After upgrading, you can re-enable persistence if needed:

```bash
touch /oem/.debug
```
