# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/SnapmakerU1-Extended-Firmware

"""Health telemetry API (`GET /server/u1_health`) and `u1_health:alert` WS event."""

from __future__ import annotations

import glob
import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set

from ..common import RequestType

if TYPE_CHECKING:
    from ..common import WebRequest
    from ..confighelper import ConfigHelper
    from .klippy_apis import KlippyAPI as APIComp

PRE_EOL_LABELS = {
    "0x01": "normal",
    "0x02": "warning",
    "0x03": "urgent",
}


def _read_text(path: str, default: str = "") -> str:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return default


def _life_time_pct(value: int) -> Optional[str]:
    if value <= 0:
        return None
    if value <= 10:
        return f"{(value - 1) * 10}%"
    return ">100%"


class U1Health:
    def __init__(self, config: ConfigHelper) -> None:
        self.server = config.get_server()
        self.eventloop = self.server.get_event_loop()
        self.klippy_apis: APIComp = self.server.lookup_component("klippy_apis")
        self.mmc_glob = config.get("mmc_glob", "/sys/bus/mmc/devices/mmc0:*")
        self.meminfo_path = config.get("meminfo_path", "/proc/meminfo")
        self.cgroup_ext_dir = config.get("cgroup_ext_dir", "/sys/fs/cgroup/ext")
        self.cpu_temp_path = config.get("cpu_temp_path", "/sys/class/thermal/thermal_zone0/temp")
        self.extended_dir = config.get("extended_dir", "/oem/modules/extended")
        self.base_version_path = config.get("base_version_path", "/etc/BASE_VERSION")
        self.profile_path = config.get("profile_path", "/etc/BUILD_PROFILE")
        self.poll_interval = config.getfloat("poll_interval", 60.0)
        self._last_alert_codes: Set[str] = set()
        self._timer_handle: Any = None

        self.server.register_endpoint(
            "/server/u1_health", RequestType.GET, self._handle_health
        )
        self.server.register_notification("u1_health:alert", "u1_health_alert")
        self.server.register_event_handler("server:klippy_ready", self._schedule_poll)

    def _schedule_poll(self, *args: Any) -> None:
        if self._timer_handle is None and self.poll_interval > 0:
            self._timer_handle = self.eventloop.delay_callback(
                self.poll_interval, self._poll_once
            )

    async def _poll_once(self) -> None:
        self._timer_handle = None
        try:
            payload = await self._collect()
            current_codes = {a["code"] for a in payload["alerts"]}
            new_alerts = [a for a in payload["alerts"] if a["code"] not in self._last_alert_codes]
            self._last_alert_codes = current_codes
            if new_alerts:
                self.server.send_event("u1_health:alert", {"alerts": new_alerts})
        except Exception:
            pass
        self._schedule_poll()

    def _read_emmc(self) -> Dict[str, Any]:
        devices = sorted(glob.glob(self.mmc_glob))
        if not devices:
            return {
                "available": False,
                "pre_eol": None,
                "pre_eol_label": "unknown",
                "life_time_a": None,
                "life_time_b": None,
                "life_time_a_pct": None,
                "life_time_b_pct": None,
            }
        dev = devices[0]
        pre_eol = _read_text(os.path.join(dev, "pre_eol_info"), "") or None
        lt_raw = _read_text(os.path.join(dev, "life_time"), "")
        lt_a: Optional[int] = None
        lt_b: Optional[int] = None
        if lt_raw:
            parts = lt_raw.split()
            if len(parts) >= 2:
                try:
                    lt_a = int(parts[0], 0)
                    lt_b = int(parts[1], 0)
                except ValueError:
                    pass
        return {
            "available": True,
            "pre_eol": pre_eol,
            "pre_eol_label": PRE_EOL_LABELS.get(pre_eol or "", "unknown"),
            "life_time_a": lt_a,
            "life_time_b": lt_b,
            "life_time_a_pct": _life_time_pct(lt_a) if lt_a is not None else None,
            "life_time_b_pct": _life_time_pct(lt_b) if lt_b is not None else None,
        }

    def _read_memory(self) -> Dict[str, Any]:
        info: Dict[str, int] = {}
        raw = _read_text(self.meminfo_path, "")
        for line in raw.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0].endswith(":"):
                try:
                    info[parts[0][:-1]] = int(parts[1]) * 1024
                except ValueError:
                    pass
        ram_total = info.get("MemTotal", 0)
        ram_avail = info.get("MemAvailable", 0)
        swap_total = info.get("SwapTotal", 0)
        swap_free = info.get("SwapFree", 0)
        cgroups: Dict[str, Dict[str, Any]] = {}
        if os.path.isdir(self.cgroup_ext_dir):
            for entry in sorted(os.listdir(self.cgroup_ext_dir)):
                d = os.path.join(self.cgroup_ext_dir, entry)
                if not os.path.isdir(d):
                    continue
                cur = _read_text(os.path.join(d, "memory.current"), "")
                if not cur:
                    continue
                peak = _read_text(os.path.join(d, "memory.peak"), "0")
                mx = _read_text(os.path.join(d, "memory.max"), "max")
                events = _read_text(os.path.join(d, "memory.events"), "")
                oom_kills = 0
                for line in events.splitlines():
                    p = line.split()
                    if len(p) == 2 and p[0] == "oom_kill":
                        try:
                            oom_kills = int(p[1])
                        except ValueError:
                            pass
                cgroups[entry] = {
                    "current_bytes": int(cur) if cur.isdigit() else 0,
                    "peak_bytes": int(peak) if peak.isdigit() else 0,
                    "max_bytes": int(mx) if mx.isdigit() else None,
                    "oom_kills": oom_kills,
                }
        return {
            "ram_total_bytes": ram_total,
            "ram_available_bytes": ram_avail,
            "swap_total_bytes": swap_total,
            "swap_used_bytes": max(0, swap_total - swap_free),
            "cgroups": cgroups,
        }

    def _read_modular_layer(self) -> Dict[str, Any]:
        active_link = os.path.join(self.extended_dir, "active")
        prev_link = os.path.join(self.extended_dir, "previous")
        pending_file = os.path.join(self.extended_dir, ".boot-pending")
        rolled_file = os.path.join(self.extended_dir, ".last-rollback")

        def link_ver(path: str) -> Optional[str]:
            if not os.path.islink(path):
                return None
            name = os.path.basename(os.readlink(path).rstrip("/"))
            return name[6:] if name.startswith("layer-") else (name or None)

        return {
            "active": link_ver(active_link),
            "previous": link_ver(prev_link),
            "pending_confirmation": os.path.exists(pending_file),
            "rolled_back": os.path.exists(rolled_file),
            "base_version": _read_text(self.base_version_path, "unknown"),
            "profile": _read_text(self.profile_path, "extended"),
        }

    async def _collect(self) -> Dict[str, Any]:
        emmc = self._read_emmc()
        memory = self._read_memory()
        modular = self._read_modular_layer()

        cpu_raw = _read_text(self.cpu_temp_path, "")
        cpu_c: Optional[float] = None
        if cpu_raw:
            try:
                cpu_c = round(int(cpu_raw) / 1000.0, 1)
            except ValueError:
                pass

        # `cpu_c` reads sysfs directly (`/sys/class/thermal/thermal_zone0/temp`).
        # `mainboard_c` comes from the optional Klipper `temperature_sensor Mainboard`
        # host temperature sensor (off by default, so `None` until enabled).
        thermal: Dict[str, Any] = {
            "cpu_c": cpu_c,
            "mainboard_c": None,
            "cavity_c": None,
            "tmc2240": {},
        }
        toolchanger: Dict[str, Any] = {}

        try:
            data = await self.klippy_apis.query_objects({
                "temperature_sensor Mainboard": ["temperature"],
                "temperature_sensor cavity": ["temperature"],
                "tmc2240 stepper_x": ["temperature"],
                "tmc2240 stepper_y": ["temperature"],
                "u1_toolchange_stats": None,
            }) or {}
            mb_t = (data.get("temperature_sensor Mainboard") or {}).get("temperature")
            cav_t = (data.get("temperature_sensor cavity") or {}).get("temperature")
            if mb_t is not None:
                thermal["mainboard_c"] = round(float(mb_t), 1)
            if cav_t is not None:
                thermal["cavity_c"] = round(float(cav_t), 1)
            for key in ("tmc2240 stepper_x", "tmc2240 stepper_y"):
                val = (data.get(key) or {}).get("temperature")
                if val is not None:
                    thermal["tmc2240"][key.split()[-1]] = round(float(val), 1)
            if isinstance(data.get("u1_toolchange_stats"), dict):
                toolchanger = data["u1_toolchange_stats"]
        except Exception:
            pass

        alerts: List[Dict[str, str]] = []
        if emmc.get("pre_eol") in ("0x02", "0x03"):
            alerts.append({
                "code": f"emmc_pre_eol_{emmc['pre_eol']}",
                "severity": "critical" if emmc["pre_eol"] == "0x03" else "warning",
                "message": f"eMMC Pre-EOL status is {emmc['pre_eol_label']}",
            })
        for cg_name, cg in memory["cgroups"].items():
            if cg.get("oom_kills", 0) > 0:
                alerts.append({
                    "code": f"cgroup_oom_{cg_name}",
                    "severity": "warning",
                    "message": f"Service cgroup ext/{cg_name} recorded {cg['oom_kills']} OOM kill(s)",
                })
        if cpu_c is not None and cpu_c >= 80.0:
            alerts.append({
                "code": "cpu_temp_high",
                "severity": "warning",
                "message": f"CPU temperature is {cpu_c} C",
            })
        if modular.get("rolled_back"):
            alerts.append({
                "code": "modular_layer_rolled_back",
                "severity": "warning",
                "message": "Modular extended layer rolled back after boot failure",
            })

        return {
            "emmc": emmc,
            "memory": memory,
            "thermal": thermal,
            "modular_layer": modular,
            "toolchanger": toolchanger,
            "alerts": alerts,
        }

    async def _handle_health(self, web_request: WebRequest) -> Dict[str, Any]:
        return await self._collect()

    def close(self) -> None:
        if self._timer_handle is not None:
            try:
                self._timer_handle.cancel()
            except Exception:
                pass
            self._timer_handle = None


def load_component(config: ConfigHelper) -> U1Health:
    return U1Health(config)
