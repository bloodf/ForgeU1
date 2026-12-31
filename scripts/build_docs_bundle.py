#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Build deterministic offline documentation JSON bundles for Firmware Config.

Stdlib only so this runs inside Docker firmware builds without host PyYAML.
Produces two static UTF-8 JSON files:
  - docs-bundle.json: full index + headings for all docs + operator doc bodies
  - docs-reference.json: markdown bodies for the developer/design category
"""

import argparse
import gzip
import hashlib
import json
import os
import posixpath
import re
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlparse

PRIMARY_MAX_BYTES = 300_000
PRIMARY_MAX_GZIP_BYTES = 95_000
REFERENCE_MAX_BYTES = 125_000
REFERENCE_MAX_GZIP_BYTES = 45_000

GITHUB_DOCS_BASE = "https://github.com/bloodf/ForgeU1/blob/develop/docs/"
GITHUB_REPO_BASE = "https://github.com/bloodf/ForgeU1/blob/develop/"

CATEGORIES = (
    ("start", "Get started"),
    ("updates", "Updates and recovery"),
    ("tweaks", "Settings and tweaks"),
    ("filament", "Filament, RFID and Spoolman"),
    ("access", "Camera, display and remote access"),
    ("design", "Development and design"),
)

# Ordered slugs per category; determines sidebar order and prev/next navigation.
TAXONOMY = {
    "start": (
        "index",
        "install",
        "firmware_config",
        "data_persistence",
        "plugins",
    ),
    "updates": (
        "firmware_upgrade",
        "modular_updates",
        "bespok3d",
        "ssh_access",
        "faulty_toolhead",
    ),
    "tweaks": (
        "tweaks",
        "klipper_includes",
        "klipper_hooks",
        "skew_correction",
        "panda_breath",
        "hostname",
    ),
    "filament": (
        "nfc_spoolman_setup",
        "spoolman",
        "design/rfid",
        "filament_feeders",
        "afc-lite",
        "multiace",
        "backup_toolhead",
        "switch_print_extruder",
    ),
    "access": (
        "assistant",
        "camera_support",
        "remote_screen",
        "helixscreen",
        "touchscreen_translations",
        "cloud",
        "https",
        "syncthing",
        "vpn",
        "monitoring",
        "notifications",
    ),
    "design": (
        "development",
        "mods",
        "fork_changes",
        "u1_apis",
        "design/printer_versions",
        "design/service_hooks",
        "design/third_party",
        "design/filament_detect",
        "design/openspool",
        "design/spoolman",
        "design/rsync_openssl",
    ),
}

REFERENCE_CATEGORIES = frozenset({"design"})

# Keep in sync with `overlays/firmware-extended/02-firmware-config/root/usr/local/share/firmware-config/html/docs.js`.
EXTERNAL_ALIASES = {
    "https://afcproject.dev/initial-startup/01-overview.html#snapmaker-u1": (
        "development",
        "experimental-afc-mod",
    ),
}

DOC_ALIASES = {
    ("rfid_support", "alternative-detection-systems"): ("design/rfid", "enabling-openrfid"),
    ("firmware_config", "heated-bed-type"): ("tweaks", "heated-bed-type"),
    ("camera_support", "moonraker-camera-configuration"): ("camera_support", "configuration"),
    ("firmware_upgrade", "fork-github-releases-updates"): ("firmware_upgrade", "forgeu1-github-releases-updates"),
    ("nfc_spoolman_setup", "1-extended-firmware"): ("nfc_spoolman_setup", "1-forgeu1"),
}

PAGES_HOSTS = frozenset({
    "forgeu1.vercel.app",
    "forgeu1.dev",
    "snapmakeru1-extended-firmware.pages.dev",
})
GITHUB_DOC_PREFIXES = (
    "/bloodf/ForgeU1/blob/develop/docs/",
    "/bloodf/ForgeU1/blob/main/docs/",
    "/bloodf/SnapmakerU1-Extended-Firmware/blob/develop/docs/",
    "/bloodf/SnapmakerU1-Extended-Firmware/blob/main/docs/",
    "/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/blob/develop/docs/",
    "/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/blob/main/docs/",
)

FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^[ \t]{0,3}(#{1,4})[ \t]+(.+?)[ \t]*$")
MD_LINK_RE = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
TABLE_LINE_RE = re.compile(r"^\|.*\|[ \t]*$")
FRONTMATTER_TITLE_RE = re.compile(r"^title[ \t]*:[ \t]*(.+?)[ \t]*$")


class DocsBundleError(ValueError):
    """Raised when documentation sources violate bundle invariants."""


def _slug_to_category() -> dict:
    mapping = {}
    for cat_id, slugs in TAXONOMY.items():
        for slug in slugs:
            if slug in mapping:
                raise DocsBundleError(f"Duplicate slug in taxonomy: {slug}")
            mapping[slug] = cat_id
    return mapping


def _humanize_slug(slug: str) -> str:
    name = slug.rsplit("/", 1)[-1]
    return re.sub(r"[-_]+", " ", name).strip().title() or slug


def _strip_inline_markdown(text: str) -> str:
    # Remove linked image badges first: [![alt](img)](url) -> alt
    out = re.sub(r"\[!\[([^\]]*)\]\([^)]*\)\]\([^)]*\)", r"\1", text)
    # Remove plain images: ![alt](img) -> alt
    out = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", out)
    # Keep visible text of links: [text](url) -> text
    out = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", out)
    # Strip inline HTML tags such as <br>
    out = re.sub(r"<[^>]+>", "", out)
    # Unwrap inline code spans while keeping content
    out = re.sub(r"`+([^`]+)`+", r"\1", out)
    # Strip emphasis / strikethrough markers carefully (keep underscores inside words)
    out = out.replace("**", "").replace("~~", "")
    out = re.sub(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"\1", out)
    out = re.sub(r"\*([^*\n]+)\*", r"\1", out)
    return re.sub(r"\s+", " ", out).strip()


def slugify_heading(raw_text: str, seen: dict) -> str:
    """GitHub-compatible heading ID generator with -1, -2 collision suffixes."""
    cleaned = _strip_inline_markdown(raw_text)
    lowered = cleaned.lower()
    kept = []
    for ch in lowered:
        if ch == " ":
            kept.append("-")
        elif ch in ("-", "_"):
            kept.append(ch)
        else:
            cat = unicodedata.category(ch)
            if cat[0] in ("L", "M", "N"):
                kept.append(ch)
    base = "".join(kept).strip()
    if not base:
        base = "section"

    if base not in seen:
        seen[base] = 0
        return base

    idx = seen[base] + 1
    while f"{base}-{idx}" in seen:
        idx += 1
    seen[base] = idx
    candidate = f"{base}-{idx}"
    seen[candidate] = 0
    return candidate


def _parse_yaml_scalar(value: str, path: str, line_no: int) -> str:
    val = value.strip()
    if not val:
        raise DocsBundleError(f"{path}:{line_no}: empty title in frontmatter")
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        if len(val) < 2:
            raise DocsBundleError(f"{path}:{line_no}: malformed quoted title in frontmatter")
        inner = val[1:-1]
        if val.startswith('"'):
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner.strip()
    if val[0] in ('"', "'", "[", "{", "|", ">"):
        raise DocsBundleError(f"{path}:{line_no}: unsupported title scalar syntax in frontmatter")
    return val


def parse_frontmatter(text: str, rel_path: str):
    """Strip leading --- frontmatter block and return (title_or_none, body)."""
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        return None, text.lstrip("\n").rstrip("\n") + "\n" if text.strip() else ""

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            end_idx = i
            break
    if end_idx is None:
        raise DocsBundleError(f"{rel_path}:1: unterminated YAML frontmatter")

    title = None
    for idx in range(1, end_idx):
        raw = lines[idx]
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = FRONTMATTER_TITLE_RE.match(raw)
        if m:
            title = _parse_yaml_scalar(m.group(1), rel_path, idx + 1)
        elif ":" not in raw:
            raise DocsBundleError(f"{rel_path}:{idx + 1}: malformed frontmatter line")

    body_lines = lines[end_idx + 1 :]
    while body_lines and not body_lines[0].strip():
        body_lines.pop(0)
    body = "\n".join(body_lines).rstrip("\n")
    return title, (body + "\n") if body else ""


def extract_headings(markdown: str) -> list:
    headings = []
    seen = {}
    fence_char = None
    fence_len = 0

    for line in markdown.split("\n"):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            rest = fm.group(2)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and not rest.strip():
                fence_char = None
                fence_len = 0
                continue
        if fence_char is not None:
            continue

        hm = HEADING_RE.match(line)
        if not hm:
            continue
        level = len(hm.group(1))
        text = hm.group(2)
        # Drop optional ATX closing hashes preceded by whitespace.
        text = re.sub(r"[ \t]+#+[ \t]*$", "", text).strip()
        if not text:
            continue
        hid = slugify_heading(text, seen)
        headings.append({
            "level": level,
            "text": _strip_inline_markdown(text),
            "id": hid,
        })
    return headings


def extract_summary(markdown: str, fallback: str) -> str:
    para = []
    fence_char = None
    fence_len = 0

    def finish(lines):
        joined = _strip_inline_markdown(" ".join(lines))
        if not joined:
            return None
        if len(joined) <= 160:
            return joined
        clipped = joined[:157].rsplit(" ", 1)[0].rstrip(",;:- ")
        return (clipped or joined[:157]) + "…"

    for line in markdown.split("\n"):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            rest = fm.group(2)
            if fence_char is None:
                if para:
                    res = finish(para)
                    if res:
                        return res
                    para = []
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and not rest.strip():
                fence_char = None
                fence_len = 0
                continue
        if fence_char is not None:
            continue

        stripped = line.strip()
        if not stripped:
            if para:
                res = finish(para)
                if res:
                    return res
                para = []
            continue

        if (
            stripped.startswith("#")
            or stripped.startswith(">")
            or stripped.startswith("<")
            or stripped.startswith("![")
            or stripped.startswith("[![")
            or stripped.startswith("---")
            or stripped.startswith("***")
            or TABLE_LINE_RE.match(stripped)
            or re.match(r"^[-*+][ \t]+", stripped)
            or re.match(r"^\d+[.)][ \t]+", stripped)
        ):
            if para:
                res = finish(para)
                if res:
                    return res
                para = []
            continue

        para.append(stripped)

    if para:
        res = finish(para)
        if res:
            return res
    return fallback


def discover_markdown_files(repo_root: str) -> list:
    docs_dir = os.path.join(repo_root, "docs")
    if not os.path.isdir(docs_dir):
        raise DocsBundleError(f"Missing docs directory: {docs_dir}")

    found = []
    for name in sorted(os.listdir(docs_dir)):
        full = os.path.join(docs_dir, name)
        if os.path.isfile(full) and name.endswith(".md"):
            found.append((name[:-3], full, f"docs/{name}"))

    design_dir = os.path.join(docs_dir, "design")
    if os.path.isdir(design_dir):
        for name in sorted(os.listdir(design_dir)):
            full = os.path.join(design_dir, name)
            if os.path.isfile(full) and name.endswith(".md"):
                found.append((f"design/{name[:-3]}", full, f"docs/design/{name}"))

    return found


def _safe_decode_once(value: str):
    if "\\" in value:
        return None
    low = value.lower()
    if "%2f" in low or "%5c" in low or "%00" in low:
        return None
    decoded = unquote(value)
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in decoded):
        return None
    if "\\" in decoded:
        return None
    return decoded


def resolve_link(raw_url: str, source_slug: str, doc_headings: dict) -> dict:
    """Resolve a Markdown link or help_url against bundled docs."""
    raw = str(raw_url or "").strip()
    if not raw:
        return {"kind": "unavailable", "reason": "Empty link"}

    if raw in EXTERNAL_ALIASES:
        target_slug, target_anchor = EXTERNAL_ALIASES[raw]
        if target_slug in doc_headings:
            anchor = target_anchor if target_anchor in doc_headings[target_slug] else None
            return {"kind": "doc", "slug": target_slug, "anchor": anchor, "missing_anchor": target_anchor if (target_anchor and not anchor) else None}

    if raw.startswith("//"):
        return {"kind": "unavailable", "reason": "Protocol-relative link"}

    parsed_path = raw
    fragment = ""
    if "#" in raw:
        parsed_path, fragment = raw.split("#", 1)
    if "?" in parsed_path:
        parsed_path = parsed_path.split("?", 1)[0]

    # Check absolute URLs
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", raw):
        u = urlparse(raw)
        if u.scheme.lower() not in ("http", "https"):
            return {"kind": "unavailable", "reason": f"Disallowed scheme: {u.scheme}"}
        if u.username is not None or u.password is not None:
            return {"kind": "unavailable", "reason": "Credentials in URL"}
        host = (u.hostname or "").lower()
        if host in PAGES_HOSTS:
            parsed_path = u.path or "/"
            if parsed_path == "/docs" or parsed_path == "/docs/":
                parsed_path = "/"
            elif parsed_path.startswith("/docs/"):
                parsed_path = "/" + parsed_path[len("/docs/"):]
            fragment = u.fragment or ""
        elif host == "github.com":
            matched_prefix = next((p for p in GITHUB_DOC_PREFIXES if u.path.startswith(p)), None)
            if not matched_prefix:
                return {"kind": "external", "url": raw}
            parsed_path = "/" + u.path[len(matched_prefix):]
            fragment = u.fragment or ""
        else:
            return {"kind": "external", "url": raw}

    decoded_path = _safe_decode_once(parsed_path)
    decoded_frag = _safe_decode_once(fragment) if fragment else ""
    if decoded_path is None or decoded_frag is None:
        return {"kind": "unavailable", "reason": "Malformed encoding"}

    # Fragment-only link
    if not decoded_path:
        target_slug = source_slug
    elif decoded_path.startswith("/"):
        norm = posixpath.normpath(decoded_path.lstrip("/"))
        if norm in (".", ""):
            target_slug = "index"
        elif norm == ".." or norm.startswith("../"):
            return {"kind": "unavailable", "reason": "Escapes docs root"}
        else:
            target_slug = norm
    else:
        base_dir = posixpath.dirname(source_slug) if source_slug else ""
        joined = posixpath.join(base_dir, decoded_path) if base_dir else decoded_path
        norm = posixpath.normpath(joined)
        if norm == ".." or norm.startswith("../"):
            repo_rel = posixpath.normpath(posixpath.join("docs", norm))
            if repo_rel == ".." or repo_rel.startswith("../"):
                return {"kind": "unavailable", "reason": "Escapes repository root"}
            url = GITHUB_REPO_BASE + repo_rel + (f"#{decoded_frag}" if decoded_frag else "")
            return {"kind": "external", "url": url}
        target_slug = "index" if norm in (".", "") else norm

    # Strip terminal .md, .html, or trailing slash
    target_slug = target_slug.rstrip("/")
    for ext in (".md", ".html"):
        if target_slug.endswith(ext):
            target_slug = target_slug[: -len(ext)]
            break
    if not target_slug:
        target_slug = "index"

    anchor = decoded_frag.strip() or None

    # Exact alias lookup
    if (target_slug, anchor) in DOC_ALIASES:
        target_slug, anchor = DOC_ALIASES[(target_slug, anchor)]

    if target_slug not in doc_headings:
        return {"kind": "unavailable", "reason": f"Unknown document: {target_slug}"}

    missing_anchor = None
    if anchor and anchor not in doc_headings[target_slug]:
        missing_anchor = anchor
        anchor = None

    return {
        "kind": "doc",
        "slug": target_slug,
        "anchor": anchor,
        "missing_anchor": missing_anchor,
    }


def _iter_non_code_lines(markdown: str):
    fence_char = None
    fence_len = 0
    for line_no, line in enumerate(markdown.split("\n"), 1):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            rest = fm.group(2)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and not rest.strip():
                fence_char = None
                fence_len = 0
                continue
        if fence_char is None:
            yield line_no, line


def _strip_inline_code(line: str) -> str:
    return re.sub(r"`+[^`]*`+", "", line)


def _validate_internal_links(docs_by_slug: dict, doc_headings: dict) -> None:
    broken = []
    for slug, rec in sorted(docs_by_slug.items()):
        for line_no, line in _iter_non_code_lines(rec["markdown"]):
            for m in MD_LINK_RE.finditer(_strip_inline_code(line)):
                target = m.group(1)
                if target.startswith(("mailto:", "#")):
                    continue
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    u = urlparse(target)
                    host = (u.hostname or "").lower()
                    if host not in PAGES_HOSTS and not any(u.path.startswith(p) for p in GITHUB_DOC_PREFIXES):
                        continue
                res = resolve_link(target, slug, doc_headings)
                if res["kind"] == "unavailable":
                    broken.append(f"docs/{slug}.md:{line_no} -> {target} ({res['reason']})")
                elif res["kind"] == "doc" and res.get("missing_anchor"):
                    broken.append(
                        f"docs/{slug}.md:{line_no} -> {target} (missing anchor #{res['missing_anchor']})"
                    )
    if broken:
        raise DocsBundleError("Broken internal documentation links:\n  " + "\n  ".join(broken))


def _atomic_write_0644(path: str, payload: bytes) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".docs-bundle-", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass
        raise


def _gzip_level9_deterministic(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=9, mtime=0)


def build_bundles(repo_root: str, check_budgets: bool = True):
    """Build (primary_bytes, reference_bytes, stats) from repo_root."""
    slug_to_cat = _slug_to_category()
    discovered = discover_markdown_files(repo_root)
    if not discovered:
        raise DocsBundleError("No markdown documents discovered under docs/")

    docs_by_slug = {}
    doc_headings = {}

    for slug, full_path, rel_path in discovered:
        if slug in docs_by_slug:
            raise DocsBundleError(f"Duplicate document slug: {slug}")
        if slug not in slug_to_cat:
            raise DocsBundleError(f"Unclassified document (add to TAXONOMY): {rel_path} (slug '{slug}')")

        with open(full_path, "rb") as f:
            raw_bytes = f.read()
        text = raw_bytes.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        fm_title, body = parse_frontmatter(text, rel_path)
        headings = extract_headings(body)
        title = fm_title or next((h["text"] for h in headings if h["level"] == 1), None) or _humanize_slug(slug)
        summary = extract_summary(body, title)

        docs_by_slug[slug] = {
            "slug": slug,
            "title": title,
            "category": slug_to_cat[slug],
            "summary": summary,
            "source_path": rel_path,
            "github_url": f"{GITHUB_DOCS_BASE}{slug}.md",
            "headings": headings,
            "markdown": body,
        }
        doc_headings[slug] = {h["id"] for h in headings}

    missing_required = [slug for slug in slug_to_cat if slug not in docs_by_slug]
    if missing_required:
        raise DocsBundleError(f"Missing required taxonomy documents: {', '.join(missing_required)}")

    _validate_internal_links(docs_by_slug, doc_headings)

    ordered_docs_primary = []
    reference_markdown = {}
    canonical_for_hash = []

    for cat_id, _cat_title in CATEGORIES:
        for slug in TAXONOMY[cat_id]:
            rec = docs_by_slug[slug]
            canonical_for_hash.append(rec)
            is_ref = cat_id in REFERENCE_CATEGORIES
            ordered_docs_primary.append({
                "slug": rec["slug"],
                "title": rec["title"],
                "category": rec["category"],
                "summary": rec["summary"],
                "source_path": rec["source_path"],
                "github_url": rec["github_url"],
                "headings": rec["headings"],
                "markdown": None if is_ref else rec["markdown"],
            })
            if is_ref:
                reference_markdown[slug] = rec["markdown"]

    hash_payload = json.dumps(
        {
            "categories": CATEGORIES,
            "docs": canonical_for_hash,
        },
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=False,
    ).encode("utf-8")
    source_sha256 = hashlib.sha256(hash_payload).hexdigest()

    epoch_env = os.environ.get("SOURCE_DATE_EPOCH")
    source_date_epoch = int(epoch_env) if epoch_env and epoch_env.isdigit() else None

    primary_obj = {
        "version": 1,
        "generated": {
            "source_sha256": source_sha256,
            "source_date_epoch": source_date_epoch,
        },
        "categories": [{"id": cid, "title": ctitle} for cid, ctitle in CATEGORIES],
        "docs": ordered_docs_primary,
    }
    reference_obj = {
        "version": 1,
        "source_sha256": source_sha256,
        "markdown": reference_markdown,
    }

    primary_bytes = json.dumps(primary_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    reference_bytes = json.dumps(reference_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    primary_gz = len(_gzip_level9_deterministic(primary_bytes))
    reference_gz = len(_gzip_level9_deterministic(reference_bytes))

    stats = {
        "doc_count": len(ordered_docs_primary),
        "primary_doc_count": len(ordered_docs_primary) - len(reference_markdown),
        "reference_doc_count": len(reference_markdown),
        "primary_bytes": len(primary_bytes),
        "primary_gzip_bytes": primary_gz,
        "reference_bytes": len(reference_bytes),
        "reference_gzip_bytes": reference_gz,
        "source_sha256": source_sha256,
    }

    if check_budgets:
        errors = []
        if stats["primary_bytes"] > PRIMARY_MAX_BYTES:
            errors.append(f"docs-bundle.json exceeds {PRIMARY_MAX_BYTES} B ({stats['primary_bytes']} B)")
        if stats["primary_gzip_bytes"] > PRIMARY_MAX_GZIP_BYTES:
            errors.append(f"docs-bundle.json gzip exceeds {PRIMARY_MAX_GZIP_BYTES} B ({stats['primary_gzip_bytes']} B)")
        if stats["reference_bytes"] > REFERENCE_MAX_BYTES:
            errors.append(f"docs-reference.json exceeds {REFERENCE_MAX_BYTES} B ({stats['reference_bytes']} B)")
        if stats["reference_gzip_bytes"] > REFERENCE_MAX_GZIP_BYTES:
            errors.append(f"docs-reference.json gzip exceeds {REFERENCE_MAX_GZIP_BYTES} B ({stats['reference_gzip_bytes']} B)")
        if errors:
            raise DocsBundleError("Size budget exceeded: " + "; ".join(errors))

    return primary_bytes, reference_bytes, stats


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build offline docs-bundle.json and docs-reference.json.")
    parser.add_argument("--repo-root", required=True, help="Repository root containing docs/")
    parser.add_argument("--output-dir", required=True, help="Target directory for generated JSON files")
    args = parser.parse_args(argv)

    try:
        primary_bytes, reference_bytes, stats = build_bundles(os.path.abspath(args.repo_root))
        out_dir = os.path.abspath(args.output_dir)
        _atomic_write_0644(os.path.join(out_dir, "docs-bundle.json"), primary_bytes)
        _atomic_write_0644(os.path.join(out_dir, "docs-reference.json"), reference_bytes)
    except DocsBundleError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        f"Bundled {stats['doc_count']} docs ({stats['primary_doc_count']} primary, "
        f"{stats['reference_doc_count']} reference): "
        f"docs-bundle.json={stats['primary_bytes']} B ({stats['primary_gzip_bytes']} B gz), "
        f"docs-reference.json={stats['reference_bytes']} B ({stats['reference_gzip_bytes']} B gz)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
