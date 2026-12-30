#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <extracted-rootfs> [overlays...]"
  exit 1
fi

set -eo pipefail

EXTRACTED_ROOTFS="$(realpath "$1")"
shift

if [[ ! -d "$EXTRACTED_ROOTFS" ]]; then
  echo "Error: Extracted rootfs directory '$EXTRACTED_ROOTFS' does not exist." >&2
  exit 1
fi

STAGING_ROOT="$(mktemp -d)"
cleanup() {
  rm -rf "$STAGING_ROOT"
}
trap cleanup EXIT

if ! command -v dos2unix >/dev/null 2>&1; then
  dos2unix() {
    local f tmp
    for f; do
      [[ -f "$f" ]] || continue
      tmp="$(mktemp)"
      tr -d '\r' < "$f" > "$tmp" && mv "$tmp" "$f"
    done
  }
  export -f dos2unix
fi

extract_patch_targets() {
  local patch_file="$1"
  awk '
  function strip_p1(p) {
    sub(/\t.*$/, "", p)
    sub(/ [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].*$/, "", p)
    sub(/\r$/, "", p)
    if (p == "/dev/null") return ""
    sub(/^[^\/]+\//, "", p)
    return p
  }
  /^@@ -[0-9]+(,[0-9]+)? \+[0-9]+(,[0-9]+)? @@/ {
    line = $0
    sub(/^@@ -/, "", line)
    sub(/ @@.*$/, "", line)
    split(line, parts, / \+/)
    n1 = split(parts[1], oldp, ",")
    n2 = split(parts[2], newp, ",")
    old_rem = (n1 > 1 ? oldp[2] + 0 : 1)
    new_rem = (n2 > 1 ? newp[2] + 0 : 1)
    next
  }
  old_rem > 0 || new_rem > 0 {
    c = substr($0, 1, 1)
    # patch also accepts empty context lines without the leading space
    if (c == " " || $0 ~ /^\r?$/) { old_rem--; new_rem-- }
    else if (c == "-") { old_rem-- }
    else if (c == "+") { new_rem-- }
    next
  }
  /^--- / {
    old_hdr = substr($0, 5)
    next
  }
  /^\+\+\+ / && old_hdr != "" {
    new_hdr = substr($0, 5)
    old_rel = strip_p1(old_hdr)
    new_rel = strip_p1(new_hdr)
    if (old_rel != "") print "OLD\t" old_rel
    else if (new_rel != "") print "NEW\t" new_rel
    old_hdr = ""
    next
  }
  { old_hdr = "" }
  ' "$patch_file"
}

find_source_file() {
  local rel_path="$1"
  local candidate="$EXTRACTED_ROOTFS/$rel_path"
  if [[ -e "$candidate" ]]; then
    echo "$candidate"
    return 0
  fi

  local root_dir
  for root_dir in "${SEEN_ROOTS[@]}"; do
    candidate="$root_dir/$rel_path"
    if [[ -e "$candidate" ]]; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

SEEN_ROOTS=()
passed=0
skipped=0
failed=0
failed_patches=()

for overlay; do
  if [[ ! -d "$overlay" ]]; then
    echo "Error: Overlay directory '$overlay' does not exist." >&2
    exit 1
  fi

  has_external_prescripts=0
  local_prescripts=()
  if [[ -d "$overlay/pre-scripts/" ]]; then
    for scriptfile in "$overlay/pre-scripts/"*.sh; do
      [[ -e "$scriptfile" ]] || continue
      if grep -q 'CREATE_FIRMWARE' "$scriptfile"; then
        has_external_prescripts=1
      else
        local_prescripts+=("$scriptfile")
      fi
    done
  fi

  if [[ -d "$overlay/patches/" ]]; then
    overlay_abs="$(realpath "$overlay")"
    mapfile_patches=()
    while IFS= read -r patchfile; do
      mapfile_patches+=("${patchfile#./}")
    done < <(cd "$overlay_abs/patches" && find . -type f -name "*.patch" | sort)

    skip_patch=()
    missing_target=()
    for idx in "${!mapfile_patches[@]}"; do
      patch_rel="${mapfile_patches[$idx]}"
      patch_abs="$overlay_abs/patches/$patch_rel"
      subdir="$(dirname "$patch_rel")"
      if [[ "$subdir" == "." ]]; then
        prefix=""
      else
        prefix="$subdir/"
      fi

      skip_this=0
      missing_this=""
      while IFS=$'\t' read -r kind target_rel; do
        [[ -z "$target_rel" ]] && continue
        full_rel="${prefix}${target_rel}"
        staged_path="$STAGING_ROOT/$full_rel"
        if [[ "$kind" == "NEW" ]]; then
          mkdir -p "$(dirname "$staged_path")"
          continue
        fi
        if [[ ! -e "$staged_path" ]]; then
          if src_path="$(find_source_file "$full_rel")"; then
            mkdir -p "$(dirname "$staged_path")"
            cp -L "$src_path" "$staged_path"
          elif [[ "$has_external_prescripts" -eq 1 ]]; then
            skip_this=1
          else
            missing_this="$full_rel"
          fi
        fi
      done < <(extract_patch_targets "$patch_abs")
      skip_patch[$idx]="$skip_this"
      missing_target[$idx]="$missing_this"
    done

    for scriptfile in "${local_prescripts[@]}"; do
      echo "[+] Running pre-script on staging root: $(basename "$scriptfile")"
      bash "$scriptfile" "$STAGING_ROOT"
    done

    for idx in "${!mapfile_patches[@]}"; do
      patch_rel="${mapfile_patches[$idx]}"
      patch_abs="$overlay_abs/patches/$patch_rel"
      subdir="$(dirname "$patch_rel")"
      patch_dir="$STAGING_ROOT/$subdir"
      mkdir -p "$patch_dir"

      if [[ "${skip_patch[$idx]}" -eq 1 ]]; then
        echo "[SKIP] $overlay: $patch_rel (target populated by pre-script)"
        skipped=$((skipped + 1))
        continue
      fi

      if [[ -n "${missing_target[$idx]}" ]]; then
        echo "[FAIL] $overlay: $patch_rel (missing target: ${missing_target[$idx]})" >&2
        failed=$((failed + 1))
        failed_patches+=("$overlay/patches/$patch_rel")
        continue
      fi

      if patch -t -F 0 --no-backup-if-mismatch -d "$patch_dir" -p1 -i "$patch_abs" </dev/null; then
        echo "[PASS] $overlay: $patch_rel"
        passed=$((passed + 1))
      else
        echo "[FAIL] $overlay: $patch_rel" >&2
        failed=$((failed + 1))
        failed_patches+=("$overlay/patches/$patch_rel")
      fi
    done
  fi

  if [[ -d "$overlay/root/" ]]; then
    SEEN_ROOTS+=("$(realpath "$overlay/root")")
  fi
done

total=$((passed + skipped + failed))
echo ""
echo "Patch check summary: $total total, $passed passed, $skipped skipped, $failed failed"

if [[ "$failed" -gt 0 ]]; then
  echo "Failed patches:" >&2
  for p in "${failed_patches[@]}"; do
    echo "  - $p" >&2
  done
  exit 1
fi
