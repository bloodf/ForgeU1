#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu

# Older Bases mount the panel directory, but do not accept a new CLI in a layer.
install -m 0755 "$1/usr/local/bin/extended-diag" "$1/usr/local/share/firmware-config/extended-diag"
