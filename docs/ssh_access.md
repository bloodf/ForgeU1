---
title: SSH Access
---

# SSH Access

Starting with v1.2.0, SSH access is supported natively via the printer GUI.

Navigate to `Settings` > `Maintenance` > `Root Access` > Agree (scroll down to accept) > `Open`.

Toggle SSH from the printer's web interface:

1. Open `http://<printer-ip>/firmware-config/` in a browser.
2. Scroll down to the SSH access section and choose one of:
   - `Enabled` - password and public key login
   - `Enabled (Public key only)` - public key login only, password login disabled
   - `Disabled`

## Enabling SSH via USB

If onboarding cannot finish or you cannot reach the touchscreen or web
interface — for example after using `extended-recover.txt` or
`full-recover.txt`, both of which reset `[remote_access]` `ssh` to `false` —
you can enable SSH on boot with a FAT32 USB drive:

1. Create an empty file named `enable-ssh.txt` on a FAT32 USB drive
   (`enable-ssh.txt.txt` is also recognised on Windows with hidden file
   extensions).
2. Insert the USB drive into the printer and restart it.
3. During boot, `S49extended-config` sets `[remote_access]` `ssh` to `true` in
   `extended2.cfg`, deletes the trigger file only if `[remote_access]` `ssh`
   reads back as `true`, writes a diagnostic log to `enable-ssh-log.txt` on
   the USB drive (UTC timestamp, SSH enable result, and IPv4 addresses on
   `eth0` and `wlan0`), and syncs the drive. If `extended2.cfg` cannot be
   parsed or `ssh` does not read back as `true`, `enable-ssh.txt` stays on the
   USB drive and `enable-ssh-log.txt` records the error and suggests
   `extended-recover.txt`.
4. The printer waits up to 90 seconds in the background for Dropbear to
   answer and for an IPv4 address on `eth0` or `wlan0`. In the log, `dropbear`
   shows whether the service answered and `ssh_enable` shows whether the
   printer applied the setting.
   Wait 2 full minutes before removing the USB drive.
5. Remove the USB drive and check `enable-ssh-log.txt` if you need to confirm
   the result or look up the printer's IP address.

`enable-ssh.txt` always sets `ssh` to `true`. If `ssh` was `pubkey_only`, the
trigger overrides it and password login works again until you set
`Enabled (Public key only)` in the web interface once more.

You can place `enable-ssh.txt` alongside `extended-recover.txt` on the same USB
drive to reset the configuration without losing SSH access. See
[Re-enabling SSH via USB](firmware_config.md#re-enabling-ssh-via-usb) for
details.

## Credentials

- User: `root` / Password: `snapmaker`
- User: `lava` / Password: `snapmaker`

With `Enabled (Public key only)`, these passwords are not accepted; log in with a key instead.

## Setting Up Public Key Login

Password login is required to upload your public key, so do this before switching to `Enabled (Public key only)`:

1. Set SSH to `Enabled` in the web interface.
2. Copy your public key to the printer for each user you need, using the password above:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` appends the key to `~/.ssh/authorized_keys` on the printer, which is the file stored in `/oem/printer_data/dropbear/` (see [Authorized Keys](#authorized-keys)).
3. Log in with the key to confirm it works:

   ```bash
   ssh root@<printer-ip>
   ```

4. Set SSH to `Enabled (Public key only)` in the web interface.

If you switch to `Enabled (Public key only)` before a key is uploaded, you can no longer log in over SSH. Use the web interface to set SSH back to `Enabled` and upload a key.

## Connecting

```bash
ssh root@<printer-ip>
```

Replace `<printer-ip>` with your printer's IP address.

## Authorized Keys

Public keys for `root` and `lava` are stored in `/oem/printer_data/dropbear/`:

- `/oem/printer_data/dropbear/authorized_keys_root`
- `/oem/printer_data/dropbear/authorized_keys_lava`

The first time SSH starts, each user's `~/.ssh/authorized_keys` is created as a symlink to its file above, so keys added there persist across reboots. If `~/.ssh/authorized_keys` already exists as a regular file, it is left unchanged and is not moved to `/oem`.

## Host Key

The ed25519 host key is stored at `/oem/printer_data/dropbear/dropbear_ed25519_host_key`. If it does not exist, it is generated with `dropbearkey`. A key previously at `/etc/dropbear/dropbear_ed25519_host_key` is moved there on startup, so the printer keeps the same host key and SSH clients do not show a changed-key warning.

## Changing Passwords

To persist password changes across reboots, enable data persistence. See [Data Persistence](data_persistence.md).

## Security Considerations

- SSH provides full system access to your printer
- Only enable SSH on trusted networks
- Consider disabling SSH when not actively needed
- Change default credentials after first login or use public key authentication
