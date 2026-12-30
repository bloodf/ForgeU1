#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

"""Check the headers a webhook sends to a local HTTP server, and what a failed one logs.

    webhook_headers_test.py <openrfid-tree-root>

<openrfid-tree-root> is the patched or installed tree. Needs Jinja2. Without
requests, http.client sends the webhooks.
"""
import configparser
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json
from json import dumps
import logging
import os
import sys
import threading
from types import SimpleNamespace
from urllib.parse import urlsplit

if len(sys.argv) != 2:
    sys.exit("Usage: webhook_headers_test.py <openrfid-tree-root>")
sys.path.insert(0, sys.argv[1])
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"


class HTTPError(Exception):
    """Stands in for requests.HTTPError."""
    def __init__(self, url, response):
        super().__init__(f"{response.status_code} Error for url: {url}")
        self.response = response


def send(method, url, json, headers, timeout):
    """Stands in for requests.request."""
    target = urlsplit(url)
    connection = HTTPConnection(target.netloc, timeout=timeout)
    connection.request(method, target.path, dumps(json), headers)
    status = connection.getresponse().status
    connection.close()
    response = SimpleNamespace(status_code=status)

    def raise_for_status():
        if status >= 400:
            raise HTTPError(url, response)

    response.raise_for_status = raise_for_status
    return response


try:
    import requests
except ModuleNotFoundError:
    print("requests is not installed, using http.client")
    sys.modules["requests"] = SimpleNamespace(request=send)

from exporters.exporter import ExporterEvent
from exporters.webhook import WebhookExporter
from runtime import Runtime

SECRET = "hunter2"
ABSENT = object()
VALID = (
    ("absent", ABSENT, {}),
    ("JSON object", '{"X-Test": "1"}', {"X-Test": "1"}),
    ("JSON object on several lines", '{\n  "X-Test": "50%",\n  "X-Empty": ""\n  }', {"X-Test": "50%", "X-Empty": ""}),
    ("empty JSON object", "{}", {}),
    ("native dictionary", {"X-Test": "caf\xe9"}, {"X-Test": "caf\xe9"}),
)
INVALID = (
    ("empty", ""),
    ("malformed JSON", '{"X-Test": "%s"' % SECRET),
    ("deeply nested JSON", "[" * 200000),
    ("JSON list", '[["X-Test", "%s"]]' % SECRET),
    ("JSON string", '"%s"' % SECRET),
    ("JSON null", "null"),
    ("number value", '{"X-Test": 1, "X-Key": "%s"}' % SECRET),
    ("null value", '{"X-Test": null, "X-Key": "%s"}' % SECRET),
    ("line break in value", r'{"X-Test": "%s\r\nX-Other: 1"}' % SECRET),
    ("trailing line break in value", r'{"X-Test": "%s\n"}' % SECRET),
    ("leading space in value", '{"X-Test": " %s"}' % SECRET),
    ("control character in value", r'{"X-Test": "%s\u0000"}' % SECRET),
    ("value outside Latin-1", r'{"X-Test": "%s\u20ac"}' % SECRET),
    ("line break in name", r'{"%s\n": "1"}' % SECRET),
    ("empty name", '{"": "%s"}' % SECRET),
    ("native null", None),
    ("native list", [["X-Test", SECRET]]),
    ("native dictionary with a list", {"X-Test": [SECRET]}),
)

received = []


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        received.append((self.path, dict(self.headers), body))
        self.send_response(500 if self.path.startswith("/fail") else 204)
        self.end_headers()

    def log_message(self, *args):
        pass


def make_exporter(url, headers):
    """Builds the exporter the way main.py does for a .cfg file, or for a .json file."""
    options = {"event": "tag_not_present", "url": url,
               "body_json_template": '{"channel": {{reader.slot}}}'}
    if isinstance(headers, str):
        options["headers"] = headers
    source = configparser.ConfigParser(interpolation=None)
    source["webhook_exporter test"] = options
    text = io.StringIO()
    source.write(text)
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(text.getvalue())
    config = {"__name": "test", **parser["webhook_exporter test"]}
    if headers is not ABSENT and not isinstance(headers, str):
        config["headers"] = headers
    return WebhookExporter(config)


def main():
    log = io.StringIO()
    logging.basicConfig(stream=log, level=logging.INFO)
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    with HTTPServer(("127.0.0.1", 0), Handler) as closed:
        closed_url = f"http://127.0.0.1:{closed.server_port}"
    failures = 0

    def notify(headers, target=url + "/test"):
        """Notifies the exporter under test and one that must always send, twice."""
        received.clear()
        log.seek(0)
        log.truncate()
        runtime = Runtime()
        runtime.exporters = [make_exporter(target, headers), make_exporter(url + "/other", ABSENT)]
        for _ in range(2):
            runtime._notify_exporters(None, None, SimpleNamespace(name="reader", slot=2),
                                      ExporterEvent.TAG_NOT_PRESENT)
        assert all(body == {"channel": 2} for _, _, body in received), received
        return [path for path, _, _ in received]

    def check(label, headers, test):
        nonlocal failures
        try:
            test(headers)
            print("PASS", label)
        except Exception as error:
            failures += 1
            print("FAIL", label, type(error).__name__, error)

    def valid(case):
        headers, expected = case
        paths = notify(headers)
        assert paths == ["/test", "/other"] * 2, (paths, log.getvalue()[-300:])
        sent = {name: value for name, value in received[0][1].items() if name.startswith("X-")}
        assert sent == expected, sent
        assert not log.getvalue(), log.getvalue()

    def invalid(headers):
        paths = notify(headers)
        output = log.getvalue()
        assert paths == ["/other"] * 2, paths
        assert "Invalid 'headers'" in output and output.count("\n") == 1, output[-300:]
        assert SECRET not in output and "Traceback" not in output, output[-300:]

    def failed(case):
        target, category, status = case
        paths = notify(json.dumps({"X-Test": SECRET}), target)
        output = log.getvalue()
        assert paths.count("/other") == 2, paths
        assert output.count("\n") == 2 and "Traceback" not in output, output[-300:]
        assert category in output and f"HTTP status {status}" in output, output[-300:]
        assert SECRET not in output and "127.0.0.1" not in output, output[-300:]

    for label, headers, expected in VALID:
        check(label, (headers, expected), valid)
    for label, headers in INVALID:
        check(label, headers, invalid)
    check("HTTP 500", (f"{url}/fail/{SECRET}", "HTTPError", 500), failed)
    check("refused connection", (f"{closed_url}/{SECRET}", "Connection", None), failed)
    server.shutdown()
    print("FAILED" if failures else "OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
