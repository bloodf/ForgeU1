# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the patched WebRTC offer against the standalone player."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


OVERLAY = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get("CACHE_DIR", OVERLAY.parents[2] / "tmp/cache")).resolve()


@unittest.skipUnless((CACHE / "v4l2-mpp").is_dir(), "v4l2-mpp cache required")
class WebrtcTest(unittest.TestCase):
    def test_offer_matches_player(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Run the build's archive and patch steps without fetching or cross-compiling.
            subprocess.run([
                "bash", "-c", 'cache_git.sh() { :; }; make() { exit 0; }; source "$0"',
                OVERLAY / "scripts/01-v4l2-mpp.sh",
            ], env=dict(os.environ, CREATE_FIRMWARE="1", CACHE_DIR=str(CACHE), BUILD_DIR=tmp),
                check=True)
            source = Path(tmp) / "v4l2-mpp"
            main = (source / "apps/stream-webrtc/main.cpp").read_text()
            request = main.split('if (type == "request") {', 1)[1].split('if (type == "answer")', 1)[0]
            offer = request.rsplit("return ", 1)[1].split(";", 1)[0]
            binary = Path(tmp) / "offer"
            subprocess.run([
                "c++", "-std=c++17", "-I", source / "deps/libdatachannel/deps/json/include",
                "-x", "c++", "-", "-o", binary,
            ], input=r"""
                #include <iostream>
                #include <nlohmann/json.hpp>
                using json = nlohmann::json;
                int main() {
                    struct Client { std::string id; } session{"42"};
                    auto client = &session;
                    std::string sdp = "v=0\r\n";
                    auto desc = &sdp;
                    json result = """ + offer + """;
                    std::cout << result.dump();
                }
            """, text=True, check=True)
            response = json.loads(subprocess.check_output([binary]))
            self.assertEqual(response, {
                "type": "offer", "id": "42", "sdp": "v=0\r\n", "iceServers": [],
            })

            player = (source / "apps/stream-http/html/webrtc.html").read_text()
            self.assertIn("peerConnection.setRemoteDescription(offer)", player)
            keys = set(re.findall(r"\boffer\.(\w+)", player))
            self.assertTrue({"id", "iceServers"} <= keys)
            self.assertFalse(keys - response.keys())


if __name__ == "__main__":
    if "--require-cache" in sys.argv:
        sys.argv.remove("--require-cache")
        if not (CACHE / "v4l2-mpp").is_dir():
            sys.exit(f"Missing required v4l2-mpp cache at {CACHE / 'v4l2-mpp'}")
    unittest.main()
