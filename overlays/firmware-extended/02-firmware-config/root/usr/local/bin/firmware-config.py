#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

import argparse
import configparser
import contextlib
import functools
import glob
import gzip
import importlib.util
import ipaddress
import json
import os
import pwd
import re
import runpy
import shutil
import signal
import socket
import stat
import subprocess
import tarfile
import threading
import time
import fcntl
import urllib.error
import urllib.request
import yaml
import zlib
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, unquote, urlencode, urlparse

def deep_merge(base, override):
    """Deep merge override into base, modifying base in place."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base

def load_functions_from_dir(functions_dir):
    """Load and deep merge all YAML files from a directory in sorted order."""
    config = {'links': {}, 'settings': {}, 'actions': {}, 'quick_actions': {}, 'status': {}, 'upgrade_url': {}, 'upgrade_upload': {}}

    if not os.path.isdir(functions_dir):
        log(f"Functions directory not found: {functions_dir}")
        return config

    yaml_files = sorted(glob.glob(os.path.join(functions_dir, '*.yaml')))
    yaml_files += sorted(glob.glob(os.path.join(functions_dir, '*.yml')))
    yaml_files = sorted(set(yaml_files))

    for yaml_file in yaml_files:
        try:
            with open(yaml_file, 'r') as f:
                data = yaml.safe_load(f)
                if data:
                    deep_merge(config, data)
            log(f"Loaded functions from: {os.path.basename(yaml_file)}")
        except Exception as e:
            log(f"Error loading {yaml_file}: {e}")

    return config

def log(msg):
    ts = time.strftime('%H:%M:%S')
    print(f"[{ts}] {msg}", flush=True)

def shell_to_cmd(shell, *args):
    cmd = ["/bin/bash", "-c", shell]
    if args:
        cmd.append("--")
        cmd.extend(args)
    return cmd

EXTENDED_CFG = os.environ.get("EXTENDED_CFG", "/home/lava/printer_data/config/extended/extended2.cfg")
# Not through `/home/lava/printer_data`, a symlink that `lava` can replace.
EXTENDED_DIR = os.environ.get("EXTENDED_DIR", "/oem/printer_data/config/extended")
# On the same filesystem as `EXTENDED_DIR`, in a folder that only root can change.
RESTORE_STAGING_DIR = os.environ.get("RESTORE_STAGING_DIR", "/oem/.firmware-config-restore")
MOONRAKER_URL = os.environ.get("MOONRAKER_URL", "http://127.0.0.1:7125")
MOONRAKER_TIMEOUT = 2
KLIPPY_SOCK_PATH = os.environ.get("KLIPPY_SOCK_PATH", "/home/lava/printer_data/comms/klippy.sock")
MOONRAKER_SOCK_PATH = os.environ.get("MOONRAKER_SOCK_PATH", "/home/lava/printer_data/comms/moonraker.sock")
HOSTNAME_PATH = os.environ.get("HOSTNAME_PATH", "/etc/hostname")
HTTPS_HOSTNAMES = "/oem/forgeu1-https/active/hostnames"
SYNCTHING_INIT = "/etc/init.d/S99syncthing"
ASSISTANT_SCRIPT = "/usr/local/share/forgeu1-assistant/inject.js"
DHCP_DOMAIN_DIR = os.environ.get("DHCP_DOMAIN_DIR", "/run/dhcp-domain")
FULLVERSION_PATH = os.environ.get("FULLVERSION_PATH", "/etc/FULLVERSION")
BASE_VERSION_PATH = os.environ.get("BASE_VERSION_PATH", "/etc/BASE_VERSION")
BUILD_PROFILE_PATH = os.environ.get("BUILD_PROFILE_PATH", "/etc/BUILD_PROFILE")
SOURCE_URL_PATH = os.environ.get("SOURCE_URL_PATH", "/etc/FIRMWARE_SOURCE_URL")
ACTIVE_LAYER_LINK = os.environ.get("ACTIVE_LAYER_LINK", "/oem/modules/extended/active")
ACTIVE_LAYER_STATUS_PATH = os.environ.get("ACTIVE_LAYER_STATUS_PATH", "/run/modular-layer/active.json")
PENDING_LAYER_PATH = os.environ.get("PENDING_LAYER_PATH", "/run/modular-upgrade/pending-layer.json")
EXTENDED_PKG_DIR = os.environ.get("EXTENDED_PKG_DIR", "/usr/local/share/extended-pkg")
EXTENDED_PKG_OVERRIDE_DIR = os.environ.get("EXTENDED_PKG_OVERRIDE_DIR", "/oem/modules/extended-pkg")
EXTENDED_PKG_APPS_DIR = os.environ.get("EXTENDED_PKG_APPS_DIR", "/oem/apps")
EXTENDED_PKG_BIN = os.environ.get("EXTENDED_PKG_BIN", "/usr/local/bin/extended-pkg")
BESPOK3D_PKG_BIN = os.environ.get("BESPOK3D_PKG_BIN", "/usr/local/bin/bespok3d-pkg")
AUTH_CFG_PATH = os.environ.get("AUTH_CFG_PATH", "/oem/printer_data/config/extended/moonraker/authorization.cfg")
GUI_LANGUAGE_HELPER = "/usr/local/share/gui-i18n/bin/gui-i18n.py"

PKG_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
PKG_KV_RE = re.compile(r'^(PKG_[A-Z0-9_]+)=(?:"([^"]*)"|\'([^\']*)\'|([^\s#]*))')

COMPANION_PLUGINS = (
    {
        "id": "u1control",
        "title": "U1 Control",
        "category": "orcaslicer",
        "repo": "https://github.com/bloodf/u1control",
        "summary": "OrcaSlicer 2.5+ plugin for toolhead mapping, live cameras, RFID profiles, Spoolman sync, file manager, and ForgeU1 settings.",
        "doc_slug": "plugins",
    },
    {
        "id": "spooler",
        "title": "Spooler",
        "category": "orcaslicer",
        "repo": "https://github.com/bloodf/spooler",
        "summary": "Spoolman inventory for OrcaSlicer with auto-synced filament profiles and live printer slots.",
        "doc_slug": "plugins",
    },
    {
        "id": "orca_print_calculator",
        "title": "Orca Print Calculator",
        "category": "orcaslicer",
        "repo": "https://github.com/bloodf/orca_print_calculator",
        "summary": "Price every build plate with Spoolman filament cost, energy, labor, fees, batch pricing, and quotes.",
        "doc_slug": "plugins",
    },
    {
        "id": "embedder",
        "title": "Embedder",
        "category": "orcaslicer",
        "repo": "https://github.com/bloodf/embedder",
        "summary": "Create magnet and NFC pockets with automatic print pauses in OrcaSlicer 2.5+.",
        "doc_slug": "plugins",
    },
    {
        "id": "orca_organizer",
        "title": "Orca Organizer",
        "category": "orcaslicer",
        "repo": "https://github.com/bloodf/orca_organizer",
        "summary": "Arrange build plates by real part geometry so concave models interlock tightly.",
        "doc_slug": "plugins",
    },
    {
        "id": "spoolancer",
        "title": "Spoolancer",
        "category": "companion",
        "repo": "https://github.com/bloodf/spoolancer",
        "summary": "Open-source ESP32-S3 filament scale with NFC, local web inventory, optional Spoolman, and printable CAD.",
        "doc_slug": "plugins",
    },
    {
        "id": "peekforge",
        "title": "PeekForge",
        "category": "companion",
        "repo": "https://github.com/bloodf/peekforge",
        "summary": "macOS Quick Look for 3D printing and CAD files (STL, multi-color 3MF, STEP, IGES, GLB, OBJ) and Markdown.",
        "doc_slug": "plugins",
    },
)

def _read_json_file(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default

def _parse_pkg_metadata(path):
    meta = {}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                m = PKG_KV_RE.match(line.strip())
                if m:
                    val = m.group(2) if m.group(2) is not None else (
                        m.group(3) if m.group(3) is not None else (m.group(4) or "")
                    )
                    meta[m.group(1)] = val
    except OSError:
        pass
    return meta

def _list_managed_apps():
    apps = []
    if not os.path.isdir(EXTENDED_PKG_DIR):
        return apps
    for name in sorted(os.listdir(EXTENDED_PKG_DIR)):
        if name.startswith(".") or not PKG_NAME_RE.match(name):
            continue
        manifest = os.path.join(EXTENDED_PKG_DIR, name)
        if not os.path.isfile(manifest):
            continue
        meta = _parse_pkg_metadata(manifest)
        pinned = meta.get("PKG_VERSION", "")
        override = os.path.join(EXTENDED_PKG_OVERRIDE_DIR, f"{name}.override")
        if os.path.isfile(override) and not os.path.islink(override):
            # The installer rejects malformed overrides and older versions.
            try:
                result = subprocess.run(
                    [EXTENDED_PKG_BIN, name, "pinned_version"],
                    env=dict(os.environ, PKG_SHARE_DIR=EXTENDED_PKG_DIR, PKG_OVERRIDE_DIR=EXTENDED_PKG_OVERRIDE_DIR),
                    capture_output=True, text=True, check=True, timeout=2,
                )
                pinned = result.stdout.strip() or pinned
            except (OSError, subprocess.SubprocessError) as e:
                log(f"Cannot resolve pinned version for {name}: {e}")
        prefix = meta.get("PKG_PREFIX") or name
        app_dir = meta.get("PKG_APP_DIR") or os.path.join(EXTENDED_PKG_APPS_DIR, name)
        if EXTENDED_PKG_APPS_DIR != "/oem/apps" and app_dir.startswith("/oem/apps/"):
            app_dir = os.path.join(EXTENDED_PKG_APPS_DIR, app_dir[len("/oem/apps/"):])
        latest = os.path.join(app_dir, "latest")
        installed_version = None
        installed = False
        if os.path.islink(latest):
            try:
                target = os.path.basename(os.readlink(latest).rstrip("/"))
                if os.path.exists(latest):
                    installed = True
                    if target.startswith(prefix + "-"):
                        installed_version = target[len(prefix) + 1:]
                    else:
                        installed_version = target
            except OSError:
                pass
        elif os.path.isdir(latest):
            installed = True
        needs_upgrade = bool(installed and pinned and installed_version and installed_version != pinned)
        apps.append({
            "id": name,
            "label": meta.get("PKG_LABEL") or name,
            "pinned_version": pinned or None,
            "installed_version": installed_version,
            "installed": installed,
            "needs_upgrade": needs_upgrade,
            "can_clean": os.path.isdir(app_dir),
        })
    return apps

def _bespok3d_status():
    if not os.path.isfile(BESPOK3D_PKG_BIN) or not os.access(BESPOK3D_PKG_BIN, os.X_OK):
        return {
            "available": False,
            "enabled": False,
            "last_refreshed": None,
            "updates_available": 0,
            "installed": [],
            "catalog": [],
        }
    try:
        res = subprocess.run(
            [BESPOK3D_PKG_BIN, "status", "--json"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            if isinstance(data, dict):
                return data
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as e:
        log(f"bespok3d-pkg status failed: {e}")
    return {
        "available": True,
        "enabled": _read_extended_value("components", "bespok3d_plugins", "true").lower() != "false",
        "last_refreshed": None,
        "updates_available": 0,
        "installed": [],
        "catalog": [],
    }

def _read_text(path, default=""):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return default

def _read_extended_value(section, key, default=""):
    cfg = configparser.RawConfigParser(strict=False)
    try:
        cfg.read(EXTENDED_CFG, encoding="utf-8")
    except (configparser.Error, OSError, UnicodeDecodeError):
        return default
    return cfg.get(section, key, fallback=default).strip()

def _active_layer_version():
    try:
        target = os.readlink(ACTIVE_LAYER_LINK)
    except OSError:
        return None
    name = os.path.basename(target.rstrip("/"))
    if name.startswith("layer-"):
        name = name[6:]
    return name or None

def web_flag(key):
    """Read a `[web]` setting of `extended2.cfg` that is on unless it is set to `false`."""
    cfg = configparser.RawConfigParser(strict=False)
    try:
        cfg.read(EXTENDED_CFG, encoding="utf-8")
    except (configparser.Error, OSError, UnicodeDecodeError) as e:
        log(f"Cannot read {EXTENDED_CFG}, using the default for {key}: {e}")
        return True
    return cfg.get("web", key, fallback="true").strip().lower() != "false"

def unix_socket_request(path, method, params=None):
    """Send one request to the API socket of Klipper or Moonraker. Returns its result, or None."""
    request = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    deadline = time.monotonic() + MOONRAKER_TIMEOUT
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.settimeout(MOONRAKER_TIMEOUT)
            sock.connect(path)
            sock.sendall(json.dumps(request).encode() + b"\x03")
            buf = b""
            # Moonraker sends notifications on the same socket, so wait for the matching id.
            while time.monotonic() < deadline:
                data = sock.recv(4096)
                if not data:
                    break
                *messages, buf = (buf + data).split(b"\x03")
                for message in messages:
                    response = json.loads(message)
                    if response.get("id") == 1:
                        return response.get("result")
    except (OSError, ValueError, AttributeError) as e:
        log(f"No answer from {path}: {e}")
    return None

def klippy_print_state():
    """The print state from Klipper itself, or None if it does not answer. Needs no login."""
    result = unix_socket_request(KLIPPY_SOCK_PATH, "objects/query", {"objects": {"print_stats": ["state"]}})
    if not isinstance(result, dict):
        return None
    try:
        return str(result["status"]["print_stats"]["state"])
    except (KeyError, TypeError):
        return None

# Returned as the print state when Moonraker answers but refuses to tell it.
PRINT_STATE_LOCKED = "unknown (auth required)"

def printer_hostnames():
    """Names that this printer goes by, without `.local`."""
    names = {_read_text(HOSTNAME_PATH), _read_extended_value("network", "hostname")}
    alias = _read_extended_value("network", "mdns_hostname_alias")
    if alias.lower() not in ("true", "false", "1", "0", "yes", "no", "on", "off"):
        names.add(alias)
    names = {name.lower() for name in names if name}
    domains = " ".join(_read_text(path) for path in glob.glob(os.path.join(DHCP_DOMAIN_DIR, "*"))).lower().split()
    return names | {f"{name}.{domain.strip('.')}" for name in names for domain in domains}

def is_local_host(netloc):
    """Whether a `Host` header names this printer.

    A page can point its own domain at the address of the printer, which makes its requests
    same-origin. It cannot do that with an IP address, a local-only name or the printer's name.
    """
    try:
        host = (urlparse(f"//{netloc}").hostname or "").rstrip(".")
    except ValueError:
        return False
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass
    if host == "localhost" or host.endswith((".local", ".lan", ".ts.net")) or host in printer_hostnames():
        return True
    # Only the exact DNS names of the active certificate. Never expand them with DHCP suffixes.
    return bool(host) and any(host == name.strip().lower().rstrip(".")
                              for name in _read_text(HTTPS_HOSTNAMES).splitlines())

ACTIONS_CGROUP = os.path.join(os.environ.get("CGROUP_ROOT", "/sys/fs/cgroup"), "ext", "actions")

def outside_service_cgroup(cmd):
    """Wrap a command to run in `ext/actions`, without the 96M limit that `S99firmware-config` sets.

    A shell joins the cgroup, because `preexec_fn` is not safe in a threaded server.
    """
    if not os.path.isdir(os.path.dirname(ACTIONS_CGROUP)):
        return cmd
    try:
        os.makedirs(ACTIONS_CGROUP, exist_ok=True)
        with open(os.path.join(ACTIONS_CGROUP, "memory.max"), "w") as f:
            f.write("max")
    except OSError as e:
        log(f"Cannot set up {ACTIONS_CGROUP}: {e}")
        return cmd
    join = '{ echo $$ > "$0/cgroup.procs"; } 2>/dev/null; exec "$@"'
    return ["/bin/sh", "-c", join, ACTIONS_CGROUP, *cmd]

@functools.lru_cache(maxsize=1)
def load_gui_languages(path):
    spec = importlib.util.spec_from_file_location("gui_i18n", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

MIB = 1024 * 1024
RESTORE_MAX_UPLOAD = 10 * MIB
RESTORE_MAX_TOTAL = 10 * MIB
RESTORE_MAX_FILE = 2 * MIB
RESTORE_MAX_MEMBERS = 500
# Room for the headers and padding of every member.
RESTORE_MAX_TAR = RESTORE_MAX_TOTAL + 2 * MIB

def unpack_config_backup(archive, workdir):
    """Check and unpack an uploaded backup. Returns the new config folder, or raises ValueError."""
    tar_path = os.path.join(workdir, "upload.tar")
    root = os.path.join(workdir, "config")
    os.mkdir(root)
    try:
        # `tarfile` reads some headers into memory whole, so limit the unpacked size before it sees them.
        with gzip.open(archive, "rb") as src, open(tar_path, "wb") as dst:
            while chunk := src.read(64 * 1024):
                if dst.tell() + len(chunk) > RESTORE_MAX_TAR:
                    raise ValueError("Archive is larger than 10 MB when unpacked")
                dst.write(chunk)

        with tarfile.open(tar_path, "r:") as tar:
            total = 0
            for count, member in enumerate(tar, 1):
                parts = member.name.split("/")
                if count > RESTORE_MAX_MEMBERS:
                    raise ValueError(f"Archive has more than {RESTORE_MAX_MEMBERS} entries")
                if member.name.startswith("/") or ".." in parts:
                    raise ValueError(f"Unsafe path in archive: {member.name}")
                if not (member.isreg() or member.isdir()):
                    raise ValueError(f"Archive may only contain files and folders: {member.name}")
                if member.size > RESTORE_MAX_FILE:
                    raise ValueError(f"File is larger than 2 MB: {member.name}")
                total += member.size
                if total > RESTORE_MAX_TOTAL:
                    raise ValueError("Archive is larger than 10 MB when unpacked")

                # Written by hand, not with `extract`: no links, owners or special modes.
                target = os.path.join(root, *(part for part in parts if part not in ("", ".")))
                if member.isdir():
                    os.makedirs(target, exist_ok=True)
                    continue
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with tar.extractfile(member) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                if member.mode & 0o100:
                    os.chmod(target, 0o755)
    except (tarfile.TarError, gzip.BadGzipFile, zlib.error, EOFError) as e:
        raise ValueError(f"Not a valid .tar.gz archive: {e}") from e
    except (FileExistsError, IsADirectoryError, NotADirectoryError) as e:
        raise ValueError("Archive uses the same name for a file and a folder") from e

    # The export has everything in `extended/`. Accept the bare content too.
    nested = os.path.join(root, "extended")
    if not os.path.exists(os.path.join(root, "extended2.cfg")) and os.path.isdir(nested):
        root = nested
    if not os.path.isfile(os.path.join(root, "extended2.cfg")):
        raise ValueError("Archive does not contain extended2.cfg")
    return root

@contextlib.contextmanager
def restore_staging():
    """Yields a new private folder for a restore, and removes it afterwards."""
    path = RESTORE_STAGING_DIR
    if os.path.lexists(path):
        # Left behind by a restore that was interrupted.
        st = os.lstat(path)
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid():
            raise OSError(f"{path} is not a folder of this service")
        shutil.rmtree(path)
    os.mkdir(path, 0o700)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)

def chown_to_lava(root):
    for folder, folders, files in os.walk(root):
        for name in folders + files:
            if os.path.islink(os.path.join(folder, name)):
                raise ValueError(f"Unexpected symlink in the restored config: {name}")
    if os.geteuid() != 0:
        return
    try:
        user = pwd.getpwnam("lava")
    except KeyError:
        log("No lava user, keeping the owner of the restored config")
        return
    for folder, _, files in os.walk(root):
        for path in (folder, *(os.path.join(folder, name) for name in files)):
            os.lchown(path, user.pw_uid, user.pw_gid)

def replace_config_dir(new_dir, config_dir):
    """Move `new_dir` to `config_dir`. Returns the path that the old config was moved to, if any."""
    parent, name = os.path.split(config_dir)
    printer_data, config = os.path.split(parent)
    # `lava` can swap these folders at any time, so work in the open folder and follow no symlinks.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    data_fd = os.open(printer_data, flags)
    try:
        fd = os.open(config, flags, dir_fd=data_fd)
    finally:
        os.close(data_fd)

    def mode(entry):
        try:
            return os.stat(entry, dir_fd=fd, follow_symlinks=False).st_mode
        except FileNotFoundError:
            return None

    try:
        backup = None
        current = mode(name)
        if current is not None:
            if not stat.S_ISDIR(current):
                raise OSError(f"{config_dir} is a symlink or not a folder")
            number = 1
            while mode(f"{name}.backup.{number}") is not None:
                number += 1
            backup = f"{name}.backup.{number}"
            os.rename(name, backup, src_dir_fd=fd, dst_dir_fd=fd)
        try:
            os.rename(new_dir, name, dst_dir_fd=fd)
        except OSError:
            if backup:
                os.rename(backup, name, src_dir_fd=fd, dst_dir_fd=fd)
            raise
    finally:
        os.close(fd)
    return backup and os.path.join(parent, backup)

# Limit concurrent page-load helpers to keep the service within its memory budget.
READ_WORKERS = 2
READ_TIMEOUT = 5

_SAFE_PATH_RE = r"[A-Za-z0-9_./:+-]+"
_EXT_CFG_BIN = "/usr/local/bin/extended-config.py"
_WEB_THEME_BIN = "/usr/local/share/firmware-config/bin/web-theme"
_AI_CTL_BIN = "/usr/local/share/firmware-config/bin/ai-detection-ctl"
_RFID_MAPPING_BIN = "/usr/local/bin/rfid_reader_mapping.py"
_SECTION_HEADER_RE_CACHE = {}

_TEST_SINGLE_RE = re.compile(rf"^test\s+-([efdxLs])\s+({_SAFE_PATH_RE})$")
_TEST_FILE_AND_NOT_RE = re.compile(
    rf"^test\s+-f\s+({_SAFE_PATH_RE})\s+-a\s+!\s+-f\s+({_SAFE_PATH_RE})$"
)
_EXT_GET = (
    rf"{_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)"
    r"""\s+(''|""|[A-Za-z0-9_.:/-]+)(?:\s+2>/dev/null)?"""
)
_BRACKET_PATH_RE = re.compile(rf"\[\s+(!\s+)?-([efdxLs])\s+({_SAFE_PATH_RE})\s+\]")
_BRACKET_EXT_GET_RE = re.compile(rf'\[\s+"\$\({_EXT_GET}\)"\s+(=|!=)\s+"([^"$`\\]*)"\s+\]')
_CAT_RE = re.compile(rf'cat\s+({_SAFE_PATH_RE})(?:\s+2>/dev/null\s+\|\|\s+echo\s+([A-Za-z0-9_-]+))?')
_EXT_GET_OPENRFID_RE = re.compile(rf"{_EXT_GET}\s*\|\s*grep\s+-qE\s+'\^openrfid\(-generic\)\?\$'")
_SED_CASE_RE = re.compile(
    rf"""VALUE=\$\(sed -n 's/\^([a-z0-9_]+): \*\\\(\[0-9\.\]\*\\\)\.\*/\\1/p' ({_SAFE_PATH_RE}) 2>/dev/null\)\n"""
    r"""case "\$VALUE" in\n((?:\s*[0-9.]+\) echo "[^"$`\\]*" ;;\n)+)\s*\*\) echo "([^"$`\\]*)" ;;\nesac"""
)
_SED_CASE_ITEM_RE = re.compile(r'([0-9.]+)\) echo "([^"]*)"')

# Parts of the `if ...; elif ...; else ...; fi` scripts that `_parse_if_chain` understands.
_CHAIN_SET_RE = re.compile(rf"([A-Z_]+)=({_SAFE_PATH_RE})")
_CHAIN_SET_EXT_RE = re.compile(rf"([A-Z_]+)=\$\({_EXT_GET}\)")
_CHAIN_IF_RE = re.compile(r"(if|elif)\s+(.+);\s+then")
_CHAIN_ECHO_RE = re.compile(r'echo\s+"([^"$`\\]*)"')
_CHAIN_PATH = rf'(?:"\$([A-Z_]+)({_SAFE_PATH_RE})?"|({_SAFE_PATH_RE}))'
_CHAIN_TEST_RE = re.compile(rf"(?:test\s+-([ef])\s+{_CHAIN_PATH}|\[\s+(!\s+)?-([ef])\s+{_CHAIN_PATH}\s+\])")
_CHAIN_GREP_RE = re.compile(
    rf"grep -q '\^([A-Za-z0-9_:# ]*)(\[\[:space:\]\]\*)?([A-Za-z0-9]*)' {_CHAIN_PATH} 2>/dev/null"
)
_CHAIN_HAS_RE = re.compile(rf'{_EXT_CFG_BIN}\s+has\s+{_CHAIN_PATH}\s+"([A-Za-z0-9_./ -]+)"\s+&>/dev/null')
_CHAIN_VAR_RE = re.compile(r'\[\s+(?:-z\s+"\$([A-Z_]+)"|"\$([A-Z_]+)"\s+=\s+"([^"$`\\]*)")\s+\]')
_TEST_N_EXT_GET_RE = re.compile(
    rf'^test\s+-n\s+"\$\({_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)(?:\s+(?!2>/dev/null)(\'\'|""|[^\s")]+))?(?:\s+2>/dev/null)?\)"$'
)
_TEST_CMP_EXT_GET_RE = re.compile(
    rf'^test\s+"\$\({_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)(?:\s+(?!2>/dev/null)([^\s")]+))?(?:\s+2>/dev/null)?\)"\s*(=|!=)\s*"([^"]*)"$'
)
_BASH_TEST_ECHO_RE = re.compile(
    rf'^test\s+-([fe])\s+({_SAFE_PATH_RE})\s*&&\s*echo\s+"([^"$`\\]*)"\s*\|\|\s*echo\s+"([^"$`\\]*)"$'
)
_BASH_EXT_GET_ONLY_RE = re.compile(
    rf"^{_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)(?:\s+(?!2>/dev/null)([^\s]+))?(?:\s+2>/dev/null)?$"
)
_BASH_EXT_GET_IF_RE = re.compile(
    rf'^([A-Za-z_][A-Za-z0-9_]*)=\$\({_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)(?:\s+(?!2>/dev/null)([^\s")]+))?(?:\s+2>/dev/null)?\)\s*\n'
    rf'\s*if\s+\[\s*"\$\1"\s*=\s*"([^"]*)"\s*\];\s*then\s+echo\s+"([^"$`\\]*)";\s*else\s+echo\s+"([^"$`\\]*)";\s*fi$'
)
_BASH_EXT_GET_NONEMPTY_RE = re.compile(
    rf'^([A-Za-z_][A-Za-z0-9_]*)=\$\({_EXT_CFG_BIN}\s+get\s+({_SAFE_PATH_RE})\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.-]+)(?:\s+(?!2>/dev/null)(\'\'|""|[^\s")]+))?(?:\s+2>/dev/null)?\)\s*\n'
    rf'\s*\[\s*-n\s+"\$\1"\s*\]\s*&&\s*echo\s+"([^"$`\\]*)"\s*\|\|\s*echo\s+"([^"$`\\]*)"$'
)

_AI_DEFAULTS = {
    "main_enable": True,
    "noodle": True,
    "clean_bed": True,
    "wraphead": False,
}


class _IniCache:
    """Thread-safe INI cache keyed by realpath, mtime_ns, size, and inode."""

    def __init__(self):
        self._lock = threading.Lock()
        self._entries = {}

    def clear(self):
        with self._lock:
            self._entries.clear()

    def get_config(self, path):
        real = os.path.realpath(path)
        st = os.stat(real)
        sig = (st.st_mtime_ns, st.st_size, st.st_ino)
        with self._lock:
            cached = self._entries.get(real)
            if cached is not None and cached[0] == sig:
                return cached[1]
        cfg = configparser.RawConfigParser(strict=False)
        # `cfg.read()` would skip a file that it cannot open, and the empty result would be cached.
        with open(real, "r", encoding="utf-8") as f:
            cfg.read_file(f)
        with self._lock:
            self._entries[real] = (sig, cfg)
        return cfg


_ini_cache = _IniCache()


def _unquote_default(raw):
    if raw is None:
        return None
    if raw in ("''", '""'):
        return ""
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in ("'", '"'):
        return raw[1:-1]
    return raw


def _fast_ext_get(cfg_file, section, key, default=None):
    try:
        cfg = _ini_cache.get_config(cfg_file)
    except (configparser.Error, OSError, UnicodeDecodeError):
        if default is None:
            return 1, ""
        return 0, default.strip()
    if default is None:
        if not cfg.has_section(section) or not cfg.has_option(section, key):
            return 1, ""
    return 0, cfg.get(section, key, fallback=default).strip()


def _fast_ext_has(cfg_file, section):
    if not os.path.exists(cfg_file):
        return 1, ""
    sec_re = _SECTION_HEADER_RE_CACHE.get(section)
    if sec_re is None:
        sec_re = re.compile(rf"^\s*\[\s*{re.escape(section)}\s*\]\s*([#;].*)?$")
        _SECTION_HEADER_RE_CACHE[section] = sec_re
    try:
        with open(cfg_file, "r", encoding="utf-8", errors="surrogateescape") as f:
            if any(sec_re.match(line) for line in f):
                return 0, "yes"
    except OSError:
        return 1, ""
    return 1, "no"


def _fast_path_test(flag, path):
    if flag == "e":
        return os.path.exists(path)
    if flag == "f":
        return os.path.isfile(path)
    if flag == "d":
        return os.path.isdir(path)
    if flag == "x":
        return os.access(path, os.X_OK)
    if flag == "L":
        return os.path.islink(path)
    if flag == "s":
        try:
            return os.path.getsize(path) > 0
        except OSError:
            return False
    return False


def _fast_web_theme_get():
    cfg_path = os.environ.get("WEB_THEME_CFG", "/home/lava/printer_data/config/extended/extended2.cfg")
    rc, raw = _fast_ext_get(cfg_path, "web", "theme", "u1-dark")
    val = raw.lower() if rc == 0 else "u1-dark"
    return 0, val if val in ("u1-dark", "u1-light", "stock") else "u1-dark"


def _fast_ai_detection_get(key):
    if key not in _AI_DEFAULTS:
        return None
    path = os.environ.get("U1_DEFECT_JSON", "/home/lava/printer_data/config/snapmaker/defect_detection.json")
    default = _AI_DEFAULTS[key]
    value = default
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            if key == "main_enable":
                value = bool(data.get("main_enable", default))
            else:
                section = data.get(key)
                if isinstance(section, dict):
                    value = bool(section.get("enable", default))
    except (OSError, ValueError):
        value = default
    return 0, "enabled" if value else "disabled"


def _bracket_term(term):
    """Function that evaluates one `[ ... ]` test, or None if it is not a known one."""
    m = _BRACKET_PATH_RE.fullmatch(term)
    if m:
        return lambda: _fast_path_test(m.group(2), m.group(3)) != bool(m.group(1))
    m = _BRACKET_EXT_GET_RE.fullmatch(term)
    if m:
        cfg_file, section, key, default, operator, expected = m.groups()
        return lambda: (
            _fast_ext_get(cfg_file, section, key, _unquote_default(default))[1] == expected
        ) == (operator == "=")
    return None


def _fast_bracket_list(text):
    """Evaluate `[ ... ] && [ ... ]` or `[ ... ] || [ ... ]`."""
    combine, separator = (any, "||") if "||" in text else (all, "&&")
    terms = [_bracket_term(term.strip()) for term in text.split(separator)]
    if None in terms:
        return None
    return (0, "") if combine(term() for term in terms) else (1, "")


def _read_lines(path):
    """Lines of a file as `grep` and `sed` see them, or none if it cannot be read."""
    try:
        with open(path, encoding="utf-8", newline="\n") as f:
            return f.read().split("\n")
    except OSError:
        return []


def _chain_condition(text):
    """Function that evaluates one condition of an `if` chain with the shell variables, or None."""
    def path(variables, name, suffix, literal):
        return variables[name] + (suffix or "") if name else literal

    m = _CHAIN_TEST_RE.fullmatch(text)
    if m:
        g = m.groups()
        flag, where, negate = (g[0], g[1:4], False) if g[0] else (g[5], g[6:9], bool(g[4]))
        return lambda v: _fast_path_test(flag, path(v, *where)) != negate
    m = _CHAIN_GREP_RE.fullmatch(text)
    if m:
        # The `C` locale meaning of `[:space:]`.
        pattern = re.compile(
            re.escape(m.group(1)) + (r"[ \t\r\f\v]*" if m.group(2) else "") + re.escape(m.group(3))
        )
        return lambda v: any(pattern.match(line) for line in _read_lines(path(v, *m.groups()[3:6])))
    m = _CHAIN_HAS_RE.fullmatch(text)
    if m:
        return lambda v: _fast_ext_has(path(v, *m.groups()[:3]), m.group(4))[0] == 0
    m = _CHAIN_VAR_RE.fullmatch(text)
    if m:
        name, expected = (m.group(1), "") if m.group(1) else (m.group(2), m.group(3))
        return lambda v: v[name] == expected
    return None


@functools.lru_cache(maxsize=128)
def _parse_if_chain(script):
    """Parse variables and an `if` chain where every branch only echoes a constant.

    Returns ([(name, function)], [(condition, text)]), or None if any line is something else.
    """
    lines = [line.strip() for line in script.splitlines() if line.strip()]
    variables, branches = [], []
    while lines:
        m = _CHAIN_SET_RE.fullmatch(lines[0])
        if m:
            variables.append((m.group(1), lambda value=m.group(2): value))
        else:
            m = _CHAIN_SET_EXT_RE.fullmatch(lines[0])
            if not m:
                break
            args = (*m.groups()[1:4], _unquote_default(m.group(5)))
            variables.append((m.group(1), lambda args=args: _fast_ext_get(*args)[1]))
        lines.pop(0)

    if len(lines) < 5 or len(lines) % 2 == 0 or lines[-3] != "else" or lines[-1] != "fi":
        return None
    for i in range(0, len(lines) - 1, 2):
        echo = _CHAIN_ECHO_RE.fullmatch(lines[i + 1])
        if not echo:
            return None
        if i == len(lines) - 3:
            condition = lambda _variables: True
        else:
            m = _CHAIN_IF_RE.fullmatch(lines[i])
            if not m or (m.group(1) == "if") != (i == 0):
                return None
            condition = _chain_condition(m.group(2))
        if condition is None:
            return None
        branches.append((condition, echo.group(1)))
    return variables, branches


def _fast_script(script):
    """Evaluate the read-only scripts of settings that only look at files and `extended2.cfg`."""
    try:
        chain = _parse_if_chain(script)
        if chain:
            variables = {name: read() for name, read in chain[0]}
            return 0, next(text for condition, text in chain[1] if condition(variables)).strip()
        m = _SED_CASE_RE.fullmatch(script)
        if m:
            key, path, cases, default = m.groups()
            line_re = re.compile(rf"{key}: *([0-9.]*)")
            found = [hit.group(1) for hit in map(line_re.match, _read_lines(path)) if hit]
            value = "\n".join(found).rstrip("\n")
            return 0, dict(reversed(_SED_CASE_ITEM_RE.findall(cases))).get(value, default).strip()
    except (KeyError, UnicodeDecodeError):
        # An unset variable, or bytes that `grep` and `sed` treat in their own way.
        pass
    return None


@functools.lru_cache(maxsize=1)
def _load_rfid_mapping(path, _mtime_ns):
    return runpy.run_path(path, run_name="rfid_reader_mapping")


def _fast_rfid_mapping(command):
    """Run a read command of `rfid_reader_mapping.py` in this process, with its own code."""
    try:
        module = _load_rfid_mapping(_RFID_MAPPING_BIN, os.stat(_RFID_MAPPING_BIN).st_mtime_ns)
        mapping, rfid_mode, external_mode = module["read_settings"]()
    except Exception as e:
        log(f"Cannot run {_RFID_MAPPING_BIN} in this process: {e}")
        return None
    if command == "mapping":
        return 0, ",".join(str(value) for value in mapping)
    if command == "external":
        return 0, external_mode
    return (0 if rfid_mode == "external" else 1), ""


def _try_fast_read_cmd(cmd):
    """Evaluate common read-only commands in-process; return None to fall back to subprocess."""
    if isinstance(cmd, (list, tuple)):
        if len(cmd) in (5, 6) and cmd[0] == _EXT_CFG_BIN and cmd[1] == "get":
            default = cmd[5] if len(cmd) == 6 else None
            return _fast_ext_get(cmd[2], cmd[3], cmd[4], default)
        if len(cmd) == 4 and cmd[0] == _EXT_CFG_BIN and cmd[1] == "has":
            return _fast_ext_has(cmd[2], cmd[3])
        if len(cmd) == 2 and cmd[0] == _WEB_THEME_BIN and cmd[1] == "get":
            return _fast_web_theme_get()
        if len(cmd) == 3 and cmd[0] == _AI_CTL_BIN and cmd[1] == "get":
            return _fast_ai_detection_get(cmd[2])
        if len(cmd) == 2 and cmd[0] == _RFID_MAPPING_BIN and cmd[1] in ("mapping", "external"):
            return _fast_rfid_mapping(cmd[1])
        if len(cmd) == 3 and cmd[0] == "bash" and cmd[1] == "-c" and isinstance(cmd[2], str):
            script = cmd[2].strip()
            m = _BASH_TEST_ECHO_RE.match(script)
            if m:
                ok = _fast_path_test(m.group(1), m.group(2))
                return 0, m.group(3) if ok else m.group(4)
            m = _BASH_EXT_GET_ONLY_RE.match(script)
            if m:
                rc, val = _fast_ext_get(m.group(1), m.group(2), m.group(3), _unquote_default(m.group(4)))
                return rc, val
            m = _BASH_EXT_GET_IF_RE.match(script)
            if m:
                _, val = _fast_ext_get(m.group(2), m.group(3), m.group(4), _unquote_default(m.group(5)))
                return 0, m.group(7) if val == m.group(6) else m.group(8)
            m = _BASH_EXT_GET_NONEMPTY_RE.match(script)
            if m:
                _, val = _fast_ext_get(m.group(2), m.group(3), m.group(4), _unquote_default(m.group(5)))
                return 0, m.group(6) if val else m.group(7)
            return _fast_script(script)
        return None

    if isinstance(cmd, str):
        text = cmd.strip()
        m = _TEST_SINGLE_RE.match(text)
        if m:
            return (0, "") if _fast_path_test(m.group(1), m.group(2)) else (1, "")
        m = _TEST_FILE_AND_NOT_RE.match(text)
        if m:
            ok = os.path.isfile(m.group(1)) and not os.path.isfile(m.group(2))
            return (0, "") if ok else (1, "")
        if text.startswith("["):
            return _fast_bracket_list(text)
        if text == f"{_RFID_MAPPING_BIN} is-external":
            return _fast_rfid_mapping("is-external")
        m = _CAT_RE.fullmatch(text)
        if m:
            try:
                with open(m.group(1), encoding="utf-8", errors="replace") as f:
                    return 0, f.read().strip()
            except OSError:
                return (0, m.group(2)) if m.group(2) else (1, "")
        m = _EXT_GET_OPENRFID_RE.fullmatch(text)
        if m:
            _, val = _fast_ext_get(*m.groups()[:3], _unquote_default(m.group(4)))
            return (0, "") if val in ("openrfid", "openrfid-generic") else (1, "")
        m = _TEST_N_EXT_GET_RE.match(text)
        if m:
            _, val = _fast_ext_get(m.group(1), m.group(2), m.group(3), _unquote_default(m.group(4)))
            return (0, "") if val else (1, "")
        m = _TEST_CMP_EXT_GET_RE.match(text)
        if m:
            _, val = _fast_ext_get(m.group(1), m.group(2), m.group(3), _unquote_default(m.group(4)))
            ok = (val == m.group(6)) if m.group(5) == "=" else (val != m.group(6))
            return (0, "") if ok else (1, "")
    return None


def run_read_cmd(cmd):
    """Run a command and return (exit code, stripped stdout), or None if it failed to run or timed out."""
    fast = _try_fast_read_cmd(cmd)
    if fast is not None:
        return fast
    try:
        with subprocess.Popen(
            cmd, shell=isinstance(cmd, str), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, errors="replace", start_new_session=True
        ) as process:
            try:
                stdout, _ = process.communicate(timeout=READ_TIMEOUT)
            except Exception:
                # Killing only the shell leaves its children holding the worker.
                os.killpg(process.pid, signal.SIGKILL)
                raise
        return process.returncode, stdout.strip()
    except Exception:
        return None

def condition_values(operand):
    """An `is`/`not` operand as config text: YAML booleans are true/false."""
    return [str(v).lower() if isinstance(v, bool) else str(v)
            for v in (operand if isinstance(operand, list) else [operand])]

def validate_condition(cond):
    """Raise ValueError unless `cond` and every condition nested in it is valid."""
    def scalar(v):
        return isinstance(v, (int, float)) or (isinstance(v, str) and "\x00" not in v)

    def text(v):
        return isinstance(v, str) and v.strip() != "" and "\x00" not in v

    def config_path(v):
        return text(v) and os.path.isabs(v) and ".." not in v.split("/")

    if text(cond):
        return
    if isinstance(cond, dict):
        keys = set(cond)
        for form in ("any", "all"):
            if keys == {form} and isinstance(cond[form], list) and cond[form]:
                for child in cond[form]:
                    validate_condition(child)
                return
        config = cond.get("config")
        compare = [k for k in ("is", "not") if k in cond]
        if (keys <= {"config", "default", "is", "not", "file"}
                and isinstance(config, list) and len(config) == 2
                and all(map(text, config)) and len(compare) == 1
                and scalar(cond.get("default", "")) and config_path(cond.get("file", EXTENDED_CFG))):
            operand = cond[compare[0]]
            values = operand if isinstance(operand, list) else [operand]
            if values and all(map(scalar, values)):
                return
    raise ValueError(f"invalid condition: {cond!r}")

def evaluate_condition(cond):
    """Evaluate a condition that passed validate_condition(). Raises when it
    cannot be evaluated; a command that exits non-zero is just False."""
    if isinstance(cond, str):
        result = run_read_cmd(cond)
        if result is None:
            raise ValueError(f"command failed to run or timed out: {cond}")
        return result[0] == 0
    if "any" in cond:
        return any(evaluate_condition(c) for c in cond["any"])
    if "all" in cond:
        return all(evaluate_condition(c) for c in cond["all"])
    value = condition_values(cond.get("default", ""))[0].strip()
    try:
        value = _ini_cache.get_config(cond.get("file", EXTENDED_CFG)).get(*cond["config"], fallback=value).strip()
    except FileNotFoundError:
        pass
    if "is" in cond:
        return value in condition_values(cond["is"])
    return value not in condition_values(cond["not"])

def is_visible(entry_id, entry):
    """Whether an entry's `if` passes. Without one it is always shown; one
    that is invalid or fails to evaluate hides it."""
    try:
        # Ignoring a key of the old syntax would show an entry that it was meant to hide.
        old_keys = {"if_cmd", "if_config", "condition"} & set(entry)
        if old_keys:
            raise ValueError(f"use `if` instead of {', '.join(sorted(old_keys))}")
        if "if" not in entry:
            return True
        cond = entry["if"]
        if isinstance(cond, list):
            cond = {"all": cond}
        validate_condition(cond)
        return evaluate_condition(cond)
    except Exception as e:
        log(f"Hiding {entry_id}, condition failed: {e}")
        return False

class ReadPool:
    """Run read commands on a few workers. Requests share identical commands that haven't finished yet."""

    def __init__(self, workers):
        self._executor = ThreadPoolExecutor(max_workers=workers)
        self._lock = threading.Lock()
        self._inflight = {}

    def submit(self, cmd):
        return self._submit(repr(cmd), run_read_cmd, cmd)

    def submit_visible(self, entry_id, entry):
        """Evaluate a whole condition on one worker, so its commands count towards the limit."""
        return self._submit(("if", entry_id, repr(entry.get("if"))), is_visible, entry_id, entry)

    def _submit(self, key, read, *args):
        with self._lock:
            future = self._inflight.get(key)
            if future is not None:
                return future
            future = self._inflight[key] = self._executor.submit(read, *args)
        # Outside the lock: runs right away if the command has already finished.
        future.add_done_callback(lambda done: self._forget(key, done))
        return future

    def _forget(self, key, future):
        with self._lock:
            if self._inflight.get(key) is future:
                del self._inflight[key]

    def invalidate(self):
        """Stop later requests from sharing commands that started before a change."""
        _ini_cache.clear()
        with self._lock:
            self._inflight.clear()

def exclusive(handler):
    """Refuse a request with a 409 while another change is running."""
    @functools.wraps(handler)
    def wrapper(self, *args):
        if not self.operation_lock.acquire(blocking=False):
            self._reject(409, "Another operation is already in progress")
            return
        try:
            response = handler(self, *args)
        finally:
            self.operation_lock.release()
        # A client may start its next change as soon as it receives the JSON reply.
        if response is not None:
            self._send_json_status(*response)
    return wrapper

class DevDocsCache:
    """In-memory docs bundle builder for local development when --docs-root is supplied."""

    def __init__(self, docs_root):
        self.docs_root = os.path.abspath(docs_root)
        self.bundler_path = os.path.join(self.docs_root, "scripts", "build_docs_bundle.py")
        self._lock = threading.Lock()
        self._mtime_sig = None
        self._files = {}

    def _source_signature(self):
        sig = []
        for sub in ("docs", os.path.join("docs", "design")):
            folder = os.path.join(self.docs_root, sub)
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                if not name.endswith(".md"):
                    continue
                full = os.path.join(folder, name)
                try:
                    st = os.stat(full)
                    sig.append((full, st.st_mtime_ns, st.st_size))
                except OSError:
                    pass
        try:
            st = os.stat(self.bundler_path)
            sig.append((self.bundler_path, st.st_mtime_ns, st.st_size))
        except OSError:
            pass
        return tuple(sig)

    def get(self, name):
        with self._lock:
            sig = self._source_signature()
            if sig != self._mtime_sig or name not in self._files:
                spec = importlib.util.spec_from_file_location("u1_build_docs_bundle", self.bundler_path)
                if spec is None or spec.loader is None:
                    raise RuntimeError(f"Cannot load docs bundler: {self.bundler_path}")
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                primary, reference, _stats = mod.build_bundles(self.docs_root)
                self._files = {
                    "/docs-bundle.json": primary,
                    "/docs-reference.json": reference,
                }
                self._mtime_sig = sig
            return self._files[name]


class FirmwareConfigHandler(SimpleHTTPRequestHandler):
    html_dir = None
    docs_cache = None
    read_pool = ReadPool(READ_WORKERS)
    operation_lock = threading.Lock()
    client_disconnected = False
    functions = {'settings': {}, 'links': {}, 'actions': {}, 'quick_actions': {}, 'status': {}, 'upgrade_url': {}, 'upgrade_upload': {}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=self.html_dir, **kwargs)

    def log_message(self, _format, *_args):
        pass

    def _handle_dev_docs(self, path):
        if self.docs_cache is None or path not in ("/docs-bundle.json", "/docs-reference.json"):
            return False
        static_path = os.path.join(self.html_dir, path.lstrip("/")) if self.html_dir else ""
        if static_path and os.path.isfile(static_path):
            return False
        try:
            payload = self.docs_cache.get(path)
        except Exception as e:
            log(f"Dev docs generation error for {path}: {e}")
            self.send_error(500, f"Documentation bundle error: {e}")
            return True
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)
        return True

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/enabled":
            # `S99modular-confirm` checks this, so it must stay fast and must not need a login.
            self.send_json({"enabled": True})
        elif path.startswith("/api/") and not is_local_host(self.headers.get("Host", "")):
            self._reject(403, "Unknown host name refused. Open this page with the IP address or name of the printer.")
        elif path == "/api/status":
            self.handle_status()
        elif path == "/api/capabilities":
            self.handle_capabilities()
        elif path == "/api/settings":
            self.handle_get_settings()
        elif path == "/api/gui-language":
            self.handle_gui_language_request()
        elif path == "/api/links":
            self.handle_get_links()
        elif path == "/api/quick-actions":
            self.handle_get_actions('quick_actions')
        elif path == "/api/actions":
            self.handle_get_actions('actions')
        elif path == "/api/updates/overview":
            self.handle_updates_overview()
        elif self._handle_dev_docs(path):
            return
        else:
            super().do_GET()

    def _content_length(self):
        try:
            return max(0, int(self.headers.get("Content-Length", 0)))
        except ValueError:
            return 0

    def send_error(self, code, message=None, explain=None):
        """Send plain text that the page shows as it is, with the `ERROR:` of a failed stream."""
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        # No Content-Length: the response ends when the handler is done and its lock is free.
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(f"ERROR: {message or self.responses[code][0]}\n".encode("utf-8", "replace"))

    def _reject(self, code, message, body_read=False):
        """Refuse a request, after reading the input that is left."""
        log(f"Rejected {self.path} ({code}): {message}")
        # Closing with unread input resets the connection, and the client may not get the response.
        remaining = 0 if body_read else self._content_length()
        while remaining > 0:
            chunk = self.rfile.read(min(64 * 1024, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
        self.send_error(code, message)

    def _check_same_origin(self):
        """Whether the request may come from this page. Clients other than browsers send neither header."""
        if self.headers.get("Sec-Fetch-Site", "none").lower() not in ("same-origin", "none"):
            return False
        origin = self.headers.get("Origin")
        if origin is None:
            return True
        host = self.headers.get("Host", "").lower()
        try:
            same_host = urlparse(origin).netloc.lower() == host
        except ValueError:
            return False
        return same_host and is_local_host(host)

    def _moonraker_auth_context(self):
        """Extract Authorization (header or moonraker_token cookie), X-Api-Key, and ?token=."""
        headers = {}
        auth_header = self.headers.get("Authorization", "").strip()
        if not auth_header:
            for part in self.headers.get("Cookie", "").split(";"):
                name, sep, cookie_val = part.partition("=")
                if sep and name.strip() == "moonraker_token" and cookie_val.strip():
                    token = unquote(cookie_val.strip())
                    if token:
                        auth_header = f"Bearer {token}"
                    break
        if auth_header:
            headers["Authorization"] = auth_header
        api_key = self.headers.get("X-Api-Key", "").strip()
        if api_key:
            headers["X-Api-Key"] = api_key
        query_token = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
        return headers, query_token

    @staticmethod
    def _moonraker_print_state(headers, query_token=""):
        """Ask Moonraker for the print state. Returns (state or None, whether it wants a login)."""
        url = f"{MOONRAKER_URL}/printer/objects/query?print_stats"
        if query_token:
            url += "&" + urlencode({"token": query_token})
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=MOONRAKER_TIMEOUT) as response:
                return json.load(response)["result"]["status"]["print_stats"]["state"], False
        except urllib.error.HTTPError as e:
            e.close()
            log(f"Cannot read the print state from Moonraker: {e}")
            return None, e.code == 401
        except Exception as e:
            log(f"Cannot read the print state from Moonraker: {e}")
            return None, False

    def _print_state(self):
        """The print state, None if nothing answers, or PRINT_STATE_LOCKED if Moonraker refuses it."""
        # With Web Authentication on, Moonraker wants the login of the user even from localhost.
        headers, query_token = self._moonraker_auth_context()
        # A `?token=` works once, and nginx has already used it to check this request.
        if query_token:
            state = klippy_print_state()
            if state is not None:
                return state
        state, denied = self._moonraker_print_state(headers, query_token)
        if denied and not query_token:
            state = klippy_print_state()
        if not denied or state is not None:
            return state
        # Moonraker trusts its own socket.
        api_key = unix_socket_request(MOONRAKER_SOCK_PATH, "access.get_api_key")
        if isinstance(api_key, str) and api_key.strip():
            state, denied = self._moonraker_print_state({"X-Api-Key": api_key.strip()})
            if not denied:
                return state
        return PRINT_STATE_LOCKED

    def _is_print_protected(self):
        """Return the print state if a print is active and protected, otherwise None."""
        if not web_flag("protect_active_print"):
            return None
        state = self._print_state()
        if state is None:
            # Klipper or Moonraker is down. Settings must keep working to repair that.
            log("Print state unknown, not blocking")
        return state if state in ("printing", "paused", PRINT_STATE_LOCKED) else None

    def _refuse_while_printing(self, body_read=False):
        """Send a 409 and return True if a protected print is active."""
        state = self._is_print_protected()
        if not state:
            return False
        self._reject(409, f"Refused while a print is active ({state}). "
                          'Disable "Protect Active Prints" in Web settings to override.', body_read)
        return True

    def _refuse_unavailable(self, entry_id, config, body_read=False):
        # A mounted layer or a driver change can invalidate an open panel.
        if is_visible(entry_id, config):
            return False
        self._reject(409, "This option is unavailable in the current configuration.", body_read)
        return True

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/gui-language":
            self.handle_gui_language_request()
            return
        if not self._check_same_origin():
            self._reject(403, "Cross-origin request refused")
            return
        if parsed.path == "/api/upgrade/url":
            self.handle_upgrade_url()
        elif parsed.path == "/api/config/restore":
            self.handle_config_restore()
        elif parsed.path == "/api/upgrade/upload":
            self.handle_upgrade_upload()
        elif parsed.path.startswith("/api/apps/"):
            parts = parsed.path[10:].split("/")
            if len(parts) == 2:
                self.handle_managed_app(parts[0], parts[1])
            else:
                self._send_json_status(404, {"ok": False, "error": "Invalid managed app path"})
        elif parsed.path.startswith("/api/bespok3d/"):
            action = parsed.path[14:].strip("/")
            self.handle_bespok3d(action)
        elif parsed.path.startswith("/api/settings/"):
            path_parts = parsed.path[14:].split('/')
            if len(path_parts) == 2:
                option = path_parts[0]
                value = path_parts[1]
                self.handle_update_setting(option, value)
            else:
                self.send_error(404, "Invalid settings path")
        elif parsed.path.startswith("/api/action/"):
            path_parts = parsed.path[12:].split('/')
            action = path_parts[0] if path_parts else None
            is_download = len(path_parts) > 1 and path_parts[1] == 'download'

            if not action:
                self.send_error(404, "Action not specified")
            elif is_download:
                self.handle_action_download(action)
            else:
                self.handle_action(action)
        else:
            self.send_error(404, "Not Found")

    def _start_text_stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

    def _write_stream_chunk(self, data):
        # The command goes on without the client. Stopping to read its output would kill it.
        if self.client_disconnected:
            return
        if isinstance(data, str):
            data = data.encode("utf-8")
        try:
            self.wfile.write(data)
            self.wfile.flush()
        except OSError as e:
            log(f"Client disconnected from {self.path}: {e}")
            self.client_disconnected = True

    def _finish_text_stream(self):
        pass

    @staticmethod
    def _drain(process):
        """Read the rest of the output. Closing the pipe would kill the command with SIGPIPE."""
        with process.stdout:
            for _line in process.stdout:
                pass
        process.wait()

    def _stream_command(self, cmd, stop_token=None, env=None):
        self.read_pool.invalidate()
        process = subprocess.Popen(
            outside_service_cgroup(cmd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            bufsize=1,
            env=env,
            start_new_session=True
        )
        draining = False
        try:
            for line in iter(process.stdout.readline, ""):
                self._write_stream_chunk(line)
                if stop_token and stop_token in line:
                    # `systemUpgrade.sh` still has to reach its forced reset.
                    threading.Thread(target=self._drain, args=(process,), daemon=True).start()
                    draining = True
                    return 0, True
            process.wait()
            return process.returncode, False
        finally:
            if not draining:
                try:
                    process.stdout.close()
                except Exception:
                    pass
            self.read_pool.invalidate()

    @exclusive
    def handle_action(self, action):
        try:
            cfg = self._get_action_config(action)
            if not cfg:
                self.send_error(400, f"Unknown action: {action}")
                return

            if self._refuse_unavailable(action, cfg):
                return
            if cfg.get("block_while_printing") and self._refuse_while_printing():
                return

            log(f"Action: {action}")

            if cfg.get("background"):
                self._start_text_stream()
                self._write_stream_chunk(f"=== {action} ===\n")
                self._write_stream_chunk(f"{cfg['message']}\n")
                subprocess.Popen(outside_service_cgroup(cfg["cmd"]), start_new_session=True)
                self.read_pool.invalidate()
                self._write_stream_chunk(f"\nSUCCESS: Completed successfully\n")
                self._finish_text_stream()
            else:
                self._start_text_stream()
                self._write_stream_chunk(f"=== {cfg.get('label', action)} ===\n")
                self._write_stream_chunk(f"{cfg['message']}\n")
                self._write_stream_chunk(f"\n")
                exit_code, stopped = self._stream_command(cfg["cmd"], stop_token=cfg.get("stop_token"))
                if exit_code == 0 or stopped:
                    self._write_stream_chunk(f"\nSUCCESS: Completed successfully (exit code: 0)\n")
                else:
                    self._write_stream_chunk(f"\nERROR: Failed with exit code: {exit_code}\n")
                self._finish_text_stream()
        except Exception as e:
            log(f"Action error: {e}")
            self.send_error(500, str(e))

    def handle_action_download(self, action):
        try:
            cfg = self._get_action_config(action)
            if not cfg:
                self.send_error(400, f"Unknown action: {action}")
                return

            if self._refuse_unavailable(action, cfg):
                return
            download_file = cfg.get("download_file")

            if not download_file:
                self.send_error(404, f"Action {action} does not provide a download file")
                return

            if not os.path.exists(download_file):
                self.send_error(404, f"Download file not found: {download_file}")
                return

            filename = os.path.basename(download_file)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()

            with open(download_file, "rb") as f:
                chunk_size = 64 * 1024
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
        except Exception as e:
            log(f"Action error: {e}")
            self.send_error(500, str(e))

    def send_json(self, data):
        response = json.dumps(data, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(response))
        self.end_headers()
        self.wfile.write(response)

    def _submit_reads(self, entries, cmds=lambda _entry: []):
        """Return read futures for each (id, entry), or None if its condition failed."""
        def submit(entry):
            return [self.read_pool.submit(cmd) if cmd else None for cmd in cmds(entry)]

        reads = [None] * len(entries)
        pending = []
        for i, (entry_id, entry) in enumerate(entries):
            if isinstance(entry, dict) and "if" in entry:
                pending.append((i, self.read_pool.submit_visible(entry_id, entry)))
            elif is_visible(entry_id, entry):
                reads[i] = submit(entry)
        for i, visible in pending:
            if visible.result():
                reads[i] = submit(entries[i][1])
        return reads

    def _read_result(self, future, default=None):
        result = future.result() if future else None
        return result[1] if result and result[0] == 0 else default

    def handle_status(self):
        try:
            status_config = self.functions.get('status', {})
            result = {}
            reads = self._submit_reads(
                list(status_config.items()), lambda cfg: [item.get('cmd') for item in cfg.get('items', [])]
            )

            for (section_key, section_cfg), values in zip(status_config.items(), reads):
                if values is None:
                    continue

                section_items = []
                has_value = False
                for item, future in zip(section_cfg.get('items', []), values):
                    value = self._read_result(future)
                    if value:
                        has_value = True
                    section_items.append({
                        'label': item.get('label', ''),
                        'value': value
                    })

                if 'if' in section_cfg and not has_value:
                    continue

                result[section_key] = {
                    'title': section_cfg.get('title', section_key),
                    'hidden': section_cfg.get('hidden', False),
                    'items': section_items
                }

            self.send_json(result)
        except Exception as e:
            log(f"Status error: {e}")
            self.send_error(500, str(e))

    def _get_setting_config(self, setting_key):
        settings = self.functions.get('settings', {})
        for group_key, group_cfg in settings.items():
            items = group_cfg.get('items', {})
            if setting_key in items:
                return items[setting_key]
        return None

    def handle_capabilities(self):
        internal_driver = _read_extended_value("camera", "internal", "paxx12").lower()
        usb_driver = _read_extended_value("camera", "usb", "none").lower()
        screen_gui = _read_extended_value("components", "gui", "snapmaker").lower()
        remote_screen_view_only = (
            _read_extended_value("web", "remote_screen_view_only", "false").lower() == "true"
        )
        # Moonraker loads SpoolLink only with a host, see `10-spoollink.sh`.
        spoollink_enabled = bool(_read_extended_value("spoolman", "host"))
        internal_enabled = internal_driver in ("paxx12", "snapmaker", "paxx12-ai")
        internal_paxx = internal_driver in ("paxx12", "paxx12-ai")
        cameras = [
            {
                "id": "internal",
                "path": "/webcam/",
                "driver": internal_driver,
                "h264": internal_paxx,
                "mjpeg": internal_enabled,
                "webrtc": internal_paxx,
                "snapshot": internal_enabled,
                "controls_api": "/webcam/api/controls",
                "enabled": internal_enabled,
            }
        ]
        if usb_driver == "paxx12":
            cameras.append({
                "id": "usb",
                "path": "/webcam2/",
                "driver": usb_driver,
                "h264": True,
                "mjpeg": True,
                "webrtc": True,
                "snapshot": True,
                "controls_api": "/webcam2/api/controls",
                "enabled": True,
            })
        payload = {
            "api_version": 1,
            "brand": "ForgeU1",
            "fork": "bloodf",
            "codename": "bloodf",
            "version": _read_text(FULLVERSION_PATH, "unknown"),
            "base_version": _read_text(BASE_VERSION_PATH, "unknown"),
            "active_layer": _active_layer_version(),
            "profile": _read_text(BUILD_PROFILE_PATH, "extended"),
            "source_url": _read_text(
                SOURCE_URL_PATH,
                "https://github.com/bloodf/ForgeU1",
            ),
            "auth_mode": "force_logins" if os.path.exists(AUTH_CFG_PATH) else "none",
            "screen_gui": screen_gui,
            "ai_assistant": (os.path.isfile(ASSISTANT_SCRIPT) and
                             _read_extended_value("components", "ai_assistant", "false").lower() == "true"),
            "remote_screen_view_only": remote_screen_view_only,
            "block_while_printing_complete": True,
            "features": [
                "modular_updates",
                "offline_docs",
                "u1_web_theme",
                "x_api_key_auth",
                *(["spoollink_status", "spoollink_assign"] if spoollink_enabled else []),
                "purifier_exhaust_status",
                "rfid_api",
                "print_schedule",
                "calibration_api",
                "u1_health",
                "camera_controls",
                "chamber_soak",
                "pause_at_layer",
                "quiet_mode",
                "night_mode_schedule",
                "ai_detection",
                "print_preflight",
                "quick_reprint",
                "remote_screen_view_only",
                *(["bespok3d_plugins"] if os.path.isfile(BESPOK3D_PKG_BIN) else []),
            ],
            "endpoints": {
                **({
                    "spoollink_status": "/server/spoollink/status",
                    "spoollink_assign": "/server/spoollink/assign",
                } if spoollink_enabled else {}),
                "rfid_api": "/server/rfid",
                "print_schedule": "/server/print_schedule",
                "calibration": "/server/calibration/summary",
                "u1_health": "/server/u1_health",
                "ai_detection": "/server/ai_detection/status",
                "print_preflight": "/server/print_preflight",
                "print_preflight_last_job": "/server/print_preflight/last_job",
                "print_preflight_reprint": "/server/print_preflight/reprint",
                "night_mode_status": "/server/night_mode/status",
                "night_mode_config": "/server/night_mode/config",
                "night_mode_toggle": "/server/night_mode/toggle",
                "remote_screen_mode": "/screen/mode",
                "camera_controls": "/server/camera_controls",
            },
            "cameras": cameras,
        }
        self.send_json(payload)

    def _send_json_status(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self, max_bytes=16384):
        length = self._content_length()
        if length == 0:
            return {}
        if length > max_bytes:
            raise ValueError("Request body too large")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON object expected")
        return data

    def handle_gui_language_request(self):
        # The printer exposes this localhost backend through nginx's Moonraker auth_request.
        if (
            not ipaddress.ip_address(self.client_address[0]).is_loopback
            or not self._check_same_origin()
            or not is_local_host(self.headers.get("Host", ""))
        ):
            self._reject(403, "Cross-origin request refused", body_read=self._content_length() > 64 * 1024)
            return
        config = self.functions.get("gui_language_upload")
        if not config or not os.path.isfile(GUI_LANGUAGE_HELPER):
            self._send_json_status(404, {"available": False})
            return
        helper = load_gui_languages(GUI_LANGUAGE_HELPER)
        languages = helper.Languages(config=EXTENDED_CFG)
        if self.command == "GET":
            try:
                self.send_json({"available": True, **languages.status()})
            except helper.LanguageError as exc:
                self._send_json_status(500, {"error": exc.key})
            except (OSError, subprocess.SubprocessError) as exc:
                log(f"Cannot read touchscreen languages: {exc}")
                self._send_json_status(500, {"error": "backendError"})
            return

        length = self._content_length()
        if length > helper.MAX_REQUEST_BYTES:
            self._send_json_status(413, {"error": "fileTooLarge"})
            return
        if not length or self.headers.get_content_type() != "application/json":
            self._send_json_status(400, {"error": "invalidJson"})
            return
        self.handle_gui_language_change(helper, languages, config, length)

    @exclusive
    def handle_gui_language_change(self, helper, languages, config, length):
        try:
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("Incomplete request")
            data = helper.parse_json(raw.decode("utf-8"))
            action = data.get("action") if isinstance(data, dict) else None
            if action not in ("upload", "select", "delete"):
                raise ValueError("Unknown action")
        except (ValueError, RecursionError):
            return 400, {"error": "invalidJson"}

        if action != "upload" and config.get(action, {}).get("block_while_printing") is not True:
            return 500, {"error": "backendError"}
        if action != "upload" and self._refuse_while_printing(body_read=True):
            return

        def restart():
            cmd = [os.path.join(os.path.dirname(GUI_LANGUAGE_HELPER), "gui-restart.sh")]
            subprocess.run(outside_service_cgroup(cmd), check=True, timeout=55, start_new_session=True)

        try:
            if action == "upload":
                languages.upload(data.get("uiName"), data.get("ui"), data.get("errorsName"), data.get("errors"))
            elif action == "select":
                languages.select(data.get("code"), restart)
            else:
                languages.delete(data.get("code"), restart)
            self.read_pool.invalidate()
            return 200, {"available": True, **languages.status()}
        except helper.LanguageError as exc:
            code = {"notFound": 404, "activeUpload": 409, "restartFailed": 500}.get(exc.key, 400)
            log(f"Touchscreen language {action} rejected: {exc.key}")
            return code, {"error": exc.key, "detail": exc.detail[:200]}
        except (OSError, subprocess.SubprocessError) as exc:
            log(f"Touchscreen language {action} failed: {exc}")
            return 500, {"error": "backendError"}

    def handle_updates_overview(self):
        active_status = _read_json_file(ACTIVE_LAYER_STATUS_PATH)
        pending_layer = _read_json_file(PENDING_LAYER_PATH)
        payload = {
            "firmware": {
                "base_version": _read_text(BASE_VERSION_PATH, "unknown"),
                "build_version": _read_text(FULLVERSION_PATH, "unknown"),
                "full_version": _read_text(FULLVERSION_PATH, "unknown"),
                "profile": _read_text(BUILD_PROFILE_PATH, "extended"),
                "source_url": _read_text(SOURCE_URL_PATH, "https://github.com/bloodf/ForgeU1"),
                "upgrade_channel": _read_extended_value("components", "fork_upgrade", "auto"),
                "modular_enabled": _read_extended_value("components", "modular_updates", "true").lower() != "false",
                "active_layer": _active_layer_version(),
                "active_layer_info": active_status if isinstance(active_status, dict) else None,
                "pending_layer": pending_layer if isinstance(pending_layer, dict) else None,
                "can_rollback": os.path.islink(ACTIVE_LAYER_LINK),
            },
            "managed_apps": _list_managed_apps(),
            "bespok3d": _bespok3d_status(),
            "companion_plugins": list(COMPANION_PLUGINS),
        }
        self.send_json(payload)

    @exclusive
    def handle_managed_app(self, pkg_name, action):
        if action not in ("download", "upgrade", "clean"):
            return 400, {"ok": False, "error": f"Unsupported action: {action}"}
        if not PKG_NAME_RE.match(pkg_name) or not os.path.isfile(os.path.join(EXTENDED_PKG_DIR, pkg_name)):
            return 404, {"ok": False, "error": f"Unknown package: {pkg_name}"}
        cmd = [EXTENDED_PKG_BIN, pkg_name, action]
        if pkg_name == "syncthing":
            # Serialize package changes with start/stop under the service lock.
            cmd = [SYNCTHING_INIT, {"download": "install", "upgrade": "upgrade", "clean": "remove"}[action]]
            if not os.path.isfile(SYNCTHING_INIT) or not os.access(SYNCTHING_INIT, os.X_OK):
                return 503, {"ok": False, "error": "Syncthing service is not available"}
        if not os.path.isfile(EXTENDED_PKG_BIN) or not os.access(EXTENDED_PKG_BIN, os.X_OK):
            return 503, {"ok": False, "error": "extended-pkg is not available"}
        state = self._is_print_protected()
        if state:
            return 409, {
                "ok": False,
                "error": f"Refused while a print is active ({state}).",
            }
        self.read_pool.invalidate()
        try:
            res = subprocess.run(
                outside_service_cgroup(cmd),
                capture_output=True,
                text=True,
                errors="replace",
                timeout=600,
            )
            output = ((res.stdout or "") + (res.stderr or "")).strip()
            return 200 if res.returncode == 0 else 500, {
                "ok": res.returncode == 0,
                "package": pkg_name,
                "action": action,
                "returncode": res.returncode,
                "output": output,
            }
        except subprocess.SubprocessError as e:
            return 500, {"ok": False, "error": str(e)}
        finally:
            self.read_pool.invalidate()

    @exclusive
    def handle_bespok3d(self, action):
        if action not in ("refresh", "install", "uninstall", "update", "service"):
            return 404, {"ok": False, "error": f"Unknown bespok3d action: {action}"}
        if not os.path.isfile(BESPOK3D_PKG_BIN) or not os.access(BESPOK3D_PKG_BIN, os.X_OK):
            return 503, {"ok": False, "error": "bespok3d-pkg is not available"}
        try:
            body = self._read_json_body()
        except (ValueError, json.JSONDecodeError) as e:
            return 400, {"ok": False, "error": str(e)}

        if action in ("install", "uninstall", "update"):
            state = self._is_print_protected()
            if state:
                return 409, {
                    "ok": False,
                    "error": f"Refused while a print is active ({state}).",
                }

        if action == "refresh":
            cmd = [BESPOK3D_PKG_BIN, "refresh"]
        elif action == "install":
            target = str(body.get("target") or body.get("name") or "").strip()
            if not target:
                return 400, {"ok": False, "error": "Missing plugin name or URL"}
            if target.startswith("https://"):
                parsed = urlparse(target)
                if parsed.scheme != "https" or not parsed.netloc or any(c.isspace() for c in target):
                    return 400, {"ok": False, "error": "Invalid HTTPS URL"}
                cmd = [BESPOK3D_PKG_BIN, "install", target, "--force-url"]
            elif PKG_NAME_RE.match(target):
                cmd = [BESPOK3D_PKG_BIN, "install", target]
            else:
                return 400, {"ok": False, "error": "Invalid plugin name"}
        elif action == "uninstall":
            name = str(body.get("name") or "").strip()
            if not PKG_NAME_RE.match(name):
                return 400, {"ok": False, "error": "Invalid plugin name"}
            cmd = [BESPOK3D_PKG_BIN, "uninstall", name]
            if body.get("purge_data"):
                cmd.append("--purge-data")
        elif action == "update":
            if body.get("all"):
                cmd = [BESPOK3D_PKG_BIN, "update", "--all"]
            else:
                name = str(body.get("name") or "").strip()
                if not PKG_NAME_RE.match(name):
                    return 400, {"ok": False, "error": "Invalid plugin name"}
                cmd = [BESPOK3D_PKG_BIN, "update", name]
        else:
            svc_action = str(body.get("action") or "").strip()
            name = str(body.get("name") or "").strip()
            if svc_action not in ("start", "stop", "restart", "status") or not PKG_NAME_RE.match(name):
                return 400, {"ok": False, "error": "Invalid service action or name"}
            cmd = [BESPOK3D_PKG_BIN, "service", svc_action, name]

        self.read_pool.invalidate()
        try:
            res = subprocess.run(
                outside_service_cgroup(cmd),
                capture_output=True,
                text=True,
                errors="replace",
                timeout=360,
            )
            output = ((res.stdout or "") + (res.stderr or "")).strip()
            return 200 if res.returncode == 0 else 500, {
                "ok": res.returncode == 0,
                "action": action,
                "returncode": res.returncode,
                "output": output,
            }
        except subprocess.SubprocessError as e:
            return 500, {"ok": False, "error": str(e)}
        finally:
            self.read_pool.invalidate()

    def handle_get_settings(self):
        try:
            settings = self.functions.get('settings', {})
            result = {}
            reads = iter(self._submit_reads([
                entry
                for group_cfg in settings.values()
                for entry in group_cfg.get('items', {}).items()
            ], lambda config: [config.get('get_cmd')]))
            for group_key, group_cfg in settings.items():
                group_label = group_cfg.get('label', group_key)
                items = group_cfg.get('items', {})
                settings_list = []
                for setting_id, config in items.items():
                    values = next(reads)
                    if values is None:
                        continue

                    current_value = self._read_result(values[0], config.get("default", ""))

                    raw_opts = config["options"]
                    setting_bwp = bool(config.get("block_while_printing", False)) or (
                        bool(raw_opts) and all(
                            bool(ov.get("block_while_printing", False)) for ov in raw_opts.values()
                        )
                    )
                    options_data = {}
                    for opt_key, opt_val in raw_opts.items():
                        opt_info = {"label": opt_val["label"]}
                        if "confirm" in opt_val:
                            opt_info["confirm"] = opt_val["confirm"]
                        if opt_val.get("hidden"):
                            opt_info["hidden"] = True
                        if "inputs" in opt_val:
                            opt_info["inputs"] = opt_val["inputs"]
                        opt_info["block_while_printing"] = bool(
                            opt_val.get("block_while_printing", False) or setting_bwp
                        )
                        options_data[opt_key] = opt_info

                    settings_list.append({
                        "id": setting_id,
                        "label": config["label"],
                        "description": config.get("description"),
                        "help_url": config.get("help_url"),
                        "current": current_value,
                        "default": config.get("default"),
                        "hidden": config.get("hidden", False),
                        "block_while_printing": setting_bwp,
                        "options": options_data
                    })
                if settings_list:
                    result[group_key] = {
                        "label": group_label,
                        "items": settings_list
                    }

            self.send_json(result)
        except Exception as e:
            log(f"Get settings error: {e}")
            self.send_error(500, str(e))

    def handle_get_links(self):
        try:
            links = self.functions.get('links', {})
            links_list = [
                {
                    "url": link_config["url"],
                    "icon": link_config["icon"],
                    "label": link_config["label"]
                }
                for link_config, reads in zip(links.values(), self._submit_reads(list(links.items())))
                if reads is not None
            ]

            self.send_json(links_list)
        except Exception as e:
            log(f"Get links error: {e}")
            self.send_error(500, str(e))

    def _get_action_config(self, action_key):
        for actions_cfg in (self.functions.get('quick_actions', {}), self.functions.get('actions', {})):
            for group_key, group_cfg in actions_cfg.items():
                items = group_cfg.get('items', {})
                if action_key in items:
                    return items[action_key]
        return None

    def handle_get_actions(self, key):
        try:
            actions_cfg = self.functions.get(key, {})
            result = {}
            reads = iter(self._submit_reads([
                entry
                for group_cfg in actions_cfg.values()
                for entry in group_cfg.get('items', {}).items()
            ]))
            for group_key, group_cfg in actions_cfg.items():
                group_label = group_cfg.get('label', group_key)
                items = group_cfg.get('items', {})
                actions_list = []
                for action_id, cfg in items.items():
                    if next(reads) is None:
                        continue

                    actions_list.append({
                        "id": action_id,
                        "label": cfg.get("label", action_id),
                        "description": cfg.get("description"),
                        "help_url": cfg.get("help_url"),
                        "confirm": cfg.get("confirm", False),
                        "background": cfg.get("background", False),
                        "download_file": cfg.get("download_file"),
                        "hidden": cfg.get("hidden", False),
                        "block_while_printing": cfg.get("block_while_printing", False)
                    })
                if actions_list:
                    result[group_key] = {
                        "label": group_label,
                        "items": actions_list
                    }

            self.send_json(result)
        except Exception as e:
            log(f"Get {key} error: {e}")
            self.send_error(500, str(e))

    @exclusive
    def handle_update_setting(self, setting_key, value):
        stream_started = False
        try:
            config = self._get_setting_config(setting_key)
            if not config:
                self.send_error(400, "Invalid setting key")
                return

            if value not in config["options"]:
                self.send_error(400, f"Invalid value. Must be one of: {', '.join(config['options'].keys())}")
                return

            option_config = config["options"][value]

            input_values = {}
            content_length = self._content_length()
            if content_length > 64 * 1024:
                self._reject(413, "Request body too large")
                return
            if content_length > 0:
                try:
                    parsed = json.loads(self.rfile.read(content_length))
                    if isinstance(parsed, dict):
                        input_values = {k: str(v) for k, v in parsed.items()}
                except Exception:
                    pass

            valid_inputs = {}
            for inp in option_config.get("inputs", []):
                name = inp.get("name")
                if not name:
                    continue
                val = input_values.pop(name, "")
                rx = inp.get("regex")
                if not val and inp.get("optional"):
                    valid_inputs[name] = ""
                    continue
                if not val or (rx and not re.fullmatch(rx, val)):
                    self.send_error(400, f"Invalid or missing input: {name}")
                    return
                valid_inputs[name] = val
            if input_values:
                self.send_error(400, f"Unknown inputs: {', '.join(input_values)}")
                return

            if self._refuse_unavailable(setting_key, config, body_read=True):
                return
            blocked = config.get("block_while_printing") or option_config.get("block_while_printing")
            if blocked and self._refuse_while_printing(body_read=True):
                return

            cmd_env = {**os.environ, **valid_inputs}
            mr_headers, _ = self._moonraker_auth_context()
            if "Authorization" in mr_headers:
                cmd_env["MOONRAKER_AUTH_HEADER"] = mr_headers["Authorization"]
            if "X-Api-Key" in mr_headers:
                cmd_env["MOONRAKER_API_KEY"] = mr_headers["X-Api-Key"]

            log(f"Updating setting {setting_key} to {value}")

            self._start_text_stream()
            stream_started = True

            self._write_stream_chunk(f"=== Updating {config['label']} ===\n")
            self._write_stream_chunk(f"Setting: {option_config['label']}\n")
            self._write_stream_chunk(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            self._write_stream_chunk(f"{'=' * 40}\n\n")

            self._write_stream_chunk(f"Applying changes...\n")
            rc, _ = self._stream_command(option_config["cmd"], env=cmd_env)

            self._write_stream_chunk(f"\n{'=' * 40}\n")
            if rc == 0:
                self._write_stream_chunk(f"SUCCESS: Setting updated successfully\n")
            else:
                self._write_stream_chunk(f"ERROR: Command completed with exit code {rc}\n")
            self._finish_text_stream()

        except Exception as e:
            log(f"Update setting error: {e}")
            try:
                if stream_started:
                    try:
                        self._write_stream_chunk(f"\nError: {e}\n")
                        self._finish_text_stream()
                    except Exception:
                        pass
                else:
                    self.send_error(500, str(e))
            except Exception:
                pass

    def stream_multipart_to_file(self, field_name, target_path):
        content_type = self.headers.get("Content-Type", "")
        content_length = int(self.headers.get("Content-Length", 0))
        boundary = None
        for part in content_type.split(";"):
            part = part.strip()
            if part.startswith("boundary="):
                boundary = part[9:].strip('"')
                break
        if not boundary or content_length == 0:
            return None, 0
        boundary_bytes = f"--{boundary}".encode()
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        try:
            os.unlink(target_path)
        except FileNotFoundError:
            pass
        tf = open(target_path, "wb")
        try:
            fcntl.flock(tf, fcntl.LOCK_EX)
            in_file_content = False
            found_closing = False
            file_size = 0
            buf = b""
            chunk_size = 64 * 1024
            remaining = content_length
            while remaining > 0:
                read_size = min(chunk_size, remaining)
                chunk = self.rfile.read(read_size)
                if not chunk:
                    break
                remaining -= len(chunk)
                buf += chunk
                if not in_file_content:
                    header_end = buf.find(b"\r\n\r\n")
                    if header_end != -1:
                        header_part = buf[:header_end]
                        if field_name.encode() in header_part:
                            in_file_content = True
                            buf = buf[header_end + 4:]
                        else:
                            buf = buf[header_end + 4:]
                if in_file_content:
                    end_pos = buf.find(boundary_bytes)
                    if end_pos != -1:
                        data = buf[:end_pos]
                        if data.endswith(b"\r\n"):
                            data = data[:-2]
                        tf.write(data)
                        file_size += len(data)
                        found_closing = True
                        break
                    else:
                        safe_len = len(buf) - len(boundary_bytes) - 4
                        if safe_len > 0:
                            tf.write(buf[:safe_len])
                            file_size += safe_len
                            buf = buf[safe_len:]
            tf.close()
            if not in_file_content or not found_closing:
                try:
                    os.unlink(target_path)
                except OSError:
                    pass
                raise ValueError("Incomplete multipart upload")
            return target_path, file_size
        except Exception:
            tf.close()
            try:
                os.unlink(target_path)
            except Exception:
                pass
            raise

    @exclusive
    def handle_config_restore(self):
        if not web_flag("config_restore"):
            self._reject(403, "Extended Config Restore is disabled in Web settings")
            return
        if "multipart/form-data" not in self.headers.get("Content-Type", ""):
            self._reject(400, "Expected multipart/form-data")
            return
        # The limit is for the file. The multipart headers around it need a bit more.
        if self._content_length() > RESTORE_MAX_UPLOAD + 64 * 1024:
            self._reject(413, "File is larger than 10 MB")
            return
        if self._refuse_while_printing():
            return

        config_dir = EXTENDED_DIR
        body_read = False
        try:
            with restore_staging() as workdir:
                body_read = True
                archive, size = self.stream_multipart_to_file("file", os.path.join(workdir, "upload.tar.gz"))
                if not size:
                    raise ValueError("No file in request")
                if size > RESTORE_MAX_UPLOAD:
                    raise ValueError("File is larger than 10 MB")
                new_dir = unpack_config_backup(archive, workdir)
                chown_to_lava(new_dir)
                backup = replace_config_dir(new_dir, config_dir)
        except ValueError as e:
            self._reject(400, str(e), body_read=True)
            return
        except OSError as e:
            self._reject(500, f"Restore failed: {e}", body_read=body_read)
            return

        self.read_pool.invalidate()
        log(f"Restored {config_dir}, old config: {backup}")
        self._start_text_stream()
        self._write_stream_chunk("=== Extended Config Restore ===\n")
        if backup:
            self._write_stream_chunk(f"Previous config saved as {os.path.basename(backup)}\n")
        self._write_stream_chunk("Reboot the printer to apply the restored config.\n")
        self._write_stream_chunk("\nSUCCESS: Extended config restored\n")

    @exclusive
    def handle_upgrade_url(self):
        cfg = self.functions.get('upgrade_url', {})
        if not cfg:
            self.send_error(404, "URL upgrade not configured")
            return

        shell_template = cfg.get('shell')
        stop_token = cfg.get('stop_token')

        stream_started = False
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length == 0:
                self.send_error(400, "Empty request body")
                return
            if content_length > 64 * 1024:
                self._reject(413, "Request body too large")
                return

            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
                url = data.get('url', '').strip()
            except json.JSONDecodeError:
                self.send_error(400, "Invalid JSON")
                return

            if not url:
                self.send_error(400, "Missing 'url' parameter")
                return

            parsed_url = urlparse(url)
            if (
                parsed_url.scheme not in ("http", "https")
                or not parsed_url.netloc
                or any(c.isspace() or ord(c) < 32 for c in url)
            ):
                self.send_error(400, "Invalid upgrade URL scheme")
                return

            if self._refuse_while_printing(body_read=True):
                return

            log(f"Upgrade from URL: {url}")
            self._start_text_stream()
            stream_started = True
            self._write_stream_chunk(f"=== Upgrade Started ===\n")
            self._write_stream_chunk(f"URL: {url}\n")
            self._write_stream_chunk(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            self._write_stream_chunk(f"{'=' * 40}\n\n")

            rc, stopped = self._stream_command(shell_to_cmd(shell_template, url), stop_token=stop_token)
            self._write_stream_chunk(f"\n{'=' * 40}\n")
            if rc == 0 or stopped:
                self._write_stream_chunk("SUCCESS: Completed successfully.\n")
            else:
                self._write_stream_chunk(f"ERROR: Failed with exit code {rc}\n")
            self._finish_text_stream()
        except Exception as e:
            log(f"Upgrade URL error: {e}")
            try:
                if stream_started:
                    self._write_stream_chunk(f"\nError: {e}\n")
                    self._finish_text_stream()
                else:
                    self.send_error(500, str(e))
            except Exception:
                pass

    @exclusive
    def handle_upgrade_upload(self):
        cfg = self.functions.get('upgrade_upload', {})
        if not cfg:
            self.send_error(404, "Upload upgrade not configured")
            return

        upload_path = cfg.get('upload_path', '/tmp/upload_file')
        shell_template = cfg.get('shell')
        stop_token = cfg.get('stop_token')

        stream_started = False
        file_path = None
        try:
            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" not in content_type:
                self.send_error(400, "Expected multipart/form-data")
                return

            if self._refuse_while_printing():
                return

            try:
                file_path, file_size = self.stream_multipart_to_file("file", upload_path)
            except ValueError as ve:
                self._reject(400, str(ve), body_read=True)
                return
            if not file_path:
                self.send_error(400, "No file in request")
                return

            log(f"Uploaded: {file_path} ({file_size} bytes)")
            self._start_text_stream()
            stream_started = True
            self._write_stream_chunk(f"=== Upgrade Started ===\n")
            self._write_stream_chunk(f"File: {file_path}\n")
            self._write_stream_chunk(f"Size: {file_size} bytes\n")
            self._write_stream_chunk(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            self._write_stream_chunk(f"{'=' * 40}\n\n")

            try:
                rc, stopped = self._stream_command(shell_to_cmd(shell_template, file_path), stop_token=stop_token)
                self._write_stream_chunk(f"\n{'=' * 40}\n")
                if rc == 0 or stopped:
                    self._write_stream_chunk("SUCCESS: Completed successfully.\n")
                else:
                    self._write_stream_chunk(f"ERROR: Failed with exit code {rc}\n")
            except Exception as e:
                self._write_stream_chunk(f"\nError: {e}\n")
            finally:
                try:
                    os.unlink(file_path)
                except Exception:
                    pass
            self._finish_text_stream()
        except Exception as e:
            log(f"Upgrade upload error: {e}")
            try:
                if stream_started:
                    self._write_stream_chunk(f"\nError: {e}\n")
                    self._finish_text_stream()
                else:
                    self.send_error(500, str(e))
            except Exception:
                pass

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    local_html_dir = os.path.join(script_dir, "html")
    installed_html_dir = "/usr/local/share/firmware-config/html"

    if os.path.isdir(local_html_dir):
        default_html_dir = local_html_dir
    else:
        default_html_dir = installed_html_dir

    # Determine default functions directory
    local_functions_dir = os.path.join(script_dir, "functions")
    installed_functions_dir = "/usr/local/share/firmware-config/functions"

    if os.path.isdir(local_functions_dir):
        default_functions_dir = local_functions_dir
    else:
        default_functions_dir = installed_functions_dir

    parser = argparse.ArgumentParser(description="Firmware Config")
    parser.add_argument("-p", "--port", type=int, default=8080, help="HTTP port")
    parser.add_argument("--bind", default="0.0.0.0", help="Bind address")
    parser.add_argument("--html-dir", default=default_html_dir, help="Path to HTML directory")
    parser.add_argument("--functions-dir", default=default_functions_dir, help="Path to directory containing YAML function files (loaded in sorted order)")
    parser.add_argument("--docs-root", default=None, help="Optional repository root for dynamic dev-mode docs bundle generation")
    args = parser.parse_args()

    if not os.path.isdir(args.functions_dir):
        log(f"ERROR: Functions directory not found: {args.functions_dir}")
        return 1

    functions = load_functions_from_dir(args.functions_dir)

    FirmwareConfigHandler.html_dir = os.fspath(args.html_dir)
    FirmwareConfigHandler.functions = functions
    if args.docs_root:
        docs_root = os.path.abspath(args.docs_root)
        bundler = os.path.join(docs_root, "scripts", "build_docs_bundle.py")
        if os.path.isdir(os.path.join(docs_root, "docs")) and os.path.isfile(bundler):
            FirmwareConfigHandler.docs_cache = DevDocsCache(docs_root)
            log(f"Dev docs fallback enabled from: {docs_root}")
        else:
            log(f"WARNING: --docs-root ignored (missing docs/ or scripts/build_docs_bundle.py): {docs_root}")
            FirmwareConfigHandler.docs_cache = None
    else:
        FirmwareConfigHandler.docs_cache = None

    server = ThreadingHTTPServer((args.bind, args.port), FirmwareConfigHandler)
    log(f"Firmware Tool Control Server running on http://{args.bind}:{args.port}")
    log(f"  HTML directory: {args.html_dir}")
    log(f"  Functions dir: {args.functions_dir}")
    log(f"")
    log(f"Available endpoints:")
    log(f"  GET  /                         - Web interface")
    log(f"  GET  /api/status               - System and network information")
    log(f"  GET  /api/settings             - Get current settings")
    log(f"  GET  /api/links                - Get available quick links")
    log(f"  GET  /api/actions              - Get available actions")
    log(f"  POST /api/upgrade                   - Upload file or download from URL and install firmware")
    log(f"  POST /api/config/restore            - Restore an extended config backup")
    log(f"  POST /api/settings/<option>/<value> - Update a setting")
    log(f"  POST /api/action/<action>           - Execute action")
    log(f"  POST /api/action/<action>/download  - Download action result file")
    log(f"")
    log(f"Available actions: {', '.join(functions.get('actions', {}).keys())}")
    log(f"Available settings: {', '.join(functions.get('settings', {}).keys())}")
    log(f"Available links: {', '.join(functions.get('links', {}).keys())}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("Shutting down...")

    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
