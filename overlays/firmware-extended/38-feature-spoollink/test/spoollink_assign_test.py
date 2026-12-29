#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

"""Test `/server/spoollink/assign`, how scans and Spoolman filaments are applied,
and Klipper's `spoollink/set` clear.

Loads the real Moonraker and Klipper `spoollink` modules with stubbed
surroundings and an in-memory Spoolman. Stdlib only, needs no server:

    spoollink_assign_test.py
"""
import asyncio
import copy
import importlib.util
import json
import os
import sys
import tempfile
import types
from urllib.parse import parse_qs, urlsplit

import spoolman_test
from spoolman_test import FEATURE_DIR, Response, check

KLIPPER_MODULE = os.path.join(FEATURE_DIR, "root/home/lava/klipper/klippy/extras/spoollink.py")


class ServerError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


# -- Moonraker endpoint --------------------------------------------------------

class Spoolman:
    """The spool routes SpoolLink uses, with the `card_uids` store."""

    def __init__(self, spools):
        self.spools = {i: {"id": i, "filament": {"material": "PLA"},
                           "extra": {"card_uids": json.dumps(uids)}}
                       for i, uids in spools.items()}
        self.fail_patch = False

    def uids(self):
        return {i: json.loads(s["extra"]["card_uids"]) for i, s in self.spools.items()}

    async def get(self, url, enable_cache=True):
        tail = url.rsplit("/", 1)[-1]
        if tail.startswith("spool?"):
            query = parse_qs(urlsplit(url).query)
            limit = int(query["limit"][0])
            offset = int(query["offset"][0])
            page = list(self.spools.values())[offset:offset + limit]
            return Response(200, json.dumps(page).encode())
        spool = self.spools.get(int(tail))
        return Response(200 if spool else 404, json.dumps(spool).encode())

    async def request(self, method, url, body=None):
        if self.fail_patch:
            raise RuntimeError("Spoolman write failed")
        spool = self.spools[int(url.rsplit("/", 1)[-1])]
        spool["extra"].update(body["extra"])
        return Response(200, json.dumps(spool).encode())


class KlippyAPI:
    def __init__(self, info):
        self.info, self.sets, self.fail_set = info, [], False
        self.error, self.gcode = "Klippy request failed", []

    async def query_objects(self, objects):
        return {"filament_detect": {"info": self.info}}

    async def _send_klippy_request(self, endpoint, params):
        if self.fail_set:
            raise ServerError(self.error)
        self.sets.append((endpoint, params))
        return {}

    async def run_gcode(self, script, *args):
        self.gcode.append(script)
        await asyncio.Event().wait()  # the G-code queue is busy


class WebRequest:
    def __init__(self, args):
        self.args = args

    def get_int(self, key):
        return int(self.args[key])

    def get_str(self, key, default):
        return str(self.args.get(key, default))


def load(spools, info=(), **config):
    link = spoolman_test.load_spoollink(**config)
    link.server.error = ServerError
    link.http_client = Spoolman(spools)
    link.klippy_apis = KlippyAPI(list(info))

    async def once(fn, *args, **kwargs):
        return await fn(*args, **kwargs)
    link._retry = once  # no backoff delays
    return link


async def assign(link, **args):
    """The endpoint's result, or its error status and message."""
    try:
        return await asyncio.wait_for(link._handle_assign(WebRequest(args)), 2)
    except ServerError as e:
        return e.status_code, str(e)


async def test_endpoint():
    print("-- validation")
    link = load({5: "AA01"})
    for args in ({"channel": -1, "spool_id": 5}, {"channel": 4, "spool_id": 5},
                 {"channel": 0, "spool_id": -1},
                 {"channel": 0, "spool_id": 0, "card_uid": "../../AA"}):
        check(f"rejects {args}", (await assign(link, **args))[0], 400)
    check("nothing changed", (link.klippy_apis.sets, link.http_client.uids()), ([], {5: "AA01"}))

    print("-- assign")
    link = load({5: "", 6: "AA01"})
    check("with card_uid", await assign(link, channel=1, spool_id=5, card_uid="aa01"),
          {"channel": 1, "spool_id": 5, "card_uid": "AA01"})
    check("card moved", link.http_client.uids(), {5: "AA01", 6: ""})
    endpoint, params = link.klippy_apis.sets[-1]
    check("applied in Klipper", (endpoint, params["channel"], params["info"]["SPOOL_ID"]),
          ("spoollink/set", 1, 5))

    link = load({5: ""}, [{"CARD_UID": 0}, {"CARD_UID": [4, 0xA1, 0xB2]}])
    check("with the channel's card", await assign(link, channel=1, spool_id=5),
          {"channel": 1, "spool_id": 5, "card_uid": "04A1B2"})
    check("card linked", link.http_client.uids(), {5: "04A1B2"})
    for channel in (0, 3):
        check(f"without a card on channel {channel}", await assign(link, channel=channel, spool_id=5),
              {"channel": channel, "spool_id": 5, "card_uid": ""})

    print("-- assign errors")
    link = load({6: "AA01"})
    # A 404 would reach JSON-RPC clients as "Method not found"
    check("unknown spool", await assign(link, channel=0, spool_id=5, card_uid="AA01"),
          (400, "Spool #5 not found in Spoolman"))
    check("nothing applied", link.klippy_apis.sets, [])
    link = load({5: ""})
    link.http_client.fail_patch = True
    check("card not linked", await assign(link, channel=0, spool_id=5, card_uid="AA01"),
          (500, "Card AA01 not linked to spool #5: Spoolman write failed"))
    link = load({5: ""})
    link.klippy_apis.fail_set = True
    check("Klipper error, with G-code busy", await assign(link, channel=0, spool_id=5),
          (500, "Spool #5 could not be applied in Klipper"))

    print("-- clear")
    link = load({5: "AA01,AA02"}, [{"CARD_UID": [0xAA, 1]}])
    check("result", await assign(link, channel=0, spool_id=0),
          {"channel": 0, "spool_id": 0, "card_uid": "AA01"})
    endpoint, params = link.klippy_apis.sets[-1]
    check("cleared in Klipper", (endpoint, params["channel"], params["status"]),
          ("spoollink/set", 0, "clear"))
    check("card unlinked", link.http_client.uids(), {5: "AA02"})
    link.http_client.fail_patch = True
    check("card not unlinked", await assign(link, channel=0, spool_id=0, card_uid="AA02"),
          (500, "Card AA02 not unlinked from spool #5: Spoolman write failed"))
    link.klippy_apis.fail_set = True
    check("Klipper error", await assign(link, channel=0, spool_id=0), (400, "Klippy request failed"))


# -- Scans ---------------------------------------------------------------------

def card(uid, time, sku=0):
    return {"CARD_UID": list(bytes.fromhex(uid)) if uid else 0,
            "CARD_EVENT_TIME": time, "SKU": sku}


async def scan(link, *info, spool_ids=None):
    """Delivers a Klipper status update and waits for what it starts."""
    status = {"filament_detect": {"info": list(info)}}
    if spool_ids is not None:
        status["print_task_config"] = {"filament_spool_id": spool_ids}
    link._handle_status_update(status, 0.)
    await asyncio.sleep(0.05)


def applied(link):
    """(channel, spool ID) of each applied spool, in order."""
    return [(p["channel"], p["info"]["SPOOL_ID"]) for _, p in link.klippy_apis.sets
            if p.get("info")]


async def test_scans():
    print("-- scans")
    link = load({5: "AA01"})
    await scan(link, card("AA01", 1, sku=900123), card("BB01", 1))
    check("known card applied, unknown card not reported", applied(link), [(0, 5)])
    check("no console error", [p["status"] for _, p in link.klippy_apis.sets], ["ok"])
    check("SKU of the tag kept", link.klippy_apis.sets[0][1]["info"]["SKU"], 900123)
    await link._resolve_spool(1, card_uid="BB01")
    check("unknown card reported when asked for", link.klippy_apis.sets[-1][1]["status"], "error")
    link._handle_klippy_disconnect()
    check("SKU forgotten on disconnect", link._channel_sku(0), 0)

    print("-- duplicate tag guard")
    link = load({5: "AA01"})
    with spoolman_test.LogCapture() as records:
        await scan(link, card("AA01", 2), card("", 0))
        await scan(link, card("AA01", 2), card("AA01", 3))
        await scan(link, card("AA01", 2), card("AA01", 3))
    check("second channel skipped", applied(link), [(0, 5)])
    check("logged once", sum("already on ch0" in r.getMessage() for r in records), 1)
    await scan(link, card("AA01", 4), card("AA01", 3))
    check("rescan of the first channel resolves", applied(link), [(0, 5), (0, 5)])
    await scan(link, card("", 5), card("AA01", 3))
    check("spool moved: resolves once the first channel is cleared", applied(link)[2:], [(1, 5)])
    link = load({5: "AA01"})
    await scan(link, card("AA01", 3), card("AA01", 2))
    check("both at once: the first read wins", applied(link), [(1, 5)])
    link = load({5: "AA01"}, [card("AA01", 1), card("AA01", 2)])
    link._klippy_ready = True
    await scan(link, *link.klippy_apis.info)
    link.klippy_apis.sets.clear()
    await link._recover_channels()
    check("recovery skips the second channel", applied(link), [(0, 5)])
    link = load({5: "AA01"}, duplicate_uid_guard=False)
    await scan(link, card("AA01", 2), card("AA01", 3))
    check("guard off", applied(link), [(0, 5), (1, 5)])

    print("-- requested spool only")
    link = load({6: "AA01"})
    error = await link._resolve_spool(0, spool_id=5, card_uid="AA01")
    check("missing spool is an error", "#5 could not be read" in error, True)
    check("the card's spool is not applied", (applied(link), link.http_client.uids()), ([], {6: "AA01"}))

    print("-- one channel at a time")
    link = load({5: "AA01", 6: ""})
    active, most = {0: 0, 1: 0}, {0: 0, 1: 0}
    apply_spool = link._apply_spool

    async def slow_apply(channel, *args, **kwargs):
        active[channel] += 1
        most[channel] = max(most[channel], active[channel])
        overlap.append(sum(active.values()))
        await asyncio.sleep(0.02)
        active[channel] -= 1
        return await apply_spool(channel, *args, **kwargs)

    overlap = []
    link._apply_spool = slow_apply
    await asyncio.gather(link._resolve_spool(0, card_uid="AA01"),
                         link._resolve_spool(0, spool_id=6), link._resolve_spool(1, spool_id=6))
    check("same channel waits, others do not", (most, max(overlap)), ({0: 1, 1: 1}, 2))
    check("applied in order", [spool for ch, spool in applied(link) if ch == 0], [5, 6])

    print("-- Klipper errors")
    for message, hint in (("Klippy request timed out", "could not be updated"),
                          ("webhooks: No registered callback for path 'spoollink/set'", "appears disabled"),
                          ("spoollink not supported", "appears disabled")):
        link = load({5: ""})
        link.klippy_apis.fail_set, link.klippy_apis.error = True, message
        await link._resolve_spool(0, spool_id=5)
        await asyncio.sleep(0)
        check(message, [hint in g for g in link.klippy_apis.gcode], [True])


async def test_filament():
    print("-- Spoolman filament")

    async def info(filament, **config):
        link = load({5: ""}, **config)
        link.http_client.spools[5]["filament"].update(filament)
        await link._resolve_spool(0, spool_id=5)
        return link.klippy_apis.sets[-1][1]["info"]

    def color(i):
        return [i[f"RGB_{n}"] for n in range(1, 6)][:i["COLOR_NUMS"]], i["ALPHA"], i["MULTI_MODE"]

    six = "010000,020000,030000,040000,050000,060000"
    check("six colors are capped", color(await info({"multi_color_hexes": six})),
          ([0x10000, 0x20000, 0x30000, 0x40000, 0x50000], 0xFF, 0))
    check("one color", color(await info({"color_hex": "ff8000"})), ([0xFF8000], 0xFF, 0))
    rgba = await info({"color_hex": "FF800040"})
    check("alpha is last", (color(rgba), rgba["ARGB_COLOR"]), (([0xFF8000], 0x40, 0), 0x40FF8000))
    for direction, mode in (("coaxial", 1), ("longitudinal", 0), (None, 0)):
        check(f"direction {direction}", color(await info(
            {"multi_color_hexes": "FF000080,00FF00", "multi_color_direction": direction})),
            ([0xFF0000, 0xFF00], 0x80, mode))
    check("extended colors off", color(await info(
        {"multi_color_hexes": "FF000080,00FF00", "multi_color_direction": "coaxial"},
        extended_colors=False)), ([0xFF0000, 0xFF00], 0xFF, 0))

    for vendor, default in (("Snapmaker", "Basic"), ("Other", "")):
        for variant, want in ((None, default), ('""', default), ('"-"', ""), ('"None"', ""),
                              ('" - "', ""), ('"Silk"', "Silk")):
            filament = {"vendor": {"name": vendor}, "extra": {"variant": variant}}
            check(f"{vendor} variant {variant}", (await info(filament))["SUB_TYPE"], want)


    print("-- whitespace")
    padded = await info({"material": " PETG ", "vendor": {"name": " Snapmaker "}})
    check("material and vendor stripped", (padded["MAIN_TYPE"], padded["VENDOR"], padded["SUB_TYPE"]),
          ("PETG", "Snapmaker", "Basic"))
    empty = await info({"material": " ", "vendor": {"name": None}})
    check("blank material and vendor", (empty["MAIN_TYPE"], empty["VENDOR"]), ("PLA", "Generic"))

    print("-- tag subtype")

    async def subtype(tag, vendor="Other", variant=None, card_uid="AA01", **config):
        link = load({5: "AA01"}, **config)
        link.http_client.spools[5]["filament"]["vendor"] = {"name": vendor}
        link.http_client.spools[5]["extra"]["card_uids"] = json.dumps("AA01,BB01")
        if variant is not None:
            link.http_client.spools[5]["filament"]["extra"] = {"variant": variant}
        link._channel_info[0] = {**card("AA01", 1), "SUB_TYPE": tag}
        await link._resolve_spool(0, card_uid=card_uid)
        return link.klippy_apis.sets[-1][1]["info"]["SUB_TYPE"]

    for args, want in ((("Silk",), "Silk"), (("Silk", "Snapmaker"), "Silk"), (("Silk", "Other", '""'), "Silk"),
                       (("Silk", "Other", '"Matte"'), "Matte"), (("Silk", "Other", '"-"'), ""),
                       (("Silk", "Snapmaker", '"none"'), ""), (("NONE",), ""), (("",), ""),
                       (("NONE", "Snapmaker"), "Basic")):
        check(f"tag, vendor, variant {args}", await subtype(*args), want)
    check("other card than the one on the channel", await subtype("Silk", card_uid="BB01"), "")
    check("setting off", await subtype("Silk", keep_tag_subtype=False), "")
    check("force generic vendor", await subtype("Silk", force_generic_vendor=True), "")


class ActiveSpool:
    """Moonraker's `spoolman` component: the event arrives after the call."""

    def __init__(self, link):
        self.link, self.spool_id, self.events = link, None, []

    def set_active_spool(self, spool_id):
        if spool_id != self.spool_id:
            self.spool_id = spool_id
            self.events.append(spool_id)

    async def deliver(self):
        """Delivers events until none are left, and Klipper's reply to each assign."""
        applied_before = -1
        while self.events or applied_before != len(self.link.klippy_apis.sets):
            applied_before = len(self.link.klippy_apis.sets)
            for spool_id in [self.events.pop(0) for _ in list(self.events)]:
                self.link._handle_active_spool_set({"spool_id": spool_id})
            await asyncio.sleep(0.01)
            ids = list(self.link._ptc_spool_ids)
            for channel, spool_id in applied(self.link):
                ids[channel] = spool_id
            self.link._handle_status_update({"print_task_config": {"filament_spool_id": ids}}, 0.)
            await asyncio.sleep(0.01)


async def test_fluidd_assign():
    print("-- spool selected in Fluidd")

    async def start(ids, extruder="extruder1", **config):
        link = load({5: "", 6: "", 7: ""}, [card("", 0), card("AA01", 1)], **config)
        active = link.server.components["spoolman"] = ActiveSpool(link)
        link._klippy_ready = True
        link._handle_status_update({"toolhead": {"extruder": extruder},
                                    "print_task_config": {"filament_spool_id": ids}}, 0.)
        await asyncio.sleep(0.01)
        await active.deliver()
        return link, active

    async def select(active, spool_id):
        active.set_active_spool(spool_id)
        await active.deliver()

    link, active = await start([5, 6, 0, 0])
    await select(active, 7)
    check("off by default: back to the toolhead's spool", (applied(link), active.spool_id), ([], 6))

    link, active = await start([5, 6, 0, 0], fluidd_assign=True)
    check("own sync is not assigned", (applied(link), active.spool_id), ([], 6))
    await select(active, 7)
    check("assigned to the active toolhead, once", (applied(link), active.spool_id), ([(1, 7)], 7))
    check("tag linked", link.http_client.uids()[7], "AA01")
    link.klippy_apis.sets.clear()
    await select(active, 5)
    check("spool of another toolhead not assigned", (applied(link), active.spool_id), ([], 7))
    await select(active, None)
    check("clearing does not unload", (applied(link), active.spool_id), ([], 7))
    await select(active, 99)
    check("unknown spool: back to the toolhead's spool", (applied(link), active.spool_id), ([], 7))

    link, active = await start([0, 5, 0, 0], fluidd_assign=True)
    # Two own changes before the event of the first arrives
    for ids in ([0, 6, 0, 0], [0, 0, 0, 0]):
        link._handle_status_update({"print_task_config": {"filament_spool_id": ids}}, 0.)
        await asyncio.sleep(0.01)
    await active.deliver()
    check("late event of an own change is not assigned", (applied(link), active.spool_id), ([], None))
    check("no own change left pending", link._own_active_spools, [])


async def test_refresh_cache():
    print("-- card cache refresh")
    with tempfile.TemporaryDirectory() as cache:
        path = lambda name: os.path.join(cache, name)

        def put(name, data):
            with open(path(name), "w") as f:
                json.dump(data, f)

        def entries():
            found = {}
            for name in sorted(os.listdir(cache)):
                if name.endswith(".json"):
                    with open(path(name)) as f:
                        found[name[:-5]] = json.load(f)["id"]
            return found

        def fill():
            for uid, spool_id in (("AA01", 9), ("AA02", 6), ("AA03", 8), ("AA04", 5)):
                put(f"{uid}.json", {"id": spool_id})
            put("notes.json", {"id": 0})

        spools = {5: "AA01,AA04", 6: "AA02", 7: "AA04"}
        link = load(spools, cache_dir=cache)
        fill()
        await link._refresh_cache()
        check("moved card updated, unknown card dropped, others kept", entries(),
              {"AA01": 5, "AA02": 6, "AA04": 5, "notes": 0})
        before = os.stat(path("AA01.json")).st_mtime_ns
        await link._refresh_cache()
        check("unchanged entry not written", os.stat(path("AA01.json")).st_mtime_ns, before)

        async def failing(url, enable_cache=True):
            return Response(500, b"database locked")
        fill()
        want, get = entries(), link.http_client.get
        link.http_client.get = failing
        with spoolman_test.LogCapture() as records:
            await link._refresh_cache()
        check("Spoolman error: nothing touched", entries(), want)
        check("error text logged", any("database locked" in r.getMessage() for r in records), True)

        async def scanned_meanwhile(url, enable_cache=True):
            put("AA03.json", {"id": 10})
            return await get(url)
        link.http_client.get = scanned_meanwhile
        await link._refresh_cache()
        check("entry written by a scan meanwhile is kept", entries().get("AA03"), 10)

        link = load(spools, cache_dir=cache, tag_store="native")
        fill()

        async def no_version(url, enable_cache=True):
            return Response(500, b"") if url.endswith("/info") else await get(url)
        link.http_client.get = no_version
        await link._refresh_cache()
        check("native tags not confirmed: nothing touched", entries(), want)

    with tempfile.TemporaryDirectory() as cache:
        spools = {i: "BB02" if i == 2201 else "" for i in range(1, 2501)}
        link = load(spools, cache_dir=cache)
        put("BB02.json", {"id": 10})
        put("BB03.json", {"id": 3})
        await link._refresh_cache()
        check("cache reconciles across 2500 spools", entries(), {"BB02": 2201})
        matches = await link._spoolman_find_by_card("bb02")
        check("card lookup reaches the third page", [spool["id"] for spool in matches], [2201])

        get = link.http_client.get
        offsets = []

        async def repeats_page(url, enable_cache=True):
            offsets.append(int(parse_qs(urlsplit(url).query)["offset"][0]))
            return await get(url.replace(f"offset={offsets[-1]}", "offset=0"), enable_cache)

        link.http_client.get = repeats_page
        try:
            await asyncio.wait_for(link._spoolman_find_by_card("BB02"), timeout=1)
        except RuntimeError as exc:
            check("repeated page error", str(exc), "Spoolman repeated spool #1 at offset 1000")
        else:
            check("repeated page error", None, RuntimeError)
        check("lookup stopped at the first repeated page", offsets, [0, 1000])

        async def no_retry(fn):
            return await fn()

        link._retry = no_retry
        await link._refresh_cache()
        check("repeated page leaves cache intact", entries(), {"BB02": 2201})

    async def started(**config):
        link = load({}, **config)
        calls = []

        async def subscribe(*args):
            return {}

        async def refresh():
            calls.append(1)
        link.klippy_apis.subscribe_objects, link._refresh_cache = subscribe, refresh
        await link._handle_klippy_ready()
        await asyncio.sleep(0)
        return len(calls)
    check("runs when Klipper is ready", await started(), 1)
    check("setting off", await started(cache_reconcile=False), 0)


async def test_no_tag_read():
    print("-- read with no tag")

    async def setup(**config):
        link = load({5: "CC01", 6: ""}, **config)
        active = []
        link.server.components["spoolman"] = type(
            "Spoolman", (), {"set_active_spool": lambda self, spool_id: active.append(spool_id)})()
        return link, active

    link, active = await setup()
    clock = [0.]
    ptc = [0, 0, 0, 0]

    async def settle():
        for _ in range(3):
            tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            if not tasks:
                break
            await asyncio.gather(*tasks)

    async def read(ch, uid=None, card_type="", target=None, state=None):
        l = target or link
        ids = ptc if state is None else state
        clock[0] += 1.
        info = {"CARD_UID": uid or 0, "CARD_TYPE": card_type,
                "OFFICIAL": False, "CARD_EVENT_TIME": clock[0]}
        infos = [{"CARD_EVENT_TIME": 0}] * 4
        infos[ch] = info
        before = len(l.klippy_apis.sets)
        l._handle_status_update({"filament_detect": {"info": infos}}, 0.)
        await settle()
        sets = [p for _, p in l.klippy_apis.sets[before:]]
        for p in sets:
            if p["status"] == "ok":
                ids[p["channel"]] = (p.get("info") or {}).get("SPOOL_ID", 0)
            elif p["status"] == "clear":
                ids[p["channel"]] = 0
        l._handle_status_update({"print_task_config": {"filament_spool_id": list(ids)}}, 0.)
        await settle()
        return sets

    def cleared(sets, ch):
        return [s.get("info") == {} and "cleared" in s["message"] for s in sets
                if s["channel"] == ch]

    link._handle_status_update({"print_task_config": {"filament_spool_id": list(ptc)}}, 0.)
    await settle()
    active.clear()  # the first sync sets no active spool
    sets = await read(0, [0xCC, 0x01], "NTAG")
    check("card read loads its spool", [s["info"]["SPOOL_ID"] for s in sets], [5])
    sets = await read(0)
    check("no tag after a card: spool cleared", (cleared(sets, 0), ptc[0]), ([True], 0))
    check("active spool on extruder 0 set, then cleared", active, [5, None])
    check("no tag again: nothing more to clear", await read(0), [])

    await link._resolve_spool(1, spool_id=6)
    ptc[1] = 6
    link._handle_status_update({"print_task_config": {"filament_spool_id": list(ptc)}}, 0.)
    check("no tag after SET_SPOOL_ID on an empty channel: spool kept",
          (await read(1), ptc[1]), ([], 6))

    del link.server.components["spoolman"]
    await read(0, [0xCC, 0x01], "NTAG")
    check("card reloads its spool without Moonraker's spoolman component", ptc[0], 5)
    check("tag answered, no UID read: spool kept",
          (await read(0, card_type="NTAG"), ptc[0]), ([], 5))
    sets = await read(0)
    check("then no tag: cleared", cleared(sets, 0), [True])

    await read(2, [0xCC, 0x01], "M1")
    ptc[2] = 6
    link._handle_status_update({"print_task_config": {"filament_spool_id": list(ptc)}}, 0.)
    check("spool changed elsewhere since the card: kept", (await read(2), ptc[2]), ([], 6))

    await read(3, [0xCC, 0x01], "NTAG")
    link._handle_klippy_disconnect()
    link._handle_status_update({"print_task_config": {"filament_spool_id": list(ptc)}}, 0.)
    check("first read after a Klipper restart: kept", (await read(3), ptc[3]), ([], 5))

    await read(3, [0xCC, 0x01], "NTAG")
    await link._resolve_spool(3, spool_id=6, card_uid="CC01")
    ptc[3] = 6
    link._handle_status_update({"print_task_config": {"filament_spool_id": list(ptc)}}, 0.)
    sets = await read(3)
    check("SET_SPOOL_ID with the card on the channel, then no tag: cleared",
          (cleared(sets, 3), ptc[3]), ([True], 0))

    # Direct assign clear drops _card_spools for that channel
    await read(0, [0xCC, 0x01], "NTAG")
    await assign(link, channel=0, spool_id=0)
    check("direct clear removes card spool tracking", 0 in link._card_spools, False)

    # clear_missing_card=False disables clearing
    off_link, _ = await setup(clear_missing_card=False)
    off_ptc = [0, 0, 0, 0]
    off_link._handle_status_update({"print_task_config": {"filament_spool_id": list(off_ptc)}}, 0.)
    await settle()
    await read(0, [0xCC, 0x01], "NTAG", target=off_link, state=off_ptc)
    check("clear_missing_card=False keeps card-loaded spool",
          (await read(0, target=off_link, state=off_ptc), off_ptc[0]), ([], 5))


async def test_drops():
    print("-- spool drops")

    async def drops(**config):
        link = load({}, **config)
        with spoolman_test.LogCapture() as records:
            await scan(link, card("AA01", 1, sku=7), spool_ids=[5, 6])
            await scan(link, card("", 2), spool_ids=[0, 6])
            link._handle_klippy_disconnect()  # a spool lost in a Klipper restart
            await scan(link, card("", 0), spool_ids=[0, 0])
        return [json.loads(r.getMessage().split("spool drop: ")[1]) for r in records
                if "spool drop: " in r.getMessage()]

    check("off by default", await drops(), [])
    check("logged", await drops(log_spool_drops=True), [
        {"ch": 0, "spool_id": 5, "CARD_UID": "", "SKU": 0, "CARD_EVENT_TIME": 2,
         "klippy_ready": False, "spoolman_connected": False},
        {"ch": 1, "spool_id": 6, "CARD_UID": "", "SKU": 0, "CARD_EVENT_TIME": 0,
         "klippy_ready": False, "spoolman_connected": False}])


async def test_startup():
    print("-- startup")
    link = load({})
    blocked = asyncio.Event()

    async def hang(*args, **kwargs):
        await blocked.wait()
        raise RuntimeError("unreachable")
    link.http_client.get = hang
    await asyncio.wait_for(link.component_init(), 1)
    check("does not wait for Spoolman", link._init_task.done(), False)
    blocked.set()
    await link._init_task


# -- Klipper `spoollink/set` ---------------------------------------------------

class PrintTaskConfig:
    config_path = "print_task.json"

    def __init__(self, config):
        self.print_task_config, self.calls = config, []

    def get_print_task_config(self):
        return copy.deepcopy(self.print_task_config)

    def backup_filament_info(self, channel):
        self.calls.append(("backup", channel))

    def update_filament_edit_flag(self):
        self.calls.append("edit flag")


class Printer:
    """Also the `gcode` and `webhooks` objects. It has no `run_script`, so a
    G-code command would fail the test."""

    def __init__(self, ptc):
        self.ptc, self.saved = ptc, []

    def lookup_object(self, name):
        return self.ptc if name == "print_task_config" else self

    def register_endpoint(self, *args):
        pass

    def has_remote_method(self, name):
        return True

    def respond_raw(self, message):
        pass

    def update_snapmaker_config_file(self, path, config, default):
        self.saved.append((path, copy.deepcopy(config)))
        return True


class KlipperRequest:
    error = ServerError

    def __init__(self, params):
        self.params, self.response = params, None

    def get(self, key, default=None):
        return self.params.get(key, default)

    get_int = get_str = get

    def send(self, data):
        self.response = data


def test_klipper_clear():
    print("-- Klipper clear")
    sys.modules["extras"] = types.SimpleNamespace(
        filament_protocol=None, print_task_config=types.SimpleNamespace(
            PHYSICAL_EXTRUDER_NUM=4, DEFAULT_PRINT_TASK_CONFIG={}))
    spec = importlib.util.spec_from_file_location("extras.spoollink", KLIPPER_MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    before = {"filament_vendor": ["Generic"] * 4, "filament_official": [True] * 4,
              "filament_sku": [7] * 4, "filament_spool_id": [1, 2, 3, 4]}
    after = {**before, "filament_official": [True, False, True, True],
             "filament_sku": [7, 0, 7, 7], "filament_spool_id": [1, 0, 3, 4]}
    ptc = PrintTaskConfig(copy.deepcopy(before))
    printer = Printer(ptc)
    link = module.SpoolLink(types.SimpleNamespace(get_printer=lambda: printer))

    def clear(channel):
        request = KlipperRequest({"channel": channel, "status": "clear", "message": "cleared"})
        link._handle_set(request)
        return request.response

    try:
        clear(4)
        check("bad channel rejected", False, True)
    except ServerError:
        check("bad channel rejected", (ptc.print_task_config, printer.saved), (before, []))
    check("response", clear(1), {})
    check("fields", ptc.print_task_config, after)
    check("backup and edit flag", ptc.calls, [("backup", 1), "edit flag"])
    check("saved", printer.saved, [("print_task.json", after)])


async def test_status_endpoint():
    print("-- status")
    link = load({})
    link._spoolman_connected = True
    res = await link._handle_status(WebRequest({}))
    check("status default", res, {
        "enabled": True,
        "spoolman_connected": True,
        "mirror_location": False,
        "printer_name": link._printer_name,
        "tag_store": "card_uids",
        "assign_supported": True,
    })
    link._spoolman_connected = False
    link._mirror_location = True
    link._tag_api = True
    link._printer_name = "u1-lab"
    res2 = await link._handle_status(WebRequest({}))
    check("status updated", res2, {
        "enabled": True,
        "spoolman_connected": False,
        "mirror_location": True,
        "printer_name": "u1-lab",
        "tag_store": "native",
        "assign_supported": True,
    })


def main():
    for test in (test_endpoint, test_status_endpoint, test_scans, test_filament, test_fluidd_assign, test_refresh_cache,
                 test_no_tag_read, test_drops, test_startup):
        asyncio.run(test())
    test_klipper_clear()
    print(f"\n{spoolman_test._passes} passed, {spoolman_test._failures} failed")
    return 1 if spoolman_test._failures else 0


if __name__ == "__main__":
    sys.exit(main())
