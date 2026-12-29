#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
# Based on the pinned acme.sh installation from upstream PR #848.

set -euo pipefail
: "${CREATE_FIRMWARE:?Run inside create_firmware.sh}"

version=3.1.8
archive="acme.sh-$version.tar.gz"
cache_file.sh "$CACHE_DIR/$archive" \
    "https://github.com/acmesh-official/acme.sh/archive/refs/tags/$version.tar.gz" \
    86aaff8ad8b4fd1c93a3fd376d2f7a90640d904fd84ccb28fdb60bdd72a1a3a7 \
    "$BUILD_DIR/forgeu1-acme"

source_dir="$BUILD_DIR/forgeu1-acme/acme.sh-$version"
dest="$ROOTFS_DIR/usr/local/share/forgeu1-acme"
install -m 0644 "$source_dir/LICENSE.md" "$dest/LICENSE.md"

# acme.sh's EAB flags and openssl HMAC invocation expose keys in argv. Pass
# credentials through the root process environment, then sign via Python stdin.
PYTHONDONTWRITEBYTECODE=1 python3 -B - "$source_dir/acme.sh" "$dest/acme.sh" <<'PY'
from pathlib import Path
import sys

source, dest = map(Path, sys.argv[1:])
script = source.read_text()
replacements = {
    # ForgeU1 renews with --issue. Stage the old ec-256 key's replacement as --renew does.
    'elif [ "$_ACME_IS_RENEW" ] && [ -s "$CERT_KEY_PATH" ] && [ "$_key_length" != "$_key" ]; then': (
        'elif { [ "$_ACME_IS_RENEW" ] || [ "$_key" = ec-256 ]; } && '
        '[ -s "$CERT_KEY_PATH" ] && [ "$_key_length" != "$_key" ]; then'
    ),
    '  _eab_kid=""\n  _eab_hmac_key=""': (
        '  _eab_kid="${FORGEU1_EAB_KID:-}"\n'
        '  _eab_hmac_key="${FORGEU1_EAB_HMAC:-}"\n'
        '  unset FORGEU1_EAB_KID FORGEU1_EAB_HMAC'
    ),
    '  if [ "$_eab_kid" ] && [ "$_eab_hmac_key" ]; then\n'
    '    _savecaconf CA_EAB_KEY_ID "$_eab_kid"\n'
    '    _savecaconf CA_EAB_HMAC_KEY "$_eab_hmac_key"\n'
    '  fi\n'
    '  _eab_kid=$(_readcaconf "CA_EAB_KEY_ID")\n'
    '  _eab_hmac_key=$(_readcaconf "CA_EAB_HMAC_KEY")': (
        '  if [ -z "$_eab_kid" ] || [ -z "$_eab_hmac_key" ]; then\n'
        '    _eab_kid=$(_readcaconf "CA_EAB_KEY_ID")\n'
        '    _eab_hmac_key=$(_readcaconf "CA_EAB_HMAC_KEY")\n'
        '  fi'
    ),
    '    eab_signature=$(printf "%s" "$eab_sign_t" | _hmac sha256 $key_hex | _base64 | _url_replace)': (
        '    eab_signature=$(printf "%s\\n%s" "$key_hex" "$eab_sign_t" | /usr/bin/python3 -B -c \''
        'import hashlib, hmac, sys; key, message = sys.stdin.buffer.read().split(b"\\n", 1); '
        'sys.stdout.buffer.write(hmac.digest(bytes.fromhex(key.decode("ascii")), message, hashlib.sha256))'
        '\' | _base64 | _url_replace)'
    ),
}
for original, replacement in replacements.items():
    if script.count(original) != 1:
        raise SystemExit("acme.sh patch anchor changed")
    script = script.replace(original, replacement)
dest.write_text(script)
dest.chmod(0o755)
PY

cache_pip.sh "$ROOTFS_DIR" --require-hashes -r "$(dirname "$0")/dnspython-requirements.txt"
