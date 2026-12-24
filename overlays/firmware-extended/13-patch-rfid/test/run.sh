#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

# Printer test: stops Klipper on the printer and runs it with test/printer.cfg.
# Ask a human before running it. The printer address comes from U1_PRINTER_HOST.

set -e

if [ -z "$U1_PRINTER_HOST" ]; then
  echo "ERROR: set U1_PRINTER_HOST to the hostname or address of the printer." >&2
  exit 1
fi

ROOT_DIR="$(dirname "$(realpath "$0")")/.."
REPO_DIR="$ROOT_DIR/../../.."

scp "$REPO_DIR/scripts/dev/run-klipper.sh" "$ROOT_DIR/test/printer.cfg" "root@$U1_PRINTER_HOST:/tmp/"
ssh -t "root@$U1_PRINTER_HOST" /tmp/run-klipper.sh /tmp/printer.cfg
