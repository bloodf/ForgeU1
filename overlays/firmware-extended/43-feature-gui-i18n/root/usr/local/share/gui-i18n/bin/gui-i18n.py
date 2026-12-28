#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Validate uploaded touchscreen files and prepare them for the stock UI."""

import argparse
from contextlib import contextmanager, suppress
import errno
import json
import math
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys


SHARE = Path(__file__).resolve().parent.parent
STORE = Path("/oem/printer_data/gui-i18n")
CONFIG = Path("/oem/printer_data/config/extended/extended2.cfg")
EXTENDED_CONFIG = "/usr/local/bin/extended-config.py"
MAX_FILE_BYTES = 256 * 1024
MAX_REQUEST_BYTES = 960 * 1024
MAX_LANGUAGES = 32
# Canonically cased BCP 47 language, with optional script and region.
CODE = re.compile(r"[a-z]{2,3}(?:-[A-Z][a-z]{3})?(?:-(?:[A-Z]{2}|[0-9]{3}))?")
SOURCES = ("locales/en-GB.json", "text/exception_en-GB.json")


class LanguageError(ValueError):
    def __init__(self, key, detail=""):
        super().__init__(detail or key)
        self.key = key
        self.detail = detail


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def invalid_constant(_):
    raise ValueError("Invalid JSON constant")


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_keys, parse_constant=invalid_constant)


def encode_json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")


def file_object(text):
    if not isinstance(text, str):
        raise LanguageError("invalidJson")
    try:
        if len(text.encode("utf-8")) > MAX_FILE_BYTES:
            raise LanguageError("fileTooLarge")
        result = parse_json(text)
    except LanguageError:
        raise
    except (ValueError, RecursionError) as exc:
        raise LanguageError("invalidJson") from exc
    if not isinstance(result, dict):
        raise LanguageError("invalidJson")
    return result


def matches(stock, custom):
    if type(stock) is not type(custom):
        return False
    if isinstance(stock, str):
        try:
            custom.encode("utf-8")
        except UnicodeError:
            return False
        return (
            "\x00" not in custom
            and (not stock.strip() or bool(custom.strip()))
            and all(stock.count(c) == custom.count(c) for c in "#%")
        )
    if isinstance(stock, float):
        return math.isfinite(custom)
    return True


def merge(stock, custom, *, validate=False, path=(), coverage=None):
    """Keep only current stock keys. Missing or outdated values fall back to English."""
    if not matches(stock, custom):
        if validate:
            raise LanguageError("invalidValue", " / ".join(path))
        return stock
    if isinstance(stock, dict):
        unknown = custom.keys() - stock.keys()
        if validate and unknown:
            raise LanguageError("invalidValue", " / ".join((*path, min(unknown))))
        return {
            key: merge(value, custom[key], validate=validate, path=(*path, key), coverage=coverage)
            if key in custom and (key != "_meta" or validate) else value
            for key, value in stock.items()
        }
    if isinstance(stock, list):
        if validate and len(custom) > len(stock):
            raise LanguageError("invalidValue", " / ".join(path))
        return [
            merge(value, custom[i], validate=validate, path=(*path, str(i)), coverage=coverage)
            if i < len(custom) else value
            for i, value in enumerate(stock)
        ]
    if coverage is not None and isinstance(stock, str) and path[0] != "_meta" and stock.strip():
        coverage.append(1)
    return custom


def count_text(value):
    if isinstance(value, dict):
        return sum(count_text(item) for key, item in value.items() if key != "_meta")
    if isinstance(value, list):
        return sum(map(count_text, value))
    return int(isinstance(value, str) and bool(value.strip()))


@contextmanager
def open_directory(path, *, create=False):
    """Walk each component without following symlinks and pin the final directory."""
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("Expected an absolute storage path")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for index, part in enumerate(path.parts[1:], 1):
            if create and index == len(path.parts) - 1:
                with suppress(FileExistsError):
                    os.mkdir(part, mode=0o700, dir_fd=fd)
            try:
                child = os.open(part, flags, dir_fd=fd)
            except OSError as exc:
                if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                    raise LanguageError("unsafeStorage") from exc
                raise
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def regular_file(fd, name):
    try:
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise LanguageError("unsafeStorage")
    return True


def atomic_write(fd, name, data):
    temporary = ".upload-" + secrets.token_hex(8)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    out = os.open(temporary, flags, mode=0o600, dir_fd=fd)
    try:
        with os.fdopen(out, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        regular_file(fd, name)
        os.replace(temporary, name, src_dir_fd=fd, dst_dir_fd=fd)
        os.fsync(fd)
    finally:
        with suppress(FileNotFoundError):
            os.unlink(temporary, dir_fd=fd)


def read_pair(fd, code):
    name = f"{code}.json"
    if not regular_file(fd, name):
        raise LanguageError("notFound")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=fd), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise LanguageError("unsafeStorage")
        data = stream.read(2 * MAX_FILE_BYTES + 64)
    if len(data) >= 2 * MAX_FILE_BYTES + 64:
        raise LanguageError("fileTooLarge")
    try:
        pair = parse_json(data.decode("utf-8"))
        if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(item, dict) for item in pair):
            raise ValueError("Expected two language objects")
        return pair
    except (ValueError, RecursionError) as exc:
        raise LanguageError("invalidJson") from exc


def valid_name(ui):
    name = ui.get("language_name")
    if not isinstance(name, str) or not name.strip() or len(name) > 80 or not name.isprintable():
        raise LanguageError("invalidName")
    return name.strip()


class Languages:
    def __init__(self, root=STORE, share=SHARE, config=CONFIG, extended_config=EXTENDED_CONFIG):
        self.root = root
        self.share = share
        self.config = config
        self.extended_config = extended_config

    def bundled(self, code):
        return (self.share / "locales" / f"{code}.json").is_file() and (
            self.share / "text" / f"exception_{code}.json"
        ).is_file()

    def check_code(self, code, *, custom_only=False):
        if not isinstance(code, str) or not CODE.fullmatch(code) or code == "en-GB":
            raise LanguageError("invalidCode")
        if custom_only and self.bundled(code):
            raise LanguageError("reservedCode")

    def get_config(self, key, default):
        return subprocess.check_output(
            [self.extended_config, "get", self.config, "components", key, default],
            text=True, timeout=5,
        ).strip()

    def save_selection(self, code):
        subprocess.run(
            [self.extended_config, "add", self.config, "components", "gui_language", code],
            check=True, stdout=subprocess.DEVNULL, timeout=5,
        )

    def status(self):
        selected = self.get_config("gui_language", "stock")
        languages = []
        with suppress(FileNotFoundError), open_directory(self.root) as fd:
            for name in sorted(os.listdir(fd)):
                code, ext = os.path.splitext(name)
                if ext != ".json" or not CODE.fullmatch(code) or code == "en-GB" or self.bundled(code):
                    continue
                try:
                    ui, _ = read_pair(fd, code)
                    languages.append({"code": code, "name": valid_name(ui)})
                except (LanguageError, OSError):
                    continue
        return {
            "selected": selected, "languages": languages,
            "maxFileBytes": MAX_FILE_BYTES, "maxRequestBytes": MAX_REQUEST_BYTES,
        }

    def upload(self, ui_name, ui_text, errors_name, errors_text):
        if not isinstance(ui_name, str) or not ui_name.endswith(".json"):
            raise LanguageError("invalidCode")
        code = ui_name[:-5]
        self.check_code(code, custom_only=True)
        if errors_name != f"exception_{code}.json":
            raise LanguageError("mismatchedFiles")
        if self.get_config("gui_language", "stock") == code:
            raise LanguageError("activeUpload")
        pair = [file_object(ui_text), file_object(errors_text)]
        valid_name(pair[0])
        for source, custom in zip(SOURCES, pair):
            stock = parse_json((self.share / "stock" / source).read_text(encoding="utf-8"))
            coverage = []
            merge(stock, custom, validate=True, coverage=coverage)
            if sum(coverage) * 2 < count_text(stock):
                raise LanguageError("insufficientCoverage")
        with open_directory(self.root, create=True) as fd:
            name = f"{code}.json"
            if not regular_file(fd, name) and sum(
                CODE.fullmatch(item[:-5]) is not None for item in os.listdir(fd) if item.endswith(".json")
            ) >= MAX_LANGUAGES:
                raise LanguageError("storageFull")
            atomic_write(fd, name, encode_json(pair))
        return code

    def prepare(self, code, stock_root, out_dir):
        """Use live English files after the hook removes its previous mounts."""
        self.check_code(code, custom_only=True)
        with open_directory(self.root) as fd:
            pair = read_pair(fd, code)
        for rel, custom, out_name in zip(SOURCES, pair, ("ui.json", "errors.json")):
            stock = parse_json((stock_root / rel).read_text(encoding="utf-8"))
            result = merge(stock, custom)
            if code == "ar-SA":
                from gui_i18n_arabic import shape_tree
                result = shape_tree(result)
            out_file = out_dir / out_name
            out_file.write_bytes(encode_json(result))
            out_file.chmod(0o644)

    def select(self, code, restart):
        previous = self.get_config("gui_language", "stock")
        if code != "stock":
            self.check_code(code)
            if not self.bundled(code):
                try:
                    with open_directory(self.root) as fd:
                        ui, _ = read_pair(fd, code)
                        valid_name(ui)
                except FileNotFoundError as exc:
                    raise LanguageError("notFound") from exc
        if code == previous:
            return
        self.save_selection(code)
        try:
            restart()
        except (OSError, subprocess.SubprocessError) as exc:
            # Restore the original preference and try to bring the old screen back.
            self.save_selection(previous)
            with suppress(OSError, subprocess.SubprocessError):
                restart()
            raise LanguageError("restartFailed") from exc

    def delete(self, code, restart):
        self.check_code(code, custom_only=True)
        try:
            with open_directory(self.root) as fd:
                if not regular_file(fd, f"{code}.json"):
                    raise LanguageError("notFound")
                if self.get_config("gui_language", "stock") == code:
                    self.select("stock", restart)
                os.unlink(f"{code}.json", dir_fd=fd)
                os.fsync(fd)
        except FileNotFoundError as exc:
            raise LanguageError("notFound") from exc


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("prepare")
    prepare.add_argument("code")
    prepare.add_argument("stock", type=Path)
    prepare.add_argument("dest", type=Path)
    select = commands.add_parser("select")
    select.add_argument("code")
    args = parser.parse_args()
    languages = Languages()
    try:
        if args.action == "prepare":
            languages.prepare(args.code, args.stock, args.dest)
        else:
            languages.select(args.code, lambda: subprocess.run(
                [SHARE / "bin" / "gui-restart.sh"], check=True, timeout=55,
            ))
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError) as exc:
        print(f"Touchscreen language: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
