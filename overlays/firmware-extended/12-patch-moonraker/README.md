# 12-patch-moonraker

Patches to the stock Moonraker in `home/lava/moonraker`. Applied in
filename order by `scripts/create_firmware.sh`
(`patch -F 0 --no-backup-if-mismatch -p1`).

## Patch set

- `01-metadata-filament-weights-colors.patch`
  - Adds `filament_weights` / `filament_colors` metadata parsing for
    G-code files (weights from `filament used [g]`, colours from
    `filament_colour`).
- `01_fix_unescaped_quotes.patch` (#750, Simon-CR)
  - `KlippyAPI._fill_metadata` appends slicer metadata to the print
    start script as `FIELD="value"` pairs. A value containing `"`
    broke the quoting of that line. The patch strips quotes from
    `filament_type` items and replaces `"` with `'` in every other
    value before it is written into the pair.
- `02-metadata-thumbnail-subdir-path.patch` (#941)
  - Fixes the thumbnail `relative_path` reported for G-code files in
    subdirectories of the `gcodes` root. Stock Moonraker writes the
    thumbnail under the root `.thumbs` dir
    (`gcodes/.thumbs/<subdir>/<name>-300x300.png`) but reported the
    path as `.thumbs/<subdir>/<name>`, which Fluidd/Mainsail resolve
    against the G-code file's own directory — doubling the subdir
    (`gcodes/tools/.thumbs/tools/...`, a 404). The patch reports the
    path relative to the G-code file's directory instead
    (`../.thumbs/tools/<name>` for `gcodes/tools/<file>`), which
    resolves to the file on disk. Root-level files are unchanged
    (`.thumbs/<name>`). The same correction is applied to the
    synthesized 96x96 thumbnail. Where the thumbnails are written
    does not change, so the printer's own screens keep working.
  - Test: `test/test_metadata_thumbnails_941.py` drives the real
    `parse_thumbnails` (root file, one-level subdir, nested subdir,
    file with no thumbnails) and, with `--expect-buggy`, proves the
    harness catches the bug on unpatched code.
- `02-subscription-cache-exclusions.patch`
  - Prevents `KlippyConnection._request_subscripton` from serving a
    cached status response when the caller requested fields omitted by
    `CACHE_EXCLUSIONS` (`configfile.config` and `configfile.settings`),
    falling through to a Klippy query instead.
- `03-fix-klippy-ready-state.patch`
  - Sets `self._klippy_started = True` right before notifying
    `server:klippy_ready` listeners so WebSocket clients receiving
    `notify_klippy_ready` observe `KlippyState.READY` instead of
    `KlippyState.STARTUP` (`503`). Wraps the notification and any
    follow-up shutdown info query in `try ... except BaseException` so
    `self._klippy_started` reverts to `False` if startup retries, while
    keeping `self._klippy_initializing = False` at the end of
    `_check_ready`.
  - Test: `test/test_klippy_ready_state.py` drives `KlippyConnection`
    to verify `READY` during `server:klippy_ready`, rollback to
    `STARTUP` on listener failure, and terminal non-`READY` startup.
- `03-metadata-thumbnail-subdir-path-cura.patch` (sibling of #941)
  - The same doubled-subdir flaw, in a different function:
    `Cura.parse_thumbnails` — the fallback that reports thumbnails
    extracted from UFP files (Cura's package format). Stock reported
    `rel_path_full` / `rel_path_medium` as
    `.thumbs/<subdir>/<name>.png`, while the thumbnail file itself
    lives under the root `.thumbs` dir
    (`gcodes/.thumbs/<subdir>/<name>.png`); Fluidd/Mainsail resolve
    the reported path against the G-code file's own directory and
    double the subdir, exactly as in #941. The patch reports both
    paths relative to the G-code file's directory instead
    (`../.thumbs/tools/<name>` for `gcodes/tools/<file>`). Root-level
    files are unchanged (`.thumbs/<name>`). Note: this is
    `Cura.parse_thumbnails`, not `Slic3rPE`'s — Slic3rPE's own
    `parse_thumbnails` just returns `None`; the flawed function is
    the UFP fallback in the `Cura` class.
  - Test: `test/test_metadata_thumbnails_941_slic3rpe.py` drives the
    real `Cura.parse_thumbnails` (root file, one-level subdir,
    nested subdir, file with no thumbnail on disk) and, with
    `--expect-buggy`, proves the harness catches the bug on
    unpatched code.
- `04-fix-list-thumbs-relpath.patch`
  - Updates `FileManager._handle_list_thumbs` (`/server/files/thumbnails`)
    to resolve each thumbnail `relative_path` against the G-code file's
    directory via `os.path.normpath` and verify the resolved path stays
    inside the `gcodes` root with `os.path.commonpath`. Fixes both the
    false-damaged reparse and the `.thumbs/.thumbs/` double-prefix on
    `../.thumbs/<subdir>/<name>` paths while rejecting directory
    traversal entries. Covered by `test/test_metadata_thumbnails_941.py`.
- `05-metadata-anchor-and-line-width-percent.patch` (#824, @LixNix)
  - Anchors the list-parser footer regexes on `; `, so keys that merely
    end in the same name (`support_nozzle_diameter`) no longer match.
    Reports a percentage `line_width` (`105%`) as `line_width_percent`
    and returns `None` for `line_width` instead of `105.0` mm.
- `06-klippy-apis-line-width-percent.patch` (#824, @LixNix)
  - `KlippyAPI._fill_metadata` forwards `LINE_WIDTH_PERCENT` to
    `SDCARD_PRINT_FILE_WITH_PARAMETERS`.
  - Test for 05 and 06: `test/test_line_width_percent.py`.
- `07-mdns-hostname-alias.patch` (#975)
  - Keeps the stock serial-based `_snapmaker._tcp` service and, next to
    it, registers an `_http._tcp` service whose SRV target is
    `<name>.local.`, so the hostname resolves over mDNS. It is skipped
    when `mdns_hostname` is not a valid DNS label, equals the instance
    name, or is the stock `U1` while `[network] hostname_mode` is
    `stock` (avoiding collisions across multiple printers). In `auto` or
    `custom` mode, stock `U1` resolves to the system hostname instead.
    The alias is unregistered and registered again with the stock
    service on address and property changes and on close.
  - Setting: `[network] mdns_hostname_alias` in `extended2.cfg` (default
    `true`), changed from Firmware Config (`root/.../14_settings_network_mdns_alias.yaml`,
    restarts Moonraker).
  - Test: `test/test_mdns_alias.py`.
- `08-guard-power-during-print.patch` (#783)
  - `/machine/reboot` and `/machine/shutdown` return 409 (`Cannot reboot
    or shut down while a firmware upgrade is in progress`) whenever
    `systemUpgrade.sh` or `rk_ota` appears in `/proc/*/cmdline`, even if
    Klippy is stopped or `[web] protect_active_print` is off. They also
    return 409 (`Cannot reboot or shut down while a print is active`)
    while `print_stats.state` is `printing` or `paused`. A Klippy that
    cannot be queried lets the request through when no upgrade is
    running.
  - Setting: `[web] protect_active_print` in `extended2.cfg` (default
    `true`), changed from Firmware Config
    (`17-feature-sudo-shim/.../15_settings_web_host_power.yaml`).
  - Test: `test/test_power_guard.py`.
- `09-job-state-copy-initial-print-stats.patch` ([Snapmaker/u1-moonraker#14](https://github.com/Snapmaker/u1-moonraker/pull/14), @alandebortolo)
  - Copies `result.get("print_stats", {})` with `dict(...)` in `JobState._handle_started` so in-place subscription-cache updates do not suppress pause/cancel events, notifications, or history when no WebSocket client is connected.
- `10-metadata-base-slicer-u1-parsers.patch` ([Snapmaker/u1-moonraker#13](https://github.com/Snapmaker/u1-moonraker/pull/13), @alandebortolo)
  - Adds the five missing `BaseSlicer` stub methods (`parse_filament_volume_type`, `parse_process_flow_support`, `parse_print_sequence`, `parse_outer_wall_speed_list`, `parse_outer_wall_acceleration_list`) returning `None`, avoiding `AttributeError` when scanning G-code from Cura or other non-Orca slicers. Placed after `parse_line_width_percent` so `mods/afc` patches remain conflict-free.
- `11-cors-allow-x-request-id.patch` ([Snapmaker/u1-moonraker#8](https://github.com/Snapmaker/u1-moonraker/pull/8), @birnam)
  - Adds `X-Request-Id` to `Access-Control-Allow-Headers` in `application.py` CORS handling.
  - Test for 09, 10, and 11: `test/test_u1_moonraker_fixes.py`.

## Compatibility notes

- Patches apply on top of each other in filename order without hunk
  overlap across `metadata.py`, `klippy_apis.py`,
  `klippy_connection.py`, and `file_manager.py`.
- The optional `mods/afc` overlay carries its own thumbnail rewrite
  (`02-metadata-thumbnail-fix.patch`), which replaces the base
  `parse_thumbnails` function onto the layout where `.thumbs` sits next
  to each G-code file, while mirroring `96x96` and `300x300` thumbnails
  into `gcodes/.thumbs/<subdir>/` for the printer touchscreen so
  same-named G-code files in different folders do not overwrite each
  other. Patch 03 (Cura UFP) and patch 04 (`_handle_list_thumbs`) work
  with both `extended` and `extended-afc`.
- Both `metadata.py` thumbnail fixes rely on standard URL dot-segment
  normalisation when clients resolve `relative_path` relative to the
  G-code file's directory, while Moonraker's `/server/files/thumbnails`
  endpoint resolves `relative_path` directly to a `gcodes`-relative
  `thumbnail_path` via patch 04.
- Patches 05 and 06 change the context that `mods/afc`'s
  `01-metadata-b8b28bc-5b92e52.patch` and `02-metadata-thumbnail-fix.patch`
  rely on. Their trailing context around `parse_line_width` was refreshed
  so the chain applies with `patch -F 0` for both `extended` and
  `extended-afc`.
