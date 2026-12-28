# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

OVERLAY = Path(__file__).resolve().parents[1]
ROOT = OVERLAY.parents[2]
STOCK = ROOT / 'tmp/extracted-2.2.0/rootfs'


class WifiPersistenceTest(unittest.TestCase):
    def test_seed_preserves_existing_files_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / 'etc/network/if-pre-up.d/wpa-conf.sh'
            script.parent.mkdir(parents=True)
            script.write_bytes((STOCK / 'etc/network/if-pre-up.d/wpa-conf.sh').read_bytes())
            subprocess.run(['patch', '-F', '0', '-p1', '-i', str(OVERLAY / 'patches/01-wpa-conf-persistent.patch')], cwd=root, check=True, stdout=subprocess.DEVNULL)
            base = root / 'oem/printer_data'
            source = root / 'stock.conf'
            source.write_text('update_config=1\n')
            text = script.read_text().replace('/oem/printer_data', str(base)).replace('[ ! -L /oem ]', f'[ ! -L {root / "oem"} ]').replace('/etc/wpa_supplicant.conf', str(source)).replace('chown lava:lava', 'true')
            script.write_text(text)
            dest = base / 'gui/wpa_supplicant.conf'
            env = dict(os.environ, IF_WPA_CONF=str(dest))
            def run():
                subprocess.run(['sh', str(script)], env=env, check=True)
            run()
            self.assertEqual(dest.read_text(), 'update_config=1\n')
            dest.write_text('saved credentials\n')
            run()
            self.assertEqual(dest.read_text(), 'saved credentials\n')
            dest.unlink()
            target = root / 'target'
            target.write_text('untouched\n')
            dest.symlink_to(target)
            run()
            self.assertTrue(dest.is_symlink())
            self.assertEqual(target.read_text(), 'untouched\n')
            dest.unlink()
            source.unlink()
            run()
            self.assertFalse(dest.exists())


if __name__ == '__main__':
    unittest.main()
