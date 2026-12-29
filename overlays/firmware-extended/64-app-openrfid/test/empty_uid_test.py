#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Run empty_uid_test.py with an installed OpenRFID tree or a clean checkout.

A checkout exercises the overlay patches in build order. Needs Jinja2.
"""
import configparser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import Mock, patch

OVERLAY = Path(__file__).resolve().parents[1]
CONFIG = OVERLAY / "root/usr/local/share/openrfid/extended"


def check_runtime(tree):
    sys.path.insert(0, str(tree))
    from exporters.moonraker_socket import MoonrakerSocketExporter
    from reader.mifare_ultralight_reader import MifareUltralightReader
    from reader.scan_result import ScanResult
    from runtime import Runtime
    from tag.openspool.processor import OpenspoolTagProcessor
    from tag.tag_types import TagType

    request = Mock()
    with patch.dict(sys.modules, requests=Mock(request=request)):
        from exporters.webhook import WebhookExporter

    exporters = []
    for transport, exporter in (("socket", MoonrakerSocketExporter), ("http", WebhookExporter)):
        config = configparser.ConfigParser(interpolation=None)
        for name in (transport, f"vendor_{transport}"):
            with (CONFIG / f"openrfid_u1_{name}.cfg").open() as file:
                config.read_file(file)
        for section in config.sections():
            exporters.append(exporter({"__name": section, **config[section]}))

    empty = ScanResult(TagType.Unknown, b"", b"\xff\x03", b"", b"")
    incomplete = ScanResult(TagType.MifareUltralight, b"", b"\x00\x44", b"", b"\x04\x00")
    uid = bytes.fromhex("04A1B2C3")
    unknown = ScanResult(TagType.Unknown, uid, b"\xff\x03", b"", b"")
    tag = ScanResult(TagType.MifareUltralight, uid, b"\x00\x44", b"", b"\x04\x00")
    # Ultralight reselects the tag before reading its NDEF record.
    payload = b'{"protocol":"openspool","type":"PLA"}'
    record = b"\xd2\x10" + bytes([len(payload)]) + b"application/json" + payload
    card = b"\xe1\x10\x12\x00\x03" + bytes([len(record)]) + record + b"\xfe"

    def run(label, budget, scans, expected, queue_during=None):
        reader = Mock(spec=MifareUltralightReader)
        reader.name, reader.slot = "slot_0_reader", 0
        results = iter(scans)

        def scan():
            if queue_during == "scan" and reader.scan.call_count == 1:
                runtime.start_reading_tag(0)
            return next(results)

        reader.scan.side_effect = scan
        reader.read_mifare_ultralight.return_value = card
        runtime = Runtime()
        runtime.config.read_retries = budget
        runtime.rfid_readers = [reader]
        runtime.read_retries_left = [0]
        runtime.mifare_ultralight_processors = [OpenspoolTagProcessor({"__name": "openspool"})]
        runtime.exporters = exporters
        runtime.start_reading_tag(0)
        request.reset_mock()

        async def send(params):
            if queue_during == "export" and socket.await_count == 1:
                runtime.start_reading_tag(0)

        # Poll past the budget to catch a request that never clears.
        with (
            patch.object(MoonrakerSocketExporter, "_call", side_effect=send) as socket,
            patch("runtime.time.sleep", side_effect=[None] * (budget + 1)),
        ):
            try:
                runtime.loop()
            except StopIteration:
                pass

        sent = [call.args[0] for call in socket.await_args_list]
        assert sent == [call.kwargs["json"] for call in request.call_args_list], label
        assert len(sent) == len(expected), (label, sent)
        for message, event in zip(sent, expected):
            assert message["channel"] == 0
            if event == "absent":
                assert message == {"channel": 0}, (label, message)
            else:
                info = message["info"]
                assert info["CARD_UID"] == list(uid), (label, info)
                if event == "read":
                    assert info["MAIN_TYPE"] == "PLA" and info["CARD_TYPE"] == "NTAG"
                else:
                    assert info == {"CARD_UID": list(uid), "CARD_TYPE": "Unknown"}
        assert reader.scan.call_count == len(scans), (label, reader.scan.call_count)
        assert runtime.read_retries_left == [0], label
        print("PASS", label)

    run("last attempt succeeds", 2, [empty, tag, tag], ["read"])
    run("known type without UID", 2, [incomplete, tag, tag], ["read"])
    run("empty UID exhausts budget", 3, [empty] * 3, ["absent"])
    run("absence and empty UID share budget", 2, [None, empty], ["absent"])
    run("single attempt", 1, [empty], ["absent"])
    run("request during last scan", 1, [empty, tag, tag], ["absent", "read"], queue_during="scan")
    run("new request keeps full budget", 2, [empty, empty, tag, tag], ["read"], queue_during="scan")
    run("no tag", 2, [None, None], ["absent"])
    run("valid UID parse error", 3, [unknown], ["parse_error"])
    run("request during export", 2, [empty, tag, tag, unknown], ["read", "parse_error"], queue_during="export")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: empty_uid_test.py <installed-tree-or-checkout>")
    source = Path(sys.argv[1])
    if (source / "src/runtime.py").is_file():
        with tempfile.TemporaryDirectory() as root:
            tree = Path(root) / "usr/local/share/openrfid"
            shutil.copytree(source / "src", tree)
            for path in sorted((OVERLAY / "patches").glob("*.patch")):
                with path.open() as file:
                    subprocess.run(["patch", "-f", "-F", "0", "-p1"], cwd=root, stdin=file, check=True)
            check_runtime(tree)
    else:
        check_runtime(source)
