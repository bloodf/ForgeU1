#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

"""Extract the English web catalogs from DOM bindings, JS calls, and overlay YAML."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re

import yaml

from build_docs_bundle import CATEGORIES


ROOT = Path(__file__).resolve().parents[1]
PANEL = Path("overlays/firmware-extended/02-firmware-config/root/usr/local/share/firmware-config/html")
FILAMENT = Path("overlays/firmware-extended/68-app-filament-ui/root/usr/local/filament-ui/html")
ASSISTANT = Path("overlays/firmware-extended/72-app-ai-assistant/root/usr/local/share/forgeu1-assistant")
GUI_LANGUAGE = Path("overlays/firmware-extended/43-feature-gui-i18n/scripts/26_settings_snapmaker_components_gui_language.yaml.tpl")
SURFACES = {
    PANEL: ("app.js", "docs.js", "topbar.js", "gui-language.js", "i18n.js"),
    FILAMENT: ("script.js",),
}
ATTRIBUTES = ("aria-label", "placeholder", "title", "data-help-label", "label")
LITERAL = r'"(?:\\.|[^"\\])*"'
# Literal keys and defaults use JSON-compatible double quotes. Dynamic YAML keys
# deliberately carry a non-literal fallback supplied by the firmware.
JS_BINDING = re.compile(rf'\b(?:t|message|richMessage|messageAttr)(?:\?\.)?\(\s*({LITERAL})\s*,\s*({LITERAL})')
KEY_PART = re.compile(r"[^a-z0-9]+")


def slug(value):
    return KEY_PART.sub("-", value.lower()).strip("-")


def add(catalog, key, text):
    if not isinstance(text, str) or not text.strip():
        return
    text = text.strip()
    if key in catalog and catalog[key] != text:
        raise ValueError(f"Different English strings for {key}: {catalog[key]!r}, {text!r}")
    catalog[key] = text


class HtmlBindings(HTMLParser):
    def __init__(self, catalog):
        super().__init__(convert_charrefs=True)
        self.catalog = catalog
        self.pending = None

    def handle_starttag(self, tag, attributes):
        if self.pending is not None:
            raise ValueError("data-i18n text must use a text-only element")
        attributes = dict(attributes)
        for attribute in ATTRIBUTES:
            key = attributes.get(f"data-i18n-{attribute}")
            if key:
                add(self.catalog, key, attributes[attribute])
        key = attributes.get("data-i18n")
        if key:
            self.pending = tag, key, []

    def handle_data(self, data):
        if self.pending is not None:
            self.pending[2].append(data)

    def handle_endtag(self, tag):
        if self.pending is not None and self.pending[0] == tag:
            _, key, parts = self.pending
            add(self.catalog, key, "".join(parts))
            self.pending = None


def yaml_bindings(root, catalog):
    field_suffixes = {
        "label": "name", "title": "title", "description": "desc",
        "confirm": "confirm", "message": "message", "placeholder": "placeholder",
    }

    def fields(prefix, node):
        for field, suffix in field_suffixes.items():
            add(catalog, f"{prefix}.{suffix}", node.get(field))

    patterns = ("**/firmware-config/functions/*.yaml", "**/firmware-config/functions/*.yml")
    paths = sorted({path for pattern in patterns for path in (root / "overlays").glob(pattern)})
    if (root / GUI_LANGUAGE).is_file():
        paths.append(root / GUI_LANGUAGE)
    for path in paths:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for section, groups in data.items():
            if section in ("upgrade_url", "upgrade_upload"):
                fields(section, groups)
                continue
            for group_id, group in groups.items():
                if section == "links":
                    # The public API identifies each link by URL.
                    fields(f'link.{slug(group["url"]) or "home"}', group)
                    continue
                if section == "status":
                    fields(f"status.{group_id}", group)
                    for item in group.get("items", []):
                        fields(f'status.{group_id}.item.{slug(item["label"])}', item)
                    continue
                fields(f"category.{section}.{group_id}", group)
                kind = "setting" if section == "settings" else "action"
                for item_id, item in group.get("items", {}).items():
                    prefix = f"{kind}.{item_id}"
                    fields(prefix, item)
                    for value, option in item.get("options", {}).items():
                        option_prefix = f"{prefix}.opt.{str(value).lower() if isinstance(value, bool) else value}"
                        add(catalog, option_prefix, option.get("label"))
                        add(catalog, f"{option_prefix}.confirm", option.get("confirm"))
                        for entry in option.get("inputs", []):
                            fields(f'{option_prefix}.input.{entry["name"]}', entry)


def extract(root, surface):
    catalog = {}
    directory = root / surface
    parser = HtmlBindings(catalog)
    parser.feed((directory / "index.html").read_text(encoding="utf-8"))
    parser.close()
    paths = [directory / filename for filename in SURFACES[surface]]
    if surface == FILAMENT:
        paths.append(root / PANEL / "i18n.js")
    else:
        paths.extend(sorted((root / ASSISTANT).glob("*.js")))
    for path in paths:
        if not path.exists():
            continue
        for match in JS_BINDING.finditer(path.read_text(encoding="utf-8")):
            key, text = map(json.loads, match.groups())
            add(catalog, key, text)
    if surface == PANEL:
        yaml_bindings(root, catalog)
        for category, label in CATEGORIES:
            add(catalog, f"docs.category.{category}", label)
    return catalog


def render(catalog):
    return json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    for surface in SURFACES:
        path = args.root / surface / "i18n/en-GB.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(render(extract(args.root, surface)), encoding="utf-8")


if __name__ == "__main__":
    main()
