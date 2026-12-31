#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
# SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

"""Generate categorized ForgeU1 release notes from CHANGELOG.md or git history."""

import argparse
import os
import re
import subprocess
import sys
from typing import Dict, List, Optional, Sequence, Tuple

SEMVER_TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
BOT_NAME_RE = re.compile(
    r"(?:\[bot\]$|^dependabot|^renovate|^github-actions|^claude\b|^gpt[-_ ]|^openai\b|"
    r"^anthropic\b|^devin$|^codex\b|^copilot\b)",
    re.IGNORECASE,
)
COAUTHOR_RE = re.compile(r"^co-authored-by:\s*(.+?)\s*$", re.IGNORECASE)
EMAIL_RE = re.compile(r"\s*<[^>]*>\s*$")

SECTION_ORDER = ("Features", "Bug Fixes", "Improvements", "Documentation")
FEAT_RE = re.compile(
    r"^(?:feat(?:\([^)]*\))?!?:|add(?:ed|ing)?\b|integrate(?:d)?\b|introduce(?:d)?\b)",
    re.IGNORECASE,
)
FIX_RE = re.compile(
    r"^(?:fix(?:\([^)]*\))?!?:|bugfix(?:\([^)]*\))?:|hotfix(?:\([^)]*\))?:|"
    r"harden(?:ed)?\b|resolve(?:d)?\b|prevent\b)",
    re.IGNORECASE,
)
DOCS_RE = re.compile(r"^(?:docs?(?:\([^)]*\))?!?:|readme\b)", re.IGNORECASE)


def normalize_version(version: Optional[str]) -> str:
    raw = (version or "").strip()
    if raw.lower().startswith("v"):
        return raw[1:]
    return raw


def parse_semver(tag: str) -> Optional[Tuple[int, int, int]]:
    m = SEMVER_TAG_RE.match(tag.strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def filter_semver_tags(tags: Sequence[str]) -> List[str]:
    valid = []
    for tag in tags:
        parsed = parse_semver(tag)
        if parsed is not None:
            valid.append((parsed, tag.strip()))
    valid.sort(key=lambda item: item[0])
    return [tag for _, tag in valid]


def read_var_from_mk(vars_path: str, key: str, default: str = "") -> str:
    try:
        with open(vars_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if stripped.startswith(f"{key}="):
                    return stripped.split("=", 1)[1].strip()
    except FileNotFoundError:
        pass
    return default


def extract_changelog_section(changelog_text: str, version: str) -> Optional[str]:
    target = normalize_version(version)
    if not target:
        return None
    header_re = re.compile(
        r"^##\s+\[?v?" + re.escape(target) + r"\]?(?:\s+-\s+.*)?\s*$",
        re.IGNORECASE,
    )
    lines = changelog_text.splitlines()
    start = -1
    for idx, line in enumerate(lines):
        if header_re.match(line.strip()):
            start = idx + 1
            break
    if start == -1:
        return None

    collected = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        if line.startswith("### "):
            collected.append("## " + line[4:])
        else:
            collected.append(line)

    body = "\n".join(collected).strip()
    return body or None


def classify_commit(subject: str) -> str:
    clean = subject.strip()
    if DOCS_RE.match(clean):
        return "Documentation"
    if FIX_RE.match(clean):
        return "Bug Fixes"
    if FEAT_RE.match(clean):
        return "Features"
    return "Improvements"


def _strip_email(name: str) -> str:
    return EMAIL_RE.sub("", name).strip()


def _is_bot(name: str) -> bool:
    return not name or bool(BOT_NAME_RE.search(name))


def _contributor_key(name: str) -> str:
    collapsed = re.sub(r"[^a-z0-9]", "", name.lower())
    return collapsed or name.lower()


def _prefer_display_name(current: str, candidate: str) -> str:
    def score(value: str) -> Tuple[int, int, int]:
        has_space = 1 if " " in value else 0
        has_upper = 1 if any(ch.isupper() for ch in value) else 0
        return (has_space, has_upper, len(value))

    return candidate if score(candidate) > score(current) else current


def parse_git_log_records(raw_log: str) -> List[Dict[str, object]]:
    """Parse records separated by NUL/RS produced by git log."""
    commits = []
    for record in raw_log.split("\x1e"):
        record = record.strip("\n\r")
        if not record:
            continue
        parts = record.split("\x1f")
        if len(parts) < 4:
            continue
        short_hash, subject, author, body = parts[0], parts[1], parts[2], parts[3]
        coauthors = []
        for line in body.splitlines():
            m = COAUTHOR_RE.match(line.strip())
            if m:
                coauthors.append(m.group(1).strip())
        commits.append(
            {
                "hash": short_hash.strip(),
                "subject": subject.strip(),
                "author": author.strip(),
                "coauthors": coauthors,
            }
        )
    return commits


def build_notes_from_commits(
    commits: Sequence[Dict[str, object]],
    repo_url: str,
    compare_range: Optional[str] = None,
) -> str:
    buckets: Dict[str, List[str]] = {name: [] for name in SECTION_ORDER}
    contributors: Dict[str, str] = {}

    for commit in commits:
        subject = str(commit.get("subject") or "").strip()
        short_hash = str(commit.get("hash") or "").strip()
        if subject:
            bucket = classify_commit(subject)
            entry = f"- {subject} (`{short_hash}`)" if short_hash else f"- {subject}"
            buckets[bucket].append(entry)

        names = [str(commit.get("author") or "")]
        names.extend(str(c) for c in (commit.get("coauthors") or []))
        for raw_name in names:
            clean = _strip_email(raw_name)
            if _is_bot(clean):
                continue
            key = _contributor_key(clean)
            if key in contributors:
                contributors[key] = _prefer_display_name(contributors[key], clean)
            else:
                contributors[key] = clean

    sections = []
    for name in SECTION_ORDER:
        items = buckets[name]
        if items:
            sections.append(f"## {name}\n\n" + "\n".join(items))

    if not sections:
        sections.append("## Improvements\n\n- No changes since the previous release.")

    if contributors:
        contrib_lines = "\n".join(
            f"- {name}"
            for name in sorted(contributors.values(), key=lambda value: value.lower())
        )
        contrib_block = (
            f"## Contributors\n\n{contrib_lines}\n\n"
            f"See [HEROES.md]({repo_url.rstrip('/')}/blob/main/HEROES.md) "
            "for all-time contributors."
        )
        sections.append(contrib_block)

    if compare_range and ".." in compare_range:
        left, right = compare_range.split("..", 1)
        left = re.sub(r"^origin/", "", left.lstrip("^").strip())
        right = re.sub(r"^origin/", "", right.strip())
        if left and right:
            sections.append(
                f"**Full Changelog**: {repo_url.rstrip('/')}/compare/{left}...{right}"
            )

    return "\n\n".join(sections)


def _git_output(repo_dir: str, args: Sequence[str]) -> str:
    proc = subprocess.run(
        ["git", "-C", repo_dir, *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def find_previous_semver_tag(repo_dir: str, current_version: str = "") -> Optional[str]:
    raw_tags = _git_output(repo_dir, ["tag", "--list", "v[0-9]*"]).splitlines()
    semver_tags = filter_semver_tags(raw_tags)
    current_tag = f"v{normalize_version(current_version)}" if current_version else ""
    filtered = [t for t in semver_tags if t != current_tag]
    return filtered[-1] if filtered else None


def read_git_commits(repo_dir: str, rev_range: str) -> List[Dict[str, object]]:
    fmt = "%h%x1f%s%x1f%an%x1f%b%x1e"
    args = ["log", "--no-merges", f"--pretty=format:{fmt}"]
    if rev_range:
        args.append(rev_range)
    return parse_git_log_records(_git_output(repo_dir, args))


NOTICE_PLACEHOLDER = "<!-- CHANGELOG_NOTICE_PLACEHOLDER -->"


def render_template(
    template_text: str,
    changelog_body: str,
    version: str,
    base_version: str,
) -> str:
    body = changelog_body.strip()
    if NOTICE_PLACEHOLDER in template_text:
        # The version's lead notes (text before its first heading) go into the template's
        # Notice section, which the release templates keep at the end of the page.
        match = re.search(r"^## ", body, re.MULTILINE)
        lead, body = (body[:match.start()], body[match.start():]) if match else (body, "")
        template_text = template_text.replace(NOTICE_PLACEHOLDER, lead.strip())
    rendered = template_text.replace("<!-- CHANGELOG_PLACEHOLDER -->", body.strip())
    if version:
        rendered = rendered.replace("{{VERSION}}", normalize_version(version))
    if base_version:
        rendered = rendered.replace("{{BASE_VERSION}}", base_version)
    return rendered


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="", help="Release version (with or without leading v).")
    parser.add_argument("--changelog", default="CHANGELOG.md", help="Path to CHANGELOG.md.")
    parser.add_argument("--template", default="", help="Optional markdown template path.")
    parser.add_argument("--output", default="", help="Optional output file path.")
    parser.add_argument("--range", dest="rev_range", default="", help="Git revision range.")
    parser.add_argument(
        "--compare-head",
        default="",
        help="Optional git ref (tag, branch, or SHA) for the right side of the compare link.",
    )
    parser.add_argument(
        "--repo-url",
        default="https://github.com/bloodf/ForgeU1",
        help="Repository base URL for compare and HEROES.md links.",
    )
    parser.add_argument("--base-version", default="", help="Stock base firmware version.")
    parser.add_argument("--repo-dir", default=".", help="Git repository directory.")
    args = parser.parse_args(argv)

    repo_dir = os.path.abspath(args.repo_dir)
    base_version = args.base_version or read_var_from_mk(
        os.path.join(repo_dir, "vars.mk"), "FIRMWARE_VERSION", ""
    )
    notes: Optional[str] = None

    if not args.rev_range and args.version and os.path.isfile(args.changelog):
        with open(args.changelog, "r", encoding="utf-8") as f:
            notes = extract_changelog_section(f.read(), args.version)

    if notes is None:
        rev_range = args.rev_range
        compare_range: Optional[str] = None
        if not rev_range:
            prev_tag = find_previous_semver_tag(repo_dir, args.version)
            if prev_tag:
                rev_range = f"{prev_tag}..HEAD"
                if args.compare_head:
                    right_ref = args.compare_head
                elif args.version:
                    right_ref = f"v{normalize_version(args.version)}"
                else:
                    right_ref = "HEAD"
                compare_range = f"{prev_tag}..{right_ref}"
        else:
            compare_range = rev_range
            if rev_range.endswith("..HEAD"):
                if args.compare_head:
                    compare_range = f"{rev_range[:-6]}..{args.compare_head}"
                elif args.version:
                    compare_range = f"{rev_range[:-6]}..v{normalize_version(args.version)}"
            elif args.compare_head and ".." in rev_range:
                left_ref = rev_range.split("..", 1)[0]
                compare_range = f"{left_ref}..{args.compare_head}"
        commits = read_git_commits(repo_dir, rev_range)
        notes = build_notes_from_commits(commits, args.repo_url, compare_range)

    if args.template:
        with open(args.template, "r", encoding="utf-8") as f:
            output_text = render_template(f.read(), notes, args.version, base_version)
    else:
        output_text = notes + "\n"

    if args.output:
        out_dir = os.path.dirname(os.path.abspath(args.output))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_text)
    else:
        sys.stdout.write(output_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
