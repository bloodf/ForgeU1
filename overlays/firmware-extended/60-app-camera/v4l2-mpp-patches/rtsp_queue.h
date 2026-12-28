// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <algorithm>
#include <cstring>
#include <deque>
#include <memory>
#include <vector>
#include "h264_frames.h"

using Buffer = std::vector<uint8_t>;
using BufferPtr = std::shared_ptr<Buffer>;

class RtspQueue {
    static constexpr size_t maxFrames = 8;
    const size_t frameLimit;
    std::deque<BufferPtr> frames;
    size_t bytes = 0;
    size_t offset = 0;
    bool waiting = true;

    // MPP emits SPS and PPS before the first slice of each IDR.
    static bool canStart(const Buffer& frame) {
        const auto *p = frame.data(), *end = p + frame.size();
        if (!h264_starts_with_idr(p, frame.size())) return false;
        bool sps = false;
        while ((p = h264_find_nal(p, end - p))) {
            const auto *header = h264_nal_header(p, end - p);
            switch (*header & 0x1f) {
            case 7: sps = true; break;
            case 8: return sps;
            case 1: case 5: return false;
            }
            p = header + 1;
        }
        return false;
    }

public:
    explicit RtspQueue(size_t limit) : frameLimit(limit) {}

    // Finish any partially delivered frame before switching to a new IDR.
    size_t resync() {
        waiting = true;
        size_t keep = offset ? 1 : 0;
        size_t dropped = frames.size() - keep;
        frames.resize(keep);
        bytes = keep ? frames.front()->size() : 0;
        return dropped;
    }

    void stop() {
        offset = 0;
        resync();
    }

    size_t push(const BufferPtr& frame) {
        if (frame->empty() || frame->size() > frameLimit)
            return resync() + 1;
        size_t dropped = 0;
        if (frames.size() >= maxFrames || bytes + frame->size() > 2 * frameLimit)
            dropped = resync();
        if (waiting && !canStart(*frame))
            return dropped + 1;
        waiting = false;
        frames.push_back(frame);
        bytes += frame->size();
        return dropped;
    }

    size_t read(uint8_t *out, size_t capacity) {
        if (frames.empty()) return 0;
        const auto& frame = *frames.front();
        size_t size = std::min(capacity, frame.size() - offset);
        std::memcpy(out, frame.data() + offset, size);
        offset += size;
        if (offset == frame.size()) {
            bytes -= frame.size();
            frames.pop_front();
            offset = 0;
        }
        return size;
    }
};
