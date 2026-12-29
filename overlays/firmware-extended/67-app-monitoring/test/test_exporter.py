#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Scrape the installed exporter against a local Moonraker fixture."""

import json
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import ProxyHandler, build_opener


class Moonraker(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        url = urlsplit(self.path)
        objects = self.server.objects
        if url.path == "/printer/objects/list":
            result = {"objects": list(objects)}
        elif url.path == "/printer/objects/query":
            query = parse_qs(url.query, keep_blank_values=True)
            self.server.queries.append(query)
            result = {"status": {k: objects[k] for k in query if k in objects}}
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"result": result}).encode())


http = build_opener(ProxyHandler({}))


def probe(url, objects, *modules):
    with HTTPServer(("127.0.0.1", 0), Moonraker) as server:
        server.objects, server.queries = objects, []
        thread = threading.Thread(target=server.serve_forever, args=(0.02,))
        thread.start()
        try:
            query = urlencode({"target": f"127.0.0.1:{server.server_port}", "modules": modules}, doseq=True)
            with http.open(f"{url}/probe?{query}", timeout=5) as response:
                lines = response.read().decode().splitlines()
        finally:
            server.shutdown()
            thread.join()
    samples = [line.rsplit(" ", 1) for line in lines if line and not line.startswith("#")]
    metrics = {name: float(value) for name, value in samples}
    assert len(metrics) == len(samples), "duplicate metric"
    return metrics, server.queries


def check(url):
    module = "snapmaker_filament_feed"
    feed = "klipper_snapmaker_filament_feed_filament_detected"
    primary = {"temperature": 26, "target": 210, "power": 0.5, "pressure_advance": 0.03, "smooth_time": 0.04}
    single = {"extruder": primary, "toolhead": {"extruder": "extruder"}}
    metrics, queries = probe(url, single, "printer_objects", module)
    assert len(queries) == 1 and "extruder1" not in queries[0]
    for field, value in primary.items():
        assert metrics[f"klipper_extruder_{field}"] == value
        assert metrics[f'klipper_extruders_{field}{{extruder="extruder"}}'] == value
    assert metrics['klipper_toolhead_active_extruder_info{extruder="extruder"}'] == 1
    assert not any(module in name for name in metrics)

    objects = {
        **single, "toolhead": {"extruder": "extruder3"}, "extruder_stepper extra": {},
        "extruder1": {"temperature": 27}, "extruder2": {"temperature": 28},
        "extruder3": {"temperature": 220, "target": 221, "power": 0, "pressure_advance": 0.02},
        "filament_feed left": {"extruder0": {"filament_detected": True},
                               "extruder1": {"filament_detected": True}},
        "filament_feed right": {"extruder2": {"filament_detected": False},
                                "extruder3": {"filament_detected": True},
                                "extruder4": {"filament_detected": True}},
        "print_task_config": {"filament_type": ["NONE", "PETG", "PLA", "ABS", "TPU"],
                              "filament_official": [False, True, None, False],
                              "filament_color_rgba": ["", "zzzzzz80", "ffffff80", "1234567", "00ffaa"]},
    }
    metrics, queries = probe(url, objects, "printer_objects", module)
    assert len(queries) == 2 and "extruder_stepper extra" not in queries[0]
    assert "extruder" in queries[0]["toolhead"][0].split(",")
    assert metrics["klipper_extruder_temperature"] == 26
    for name, value in zip(("extruder", "extruder1", "extruder2", "extruder3"), (26, 27, 28, 220)):
        assert queries[0][name] == [""]
        assert metrics[f'klipper_extruders_temperature{{extruder="{name}"}}'] == value
    assert metrics['klipper_toolhead_active_extruder_info{extruder="extruder3"}'] == 1
    assert metrics['klipper_extruders_power{extruder="extruder3"}'] == 0
    assert metrics['klipper_extruders_pressure_advance{extruder="extruder3"}'] == 0.02
    assert 'klipper_extruders_power{extruder="extruder2"}' not in metrics
    for field in ("target", "pressure_advance", "smooth_time"):
        assert f'klipper_extruders_{field}{{extruder="extruder2"}}' not in metrics
    assert sum(k.startswith(feed) for k in metrics) == 5
    for channel, value in enumerate((1, 1, 0, 1, 1)):
        side = "left" if channel < 2 else "right"
        assert metrics[f'{feed}{{channel="{channel}",feed="{side}"}}'] == value
    info = "klipper_snapmaker_filament_feed_filament_info"
    assert metrics[f'{info}{{channel="1",color="",material="PETG",sub_type="",vendor=""}}'] == 1
    assert metrics[f'{info}{{channel="2",color="FFFFFF",material="PLA",sub_type="",vendor=""}}'] == 1
    assert metrics[f'{info}{{channel="3",color="",material="ABS",sub_type="",vendor=""}}'] == 1
    assert metrics[f'{info}{{channel="4",color="00FFAA",material="TPU",sub_type="",vendor=""}}'] == 1
    official = "klipper_snapmaker_filament_feed_filament_official"
    assert {k: v for k, v in metrics.items() if k.startswith(official)} == {
        f'{official}{{channel="1"}}': 1,
        f'{official}{{channel="3"}}': 0,
    }

    metrics, queries = probe(url, objects, "printer_objects")
    assert not any(module in name for name in metrics) and len(queries) == 1

    metrics, _ = probe(url, {"extruder": {"temperature": 0, "power": None}}, "printer_objects")
    assert metrics["klipper_extruder_temperature"] == 0
    assert "klipper_extruder_power" not in metrics
    assert 'klipper_extruders_power{extruder="extruder"}' not in metrics

    empty = dict.fromkeys(primary)
    incomplete = {
        **objects, "extruder": {"target": 210}, "extruder1": {"temperature": None, "target": 0},
        "extruder2": {"temperature": 0}, "extruder3": {}, "extruder4": empty,
    }
    metrics, _ = probe(url, incomplete, "printer_objects")
    assert {k: v for k, v in metrics.items() if k.startswith(("klipper_extruder_", "klipper_extruders_"))} == {
        "klipper_extruder_target": 210,
        'klipper_extruders_target{extruder="extruder"}': 210,
        'klipper_extruders_target{extruder="extruder1"}': 0,
        'klipper_extruders_temperature{extruder="extruder2"}': 0,
    }
    assert metrics['klipper_toolhead_active_extruder_info{extruder="extruder3"}'] == 1

    for field in primary:
        metrics, _ = probe(url, {"extruder": {**empty, field: 0}}, "printer_objects")
        assert {k: v for k, v in metrics.items() if k.startswith(("klipper_extruder_", "klipper_extruders_"))} == {
            f"klipper_extruder_{field}": 0, f'klipper_extruders_{field}{{extruder="extruder"}}': 0,
        }
    for reading in ({}, empty):
        metrics, _ = probe(url, {"extruder": reading}, "printer_objects")
        assert not any(k.startswith(("klipper_extruder_", "klipper_extruders_")) for k in metrics)

    partial = {"filament_feed left": {"extruder0": {"module_exist": True}}}
    metrics, _ = probe(url, partial, module)
    assert not any(k.startswith(feed) for k in metrics)
    assert metrics['klipper_snapmaker_filament_feed_module_present{channel="0",feed="left"}'] == 1


if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        address = f"127.0.0.1:{sock.getsockname()[1]}"
    base_url = f"http://{address}"
    with subprocess.Popen([sys.argv[1], "-web.listen-address", address, "-logging.level", "error"],
                          env={**os.environ, "MOONRAKER_APIKEY": ""}) as exporter:
        try:
            for _ in range(100):
                if exporter.poll() is not None:
                    raise RuntimeError("exporter exited during startup")
                try:
                    with http.open(base_url + "/metrics", timeout=2) as response:
                        response.read()
                    break
                except URLError:
                    time.sleep(0.05)
            else:
                raise RuntimeError("exporter did not start")
            check(base_url)
        finally:
            exporter.terminate()
    print("Single and four-tool metrics, optional feeders and absent fields passed")
