---
title: Firmware Configuration
---

# Firmware Configuration


> **Note for users upgrading to v1.1.0:** The configuration file has been renamed from `extended.cfg` to `extended2.cfg`. During the first boot after upgrading a new `extended2.cfg` will be created with default settings. You will need to migrate your custom settings from `extended.cfg` to `extended2.cfg` manually or use `http://IP/firmware-config`

The extended firmware provides two ways to configure firmware behavior:

1. **Firmware Config Web Interface** - A web-based tool for managing settings, firmware upgrades, and troubleshooting
2. **extended2.cfg** - A configuration file for customizing firmware behavior

## Firmware Config Web Interface

Access the Firmware Config tool at `http://<printer-ip>/firmware-config/`, or
with **Firmware Config** in the top bar of Fluidd and Mainsail. The button opens
in a new tab. Fluidd shows it when the selected Moonraker connection uses the
same hostname as this page, regardless of port, and hides it when another
hostname is selected.

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config in the Fluidd top bar](screenshots/firmware-config-topbar.png) | ![Firmware Config in the Mainsail top bar](screenshots/firmware-config-topbar-mainsail.png) |

**Note:** The Firmware Config interface is only available when Advanced Mode is enabled. On the printer touchscreen, go to **Settings > Maintenance > Advanced Mode** and enable it, then restart the printer.

![Firmware Config overview](screenshots/firmware-config.png)

### Status

Displays system information including:
- Base firmware version
- Build version and profile
- Active firmware slot (A/B)
- Device name

### Quick Links

Dynamic links based on current settings:
- **Web Interface** - Opens Fluidd/Mainsail
- **Internal Camera** - Camera stream (when paxx12 service is enabled)
- **USB Camera** - USB camera stream (when enabled)
- **Remote Screen** - Remote screen access (when enabled)
- **Push Notifications** - Notification settings ([Push Notifications](notifications.md))

### Settings

After a save, the dialog waits for the updated settings. If the save succeeded
but the page could not reload them, close the dialog and choose **Refresh**
instead of repeating the change. Refresh requests time out after 30 seconds.
Actions become available as each list loads with its confirmation prompts.

Toggle settings directly from the web interface:

| Setting | Options | Description |
|---------|---------|-------------|
| Frontend | Fluidd, Mainsail | Switch between web interfaces |
| Require Login (Fluidd only) | Enabled, Disabled | Require login for Moonraker API access |
| Internal Camera | Paxx12, Snapmaker, Disabled | Select camera service |
| Internal Camera Resolution | 1080p30, 1080p25, 1080p15, 1080p5 | Framerate for the internal camera (paxx12 service only; resolution is fixed at 1080p for AI detection) |
| Camera RTSP Stream | Enabled, Disabled | Enable RTSP streaming |
| USB Camera | Enabled, Disabled | Enable USB camera support |
| USB Camera Resolution | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Resolution and framerate for the USB camera (paxx12 service only) |
| Remote Screen | Enabled, Disabled | Enable remote screen access |
| Protect Active Prints | Enabled, Disabled | Refuse changes that would stop an active print ([details](#protect-active-prints)) |
| Extended Config Restore | Enabled, Disabled | Show the backup and restore section ([details](#backup-and-restore)) |
| Klipper Metrics Exporter | Enabled, Disabled | Enable Prometheus metrics |
| VPN Provider | None, Tailscale | Enable VPN remote access (Experimental) |
| Cloud | None, OctoEverywhere | Enable Cloud-based remote access (Experimental) |
| Snapmaker Components | Filament Detection, Heated Bed Type, Filament Feeders, Touchscreen GUI (Experimental) | Select built-in Snapmaker hardware and UI components |
| Integrations | Firmware Upgrade, AFC Lite via Fluidd/Mainsail, Spoolman Integration, Spoolman Tag Storage, PandaBreath / DragonBreath Chamber Heater | Optional accessory and service integrations |
| Print Preferences | Force Bed Mesh Calibration, Object Processing for Adaptive Mesh, Force Timelapse | Print behavior preferences |
| Tweaks | Max Speed, TMC AutoTune, TMC Reduced Current, RFID Reader Power (Slots 3 and 4) | Experimental Klipper tweaks ([tweaks](tweaks.md)) |
| Troubleshooting | Faulty Toolhead Bypass | Temporary toolhead thermistor bypass so the remaining toolheads can still be used ([faulty_toolhead](faulty_toolhead.md)) |

![Firmware Config settings](screenshots/firmware-config-settings.png)

Changes are applied immediately and relevant services are restarted.

Firmware Config runs one change at a time. A change started while another one is
running is refused with `Another operation is already in progress`. A change that
has started runs to the end, even if you close the page.

### Protect Active Prints

While a print is printing or paused, Firmware Config refuses:

- Firmware upgrades, from a URL or a file
- Restoring an extended config backup
- **Restart Klipper** and **Reboot System**
- **Reset Extended to Defaults**, **Reset Extended to Backup Firmware** and **Switch to Backup Firmware**
- Other settings and actions marked with `block_while_printing: true` in their YAML file

Settings without that mark still restart services during a print. Firmware Config
asks Moonraker for the print state. If Moonraker does not answer within 2 seconds,
the change is allowed, so you can still repair a printer with a broken configuration.

To make these changes during a print anyway, set **Protect Active Prints** to
**Disabled**.

### RFID Reader Power (Slots 3 and 4)

Keep **Stock** if all your tags read correctly. Slots 3 and 4 share one reader, and
with a tagged spool on slot 4, slot 3 may not be read or may show slot 4's
filament. In that case choose **Reduced**, which lowers the reader
power of slots 3 and 4 to about a quarter. Both change together because lowering
only slot 3 made slot 4 stop reading for one user. Slots 1 and 2 are never changed.

If a slot then stops reading its own tag, go back to **Stock** and check the tag
placement.

To check a change:

1. Load a tagged spool on both slot 3 and slot 4.
2. Open the Filament page and press **Read spool tags** a few times. Changing the setting restarts the readers, so the tags have to be read again.
3. Repeat with only the slot 3 spool, then only the slot 4 spool.

Each slot should show its own filament every time. Details: [RFID Reader Power](design/rfid.md#rfid-reader-power).

### Troubleshooting

Available actions:
- **Show MCUs Version** - Display microcontroller firmware versions
- **Collect System Logs** - Generate and download system logs for debugging
- **Export Extended Config Backup** - Download the extended configuration ([details](#backup-and-restore))
- **Restart Klipper** - Restart the Klipper service
- **Restart Moonraker** - Restart the Moonraker service
- **Reboot System** - Reboot the printer
- **Revert Changes** - Remove configuration changes and disable data persistence
- **Recover to Backup Firmware** - Restore previous firmware version

### Backup and Restore

**Export** downloads `extended-config-backup.tar.gz`, a copy of the `extended`
folder with `extended2.cfg` and the files in `klipper/` and `moonraker/`. It
contains any passwords and tokens stored in these files, so don't share it
publicly. Tweaks that are links to files in the firmware are stored as copies.
After a restore they stay as they were in the backup, and firmware upgrades no
longer update them. To link such a tweak again, disable and enable it.

To restore a backup:

1. Select the `.tar.gz` file and press **Restore**
2. The current `extended` folder is renamed to `extended.backup.N`, and the backup takes its place
3. Reboot the printer

The file may be up to 10 MB, and up to 10 MB when unpacked, with at most 500 entries
and 2 MB per file. Archives with links, device files or paths outside the folder
are refused, and the current configuration stays as it is.

Set **Extended Config Restore** to **Disabled** to hide the section and refuse
restore uploads.

### Firmware Upgrade

Upgrade firmware using one of two methods:

**Download from URL:**
1. Enter a firmware URL
2. Click "Download & Upgrade"
3. The system downloads and installs the firmware

**Upload File:**
1. Select or drag-and-drop a firmware file
2. Click "Upload & Upgrade"
3. The file is uploaded and installed

The system reboots automatically after a successful upgrade.

## Configuration File (extended2.cfg)

For advanced configuration, edit the configuration file directly.

### File Location

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Editing the Configuration File

The `extended2.cfg` file is automatically created by the firmware.

Some Firmware Config options, such as tweaks and troubleshooting helpers,
install files into `extended/klipper/` or `extended/moonraker/` instead of
writing to `extended2.cfg`.

#### Via Fluidd/Mainsail

1. On the printer, go to **Settings > Maintenance > Advanced Mode** and enable it
2. Open Fluidd or Mainsail in your web browser (`http://<printer-ip>`)
3. Go to the **Configuration** tab
4. Navigate to the `extended` directory and open `extended2.cfg`
5. Add or modify your configuration options (see below)
6. Save the file
7. Reboot the printer

#### Via SSH

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

After saving, reboot the printer.

### Configuration Options

#### [web]

**frontend** - Web interface selection (only one can be active)
- `fluidd` (default) - Fluidd web interface
- `mainsail` - Mainsail web interface

**firmware_config** - Enable or disable the Firmware Config web interface
- `true` (default) - Firmware Config available at `/firmware-config/` when Advanced Mode is enabled
- `false` - Firmware Config disabled even when Advanced Mode is enabled

**remote_screen** - Enable remote screen access at `http://<printer-ip>/screen/`
- `true` - Enable remote screen viewing and touch control in web browser
- `false` (default) - Remote screen access disabled

Note: Remote screen requires additional Moonraker configuration. See [Remote Screen Access](remote_screen.md) for complete setup.

**protect_active_print** - Refuse Firmware Config changes that would stop an active print
- `true` (default) - See [Protect Active Prints](#protect-active-prints)
- `false` - Allow them

**config_restore** - Restore an extended config backup in Firmware Config
- `true` (default) - See [Backup and Restore](#backup-and-restore)
- `false` - Hide the section and refuse restore uploads

#### [camera]

**internal** - Internal camera service selection (only one can be active)
- `paxx12` (default) - Hardware-accelerated v4l2-mpp camera service with WebRTC and timelapse
- `snapmaker` - Native Snapmaker camera service
- `none` - Disable internal camera

**internal_resolution** - Internal camera framerate (paxx12 service only; resolution is fixed at 1080p for AI detection)
- `1080p30`, `1080p25` (default), `1080p15`, `1080p5`

**usb** - USB camera service selection
- `paxx12` - Enable USB camera with paxx12 service at `http://<printer-ip>/webcam2/`
- `none` (default) - USB camera disabled

**usb_resolution** - USB camera resolution and framerate (paxx12 service only)
- `1080p30`, `1080p25` (default), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Enable RTSP streaming support (paxx12 service only)
- `true` - Enable RTSP streaming at `rtsp://<printer-ip>:8554/stream` (internal) and `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (default) - RTSP streaming disabled

**logs** - Camera service logging destination
- `syslog` - Enable logging to `/var/log/messages`

#### [components]

**rfid** - Filament tag detection system
- `snapmaker` (default) - Snapmaker's built-in RFID reader
- `external` - Disable built-in readers (useful for external readers)
- `openrfid` - Alternative detection with extended spool/tag support
- `openrfid-generic` - Same as openrfid, labels all spool vendors as generic

See [Alternative Filament Detection](design/rfid.md#enabling-openrfid) for setup instructions.

#### [rfid_power]

**slot34** - RFID reader power of slots 3 and 4
- `stock` (default) - Power from the stock config (`medium` for slot 3 on some boards, otherwise full)
- `reduced` - About 25% of stock power for slots 3 and 4

See [RFID Reader Power](design/rfid.md#rfid-reader-power).

#### [remote_access]

**ssh** - Enable SSH remote access via dropbear
- `true` - Enable SSH access (password and public key login)
- `pubkey_only` - Enable SSH access, public key login only (password login disabled)
- `false` (default) - SSH disabled

See [SSH Access](ssh_access.md) for details on authorized keys and host keys.

**vpn** - VPN provider for remote access (only one can be active)
- `none` (default) - VPN disabled
- `tailscale` - Connect to your Tailnet via [Tailscale](https://tailscale.com)

See [VPN Remote Access](vpn.md) for setup instructions.

**cloud**
- `none` (default) - No cloud providers enabled.
- `octoeverywhere` - [OctoEverywhere.com](https://octoeverywhere.com) remote access

See the [3D Printing Clouds](cloud.md) for setup instructions.

#### [runtime]

**service_supervisor** - Restart services of the extended firmware when they crash
- `true` (default) - Run Firmware Config and other supported services under `fake-service`
- `false` - Start them directly

#### [monitoring]

**klipper_exporter** - Enable Prometheus metrics exporter for Klipper
- `:9101` - Enable metrics at `http://<printer-ip>:9101/metrics`
- Custom format: `[host]:port` (e.g., `127.0.0.1:9101`, `:8080`)
- Not set (default) - Klipper exporter disabled

See [Monitoring](monitoring.md) for integration with Grafana, Home Assistant, or DataDog.

### Example Configuration

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Identifying Customized Settings

When you modify a configuration file, the system automatically creates a `.default` file alongside it containing the original default values. For example, if you customize `extended2.cfg`, you'll find `extended2.cfg.default` in the same directory.

This makes it easy to:
- See which files you have customized
- Compare your changes against the defaults
- Restore default values if needed

The `.default` files are updated on each boot to reflect the current firmware defaults.

## Important Notes

- After making changes to `extended2.cfg`, reboot the printer for changes to take effect
- The file uses INI-style format with sections like `[camera]` and `[web]`
- Lines starting with `#` are comments and ignored
- If `extended2.cfg` has a line that can't be parsed, services use their default settings until it is fixed
- Only one camera service can be active at a time for internal camera
- Only one web interface can be active at a time
- Many Firmware Config settings update `extended2.cfg`, but some options also
  manage files in `extended/klipper/` or `extended/moonraker/`

## Recovery & Reset

### Reset to Default Configuration

To restore default extended configuration, remove or rename the `extended` folder in Fluidd/Mainsail Configuration tab, then reboot.

### Password Recovery

If you forget your Moonraker admin password when Require Login/Password (Fluidd only) is enabled:

1. Create an empty file named `extended-recover.txt` on a USB drive
2. Insert the USB drive into the printer
3. Restart the printer
4. The extended configuration (including authentication settings) will be backed up and reset
5. Remove the USB drive
6. Re-enable Require Login/Password (Fluidd only) in Firmware Config to generate a new admin password

**Important:** The `extended-recover.txt` method resets ALL extended configuration, not just authentication. Your other settings (camera, VPN, etc.) will also be reset to defaults.

### Recovery from Configuration Issues

If an invalid configuration breaks Moonraker (printer won't connect to WiFi):

1. Create an empty file named `extended-recover.txt` on a USB drive
2. Insert the USB drive into the printer
3. Restart the printer
4. The extended configuration will be backed up to `extended.backup.N` and reset to defaults
5. Remove the USB drive (the recovery file will be automatically deleted)

On Windows with "Hide extensions for known file types" enabled, the file may be
saved as `extended-recover.txt.txt`. Both names are recognised.

The printer must be able to delete `extended-recover.txt` and `full-recover.txt`. If
the USB drive is write-protected, the recovery is skipped, because it would repeat
on every boot.

**Important:** Both `extended-recover.txt` and `full-recover.txt` reset
`[remote_access]` `ssh` to `false`. If onboarding cannot finish, SSH is locked
out unless you also place `enable-ssh.txt` on the USB drive (see
[Re-enabling SSH via USB](#re-enabling-ssh-via-usb)).

### Full Recovery

If the extended reset above is not enough — for example a persisted change or
`/oem/.debug` flag keeps a broken state across reboots — use full recovery. In
addition to resetting the extended configuration, it removes `/oem/.printer_data`
and `/oem/.debug`, then reboots so the overlay (`S01aoverlayfs`) and printer data
(`S48setup-lava-env`) are rebuilt from defaults on the next boot.

1. Create an empty file named `full-recover.txt` on a USB drive
   (`full-recover.txt.txt` is also recognised)
2. Insert the USB drive into the printer
3. Restart the printer
4. The printer removes the recovery file, clears the persistence and debug flags,
   flags the extended configuration for reset, and reboots
5. Remove the USB drive

**Important:** Full recovery resets ALL extended configuration (including
`[remote_access]` `ssh` back to `false`) and clears persisted changes and
printer data. Use it only when a normal `extended-recover.txt` reset does not
resolve the issue.

### Re-enabling SSH via USB

Both `extended-recover.txt` and `full-recover.txt` reset `[remote_access]` `ssh`
in `extended2.cfg` to `false`, which locks out SSH if onboarding cannot finish.
To enable SSH on boot without the touchscreen or web interface:

1. Create an empty file named `enable-ssh.txt` on a FAT32 USB drive
   (`enable-ssh.txt.txt` is also recognised on Windows with hidden file
   extensions)
2. Insert the USB drive into the printer
3. Restart the printer
4. During boot, `S49extended-config` sets `[remote_access]` `ssh` to `true` in
   `extended2.cfg` and deletes the trigger file, then `S50dropbear` starts SSH
5. Remove the USB drive

You can place `enable-ssh.txt` alongside `extended-recover.txt` (or
`full-recover.txt`) on the same USB drive to reset the configuration and keep
SSH enabled after recovery.

### Custom Extensions Installed via SSH

The recovery methods above only reset changes made through the supported extended
configuration. Installing third-party extensions or modifications over SSH (for
example [helixscreen](https://github.com/prestonbrown/helixscreen)) writes files
outside that mechanism, so neither `extended-recover.txt` nor `full-recover.txt`
is guaranteed to undo them. Such changes can break the system, and in some cases
make it very hard to recover.

Only install custom extensions over SSH if you understand the risks and know how
to restore the printer. If something breaks, try recovery in this order:

1. `extended-recover.txt` — resets the extended configuration only
2. `full-recover.txt` — also clears persisted changes, printer data and the debug
   flag, then reboots
3. Reflash stock or extended firmware (see [Installation Guide](install.md)) if
   neither recovery method fixes the problem

## Related Documentation

- [Camera Support](camera_support.md) - Camera features and WebRTC streaming
- [Klipper and Moonraker Custom Includes](klipper_includes.md) - Add custom configuration files
- [Klipper Print Hooks](klipper_hooks.md) - React to print lifecycle events via hook macros
- [Data Persistence](data_persistence.md) - Understanding persistent storage
- [VPN Remote Access](vpn.md) - Secure remote access via Tailscale
- [Panda Breath Chamber Heater](panda_breath.md) - BIQU Panda Breath integration with Klipper
