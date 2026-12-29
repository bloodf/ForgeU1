#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Check and install fork firmware upgrades directly from GitHub Releases."""

import argparse
import configparser
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlparse


SOURCE_URL_PATH = "/etc/FIRMWARE_SOURCE_URL"
FULLVERSION_PATH = "/etc/FULLVERSION"
ACTIVE_LAYER_STATUS_PATH = "/run/modular-layer/active.json"
BUILD_PROFILE_PATH = "/etc/BUILD_PROFILE"
EXTENDED_CFG_PATH = "/home/lava/printer_data/config/extended/extended2.cfg"
PENDING_JSON_PATH = "/run/fork-upgrade/pending.json"
UPGRADE_BIN_PATH = "/userdata/firmware_upgrade.bin"
SYSTEM_UPGRADE_SCRIPT = "/home/lava/bin/systemUpgrade.sh"
EXTENDED_MODULE_BIN = "/usr/local/bin/extended-module"

VALID_CHANNELS = ("none", "auto", "stable", "testing", "rolling")
REPO_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
PROFILE_RE = re.compile(r"^[A-Za-z0-9-]+$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
MD5_RE = re.compile(r"^[0-9a-f]{32}$")


class UpgradeError(Exception):
    """Expected user-facing upgrade error."""


def remove_quiet(*paths: str) -> None:
    for path in paths:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def read_text_file(path: str, default: str = "") -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return default


def resolve_curl_bin() -> str:
    if os.path.isfile("/usr/local/bin/curl") and os.access("/usr/local/bin/curl", os.X_OK):
        return "/usr/local/bin/curl"
    return shutil.which("curl") or "curl"


# Keep in sync with `web/src/lib/firmware-releases.ts`.
SEMVER_RE = re.compile(
    r"([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([A-Za-z0-9._-]+))?(?:\+[A-Za-z0-9._-]+)?"
)
LEGACY_FORK_RE = re.compile(r"^2\.2\.0-(?:bloodf|forgeu1|paxx12)(?:[-._]|$)", re.IGNORECASE)
STABLE_RANK = 4
PRERELEASE_RANKS = {"rc": 3, "beta": 2, "alpha": 1}


def parse_semver_key(ver: str):
    """Sort key of a semantic version, or None. Any other suffix ranks below `alpha`."""
    if not isinstance(ver, str):
        return None
    stripped = re.sub(r"^[vV]", "", ver.strip())
    if LEGACY_FORK_RE.match(stripped):
        return None
    m = SEMVER_RE.fullmatch(stripped)
    if not m:
        return None
    core = tuple(int(part) for part in m.group(1, 2, 3))
    if not m.group(4):
        return (core, STABLE_RANK, ())
    # Numbers sort by value and before words.
    tokens = tuple(
        (0, int(token), "") if token.isdigit() else (1, 0, token)
        for token in re.findall(r"[0-9]+|[a-z]+", m.group(4).lower())
    )
    return (core, PRERELEASE_RANKS.get(tokens[0][2], 0) if tokens else 0, tokens)


def compare_versions(a: str, b: str):
    ka = parse_semver_key(a)
    kb = parse_semver_key(b)
    if ka is None or kb is None:
        return None
    if ka < kb:
        return -1
    if ka > kb:
        return 1
    return 0


def read_fork_upgrade_channel(cfg_path: str = EXTENDED_CFG_PATH) -> str:
    cfg = configparser.RawConfigParser(strict=False)
    if os.path.isfile(cfg_path):
        try:
            cfg.read(cfg_path, encoding="utf-8")
        except (configparser.Error, OSError, UnicodeDecodeError):
            return "auto"
    channel = cfg.get("components", "fork_upgrade", fallback="auto").strip().lower()
    if channel not in VALID_CHANNELS:
        raise UpgradeError(
            f"Invalid fork_upgrade channel '{channel}'; expected one of: "
            f"{', '.join(VALID_CHANNELS)}."
        )
    return channel


def resolve_effective_channel(channel: str, current_version: str) -> str:
    if channel == "auto":
        return "rolling" if "-develop-" in (current_version or "").lower() else "stable"
    return channel


def validate_github_url(url: str, allowed_hosts=("api.github.com", "github.com")) -> str:
    cleaned = (url or "").strip()
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or parsed.hostname not in allowed_hosts:
        raise UpgradeError(
            f"Refusing URL '{cleaned}': host must be HTTPS on {', '.join(allowed_hosts)}."
        )
    return cleaned


def parse_github_repo_url(source_url: str):
    cleaned = validate_github_url(source_url, allowed_hosts=("github.com",))
    parsed = urlparse(cleaned)
    rel_path = parsed.path.strip("/")
    if rel_path.endswith(".git"):
        rel_path = rel_path[:-4]
    parts = [p for p in rel_path.split("/") if p]
    if len(parts) != 2 or not all(REPO_SEGMENT_RE.match(p) for p in parts):
        raise UpgradeError(
            f"Invalid GitHub repository URL '{source_url}'; expected "
            "https://github.com/<owner>/<repo>."
        )
    return parts[0], parts[1]


def allowed_download_prefixes(owner: str, repo: str) -> tuple:
    prefixes = [f"https://github.com/{owner}/{repo}/releases/download/"]
    if (owner.lower(), repo.lower()) == ("bloodf", "snapmakeru1-extended-firmware"):
        prefixes.append("https://github.com/bloodf/ForgeU1/releases/download/")
    return tuple(prefixes)


def is_allowed_download_url(url: str, owner: str, repo: str) -> bool:
    for prefix in allowed_download_prefixes(owner, repo):
        if url.startswith(prefix):
            # Keep the tag and asset inside the repository even after URL normalization.
            parts = unquote(url[len(prefix):]).split("/")
            return len(parts) == 2 and all(
                part not in (".", "..") and re.fullmatch(r"[\w.+-]+", part) for part in parts
            )
    return False


def build_release_api_url(source_url: str, channel: str) -> str:
    owner, repo = parse_github_repo_url(source_url)
    if channel == "stable":
        url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    elif channel == "testing":
        url = f"https://api.github.com/repos/{owner}/{repo}/releases?per_page=10"
    elif channel == "rolling":
        url = f"https://api.github.com/repos/{owner}/{repo}/releases/tags/rolling"
    else:
        raise UpgradeError(f"Unsupported fork firmware upgrade channel '{channel}'.")
    return validate_github_url(url, allowed_hosts=("api.github.com",))


def select_release_for_channel(payload, effective_channel: str) -> dict:
    if effective_channel == "testing":
        if not isinstance(payload, list):
            raise UpgradeError("Unexpected JSON payload for testing releases list.")
        for item in payload:
            if not isinstance(item, dict) or item.get("draft"):
                continue
            if str(item.get("tag_name") or "").strip().lower() == "rolling":
                continue
            return item
        raise UpgradeError("No non-rolling release found on the testing channel.")
    if not isinstance(payload, dict):
        raise UpgradeError("Unexpected JSON payload from GitHub Releases API.")
    return payload


def match_release_asset(release: dict, profile: str) -> dict:
    clean_profile = (profile or "").strip()
    if not clean_profile or not PROFILE_RE.match(clean_profile):
        raise UpgradeError(f"Invalid build profile '{profile}'.")
    prefix = f"U1_{clean_profile}_"
    suffix = "_upgrade.bin"
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise UpgradeError("Release response does not contain an assets list.")

    matches = []
    for asset in assets:
        if not isinstance(asset, dict):
            continue
        name = str(asset.get("name") or "")
        if not (name.startswith(prefix) and name.endswith(suffix)):
            continue
        mid = name[len(prefix):-len(suffix)]
        if not mid:
            continue
        matches.append(asset)

    if not matches:
        tag = release.get("tag_name") or "unknown"
        raise UpgradeError(
            f"No '{prefix}*{suffix}' asset found in release '{tag}' for "
            f"build profile '{clean_profile}'."
        )
    if len(matches) > 1:
        names = ", ".join(str(a.get("name")) for a in matches)
        raise UpgradeError(
            f"Multiple matching assets found for profile '{clean_profile}': {names}."
        )

    asset = matches[0]
    validate_github_url(
        str(asset.get("browser_download_url") or ""),
        allowed_hosts=("github.com",),
    )
    return asset


def parse_checksums_table(body: str, asset_name: str) -> dict:
    """Parse exact row written by .github/scripts/append_checksums.js.

    Expected row format:
        | <file> | <md5> | <sha256> | <size> |
    """
    row_re = re.compile(
        r"^\|\s*"
        + re.escape(asset_name)
        + r"\s*\|\s*([0-9a-fA-F]{32})\s*\|\s*([0-9a-fA-F]{64})\s*\|\s*(\d+)\s*\|\s*$"
    )
    for raw_line in (body or "").splitlines():
        m = row_re.match(raw_line.strip())
        if m:
            return {
                "md5": m.group(1).lower(),
                "sha256": m.group(2).lower(),
                "size": int(m.group(3)),
            }
    raise UpgradeError(
        f"Checksum entry for '{asset_name}' not found in release notes."
    )


def extract_release_version(release: dict, asset_name: str, profile: str) -> str:
    # Only the rolling release, whose tag never changes, carries its version in the name.
    raw_tag = str(release.get("tag_name") or "").strip()
    if raw_tag and raw_tag.lower() != "rolling":
        ver = re.sub(r"^v", "", raw_tag, flags=re.IGNORECASE).strip()
        if ver:
            return ver
    raw_name = str(release.get("name") or "").strip()
    if raw_name and raw_name.lower() != "rolling":
        ver = re.sub(r"^(?:Rolling:\s*)?v", "", raw_name, flags=re.IGNORECASE).strip()
        if ver and ver.lower() != "rolling":
            return ver
    prefix = f"U1_{profile}_"
    suffix = "_upgrade.bin"
    if asset_name.startswith(prefix) and asset_name.endswith(suffix):
        return asset_name[len(prefix):-len(suffix)]
    raise UpgradeError("Unable to determine release version.")


def extract_release_notes(body: str) -> list:
    notice = []
    legacy = {"## new features and key changes": [], "## changes since last release": []}
    categorized = []
    fallback = []
    heading = ""
    continuing = False
    for raw in (body or "").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            heading = line.lower()
            continuing = False
        elif heading == "## notice":
            line = re.sub(r"^>\s*", "", line)
            if not line:
                continuing = False
                continue
            if re.match(r"^-\s+", line):
                notice.append(line[2:].strip())
            elif continuing:
                notice[-1] += " " + line
            else:
                notice.append(line)
            continuing = True
        elif re.match(r"^-\s+", line):
            item = line[2:].strip()
            if heading in legacy:
                legacy[heading].append(item)
            elif heading in ("## features", "## bug fixes", "## security & reliability", "## improvements"):
                categorized.append(item)
            elif heading != "## checksums":
                fallback.append(item)

    changes = legacy["## new features and key changes"] or legacy["## changes since last release"] or categorized
    # Fallback: collect top-level bullets outside the checksums section.
    return list(dict.fromkeys(notice + (changes or fallback)))


def curl_fetch_json(url: str):
    validate_github_url(url, allowed_hosts=("api.github.com",))
    proc = subprocess.run(
        [
            resolve_curl_bin(),
            "-L",
            "-f",
            "-sS",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--connect-timeout",
            "15",
            "--max-time",
            "60",
            "-H",
            "Accept: application/vnd.github+json",
            "-H",
            "User-Agent: forgeu1-firmware",
            url,
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or f"curl exited {proc.returncode}").strip()
        raise UpgradeError(f"Failed to query GitHub Releases API: {detail}")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise UpgradeError(f"Invalid JSON from GitHub Releases API: {exc}") from exc
    if not isinstance(data, (dict, list)):
        raise UpgradeError("Unexpected JSON payload from GitHub Releases API.")
    return data


def write_json_atomic(path: str, payload: dict) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    existed = os.path.isdir(parent)
    os.makedirs(parent, mode=0o700, exist_ok=True)
    if not existed or parent == "/run/fork-upgrade":
        os.chmod(parent, 0o700)
    fd, tmp_path = tempfile.mkstemp(prefix=".pending-", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp_path, path)
    except BaseException:
        remove_quiet(tmp_path)
        raise


def check_upgrade(
    source_url_path: str = SOURCE_URL_PATH,
    fullversion_path: str = FULLVERSION_PATH,
    build_profile_path: str = BUILD_PROFILE_PATH,
    cfg_path: str = EXTENDED_CFG_PATH,
    pending_path: str = PENDING_JSON_PATH,
    active_layer_path: str = ACTIVE_LAYER_STATUS_PATH,
    fetch_json=curl_fetch_json,
    out=sys.stdout,
) -> int:
    remove_quiet(pending_path, f"{pending_path}.tmp")

    channel = read_fork_upgrade_channel(cfg_path)
    if channel == "none":
        raise UpgradeError("Fork firmware upgrade channel is set to Disabled.")

    source_url = read_text_file(source_url_path)
    if not source_url:
        raise UpgradeError(f"Missing repository URL in {source_url_path}.")

    owner, repo = parse_github_repo_url(source_url)

    profile = read_text_file(build_profile_path, default="extended")
    current_version = read_text_file(fullversion_path, default="unknown")
    active_layer_version = ""
    try:
        with open(active_layer_path, "r", encoding="utf-8") as f:
            active_data = json.load(f)
        if isinstance(active_data, dict):
            active_layer_version = str(active_data.get("version") or "").strip()
    except (OSError, json.JSONDecodeError):
        active_layer_version = ""
    # `auto` follows the Base image, not a modular layer from another channel.
    effective_channel = resolve_effective_channel(channel, current_version)

    api_url = build_release_api_url(source_url, effective_channel)
    auto_note = " [auto]" if channel == "auto" else ""
    print(
        f"Checking GitHub Releases ({owner}/{repo}, {effective_channel} channel{auto_note}, "
        f"profile {profile})...",
        file=out,
    )
    if active_layer_version:
        print(f"Active modular layer: {active_layer_version} (Base: {current_version})", file=out)
    payload = fetch_json(api_url)
    release = select_release_for_channel(payload, effective_channel)

    asset = match_release_asset(release, profile)
    asset_name = str(asset["name"])
    download_url = validate_github_url(
        str(asset["browser_download_url"]),
        allowed_hosts=("github.com",),
    )
    if not is_allowed_download_url(download_url, owner, repo):
        raise UpgradeError(
            "Refusing download URL outside configured repository prefix "
            f"'{', '.join(allowed_download_prefixes(owner, repo))}'."
        )

    checksums = parse_checksums_table(release.get("body") or "", asset_name)
    api_size = asset.get("size")
    if isinstance(api_size, int) and api_size != checksums["size"]:
        raise UpgradeError(
            f"Asset size mismatch for '{asset_name}': GitHub API reports "
            f"{api_size} bytes, checksum table reports {checksums['size']} bytes."
        )

    version = extract_release_version(release, asset_name, profile)
    cmp_ver = compare_versions(version, current_version) if effective_channel != "rolling" else None
    if version == current_version or (cmp_ver is not None and cmp_ver <= 0):
        print(f"Already up to date ({current_version}).", file=out)
        return 0

    release_title = str(release.get("name") or release.get("tag_name") or version)
    notes = extract_release_notes(release.get("body") or "")

    print(file=out)
    print(f"Update available: {release_title}", file=out)
    print(f"Asset: {asset_name}", file=out)
    print(f"Version: {version} (current: {current_version})", file=out)
    print(f"Size: {checksums['size'] // (1024 * 1024)} MB ({checksums['size']} bytes)", file=out)
    print(f"SHA256: {checksums['sha256']}", file=out)
    if notes:
        print(file=out)
        print("Release notes:", file=out)
        for item in notes:
            print(f"  - {item}", file=out)
    print(file=out)
    print(
        'Use "Install Fork Firmware Upgrade" to download and install this update.',
        file=out,
    )

    pending = {
        "channel": effective_channel,
        "profile": profile,
        "name": release_title,
        "tag_name": str(release.get("tag_name") or ""),
        "version": version,
        "current_version": current_version,
        "asset_name": asset_name,
        "download_url": download_url,
        "sha256": checksums["sha256"],
        "md5": checksums["md5"],
        "size": checksums["size"],
    }
    write_json_atomic(pending_path, pending)
    return 0


def compute_sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_downloaded_file(path: str, expected_size: int, expected_sha256: str) -> None:
    actual_size = os.path.getsize(path)
    if actual_size != expected_size:
        raise UpgradeError(
            f"Downloaded file size ({actual_size} bytes) does not match "
            f"expected size ({expected_size} bytes)."
        )
    actual_sha256 = compute_sha256(path)
    if actual_sha256.lower() != expected_sha256.lower():
        raise UpgradeError(
            f"SHA256 mismatch:\n  expected: {expected_sha256}\n  actual:   {actual_sha256}"
        )


def curl_download_file(url: str, dest_path: str) -> int:
    validate_github_url(url, allowed_hosts=("github.com",))
    proc = subprocess.run(
        [
            resolve_curl_bin(),
            "-L",
            "-f",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--progress-bar",
            "--connect-timeout",
            "15",
            "--max-time",
            "900",
            url,
            "-o",
            dest_path,
        ]
    )
    return proc.returncode


def run_system_upgrade(bin_path: str, upgrade_script: str = SYSTEM_UPGRADE_SCRIPT, out=sys.stdout) -> int:
    out.flush()
    proc = subprocess.Popen(
        [upgrade_script, "upgrade", "all", bin_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in iter(proc.stdout.readline, ""):
        out.write(line)
        out.flush()
    return proc.wait()


def install_upgrade(
    source_url_path: str = SOURCE_URL_PATH,
    pending_path: str = PENDING_JSON_PATH,
    bin_path: str = UPGRADE_BIN_PATH,
    build_profile_path: str = BUILD_PROFILE_PATH,
    module_bin: str = EXTENDED_MODULE_BIN,
    download_fn=curl_download_file,
    upgrade_fn=run_system_upgrade,
    out=sys.stdout,
) -> int:
    source_url = read_text_file(source_url_path)
    if not source_url:
        raise UpgradeError(f"Missing firmware source URL in {source_url_path}.")
    owner, repo = parse_github_repo_url(source_url)

    try:
        with open(pending_path, "r", encoding="utf-8") as f:
            pending = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        raise UpgradeError(
            'No pending fork firmware upgrade. Run "Check for Fork Firmware Upgrade" first.'
        ) from exc

    if not isinstance(pending, dict):
        raise UpgradeError("Pending fork upgrade metadata is invalid.")

    current_profile = read_text_file(build_profile_path)
    pending_profile = str(pending.get("profile") or "").strip()
    if current_profile and pending_profile and pending_profile != current_profile:
        raise UpgradeError(
            f"Refusing upgrade for profile '{pending_profile}' on '{current_profile}' build."
        )

    download_url = validate_github_url(
        str(pending.get("download_url") or ""),
        allowed_hosts=("github.com",),
    )
    if not is_allowed_download_url(download_url, owner, repo):
        raise UpgradeError(
            "Refusing download URL outside configured repository prefix "
            f"'{', '.join(allowed_download_prefixes(owner, repo))}'."
        )
    expected_sha256 = str(pending.get("sha256") or "").strip().lower()
    if not SHA256_RE.match(expected_sha256):
        raise UpgradeError("Pending fork upgrade metadata has an invalid SHA256 digest.")

    expected_size = pending.get("size")
    if not isinstance(expected_size, int) or expected_size <= 0:
        raise UpgradeError("Pending fork upgrade metadata has an invalid file size.")

    tmp_file = f"{bin_path}.tmp"
    os.makedirs(os.path.dirname(os.path.abspath(bin_path)), exist_ok=True)
    remove_quiet(tmp_file)

    print(f"Downloading {pending.get('asset_name') or download_url}...", file=out)
    rc = download_fn(download_url, tmp_file)
    if rc != 0 or not os.path.isfile(tmp_file):
        remove_quiet(tmp_file)
        raise UpgradeError("Failed to download fork firmware upgrade file.")

    print("Verifying file size and SHA256 checksum...", file=out)
    try:
        verify_downloaded_file(tmp_file, expected_size, expected_sha256)
    except BaseException:
        remove_quiet(tmp_file)
        raise
    print("SHA256 verified.", file=out)

    os.replace(tmp_file, bin_path)
    remove_quiet(pending_path)

    print(
        f"Starting upgrade ({expected_size // (1024 * 1024)} MB)...",
        file=out,
    )
    try:
        rc = upgrade_fn(bin_path, out=out)
    except BaseException:
        remove_quiet(bin_path)
        raise
    if rc != 0:
        remove_quiet(bin_path)
    elif module_bin and os.path.isfile(module_bin) and os.access(module_bin, os.X_OK):
        subprocess.run([module_bin, "reset"], capture_output=True, text=True)
    return rc


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check and install fork firmware upgrades from GitHub Releases."
    )
    parser.add_argument("action", choices=("check", "install"))
    args = parser.parse_args(argv)

    try:
        if args.action == "check":
            return check_upgrade()
        return install_upgrade()
    except UpgradeError as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
