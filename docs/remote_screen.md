---
title: Remote Screen Access
---

# Remote Screen Access


View and control your printer's touchscreen remotely from any web browser.

## Features

- Full screen mirroring with touch control support
- Works on desktop, tablet, and phone browsers
- Authentication inherited from Fluidd/Mainsail
- Progressive Web App (PWA) support

## Access

Once enabled: `http://<printer-ip>/screen/`

## Enabling Remote Screen

Remote screen is disabled by default.

### Using firmware-config Web UI (preferred)

Navigate to the [firmware-config](firmware_config.md) web interface, go to the Web section, and enable Remote Screen Access.

### Manual Setup (advanced)

**Step 1:** Edit `/home/lava/printer_data/config/extended/extended2.cfg`, set remote_screen to true:
```ini
[web]
remote_screen: true
```

**Step 2:** Edit `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg`, set enabled to true:
```ini
[webcam gui]
enabled: true
```

**Step 3:** Reboot the printer for changes to take effect.

**Editing via Fluidd/Mainsail:**
1. Enable **Advanced Mode** in printer settings
2. Open Fluidd/Mainsail Configuration tab
3. Edit the configuration files
4. Save and reboot

**Editing via SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Troubleshooting

**Remote screen not accessible:**
- Verify remote screen is enabled in both config files
- Reboot printer after enabling
- Check that Fluidd/Mainsail web interfaces work normally

**Screen appears frozen:**
- Refresh browser page
- Check if physical printer screen responds
- Restart service: `ssh lava@<printer-ip>` then `sudo /etc/init.d/S99fb-http restart`

## View-only mode

Toggle **Remote Screen Mode** in [firmware-config](firmware_config.md) under **Web** to switch between `Control (Touch Enabled)` and `View Only (Touch Blocked)`. The setting persists in `[web] remote_screen_view_only` in `extended2.cfg` and controls `/run/remote-screen-view-only`:

- `GET /screen/mode` returns `{"view_only":true}` or `{"view_only":false}` (authenticated).
- In view-only mode, `/screen/touch` returns `403` while `/screen/snapshot` and `/screen/stream` continue serving frames.

## Technical Details

The remote screen uses a lightweight Python HTTP server (`fb-http-server.py`) that captures framebuffer snapshots and processes touch input, served through nginx. For implementation details, see [overlay README](../overlays/firmware-extended/61-app-remote-screen/README.md).
