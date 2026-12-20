---
title: Printer Hostname
---

# Printer Hostname

The printer can send either the stock hostname (`U1`), its configured printer name, or a custom name to your router when requesting an IP address (DHCP). Most home routers add that hostname to local DNS so you can reach the printer at an address like `http://workshop-u1.home.lan` instead of its IP address.

By default, this fork uses **Stock (U1)** so behavior matches stock firmware until you enable automatic or custom hostnames in Firmware Config.

## Modes

Configure the mode in [Firmware Config](firmware_config.md) under **Settings > Network > Hostname**, or in `extended/extended2.cfg` under `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Stock (U1)** (`stock`, default) — keeps the system hostname as `U1` and does not run the background rename watcher. Switching back from `auto` or `custom` restores `U1` and renews the DHCP lease.
- **Automatic (Printer Name)** (`auto`) — turns the printer name set on the touchscreen or in Fluidd into a valid hostname and watches for renames. Within a few seconds of a rename, the hostname updates and the printer renews its DHCP lease.
- **Custom…** (`custom`) — uses the fixed hostname stored in `[network] hostname` (1–63 letters, digits or hyphens).

## Renaming the Printer

When **Automatic (Printer Name)** is selected, the printer name is converted to an RFC 1123 hostname label:

- letters are lowercased
- apostrophes are removed
- spaces and other characters become `-`
- repeated `-` characters are collapsed and leading/trailing `-` characters are trimmed
- the result is cut to 63 characters

| Printer name | Hostname |
|--------------|----------|
| `U1` (default) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (nothing usable is left) |

## Configuring in Firmware Config

1. Open [Firmware Config](firmware_config.md).
2. Go to **Settings > Network > Hostname** and choose **Stock (U1)**, **Automatic (Printer Name)**, or **Custom…**.
3. For **Custom…**, enter a hostname of 1–63 letters, digits or hyphens.

![Hostname setting in Firmware Config](screenshots/hostname-setting.png)

![Entering a custom hostname](screenshots/hostname-custom.png)

To change an existing custom hostname, pick **Stock (U1)** or **Automatic (Printer Name)**, then pick **Custom…** again.

The **Network** section at the top of Firmware Config shows the current hostname, with your router's DNS domain added if the router provides one. For example: `workshop-u1.home.lan`.

![Current hostname in the Network status section](screenshots/hostname-status.png)

If the name does not resolve, check your router's settings. Some routers do not register DHCP hostnames in DNS, or require enabling "DHCP hostname registration" or "Local DNS".
