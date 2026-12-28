# Touchscreen translations

Extra languages for the stock touchscreen UI. User documentation is in
[`docs/touchscreen_translations.md`](../../../docs/touchscreen_translations.md).

## How it works

The stock UI (`/usr/bin/gui`) reads its texts from JSON files in
`/home/lava/resource`: `locales/<code>.json` for the UI and
`text/exception_<code>.json` for error messages. The `gui` binary is not
changed. The overlay ships the translations in the same layout under
`/usr/local/share/gui-i18n`.

When a language is selected, the `/etc/hooks/lmd.d/35-gui-i18n.sh` hook
bind-mounts its two files read-only over `locales/en-GB.json` and
`text/exception_en-GB.json` before `lmd` starts the UI. The mounts live only in
memory: selecting `stock` removes them at the next `lmd` start and there is
nothing to undo on disk. pushraker reads `exception_en-GB.json` too, so its
error notifications use the selected language.

Uploaded translations are stored as one JSON pair per language in
`/oem/printer_data/gui-i18n/`. The API validates them against pristine stock
files sampled at build time. At startup the hook merges the pair against live
stock files, retaining English for missing and incompatible entries. It mounts
the merged files from `/run`. The selected code lives in `extended2.cfg`, so
the existing USB config reset restores the stock language selection.

The helper scripts, base references and fonts live in `usr/local/share/gui-i18n`.
That directory and `etc/hooks` are included in modular overlays. The feature
uses the existing Python and build-time `jq` dependencies.

## What the build does

`scripts/01-gui-i18n.sh` runs `scripts/compare_keys.py` on all
`gui-i18n/locales/*.json` files against the stock `locales/en-GB.json`, and on
the matching `text/exception_<code>.json` files against the stock
`text/exception_en-GB.json`, of the firmware it is built on. It prints `OK` per
file, or fails the build and lists what differs:

- a stock key that is missing, or a key that stock does not have, at any level
- a value of another type
- a text with a different number of `#` or `%` characters than stock. The GUI
  replaces `#` with a number

After a stock firmware update that adds keys, the build therefore stops until
the translations are brought up to date.

The build then writes the **Touchscreen Language** setting: the static part
from `scripts/26_settings_snapmaker_components_gui_language.yaml.tpl`, then one
option per language, labelled with its `language_name`. It fails if a file is
not named like `pl-PL.json`.

## Adding or updating a language

1. Add `root/usr/local/share/gui-i18n/locales/<code>.json` and
   `root/usr/local/share/gui-i18n/text/exception_<code>.json`. Start from the
   stock `en-GB` files in `tmp/extracted-<version>/rootfs/home/lava/resource/`
   (see [Extract Firmware](../../../docs/development.md#extract-firmware)),
   keep their keys and set `language_name` to the name of the language in that
   language.
2. Add a row to the language table in `docs/touchscreen_translations.md`, and
   the code to the `gui_language` comment in `extended2.cfg` and to
   `docs/firmware_config.md`.
3. Run the build. It prints `OK` for each file, or what to fix.

The stock GUI uses Roboto. For `ar-SA` and `ro-RO`, the font hook mounts
replacements from `fonts/`. The license and modification notices are in each
font directory. These fonts are separate from the GPL-licensed overlay code.

For a new stock firmware, translate the keys that the build reports as missing
and update those whose English text changed.
