# 42-feature-pushraker: Push Notifications (pushraker harness)

Print, progress, fault and filament notifications with images, sent through
[Apprise](https://github.com/caronc/apprise) to ntfy, Gotify, Pushover, Telegram,
Discord, email or a webhook. The notifications themselves are
[pushraker](https://github.com/noon92/pushraker), a Moonraker component for
any Klipper printer, published on PyPI. This overlay builds one pinned
release into the firmware image and wires it in; a new firmware brings a
new pushraker. Notifications are off until the user sets them up on its page
(Firmware Config > Links > Push Notifications).
User documentation: the [Push Notifications guide](https://github.com/noon92/pushraker/blob/main/docs/guide.md) in pushraker's repository.

## Layout

| Path | What |
| --- | --- |
| `scripts/01-install-pushraker.sh` | Installs the pinned wheel and links the settings page and Klipper macros under `/usr/local/share/pushraker/` |
| `root/usr/local/share/firmware-config/extended/{klipper,moonraker}/05_pushraker.cfg` | Include the Base configuration without absolute symlinks in the modular layer |
| `root/home/lava/moonraker/moonraker/components/pushraker.py` | One-line shim: `[pushraker]` loads the package's component |
| `root/usr/local/share/pushraker/moonraker.cfg` | `[pushraker]` with the U1 specifics (`name: U1`, the Snapmaker error-code index URL) |
| `root/etc/nginx/fluidd.d/pushraker.conf` | `/notifications/` serves the package's settings page |
| `root/usr/local/share/firmware-config/functions/62_links_notifications.yaml` | The Push Notifications link |

## Pinned wheel

The install script downloads the wheel from its direct PyPI file URL into the
build's pip cache, checks its SHA-256 and installs it by path. This does not
depend on PyPI's index still listing the release (it stopped listing 0.4.9).
The dependencies still come from the index by name. To change the version,
update `PUSHRAKER_VERSION`, `PUSHRAKER_SHA256` and the directory part of
`PUSHRAKER_URL` together.

## On the printer

- `extended/moonraker/05_pushraker.cfg` and `extended/klipper/05_pushraker.cfg`:
  include the files in `/usr/local/share/pushraker/`, so they follow the Base image. The
  Klipper file holds the [print hooks](../../../docs/klipper_hooks.md)
  (`_PRINT_END_NTFY`, `_CANCEL_PRINT_NTFY`), driven by `SET_GCODE_VARIABLE`
  from the component.
- `printer_data/config/pushraker.conf` (settings) and
  `printer_data/pushraker.secrets` (tokens, 0600), written by the page.

## Tests

pushraker's own: `python tests/test_pushraker.py` in its repository.
