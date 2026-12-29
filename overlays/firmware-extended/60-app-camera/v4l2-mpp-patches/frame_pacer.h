// SPDX-License-Identifier: GPL-3.0-or-later
#ifndef FRAME_PACER_H
#define FRAME_PACER_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    int64_t period_ns;
    int64_t next_ns;
    int64_t last_ns;
} frame_pacer_t;

static inline void frame_pacer_init(frame_pacer_t *pacer, int fps)
{
    pacer->period_ns = fps > 0 ? 1000000000 / fps : 0;
    pacer->next_ns = 0;
    pacer->last_ns = -1;
}

static inline bool frame_pacer_should_encode(frame_pacer_t *pacer, int64_t now_ns)
{
    int64_t period = pacer->period_ns;
    if (!period)
        return true;

    // Restart after a pause or clock reset so missed frames earn no credit.
    if (pacer->last_ns < 0 || now_ns < pacer->last_ns || now_ns - pacer->next_ns >= period)
        pacer->next_ns = now_ns;
    pacer->last_ns = now_ns;

    // Two arrivals can differ by 20 ms with +/-10 ms of sensor jitter.
    int64_t early_ns = period * 2 / 3;
    if (early_ns > 20000000)
        early_ns = 20000000;
    if (pacer->next_ns - now_ns > early_ns)
        return false;

    pacer->next_ns += period;
    return true;
}

#endif
