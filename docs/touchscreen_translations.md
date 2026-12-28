---
title: Touchscreen Translations
---

# Touchscreen Translations

Choose a bundled translation or upload your own touchscreen text and error
messages. The printer uses its stock languages by default.

| Option | Language |
|---|---|
| `stock` | Languages of the stock firmware (default) |
| `pl-PL` | Polski (Polish) |
| `it-IT` | Italiano (Italian) |
| `pt-PT` | Português (Portuguese, Portugal) |

## Selecting a language

1. Open [U1 Studio](firmware_config.md).
2. Under Snapmaker Components, pick the language in **Touchscreen Language**.
   The touchscreen UI restarts.
3. On the touchscreen, select English. It now shows the selected language.

Or set it by hand over [SSH](ssh_access.md), in `extended/extended2.cfg`, and
reboot:

```ini
[components]
gui_language: pl-PL
```

## Uploading a language

1. Start from the stock English files in `/home/lava/resource/locales/en-GB.json`
   and `/home/lava/resource/text/exception_en-GB.json`. Select **Use stock
   languages** before copying the files so you get the original English text.
2. Name your files `<code>.json` and `exception_<code>.json`, using the same
   language tag in both. Examples include `cs-CZ` and `sr-Latn-RS`. English
   (`en-GB`) and bundled translations cannot be overwritten. Set
   `language_name` in the touchscreen file to the name shown in U1 Studio.
3. Open **Touchscreen language files** in U1 Studio Settings. Choose both
   files, select **Upload language files**, then **Enable** the saved language.
   The touchscreen restarts. Select English on the touchscreen.

Use UTF-8 JSON with unique keys, the stock value types, and the same number of
`#` and `%` placeholders in each string. Each file can be up to 256 KiB.
Supply at least half the stock text entries in each file. Missing entries
use the current stock English text. You can store up to 32 uploaded languages.

Select another language or **Use stock languages** before replacing an active
upload. Deleting an active upload switches to stock languages first. The
**Protect Active Prints** setting blocks language changes and deletions during
a print or pause.

If you cannot open U1 Studio, use the USB `extended-recover.txt` or
`full-recover.txt` procedure in the [installation guide](install.md). Recovery resets
the language selection to stock. Uploaded files stay on disk and can be
selected again later.

## Limits

- The selected language replaces English only. The other stock languages are
  unchanged, so select English on the touchscreen to see it.
- Only the stock Snapmaker UI is translated, not
  [HelixScreen](helixscreen.md), the web interfaces or other apps. Nothing is
  changed while HelixScreen is the selected GUI.
- [Push notifications](notifications.md) take error messages from the same
  English file, so they are sent in the selected language as well.
- Most uploads use the stock Roboto fonts. The `ar-SA` and `ro-RO` tags use
  bundled fonts for Arabic and Romanian. Text that uses other unsupported
  characters may render incorrectly.

## Adding a language

Translations are welcome as pull requests. How the feature works and how to add
or update a language is in the
[overlay README](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Credits

The mechanism and the Polish translation are by xtronets
([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)).
The Italian and Portuguese translations are by u1lab
([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)).
The upload feature and extra fonts draw on upstream
[#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032).
