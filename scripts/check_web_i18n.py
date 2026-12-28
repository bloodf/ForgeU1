#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

"""Check that all on-printer web translations match their English sources."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

from extract_web_i18n import ROOT, SURFACES, extract, render


LOCALES = frozenset((
    "en-GB", "de-DE", "es-ES", "fr-FR", "he-IL", "it-IT", "ja-JP", "ko-KR",
    "pl-PL", "pt-BR", "pt-PT", "ru-RU", "tr-TR", "zh-CN", "zh-TW",
))
PLACEHOLDER = re.compile(r"\{([a-zA-Z][a-zA-Z0-9_]*)\}")
HTML_TAG = re.compile(r"<\s*/?\s*[a-zA-Z][a-zA-Z0-9:-]*(?=[\s/>])[^>]*>|<!--|<!DOCTYPE", re.I)
ANGLE_TOKENS = re.compile(r"`<hostname>\.local`|<printer> T<n>")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def load_catalog(path):
    catalog = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(catalog, dict):
        raise ValueError("expected a JSON object")
    return catalog


def validate_catalog(source, translation):
    for key in sorted(source.keys() - translation.keys()):
        yield f"missing key {key}"
    for key in sorted(translation.keys() - source.keys()):
        yield f"extra key {key}"
    for key, text in sorted(translation.items()):
        if not isinstance(text, str) or not text.strip():
            yield f"{key}: expected nonempty text"
            continue
        # These two forms are literal hostname and Spoolman location examples.
        if HTML_TAG.search(ANGLE_TOKENS.sub("", text)):
            yield f"{key}: raw HTML"
        if key in source and Counter(PLACEHOLDER.findall(text)) != Counter(PLACEHOLDER.findall(source[key])):
            yield f"{key}: placeholders differ"


def check(root):
    for surface in SURFACES:
        directory = root / surface / "i18n"
        paths = {path.name: path for path in directory.glob("*.json")}
        expected = {f"{locale}.json" for locale in LOCALES}
        for name in sorted(expected - paths.keys()):
            yield f"{surface}/i18n/{name}: missing catalog"
        for name in sorted(paths.keys() - expected):
            yield f"{surface}/i18n/{name}: unexpected catalog"
        source = extract(root, surface)
        english = paths.get("en-GB.json")
        if english and english.read_text(encoding="utf-8") != render(source):
            yield f"{surface}/i18n/en-GB.json: run scripts/extract_web_i18n.py"
        for name in sorted(expected & paths.keys()):
            path = paths[name]
            try:
                catalog = load_catalog(path)
            except (OSError, UnicodeError, ValueError) as error:
                yield f"{path.relative_to(root)}: {error}"
                continue
            for error in validate_catalog(source, catalog):
                yield f"{path.relative_to(root)}: {error}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors = list(check(args.root))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Checked {len(LOCALES)} catalogs across {len(SURFACES)} surfaces")
    return 0


if __name__ == "__main__":
    sys.exit(main())
