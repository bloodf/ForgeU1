#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Based on the RFC 2136 hook from upstream PR #848 (GPL-3.0-or-later).

dns_forgeu1_rfc2136_add() {
    /usr/local/sbin/forgeu1-acme-dns add "$1" "$2"
}

dns_forgeu1_rfc2136_rm() {
    /usr/local/sbin/forgeu1-acme-dns remove "$1" "$2"
}
