#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
# SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

set -euo pipefail

ROOT_DIR="$(realpath "$(dirname "$0")/..")"
# shellcheck source=/dev/null
source "$ROOT_DIR/vars.mk"

DEFAULT_VERSION="${FORGEU1_VERSION:-1.0.0}"
SEMVER_RE='^v([0-9]+)\.([0-9]+)\.([0-9]+)$'
EXPLICIT_RE='^v?([0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?)$'

latest_semver_tag() {
  git -C "$ROOT_DIR" tag --list 'v[0-9]*' \
    | grep -E "$SEMVER_RE" \
    | sort -V \
    | tail -n 1 || true
}

bump_semver() {
  local ver="$1"
  local kind="$2"
  local major minor patch
  IFS='.' read -r major minor patch <<< "${ver#v}"
  case "$kind" in
    major)
      echo "v$((major + 1)).0.0"
      ;;
    minor)
      echo "v${major}.$((minor + 1)).0"
      ;;
    patch)
      echo "v${major}.${minor}.$((patch + 1))"
      ;;
    *)
      echo "error: unknown bump kind '$kind'" >&2
      exit 1
      ;;
  esac
}

next_base_version() {
  local last_tag
  last_tag="$(latest_semver_tag)"
  if [[ -z "$last_tag" ]]; then
    echo "v${DEFAULT_VERSION}"
  else
    bump_semver "$last_tag" "patch"
  fi
}

cmd="${1:-patch}"
arg="${2:-}"

case "$cmd" in
  patch|minor|major)
    last_tag="$(latest_semver_tag)"
    if [[ -z "$last_tag" ]]; then
      echo "v${DEFAULT_VERSION}"
    else
      bump_semver "$last_tag" "$cmd"
    fi
    ;;
  dev)
    if [[ -z "$arg" ]]; then
      arg="$(git -C "$ROOT_DIR" rev-parse --short HEAD 2>/dev/null || echo "dev")"
    fi
    echo "$(next_base_version)-develop-${arg}"
    ;;
  pr)
    if [[ -z "$arg" ]]; then
      echo "usage: $0 pr <number>" >&2
      exit 1
    fi
    arg="${arg#pr}"
    if [[ ! "$arg" =~ ^[0-9]+$ ]]; then
      echo "error: PR number must be numeric, got '$arg'" >&2
      exit 1
    fi
    echo "$(next_base_version)-pr${arg}"
    ;;
  *)
    if [[ "$cmd" =~ $EXPLICIT_RE ]]; then
      echo "v${BASH_REMATCH[1]}"
    else
      echo "usage: $0 [patch|minor|major|dev [suffix]|pr <number>|vX.Y.Z[-prerelease]]" >&2
      exit 1
    fi
    ;;
esac
