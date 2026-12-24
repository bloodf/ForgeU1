# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @BorjaLL

# Writes OpenSpool tags to NTAG215/216 through the built-in FM175xx reader.
# Loaded by `filament_detect.py` when `[components] rfid_tag_writer` is enabled.
# Tag access runs as a raw job on the reader thread; see docs/design/rfid.md#writing-tags.

import json
import logging
import math
import threading
import time

from . import filament_protocol
from . import filament_protocol_ndef

# Pages this writer may change: user memory present on both NTAG215 and NTAG216
USER_FIRST_PAGE = 4
USER_LAST_PAGE = 127
# Page 4 while the other pages are written, tried in this order: the first
# with which every torn page write reads as the old data, none or the new
BLANK_HEADERS = ([0x03, 0x00, 0xFE, 0x00],  # empty NDEF message, then terminator
                 [0xFE, 0x00, 0x00, 0x00],  # terminator
                 [0xFE, 0xFE, 0xFE, 0xFE])
BLANK_HEADER = BLANK_HEADERS[0]
# The printer's scan reads pages 0-134 (13-patch-rfid patch 01) and parses that
READER_IMAGE_BYTES = 540
MIME_TYPE = b'application/json'

# Full GET_VERSION answer -> (name, capability container, dynamic lock page).
# The configuration pages CFG0 and CFG1 follow the dynamic lock page.
NTAG_MODELS = {
    (0x00, 0x04, 0x04, 0x02, 0x01, 0x00, 0x11, 0x03):
        ('NTAG215', [0xE1, 0x10, 0x3E, 0x00], 0x82),
    (0x00, 0x04, 0x04, 0x02, 0x01, 0x00, 0x13, 0x03):
        ('NTAG216', [0xE1, 0x10, 0x6D, 0x00], 0xE2),
}
NTAG213_VERSION = (0x00, 0x04, 0x04, 0x02, 0x01, 0x00, 0x0F, 0x03)
SAK_NTAG = 0x00
SAK_MIFARE_CLASSIC_1K = 0x08
# raw_* errors (FM175XX_*). ERR_NO_TAG from raw_activate means that no tag
# answered the wake-up; from raw_read_pages and raw_write_page, that the
# selected tag did not answer.
ERR_NO_TAG = -20
ERR_WRITE_NAK = -30
# Page write or read-back errors after which the tag is selected again and
# the write retried. Any other error, such as a collision, ends the job.
RETRY_ERRORS = (ERR_NO_TAG, ERR_WRITE_NAK)

# print_stats states in which tags may be written; anything else is refused
IDLE_PRINT_STATES = ('standby', 'complete', 'cancelled', 'error')

WRITE_RETRIES = 3
PEEK_TIMEOUT = 60.
WRITE_TIMEOUT = 120.
# FILAMENT_TAG_WRITE waits this long for the tag check and the write plan, so
# a refusal is reported before the command returns. A job still checking
# after it reports its result when it ends.
START_WAIT = 30.
HEX_DIGITS = '0123456789ABCDEF'

class TagError(Exception):
    pass

class NoTagError(TagError):
    """No tag answered the wake-up. For a peek this is a result, not a fault."""
    pass

def format_uid(uid):
    return ''.join('%02X' % b for b in uid)

def parse_hex(text, sizes, what):
    text = text.upper()
    if len(text) not in sizes or any(c not in HEX_DIGITS for c in text):
        raise ValueError("%s must be %s hex digits" % (
            what, ' or '.join(str(n) for n in sizes)))
    return text

def parse_uid(text):
    return list(bytes.fromhex(parse_hex(text.replace(':', ''), (8, 14, 20), "UID")))

def parse_color(text):
    text = text.strip()
    return parse_hex(text[1:] if text.startswith('#') else text, (6,), "colour")

def build_openspool_payload(fields):
    """OpenSpool JSON (openspool.io/rfid.html) plus the U1 extended fields
    read by filament_protocol_ndef. `fields` keys: type, color_hex, brand,
    subtype, min_temp, max_temp, bed_min_temp, bed_max_temp, alpha, weight,
    diameter, additional_color_hexes."""
    data = {'protocol': 'openspool', 'version': '1.0',
            'type': fields['type'], 'color_hex': fields['color_hex'],
            'brand': fields.get('brand') or 'Generic'}
    for key in ('min_temp', 'max_temp', 'bed_min_temp', 'bed_max_temp'):
        if fields.get(key) is not None:
            data[key] = str(int(fields[key]))
    for key in ('subtype', 'alpha', 'weight', 'diameter'):
        if fields.get(key) is not None:
            if isinstance(fields[key], float) and not math.isfinite(fields[key]):
                raise ValueError("%s must be a finite number" % key.upper())
            data[key] = fields[key]
    if fields.get('additional_color_hexes'):
        data['additional_color_hexes'] = list(fields['additional_color_hexes'])
    return json.dumps(data, separators=(',', ':'), allow_nan=False).encode('ascii')

def encode_ndef_tlv(payload):
    """One NDEF MIME record (TNF 2) in an NDEF message TLV, then a terminator TLV."""
    if len(payload) < 256:
        record = bytes([0xD2, len(MIME_TYPE), len(payload)])  # MB ME SR, TNF 2
    else:
        record = bytes([0xC2, len(MIME_TYPE)]) + len(payload).to_bytes(4, 'big')
    record += MIME_TYPE + payload
    if len(record) < 0xFF:
        tlv = bytes([0x03, len(record)])
    else:
        tlv = bytes([0x03, 0xFF]) + len(record).to_bytes(2, 'big')
    return tlv + record + b'\xFE'

def tlv_to_pages(tlv):
    data = bytes(tlv) + b'\x00' * (-len(tlv) % 4)
    pages = [list(data[i:i + 4]) for i in range(0, len(data), 4)]
    if USER_FIRST_PAGE + len(pages) - 1 > USER_LAST_PAGE:
        raise TagError("tag data is %d bytes, at most %d fit"
                       % (len(tlv), (USER_LAST_PAGE - USER_FIRST_PAGE + 1) * 4))
    return pages

def user_area_empty(data):
    """True when the TLVs up to the terminator (or the end of `data`) are only
    NULL TLVs, lock and memory control TLVs of the Type 2 form (1-byte length
    3) and empty NDEF message TLVs. Anything else, including a proprietary or
    reserved TLV, is data."""
    i = 0
    while i < len(data):
        tag = data[i]
        if tag == 0x00:  # NULL TLV
            i += 1
        elif tag == 0xFE:  # terminator
            return True
        elif tag in (0x01, 0x02):  # lock or memory control TLV
            if data[i + 1:i + 2] != [0x03] or i + 5 > len(data):
                return False
            i += 5
        elif tag == 0x03:  # NDEF message TLV, empty: 03 00 or 03 FF 00 00
            if data[i + 1:i + 2] == [0x00]:
                i += 2
            elif data[i + 1:i + 4] == [0xFF, 0x00, 0x00]:
                i += 4
            else:
                return False
        else:
            return False
    return True

def parse_tag_image(image):
    """The OpenSpool info the printer's scan reads from a tag image from
    page 0, or None."""
    error, info = filament_protocol_ndef.ndef_proto_data_parse(list(image[:READER_IMAGE_BYTES]))
    if error != filament_protocol.FILAMENT_PROTO_OK:
        return None
    return info

def describe(info):
    return "%s %s %s #%06X" % (info.get('VENDOR'), info.get('MAIN_TYPE'),
                               info.get('SUB_TYPE'), info.get('RGB_1', 0))

# Tag operations. They run on the reader thread through the raw_* methods of
# fm175xx_reader and raise TagError on any refusal or failure. `guard` raises
# when the job must stop (cancel, or a print running).

def activate(reader, channel, uid=None, guard=None):
    if guard:
        guard()
    err, got, sak = reader.raw_activate(channel)
    if err == ERR_NO_TAG:
        raise NoTagError("no tag on channel %d" % channel)
    if err != 0 or not got:
        raise TagError("no single tag answered on channel %d (error %d)"
                       % (channel, err))
    if uid is not None and got != uid:
        raise TagError("tag UID changed on channel %d: expected %s, got %s"
                       % (channel, format_uid(uid), format_uid(got)))
    return got, sak

def read_pages(reader, first, last, guard=None):
    data = []
    for page in range(first, last + 1, 4):
        if guard:
            guard()
        err, block = reader.raw_read_pages(page)
        if err != 0 or block is None or len(block) != 16:
            raise TagError("read of page %d failed (error %d)" % (page, err))
        data += block
    return data[:(last - first + 1) * 4]

def check_sibling(reader, channel, uid, guard=None):
    # Channels 0/1 and 2/3 share one reader chip; the other coil can wake the
    # same tag. Only no answer, or one other tag, is accepted there.
    sibling = channel ^ 1
    if guard:
        guard()
    err, got, _ = reader.raw_activate(sibling)
    if err == ERR_NO_TAG:
        return
    if err != 0 or not got:
        raise TagError("channel %d answered with error %d, a tag may reach both coils"
                       % (sibling, err))
    if got == uid:
        raise TagError("tag %s also answers on channel %d" % (format_uid(uid), sibling))

def identify(reader, sak, guard=None):
    """Returns (model, layout, reason) for the selected tag. `layout` holds
    every byte the write depends on: GET_VERSION, pages 0-3, the dynamic lock
    page, CFG0 and CFG1. It is None when the tag may not be written."""
    if sak == SAK_MIFARE_CLASSIC_1K:
        return 'MIFARE Classic', None, "MIFARE Classic tags are not written"
    if sak != SAK_NTAG:
        return 'unknown', None, "unknown tag type (SAK 0x%02X)" % sak
    version = reader.raw_get_version()
    version = tuple(version) if version else None
    if version == NTAG213_VERSION:
        return 'NTAG213', None, "NTAG213 is too small, use NTAG215 or NTAG216"
    if version not in NTAG_MODELS:
        return 'unknown', None, "not an NTAG215 or NTAG216 (GET_VERSION %s)" % (
            format_uid(version) if version else 'no answer')
    model, cc, dyn_lock_page = NTAG_MODELS[version]
    area_last = USER_FIRST_PAGE - 1 + cc[2] * 2  # last page of the CC data area
    head = read_pages(reader, 0, 3, guard)
    # One READ per page: a READ that runs into a read-protected page wraps to
    # page 0, so only the first page of each answer is used.
    config = []
    for page in range(dyn_lock_page, dyn_lock_page + 3):
        if guard:
            guard()
        try:
            config.append(read_pages(reader, page, page))
        except TagError:
            return model, None, "lock and configuration pages are not readable"
    dyn_lock, cfg0, cfg1 = config
    layout = {'version': version, 'head': head, 'config': dyn_lock + cfg0 + cfg1,
              'area_last': area_last}
    if head[12:16] != cc:
        reason = "capability container %s is not the %s one (%s)" % (
            format_uid(head[12:16]), model, format_uid(cc))
    elif head[0] == 0xE1:
        # filament_protocol_ndef takes byte 0 = E1 for a CC at page 0
        reason = "UID starts with E1, the NDEF parser would misread the tag"
    elif head[10] or head[11]:
        reason = "static lock bits are set"
    elif dyn_lock[0] or dyn_lock[1] or dyn_lock[2]:
        reason = "dynamic lock bits are set"
    elif cfg0[0] & 0xC0:
        reason = "UID or counter mirror is on"
    elif cfg0[3] <= area_last:
        reason = "password protection starts at page %d" % cfg0[3]
    else:
        return model, layout, None
    return model, None, reason

def _tlv_used_bytes(data):
    """Bytes occupied by TLVs in `data` up to and including the terminator."""
    i = 0
    while i < len(data):
        tag = data[i]
        if tag == 0x00:
            i += 1
        elif tag == 0xFE:
            return i + 1
        elif tag in (0x01, 0x02):
            if i + 2 > len(data):
                return len(data)
            i += 2 + data[i + 1]
        elif tag == 0x03:
            if i + 2 > len(data):
                return len(data)
            length = data[i + 1]
            if length == 0xFF:
                if i + 4 > len(data):
                    return len(data)
                length = (data[i + 2] << 8) | data[i + 3]
                i += 4 + length
            else:
                i += 2 + length
        else:
            return len(data)
    return i


def _free_bytes(res):
    if res.get('reason') is not None or res.get('user') is None:
        return 0
    capacity = (USER_LAST_PAGE - USER_FIRST_PAGE + 1) * 4
    if res.get('empty'):
        return capacity
    return max(0, capacity - _tlv_used_bytes(res['user']))


def _format_openspool(info):
    if info is None:
        return None
    out = {}
    for key, val in info.items():
        if key in ('CARD_UID',):
            continue
        if isinstance(val, (str, int, float, bool)) or val is None:
            out[key] = val
    return out


def _error_code_for(err, timed_out=False, cancelled=False):
    if isinstance(err, NoTagError):
        return 'no_tag'
    if timed_out:
        return 'timeout'
    if cancelled:
        return 'cancelled'
    text = str(err).lower()
    if 'disabled' in text:
        return 'reader_disabled'
    if 'still running' in text or 'busy' in text:
        return 'busy'
    if 'printer state' in text:
        return 'printing'
    if 'no tag' in text:
        return 'no_tag'
    if any(k in text for k in ('ntag213', 'mifare', 'not an ntag', 'unknown tag')):
        return 'unsupported_chip'
    if any(k in text for k in ('lock', 'password', 'mirror', 'capability container')):
        return 'locked'
    if 'timed out' in text or 'timeout' in text:
        return 'timeout'
    if 'cancelled' in text:
        return 'cancelled'
    return 'write_failed'


def _reason_error_code(reason):
    if not reason:
        return None
    text = reason.lower()
    if any(k in text for k in ('ntag213', 'mifare', 'not an ntag', 'unknown tag')):
        return 'unsupported_chip'
    if any(k in text for k in ('lock', 'password', 'mirror', 'capability container', 'starts with e1')):
        return 'locked'
    return 'unsupported_chip'


def inspect(reader, channel, uid=None, guard=None):
    """Identify the tag on `channel`. Returns a dict; 'reason' is None when
    the tag may be written. The tag stays selected."""
    uid, _ = activate(reader, channel, uid, guard)
    check_sibling(reader, channel, uid, guard)
    uid, sak = activate(reader, channel, uid, guard)
    res = {'uid': uid, 'model': 'unknown', 'reason': None, 'empty': None,
           'info': None, 'layout': None, 'user': None}
    res['model'], res['layout'], res['reason'] = identify(reader, sak, guard)
    if res['reason']:
        if res['model'] == 'NTAG213':
            try:
                head = read_pages(reader, 0, 3, guard)
                user = read_pages(reader, USER_FIRST_PAGE, 39, guard)
                res['user'] = user
                res['info'] = parse_tag_image(head + user)
                res['empty'] = res['info'] is None and user_area_empty(user)
            except TagError:
                pass
        return res
    # The whole CC data area (NTAG216: 872 bytes), though only pages 4-127
    # are written
    res['user'] = read_pages(reader, USER_FIRST_PAGE, res['layout']['area_last'], guard)
    res['info'] = parse_tag_image(res['layout']['head'] + res['user'])
    res['empty'] = res['info'] is None and user_area_empty(res['user'])
    return res

def reselect(reader, channel, uid, layout, user, page, data, guard):
    """Select the tag again and check it is the one inspected: same sibling
    rule, UID, model, capability container, locks and configuration, and
    the data area as `user` (the inspected data with the pages written so
    far), except `page`, the one being written, which must hold its value
    in `user` or `data`."""
    check_sibling(reader, channel, uid, guard)
    _, sak = activate(reader, channel, uid, guard)
    _, now, reason = identify(reader, sak, guard)
    if now != layout:
        raise TagError("tag on channel %d is not the inspected one after reselection: %s"
                       % (channel, reason or "version, pages 0-3 or configuration differ"))
    got = read_pages(reader, USER_FIRST_PAGE, layout['area_last'], guard)
    i = (page - USER_FIRST_PAGE) * 4
    if got[:i] + got[i + 4:] != user[:i] + user[i + 4:]:
        raise TagError("tag on channel %d is not the inspected one after reselection: "
                       "user pages differ" % channel)
    if got[i:i + 4] not in (user[i:i + 4], list(data)):
        raise TagError("tag on channel %d is not the inspected one after reselection: "
                       "page %d holds neither its old nor its new data" % (channel, page))

def write_order(pages, blank):
    """Page 4 blanked first and written last, so a write that stops part way
    leaves page 4 blank."""
    order = [(USER_FIRST_PAGE, list(blank))]
    order += [(USER_FIRST_PAGE + i, pages[i]) for i in range(1, len(pages))]
    return order + [(USER_FIRST_PAGE, pages[0])]

class _ThreadLogFilter(logging.Filter):
    # Drops this thread's log lines: the NDEF parser logs a dump per call
    def __init__(self):
        super().__init__()
        self.thread = threading.get_ident()

    def filter(self, record):
        return record.thread != self.thread

def torn_states_read(head, user, order, allowed, guard=None):
    """True when, at every write of `order` on the data area `user`, every
    mix of old and new bytes of the page reads with the printer's parser
    as one of `allowed`."""
    user = list(user)
    for page, data in order:
        if guard:
            guard()
        i = (page - USER_FIRST_PAGE) * 4
        old = user[i:i + 4]
        mixes = {tuple(data[b] if mask >> b & 1 else old[b] for b in range(4))
                 for mask in range(16)}
        mixes.discard(tuple(old))  # the state before this write
        for mix in mixes:
            user[i:i + 4] = mix
            if parse_tag_image(head + user) not in allowed:
                return False
        user[i:i + 4] = list(data)
    return True

def plan_write(head, old_user, pages, guard=None):
    """Check before any write that the new data parses as OpenSpool with this
    tag's pages 0-3 and data past it, and choose the blank page 4 with which
    a write torn at any page, with any of its bytes written, reads as the
    old data, nothing, or the new data. Returns (expected parse of the
    written tag, write order)."""
    new = [b for p in pages for b in p]
    expected = parse_tag_image(head + new + old_user[len(new):])
    if expected is None:
        raise TagError("the new tag data does not parse as OpenSpool, nothing written")
    allowed = [None, parse_tag_image(head + old_user), expected]
    blanks = list(BLANK_HEADERS)
    if old_user[0:4] not in blanks:
        blanks.append(old_user[0:4])  # page 4 left as it is until the end
    quiet = _ThreadLogFilter()
    root = logging.getLogger()
    root.addFilter(quiet)
    try:
        for blank in blanks:
            order = write_order(pages, blank)
            if torn_states_read(head, old_user, order, allowed, guard):
                return expected, order
    finally:
        root.removeFilter(quiet)
    raise TagError("a write torn part way could make the tag read as other data, nothing written")

def write_page(reader, channel, uid, layout, user, page, data, guard):
    """Write one page and read it back. A NAK, no answer or a read-back
    mismatch is retried after `reselect`; any other error, such as a
    collision, ends the job at once. `user` is updated with the page."""
    for attempt in range(WRITE_RETRIES):
        if attempt:
            reselect(reader, channel, uid, layout, user, page, data, guard)
        guard()
        err = reader.raw_write_page(page, data)
        if err == 0:
            err, block = reader.raw_read_pages(page)
            if err == 0 and block is not None and block[0:4] == list(data):
                i = (page - USER_FIRST_PAGE) * 4
                user[i:i + 4] = list(data)
                return
        if err not in RETRY_ERRORS and err != 0:
            raise TagError("write of page %d failed with error %d, not retried" % (page, err))
    raise TagError("write of page %d failed" % page)

def write_tag(reader, channel, uid, pages, overwrite, guard, progress=None, started=None):
    """Write `pages` from page 4 on, in the order from `plan_write`. `started`
    is called once the checks have passed, before the first page write."""
    res = inspect(reader, channel, uid, guard)
    if res['reason']:
        raise TagError(res['reason'])
    if not res['empty'] and not overwrite:
        raise TagError("tag already holds data, use OVERWRITE=1 to replace it")
    layout = res['layout']
    user = list(res['user'])
    expected, order = plan_write(layout['head'], res['user'], pages, guard)
    if started:
        started()
    for n, (page, data) in enumerate(order):
        write_page(reader, channel, uid, layout, user, page, data, guard)
        if progress:
            progress(n + 1, len(order))
    head = read_pages(reader, 0, 3)
    user = read_pages(reader, USER_FIRST_PAGE, USER_FIRST_PAGE + len(pages) - 1)
    if head != layout['head'] or user != [b for p in pages for b in p]:
        raise TagError("read-back does not match the written data")
    if parse_tag_image(head + user + res['user'][len(user):]) != expected:
        raise TagError("written tag does not parse as the planned OpenSpool record")
    return expected

class FilamentTagWriter:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.gcode = self.printer.lookup_object('gcode')
        self.reader = None
        self.print_stats = None
        # The running job. It is kept until the reader has finished it, even
        # after a timeout, so no second job can start under it.
        self.job = None
        self.status = {'state': 'idle', 'channel': -1, 'uid': '',
                       'progress': 0, 'total': 0, 'message': ''}
        self.last_result = {
            'channel': -1,
            'state': 'idle',
            'uid': '',
            'chip': '',
            'writable': False,
            'free_bytes': 0,
            'current_openspool': None,
            'progress': 0,
            'total': 0,
            'error_code': None,
            'message': '',
        }
        self.poll_timer = self.reactor.register_timer(self._poll_job)
        self.printer.register_event_handler('klippy:ready', self._handle_ready)
        self.gcode.register_command('FILAMENT_TAG_PEEK', self.cmd_FILAMENT_TAG_PEEK,
                                    desc=self.cmd_FILAMENT_TAG_PEEK_help)
        self.gcode.register_command('FILAMENT_TAG_WRITE', self.cmd_FILAMENT_TAG_WRITE,
                                    desc=self.cmd_FILAMENT_TAG_WRITE_help)
        self.gcode.register_command('FILAMENT_TAG_CANCEL', self.cmd_FILAMENT_TAG_CANCEL,
                                    desc=self.cmd_FILAMENT_TAG_CANCEL_help)
        webhooks = self.printer.lookup_object('webhooks', None)
        if webhooks is not None:
            webhooks.register_endpoint('filament_tag_writer/peek', self._wh_peek)
            webhooks.register_endpoint('filament_tag_writer/write', self._wh_write)
            webhooks.register_endpoint('filament_tag_writer/cancel', self._wh_cancel)
            webhooks.register_endpoint('filament_tag_writer/status', self._wh_status)

    def _snapshot(self):
        out = dict(self.last_result)
        out['progress'] = self.status.get('progress', 0)
        out['total'] = self.status.get('total', 0)
        return out

    def _set_result(self, **kwargs):
        self.last_result.update(kwargs)

    def _handle_ready(self):
        self.reader = self.printer.lookup_object('fm175xx_reader', None)
        self.print_stats = self.printer.lookup_object('print_stats', None)

    def get_status(self, eventtime=None):
        return dict(self.status)

    def _print_idle(self):
        state = getattr(self.print_stats, 'state', None)
        return state in IDLE_PRINT_STATES, state

    def _guard(self, job):
        # Called on the reader thread before every activation, READ of the
        # inspection and page write. The job deadline is enforced here.
        if time.monotonic() > job['deadline']:
            job['timed_out'] = True
            raise TagError("timed out after %.0f s" % job['timeout'])
        if job['cancel'].is_set():
            raise TagError("cancelled")
        idle, state = self._print_idle()
        if not idle:
            raise TagError("printer state is %r, tags are written only when no print is running" % (state,))

    def _start_job(self, channel, kind, func, timeout, total=0, uid=None):
        if self.reader is None or not getattr(self.reader, 'enabled', False):
            raise TagError("built-in RFID reader is disabled")
        if self.job is not None:
            raise TagError("a tag job is still running on channel %d" % self.job['channel'])
        idle, state = self._print_idle()
        if not idle:
            raise TagError("printer state is %r, tags are written only when no print is running" % (state,))
        if not isinstance(channel, int) or isinstance(channel, bool) or not 0 <= channel <= 3:
            raise ValueError("channel must be 0 to 3")
        fd = self.printer.lookup_object('filament_detect', None)
        head_to_reader = getattr(fd, '_head_to_reader', None)
        if head_to_reader is not None and 0 <= channel < len(head_to_reader):
            reader_ch = head_to_reader[channel]
        else:
            reader_ch = channel
        job = {'kind': kind, 'channel': channel, 'uid': uid, 'raw': None,
               'cancel': threading.Event(), 'timeout': timeout,
               'deadline': time.monotonic() + timeout, 'timed_out': False}

        def run(reader, ch):
            return func(reader, ch, job)
        uid_str = format_uid(uid) if uid else ''
        self.status = {'state': kind, 'channel': channel,
                       'uid': uid_str,
                       'progress': 0, 'total': total, 'message': ''}
        self._set_result(channel=channel, state=kind, uid=uid_str, chip='',
                         writable=False, free_bytes=0, current_openspool=None,
                         progress=0, total=total, error_code=None, message='')
        self.job = job
        try:
            job['raw'] = self.reader.raw_job_submit(reader_ch, run)
        except (RuntimeError, ValueError) as e:
            self.job = None
            err_code = _error_code_for(e)
            self.status.update({'state': 'failed', 'message': str(e)})
            self._set_result(state='failed', error_code=err_code, message=str(e))
            raise TagError(str(e))
        return job

    def _start(self, gcmd, kind, func, timeout, total=0, uid=None):
        channel = gcmd.get_int('CHANNEL', minval=0, maxval=3)
        try:
            return self._start_job(channel, kind, func, timeout, total=total, uid=uid)
        except (TagError, ValueError) as e:
            raise gcmd.error(str(e))

    def _wait(self, events, timeout):
        # True once any of `events` is set, False after `timeout`
        deadline = self.reactor.monotonic() + timeout
        while not any(e.is_set() for e in events):
            now = self.reactor.monotonic()
            if now > deadline:
                return False
            self.reactor.pause(now + 0.05)
        return True

    def _finish_peek(self, job):
        raw = job['raw']
        ch = job['channel']
        if not self._wait((raw['done'],), PEEK_TIMEOUT + 1.):
            job['cancel'].set()
            job['timed_out'] = True
            self.status.update({'state': 'failed', 'message': 'peek timed out'})
            self._set_result(channel=ch, state='failed', error_code='timeout',
                             message='peek timed out')
            self.reactor.update_timer(self.poll_timer, self.reactor.NOW)
            return None, "channel %d: tag peek timed out" % ch
        self.job = None
        if isinstance(raw['error'], NoTagError):
            self.status.update({'state': 'idle', 'uid': '', 'message': 'no tag'})
            self._set_result(channel=ch, state='idle', uid='', chip='',
                             writable=False, free_bytes=0, current_openspool=None,
                             error_code='no_tag', message='no tag')
            return 'no_tag', "channel %d: no tag" % ch
        if raw['error'] is not None:
            state = 'failed' if job['timed_out'] else 'idle'
            err_code = _error_code_for(
                raw['error'], timed_out=job['timed_out'],
                cancelled=job['cancel'].is_set())
            self.status.update({'state': state, 'message': str(raw['error'])})
            self._set_result(channel=ch, state=state, error_code=err_code,
                             message=str(raw['error']))
            return None, "channel %d: tag peek failed: %s" % (ch, raw['error'])
        res = raw['result']
        uid_str = format_uid(res['uid'])
        writable = res['reason'] is None
        openspool = _format_openspool(res['info'])
        self.status.update({'state': 'idle', 'uid': uid_str})
        if res['info'] is not None:
            content = "OpenSpool %s" % describe(res['info'])
        elif res['empty']:
            content = "empty"
        elif res['empty'] is None:
            content = "not read"
        else:
            content = "other data"
        msg = "channel %d: UID=%s %s, %s, %s" % (
            ch, uid_str, res['model'], content,
            'writable' if writable else 'not writable: ' + res['reason'])
        self._set_result(
            channel=ch, state='idle', uid=uid_str, chip=res['model'],
            writable=writable, free_bytes=_free_bytes(res),
            current_openspool=openspool,
            error_code=None if writable else _reason_error_code(res['reason']),
            message=msg,
        )
        return 'ok', msg

    cmd_FILAMENT_TAG_PEEK_help = "Identify the tag on a channel without changing it"
    def cmd_FILAMENT_TAG_PEEK(self, gcmd):
        # The peek's outcome, also no tag or a failed read, is a response,
        # not a command error: on the U1 a command error raises a machine
        # exception on the screen. Only a refused command is an error.
        job = self._start(gcmd, 'peek', lambda reader, ch, job: inspect(
            reader, ch, guard=lambda: self._guard(job)), PEEK_TIMEOUT)
        outcome, msg = self._finish_peek(job)
        if outcome is None:
            self.gcode.respond_raw("!! " + msg)
        else:
            gcmd.respond_info(msg)

    cmd_FILAMENT_TAG_WRITE_help = "Write an OpenSpool tag on a channel (NTAG215/216)"
    def cmd_FILAMENT_TAG_WRITE(self, gcmd):
        try:
            uid = parse_uid(gcmd.get('UID'))
            fields = {
                'type': gcmd.get('TYPE'),
                'color_hex': parse_color(gcmd.get('COLOR')),
                'brand': gcmd.get('BRAND', 'Generic'),
                'subtype': gcmd.get('SUBTYPE', None),
                'min_temp': gcmd.get_int('MIN_TEMP', None, minval=0, maxval=500),
                'max_temp': gcmd.get_int('MAX_TEMP', None, minval=0, maxval=500),
                'bed_min_temp': gcmd.get_int('BED_MIN_TEMP', None, minval=0, maxval=150),
                'bed_max_temp': gcmd.get_int('BED_MAX_TEMP', None, minval=0, maxval=150),
                'alpha': gcmd.get_int('ALPHA', None, minval=0, maxval=255),
                'weight': gcmd.get_int('WEIGHT', None, minval=0, maxval=100000),
                'diameter': gcmd.get_float('DIAMETER', None, above=0., maxval=10.),
                'additional_color_hexes': [
                    parse_color(c) for c in gcmd.get('ADDITIONAL_COLORS', '').split(',') if c],
            }
            if len(fields['additional_color_hexes']) > 4:
                raise ValueError("at most 4 ADDITIONAL_COLORS")
            for key in ('type', 'brand', 'subtype'):
                if fields[key] is not None and not 0 < len(fields[key]) <= 32:
                    raise ValueError("%s must be 1 to 32 characters" % key.upper())
            pages = tlv_to_pages(encode_ndef_tlv(build_openspool_payload(fields)))
        except (ValueError, TagError) as e:
            raise gcmd.error(str(e))
        overwrite = gcmd.get_int('OVERWRITE', 0, minval=0, maxval=1) == 1
        started = threading.Event()

        def job_func(reader, channel, job):
            def progress(done, total):
                if self.job is job:
                    self.status.update({'progress': done, 'total': total})
            return write_tag(reader, channel, uid, pages, overwrite,
                             lambda: self._guard(job), progress, started.set)
        job = self._start(gcmd, 'writing', job_func, WRITE_TIMEOUT, total=len(pages) + 1, uid=uid)
        raw = job['raw']
        # Wait for the tag check, so a refusal is the only line printed
        self._wait((started, raw['done']), START_WAIT)
        if started.is_set():
            gcmd.respond_info("channel %d: writing tag %s (%d pages)"
                              % (job['channel'], format_uid(uid), len(pages) + 1))
        elif not raw['done'].is_set():
            gcmd.respond_info("channel %d: checking tag %s, the result follows when the job ends"
                              % (job['channel'], format_uid(uid)))
        if raw['done'].is_set():
            self._poll_job(self.reactor.monotonic())
        else:
            self.reactor.update_timer(self.poll_timer, self.reactor.NOW)

    def _poll_job(self, eventtime):
        job = self.job
        if job is None:
            return self.reactor.NEVER
        raw = job['raw']
        if not raw['done'].is_set():
            # The reader thread enforces the deadline at its next step. A job
            # past its last page write may still succeed: only the end of the
            # job is reported as its result.
            if job['kind'] == 'writing' and time.monotonic() > job['deadline']:
                self.status['message'] = "past %.0f s, stopping" % job['timeout']
            return eventtime + 0.2
        self.job = None
        if job['kind'] != 'writing':
            return self.reactor.NEVER  # a peek that ended after its timeout
        ch = job['channel']
        if raw['error'] is not None:
            cancelled = job['cancel'].is_set() and not job['timed_out']
            state = 'cancelled' if cancelled else 'failed'
            msg = "channel %d: tag write %s: %s" % (ch, state, raw['error'])
            err_code = _error_code_for(
                raw['error'], timed_out=job['timed_out'], cancelled=cancelled)
            self.status.update({'state': state, 'message': str(raw['error'])})
            self._set_result(channel=ch, state=state, error_code=err_code,
                             message=str(raw['error']))
            self.gcode.respond_raw("!! " + msg)
        else:
            msg = ("channel %d: tag %s written: %s. Run FILAMENT_DT_UPDATE CHANNEL=%d to load it"
                   % (ch, format_uid(job['uid']), describe(raw['result']), ch))
            self.status.update({'state': 'done', 'message': describe(raw['result'])})
            self._set_result(
                channel=ch, state='done', uid=format_uid(job['uid']),
                writable=True, current_openspool=_format_openspool(raw['result']),
                progress=self.status.get('total', 0), error_code=None,
                message=describe(raw['result']),
            )
            self.gcode.respond_info(msg)
        logging.info("[filament_tag_writer] %s", msg)
        return self.reactor.NEVER

    def _wh_status(self, web_request):
        web_request.send(self._snapshot())

    def _wh_cancel(self, web_request):
        job = self.job
        if job is None:
            snap = self._snapshot()
            snap['message'] = 'no tag job is running'
            web_request.send(snap)
            return
        job['cancel'].set()
        snap = self._snapshot()
        snap['message'] = 'tag job cancel requested'
        web_request.send(snap)

    def _wh_peek(self, web_request):
        channel = web_request.get_int('channel', None)
        if channel is None or not 0 <= channel <= 3:
            web_request.send({'channel': -1 if channel is None else channel,
                              'state': 'failed', 'uid': '', 'chip': '',
                              'writable': False, 'free_bytes': 0,
                              'current_openspool': None, 'progress': 0, 'total': 0,
                              'error_code': 'invalid_params',
                              'message': 'channel must be 0 to 3'})
            return
        try:
            job = self._start_job(channel, 'peek', lambda reader, ch, job: inspect(
                reader, ch, guard=lambda: self._guard(job)), PEEK_TIMEOUT)
        except (TagError, ValueError) as e:
            web_request.send({'channel': channel, 'state': 'failed', 'uid': '',
                              'chip': '', 'writable': False, 'free_bytes': 0,
                              'current_openspool': None, 'progress': 0, 'total': 0,
                              'error_code': _error_code_for(e), 'message': str(e)})
            return
        self._finish_peek(job)
        web_request.send(self._snapshot())

    def _wh_write(self, web_request):
        channel = web_request.get_int('channel', None)
        try:
            if channel is None or not 0 <= channel <= 3:
                raise ValueError("channel must be 0 to 3")
            uid = parse_uid(web_request.get_str('uid'))
            add_colors = web_request.get('additional_color_hexes', None)
            if add_colors is None:
                add_list = []
            elif isinstance(add_colors, str):
                add_list = [parse_color(c) for c in add_colors.split(',') if c.strip()]
            elif isinstance(add_colors, list):
                add_list = [parse_color(str(c)) for c in add_colors if str(c).strip()]
            else:
                raise ValueError("additional_color_hexes must be a list or comma-separated string")
            if len(add_list) > 4:
                raise ValueError("at most 4 additional_color_hexes")
            fields = {
                'type': web_request.get_str('type'),
                'color_hex': parse_color(web_request.get_str('color_hex')),
                'brand': web_request.get_str('brand', 'Generic'),
                'subtype': web_request.get_str('subtype', None),
                'min_temp': web_request.get_int('min_temp', None),
                'max_temp': web_request.get_int('max_temp', None),
                'bed_min_temp': web_request.get_int('bed_min_temp', None),
                'bed_max_temp': web_request.get_int('bed_max_temp', None),
                'alpha': web_request.get_int('alpha', None),
                'weight': web_request.get_int('weight', None),
                'diameter': web_request.get_float('diameter', None),
                'additional_color_hexes': add_list,
            }
            for key in ('min_temp', 'max_temp'):
                if fields[key] is not None and not 0 <= fields[key] <= 500:
                    raise ValueError("%s must be 0 to 500" % key)
            for key in ('bed_min_temp', 'bed_max_temp'):
                if fields[key] is not None and not 0 <= fields[key] <= 150:
                    raise ValueError("%s must be 0 to 150" % key)
            if fields['alpha'] is not None and not 0 <= fields['alpha'] <= 255:
                raise ValueError("alpha must be 0 to 255")
            if fields['weight'] is not None and not 0 <= fields['weight'] <= 100000:
                raise ValueError("weight must be 0 to 100000")
            if fields['diameter'] is not None and not 0.0 < fields['diameter'] <= 10.0:
                raise ValueError("diameter must be > 0 and <= 10")
            for key in ('type', 'brand', 'subtype'):
                if fields[key] is not None and not 0 < len(fields[key]) <= 32:
                    raise ValueError("%s must be 1 to 32 characters" % key)
            pages = tlv_to_pages(encode_ndef_tlv(build_openspool_payload(fields)))
            raw_overwrite = web_request.get('overwrite', False)
            if isinstance(raw_overwrite, bool):
                overwrite = raw_overwrite
            elif isinstance(raw_overwrite, int):
                overwrite = raw_overwrite != 0
            else:
                overwrite = str(raw_overwrite).strip().lower() in ('1', 'true', 'yes', 'on')
        except (ValueError, TagError) as e:
            web_request.send({'channel': -1 if channel is None else channel,
                              'state': 'failed', 'uid': '', 'chip': '',
                              'writable': False, 'free_bytes': 0,
                              'current_openspool': None, 'progress': 0, 'total': 0,
                              'error_code': 'invalid_params', 'message': str(e)})
            return
        started = threading.Event()

        def job_func(reader, ch, job):
            def progress(done, total):
                if self.job is job:
                    self.status.update({'progress': done, 'total': total})
            return write_tag(reader, ch, uid, pages, overwrite,
                             lambda: self._guard(job), progress, started.set)

        try:
            job = self._start_job(channel, 'writing', job_func, WRITE_TIMEOUT,
                                  total=len(pages) + 1, uid=uid)
        except (TagError, ValueError) as e:
            web_request.send({'channel': channel, 'state': 'failed',
                              'uid': format_uid(uid), 'chip': '',
                              'writable': False, 'free_bytes': 0,
                              'current_openspool': None, 'progress': 0, 'total': 0,
                              'error_code': _error_code_for(e), 'message': str(e)})
            return
        raw = job['raw']
        self._wait((started, raw['done']), START_WAIT)
        if raw['done'].is_set():
            self._poll_job(self.reactor.monotonic())
        else:
            self.reactor.update_timer(self.poll_timer, self.reactor.NOW)
            if started.is_set():
                self._set_result(message='writing tag %s (%d pages)' % (
                    format_uid(uid), len(pages) + 1))
            else:
                self._set_result(message='checking tag %s' % format_uid(uid))
        web_request.send(self._snapshot())

    cmd_FILAMENT_TAG_CANCEL_help = "Stop a running tag write before its next page"
    def cmd_FILAMENT_TAG_CANCEL(self, gcmd):
        job = self.job
        if job is None:
            gcmd.respond_info("no tag job is running")
            return
        job['cancel'].set()
        gcmd.respond_info("tag job cancel requested")

def load_config(config):
    return FilamentTagWriter(config)
