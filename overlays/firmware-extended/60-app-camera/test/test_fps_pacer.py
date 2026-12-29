# SPDX-License-Identifier: GPL-3.0-or-later
"""Check both capture loops and run their frame pacer on the host."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

OVERLAY = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get("CACHE_DIR", OVERLAY.parents[2] / "tmp/cache")).resolve()

TEST = r"""
#include "frame_pacer.h"
#include <assert.h>

static void check_rate(int fps)
{
    frame_pacer_t pacer;
    frame_pacer_init(&pacer, fps);
    int count = 0;
    for (int i = 0; i < 300; i++) {
        int64_t now = i * 1000000000LL / 30;
        if (frame_pacer_should_encode(&pacer, now))
            count++;
        assert(count * 30 <= (i + 1) * fps + 30);
        if ((i + 1) % 6 == 0)
            assert(count * 30 == (i + 1) * fps);
    }
    assert(count == 10 * fps);
}

int main(void)
{
    check_rate(25);
    check_rate(15);
    check_rate(5);

    frame_pacer_t pacer;
    frame_pacer_init(&pacer, 30);
    for (int i = 0; i < 300; i++) {
        int64_t jitter = i % 2 ? -10000000 : 10000000;
        assert(frame_pacer_should_encode(&pacer, i * 1000000000LL / 30 + jitter));
    }

    frame_pacer_init(&pacer, 30);
    for (int i = 0; i < 150; i++)
        assert(frame_pacer_should_encode(&pacer, i * 1000000000LL / 15));
    assert(!frame_pacer_should_encode(&pacer, 149 * 1000000000LL / 15 + 1));
    assert(frame_pacer_should_encode(&pacer, 12000000000LL));
    assert(!frame_pacer_should_encode(&pacer, 12000000001LL));
    assert(frame_pacer_should_encode(&pacer, 0));
    assert(!frame_pacer_should_encode(&pacer, 1));
    assert(frame_pacer_should_encode(&pacer, 33333333));

    for (int fps = -1; fps <= 0; fps++) {
        frame_pacer_init(&pacer, fps);
        assert(frame_pacer_should_encode(&pacer, 0));
        assert(frame_pacer_should_encode(&pacer, 0));
    }
    return 0;
}
"""


def check(source, tmp):
    include = source / "common/capture-common"
    assert (include / "frame_pacer.h").read_bytes() == (
        OVERLAY / "v4l2-mpp-patches/frame_pacer.h").read_bytes()
    for mode in ("raw", "jpeg"):
        main = (source / f"apps/capture-v4l2-{mode}-mpp/main.c").read_text()
        assert '#include "frame_pacer.h"' in main
        assert "frame_pacer_init(&pacer, fps)" in main
        gate = main.index("frame_pacer_should_encode(")
        assert main.rindex("sock_accept_clients(") < gate < main.index("frames_this_second++")
        assert re.search(r"!frame_pacer_should_encode\(&pacer, now_ns\)\) \{\s*"
                         r"v4l2_capture_release_frame\(&v4l2, &buf\);\s*continue;", main)
        assert "frame_delay_us" not in main and "usleep(" not in main
        assert "sock_wait_fds(socks, idle_ms)" in main

    binary = tmp / "pacer"
    for compiler, standard, language in (("cc", "c11", "c"), ("c++", "c++17", "c++")):
        subprocess.run([
            compiler, f"-std={standard}", "-Wall", "-Wextra", "-Werror",
            "-I", include, "-x", language, "-", "-o", binary,
        ], input=TEST, text=True, check=True)
        subprocess.run([binary], cwd=tmp, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", type=Path)
    parser.add_argument("--require-cache", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        source = args.source
        if source is None or args.require_cache:
            if not (CACHE / "v4l2-mpp").is_dir():
                if args.require_cache:
                    parser.error(f"Missing required v4l2-mpp cache at {CACHE / 'v4l2-mpp'}")
                parser.exit(message="Skipped frame pacer test (v4l2-mpp cache required)\n")
            # Stop at the first make call, after the build stages the patched sources.
            subprocess.run([
                "bash", "-c", 'cache_git.sh() { :; }; make() { exit 0; }; source "$0"',
                OVERLAY / "scripts/01-v4l2-mpp.sh",
            ], env=dict(os.environ, CREATE_FIRMWARE="1", CACHE_DIR=str(CACHE), BUILD_DIR=directory),
                check=True)
            source = tmp / "v4l2-mpp"
        check(source, tmp)
    print("Raw and JPEG capture pacing passed in C11 and C++17")
