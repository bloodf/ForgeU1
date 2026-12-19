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
