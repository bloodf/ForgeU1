#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the same Annex B parser and client queues as the staged RTSP server."""

import subprocess
import sys
import tempfile
from pathlib import Path


TEST = r"""
#include <cassert>
#include "rtsp_queue.h"

const Buffer aud{0,0,0,1,9,0xf0};
const Buffer idr{0,0,1,0x67,1, 0,0,1,0x68,2, 0,0,1,0x65,0x80,3};
const Buffer delta{0,0,0,1,0x41,0x80,4};
const Buffer tail{0,0,1,0x41,0x40,5};
std::vector<Buffer> parsed;

Buffer join(std::initializer_list<Buffer> parts) {
    Buffer result;
    for (const auto& part : parts) result.insert(result.end(), part.begin(), part.end());
    return result;
}

void collect(const uint8_t *p, size_t n) {
    parsed.emplace_back(p, p + n);
}

Buffer read(RtspQueue& queue, size_t n = 256) {
    Buffer out(n);
    out.resize(queue.read(out.data(), n));
    return out;
}

int main() {
    // An encoder write may span reads, or one read may contain several writes.
    const Buffer input = join({idr, aud, delta, tail, aud, idr, aud});
    for (size_t step = 1; step <= input.size(); step++) {
        parsed.clear();
        const auto *p = input.data();
        for (size_t n = 0; n < input.size(); n += step) {
            auto *end = input.data() + std::min(input.size(), n + step);
            auto *next = h264_process_frames(p, end, collect);
            if (next) p = next;
        }
        assert(parsed == std::vector<Buffer>({idr, join({aud, delta, tail}), join({aud, idr})}));
    }

    auto key = std::make_shared<Buffer>(idr);
    auto next = std::make_shared<Buffer>(delta);
    RtspQueue fast(128), slow(128);
    for (auto *q : {&fast, &slow}) {
        assert(q->push(next) == 1);
        assert(q->push(key) == 0);
        for (int i = 0; i < 7; i++) assert(q->push(next) == 0);
    }
    auto prefix = read(slow, 5);
    assert(read(fast) == idr);
    assert(slow.push(next) == 8);
    assert(fast.push(next) == 0);
    for (int i = 0; i < 8; i++) assert(read(fast) == delta);
    assert(read(fast).empty());
    assert(slow.push(next) == 1);
    assert(slow.push(std::make_shared<Buffer>(Buffer{0,0,1,0x65,0x80})) == 1);
    assert(slow.push(key) == 0);
    assert(join({prefix, read(slow)}) == idr);
    assert(read(slow) == idr);
    assert(read(slow).empty());

    RtspQueue limited(idr.size());
    assert(limited.push(key) == 0);
    read(limited, 1);
    assert(limited.push(key) == 0);
    assert(limited.push(key) == 1);  // Fresh IDR replaces a full backlog.
    assert(read(limited).size() == idr.size() - 1);
    assert(read(limited) == idr);
    assert(limited.push(std::make_shared<Buffer>(idr.size() + 1)) == 1);
    assert(limited.push(next) == 1);
    assert(limited.push(key) == 0);
    read(limited, 1);
    limited.stop();
    assert(read(limited).empty());
    assert(limited.push(next) == 1);
}
"""


if __name__ == "__main__":
    source = Path(sys.argv[1])
    with tempfile.TemporaryDirectory() as tmp:
        test = Path(tmp) / "rtsp"
        subprocess.run([
            "c++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
            "-I", source / "apps/stream-rtsp", "-I", source / "common/stream-common",
            "-x", "c++", "-", "-o", test,
        ], input=TEST, text=True, check=True)
        subprocess.run([test], cwd=tmp, check=True)
    print("RTSP burst, split reads, client isolation and keyframe recovery passed")
