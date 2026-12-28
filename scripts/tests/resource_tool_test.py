#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Round-trip short filenames and check high-bit input under ASan and UBSan."""

from pathlib import Path
import subprocess
import tempfile
import unittest


class ResourceToolTest(unittest.TestCase):
    def test_pack_unpack(self):
        source = Path(__file__).resolve().parents[2] / "tools/resource_tool"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "test.c").write_text("""
#define main resource_tool_main
#include "resource_tool.c"
#undef main
#include <assert.h>

int main(int argc, char **argv)
{
    uint8_t bytes[] = {0x78, 0x56, 0x34, 0x82};
    uint32_t input;
    memcpy(&input, bytes, sizeof(input));
    assert(switch_int(input) == 0x82345678u);
    assert(has_dtb_suffix("a.dtb") && !has_dtb_suffix("a.dtb.tmp"));
    return resource_tool_main(argc, argv);
}
""")
            subprocess.run(["cc", "-O2", "-Werror=format", "-fsanitize=address,undefined",
                            "-fno-sanitize-recover=all", "-I", source, "test.c", "-o", "tool"],
                           cwd=root, check=True)
            files = {"a": b"A", "bc": bytes(range(256)) * 2, "123": b"x" * 513,
                     "sample.bin": b"\xff" * 1023}
            for name, data in files.items():
                (root / name).write_bytes(data)
            subprocess.run(["./tool", "--pack", "--image=test.img", *files], cwd=root, check=True)
            subprocess.run(["./tool", "--unpack", "--image=test.img", "out"], cwd=root, check=True)
            for name, data in files.items():
                self.assertEqual((root / "out" / name).read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
