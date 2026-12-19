---
title: SSH Access
---

# SSH Access

Starting with v1.2.0, SSH access is supported natively via the printer GUI.

Navigate to `Settings` > `Maintenance` > `Root Access` > Agree (scroll down to accept) > `Open`.

Toggle SSH from the printer's web interface:

1. Open `http://<printer-ip>/firmware-config/` in a browser.
2. Scroll down to the SSH access section and enable it.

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
   `extended2.cfg` and deletes the trigger file, then `S50dropbear` starts SSH.
4. Remove the USB drive.

You can place `enable-ssh.txt` alongside `extended-recover.txt` on the same USB
drive to reset the configuration without losing SSH access. See
[Re-enabling SSH via USB](firmware_config.md#re-enabling-ssh-via-usb) for
details.

## Credentials

- User: `root` / Password: `snapmaker`
- User: `lava` / Password: `snapmaker`

## Connecting

```bash
ssh root@<printer-ip>
```

Replace `<printer-ip>` with your printer's IP address.

## Changing Passwords

To persist password changes across reboots, enable data persistence. See [Data Persistence](data_persistence.md).

## Security Considerations

- SSH provides full system access to your printer
- Only enable SSH on trusted networks
- Consider disabling SSH when not actively needed
- Change default credentials after first login
