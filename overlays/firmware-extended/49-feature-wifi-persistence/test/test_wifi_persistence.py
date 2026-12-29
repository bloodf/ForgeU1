# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

OVERLAY = Path(__file__).resolve().parents[1]
ROOT = OVERLAY.parents[2]
STOCK = ROOT / 'tmp/extracted-2.2.0/rootfs'


class WifiPersistenceTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = root = Path(directory.name).resolve()
        self.script = root / 'etc/network/if-pre-up.d/wpa-conf.sh'
        self.script.parent.mkdir(parents=True)
        self.script.write_bytes((STOCK / 'etc/network/if-pre-up.d/wpa-conf.sh').read_bytes())
        subprocess.run(['patch', '-F', '0', '-p1', '-i', str(OVERLAY / 'patches/01-wpa-conf-persistent.patch')], cwd=root, check=True, stdout=subprocess.DEVNULL)
        (root / 'oem').mkdir()
        self.staging = root / 'oem/.hook-tmp'
        self.gui = root / 'oem/printer_data/gui'
        self.dest = self.gui / 'wpa_supplicant.conf'
        self.source = root / 'stock.conf'
        self.source.write_text('update_config=1\n')
        self.script.write_text(self.script.read_text().replace('/oem', str(root / 'oem')).replace('/etc/wpa_supplicant.conf', str(self.source)))
        self.chown_log = root / 'chown.log'
        self.stub('chown', '')

    def stub(self, name, body):
        """Put a command that logs its arguments and runs `body` first in `PATH`."""
        path = self.root / 'bin' / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{self.root}/{name}.log"\n{body}\n')
        path.chmod(0o755)

    def run_script(self):
        env = dict(os.environ, IF_WPA_CONF=str(self.dest), PATH=f'{self.root}/bin:{os.environ["PATH"]}')
        subprocess.run(['sh', str(self.script)], env=env, check=True)
        self.assertEqual(list(self.root.rglob('.wpa-seed.*')), [])

    def test_seed_preserves_existing_files_and_symlinks(self):
        self.run_script()
        self.assertEqual(self.dest.read_text(), 'update_config=1\n')
        self.dest.write_text('saved credentials\n')
        self.run_script()
        self.assertEqual(self.dest.read_text(), 'saved credentials\n')
        self.dest.unlink()
        target = self.root / 'target'
        target.write_text('untouched\n')
        self.dest.symlink_to(target)
        self.run_script()
        self.assertTrue(self.dest.is_symlink())
        self.assertEqual(target.read_text(), 'untouched\n')
        self.dest.unlink()
        self.source.unlink()
        self.run_script()
        self.assertFalse(self.dest.exists())

    def test_seed_is_prepared_in_private_directory(self):
        self.staging.mkdir(mode=0o755)
        self.run_script()
        self.assertEqual(stat.S_IMODE(self.staging.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.dest.stat().st_mode), 0o600)
        self.assertTrue(self.chown_log.read_text().startswith(f'lava:lava {self.staging}/.wpa-seed.'))

    def test_refuses_symlinked_staging_directory(self):
        victim = self.root / 'victim'
        victim.mkdir(mode=0o755)
        self.staging.symlink_to(victim)
        self.run_script()
        self.assertFalse(self.dest.exists())
        self.assertFalse(self.chown_log.exists())
        self.assertEqual(stat.S_IMODE(victim.stat().st_mode), 0o755)
        self.assertEqual(list(victim.iterdir()), [])

    def test_paths_swapped_during_seed_are_not_followed(self):
        victim = self.root / 'victim'
        victim.mkdir()
        # `chown` runs after the first path checks and before the link is made.
        for name, swap in (
            ('directory', f'rmdir "{self.gui}" && ln -s "{victim}" "{self.gui}"'),
            ('symlink', f'ln -s "{victim}" "{self.dest}"'),
            ('file', f'echo saved > "{self.dest}"'),
        ):
            with self.subTest(swap=name):
                self.stub('chown', swap)
                self.run_script()
                self.assertEqual(list(victim.iterdir()), [])
                if name == 'directory':
                    self.gui.unlink()
                elif name == 'symlink':
                    self.assertTrue(self.dest.is_symlink())
                    self.dest.unlink()
                else:
                    self.assertEqual(self.dest.read_text(), 'saved\n')


if __name__ == '__main__':
    unittest.main()
