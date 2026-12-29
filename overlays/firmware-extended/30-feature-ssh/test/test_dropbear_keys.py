#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run the patched S50dropbear in a temporary filesystem with fake system commands."""

import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[4]
PATCH = Path(__file__).resolve().parents[1] / "patches/01-check-ssh-config.patch"

# Used when the stock firmware is not extracted, as in CI. It has the lines the
# patch needs as context. Set STOCK_S50DROPBEAR to test another copy.
STAND_IN = """\
#!/bin/sh
log()
{
	logger -p user.info -t "dropbear[$$]" -- "$1"
	echo "$1"
}

start() {
	DROPBEAR_ARGS="$DROPBEAR_ARGS -R"

	# If /etc/dropbear is a symlink to /var/run/dropbear, and
	#   - the filesystem is RO (i.e. we can not rm the symlink),
	if false; then
		if false; then
			:
		fi
	fi

	log "Starting dropbear sshd: "
	umask 077

	start-stop-daemon -S -q -p /var/run/dropbear.pid \\
		--exec /usr/sbin/dropbear -- $DROPBEAR_ARGS
}
start
"""


def stock_script():
    override = os.environ.get("STOCK_S50DROPBEAR")
    if override:
        return Path(override).read_text()
    found = sorted(REPO.glob("tmp/extracted-*/rootfs*/etc/init.d/S50dropbear"))
    for path in found:
        text = path.read_text()
        if "extended-config.py" not in text:
            return text
    return STAND_IN


class DropbearKeysTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.tmp = Path(work.name).resolve()
        self.root_dir = self.tmp / "oem/dropbear"
        self.lava_dir = self.tmp / "oem/printer_data/dropbear"
        self.host_key = self.root_dir / "dropbear_ed25519_host_key"
        self.root_keys = self.root_dir / "authorized_keys_root"
        self.lava_keys = self.lava_dir / "authorized_keys_lava"
        self.old_host_key = self.lava_dir / "dropbear_ed25519_host_key"
        self.old_root_keys = self.lava_dir / "authorized_keys_root"
        self.root_link = self.tmp / "root/.ssh/authorized_keys"
        self.lava_link = self.tmp / "home/lava/.ssh/authorized_keys"
        self.calls = self.tmp / "calls"
        for name in ("root", "home/lava", "etc/dropbear", "oem/printer_data", "bin", "init"):
            (self.tmp / name).mkdir(parents=True)

        self.command("logger", ":")
        for name in ("chown", "start-stop-daemon"):
            self.command(name, f'echo "{name} $*" >> "{self.calls}"')
        self.command("dropbearkey", 'while [ "$1" != -f ]; do shift; done; echo generated > "$2"')
        self.command("extended-config.py", "echo pubkey_only")

        (self.tmp / "init/etc/init.d").mkdir(parents=True)
        self.script = self.tmp / "init/etc/init.d/S50dropbear"
        self.script.write_text(stock_script())
        subprocess.run(["patch", "-F", "0", "-p1", "-i", str(PATCH)],
                       cwd=self.tmp / "init", check=True, stdout=subprocess.DEVNULL)
        text = self.script.read_text().replace("/usr/local/bin/", f"{self.tmp}/bin/")
        for prefix in ("/oem/", "/etc/d", "/home/lava", "/root"):
            text = text.replace(f'"{prefix}', f'"{self.tmp}{prefix}')
            text = text.replace(f" {prefix}", f" {self.tmp}{prefix}")
        self.script.write_text(text)

    def command(self, name, body):
        path = self.tmp / "bin" / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def start(self):
        self.calls.write_text("")
        env = dict(os.environ, PATH=f"{self.tmp}/bin:{os.environ['PATH']}")
        result = subprocess.run(["sh", str(self.script), "start", "--force"], env=env,
                                check=True, capture_output=True, text=True, timeout=10)
        self.daemon = [line for line in self.calls.read_text().splitlines()
                       if line.startswith("start-stop-daemon")]
        self.assertEqual(len(self.daemon), 1, result.stdout + result.stderr)
        return result.stdout

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(0o644)

    def assertMode(self, path, mode):
        self.assertFalse(path.is_symlink(), path)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode, path)

    def test_fresh_start(self):
        self.start()
        self.assertMode(self.root_dir, 0o700)
        self.assertMode(self.lava_dir, 0o700)
        for path in (self.host_key, self.root_keys, self.lava_keys):
            self.assertMode(path, 0o600)
        self.assertEqual(self.host_key.read_text(), "generated\n")
        self.assertEqual(os.readlink(self.root_link), str(self.root_keys))
        self.assertEqual(os.readlink(self.lava_link), str(self.lava_keys))
        self.assertIn(f"-s -r {self.host_key}", self.daemon[0])
        owners = self.calls.read_text()
        for owner, path in (("root", self.root_dir), ("root", self.host_key), ("lava", self.lava_dir)):
            self.assertIn(f"chown -h {owner}:{owner} {path}\n", owners)
        self.assertIn(f"{self.root_link.parent} {self.root_keys}\n", owners)
        self.assertIn(f"chown -h lava:lava {self.lava_link.parent} {self.lava_keys}\n", owners)

    def test_migrates_once_and_repoints_link(self):
        self.put(self.old_host_key, "old host\n")
        self.put(self.old_root_keys, "old root\n")
        self.put(self.lava_keys, "lava\n")
        kept_by_lava = self.lava_dir / "hardlink"
        os.link(self.old_root_keys, kept_by_lava)
        self.root_link.parent.mkdir()
        self.root_link.symlink_to(self.old_root_keys)
        self.start()
        self.assertEqual(self.host_key.read_text(), "old host\n")
        self.assertEqual(self.root_keys.read_text(), "old root\n")
        self.assertEqual(self.lava_keys.read_text(), "lava\n")
        for path in (self.host_key, self.root_keys, self.lava_keys):
            self.assertMode(path, 0o600)
        self.assertFalse(self.old_host_key.exists())
        self.assertFalse(self.old_root_keys.exists())
        self.assertFalse(self.root_keys.samefile(kept_by_lava))
        self.assertEqual(os.readlink(self.root_link), str(self.root_keys))

        # lava plants new files, then root deletes its own copies.
        self.put(self.old_host_key, "planted\n")
        self.put(self.old_root_keys, "planted\n")
        self.host_key.unlink()
        self.root_keys.unlink()
        self.root_link.unlink()
        self.start()
        self.assertEqual(self.host_key.read_text(), "generated\n")
        self.assertEqual(self.root_keys.read_text(), "")

    def test_etc_host_key_is_the_second_choice(self):
        etc_key = self.tmp / "etc/dropbear/dropbear_ed25519_host_key"
        self.put(etc_key, "etc\n")
        self.start()
        self.assertEqual(self.host_key.read_text(), "etc\n")
        self.assertMode(self.host_key, 0o600)
        self.assertFalse(etc_key.exists())

    def test_leaves_custom_authorized_keys(self):
        self.put(self.root_link, "custom\n")
        self.start()
        self.assertFalse(self.root_link.is_symlink())
        self.assertEqual(self.root_link.read_text(), "custom\n")
        self.root_link.unlink()
        self.root_link.symlink_to("/custom/keys")
        self.start()
        self.assertEqual(os.readlink(self.root_link), "/custom/keys")

    def test_refuses_root_dir_that_is_a_symlink_or_file(self):
        self.put(self.old_root_keys, "old root\n")
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        for make in (lambda: self.root_dir.symlink_to(elsewhere), self.root_dir.touch):
            self.root_link.parent.mkdir(exist_ok=True)
            self.root_link.symlink_to(self.old_root_keys)
            make()
            self.start()
            self.assertEqual(list(elsewhere.iterdir()), [])
            self.assertNotIn(" -r ", self.daemon[0])
            self.assertFalse(self.root_link.is_symlink())
            self.assertTrue(self.old_root_keys.exists())
            self.root_dir.unlink()

    def test_refuses_symlinked_files(self):
        target = self.tmp / "target"
        self.put(target, "target\n")
        self.root_dir.mkdir()
        self.lava_dir.mkdir()
        for path in (self.host_key, self.root_keys, self.lava_keys):
            path.symlink_to(target)
        out = self.start()
        self.assertEqual(out.count("Refusing to use"), 3, out)
        self.assertNotIn(" -r ", self.daemon[0])
        self.assertFalse(self.root_link.is_symlink())
        self.assertFalse(self.lava_link.is_symlink())
        self.assertEqual(target.read_text(), "target\n")
        self.assertMode(target, 0o644)

    def assertLavaKeysRefused(self):
        out = self.start()
        self.assertIn(f"Refusing to use {self.lava_keys}: it is not a regular file", out)
        self.assertFalse(self.lava_link.is_symlink())
        self.assertEqual(os.readlink(self.root_link), str(self.root_keys))

    def test_refuses_fifo_without_hanging(self):
        self.lava_dir.mkdir()
        os.mkfifo(self.lava_keys)
        self.assertLavaKeysRefused()

    def test_refuses_directory_as_authorized_keys(self):
        self.lava_keys.mkdir(parents=True)
        self.assertLavaKeysRefused()

    def test_refuses_symlinked_legacy_files(self):
        target = self.tmp / "target"
        self.put(target, "target\n")
        self.lava_dir.mkdir()
        self.old_host_key.symlink_to(target)
        self.old_root_keys.symlink_to(target)
        self.start()
        self.assertEqual(self.host_key.read_text(), "generated\n")
        self.assertEqual(self.root_keys.read_text(), "")
        self.assertMode(target, 0o644)

    def test_refuses_symlinked_legacy_and_ssh_dirs(self):
        elsewhere = self.tmp / "elsewhere"
        self.put(elsewhere / "authorized_keys_root", "planted\n")
        self.put(elsewhere / "dropbear_ed25519_host_key", "planted\n")
        self.lava_dir.symlink_to(elsewhere)
        self.start()
        self.assertEqual(self.host_key.read_text(), "generated\n")
        self.assertEqual(self.root_keys.read_text(), "")
        self.assertFalse(self.lava_link.is_symlink())
        self.assertFalse((elsewhere / "authorized_keys_lava").exists())

        self.lava_dir.unlink()
        self.root_link.unlink()
        self.root_link.parent.rmdir()
        for link in (self.root_link, self.lava_link):
            link.parent.symlink_to(elsewhere)
        self.start()
        self.assertFalse((elsewhere / "authorized_keys").is_symlink())


if __name__ == "__main__":
    unittest.main()
