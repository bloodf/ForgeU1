# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

OVERLAY = Path(__file__).resolve().parents[1]


class ManualExposureTest(unittest.TestCase):
    def test_boot_selection_keeps_auto_and_other_modes_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / 'config'
            config.write_text('#!/bin/sh\ncase "$4" in internal) echo "$CAMERA_MODE";; internal_exposure) echo "$EXPOSURE_MODE";; esac\n')
            config.chmod(0o755)
            helper = root / 'helper'
            helper.write_text('#!/bin/sh\ntouch "$CALLED"\n')
            helper.chmod(0o755)
            init = OVERLAY / 'root/etc/init.d/S50camera-exposure'
            script = root / 'init'
            script.write_text(init.read_text().replace('/usr/local/bin/extended-config.py', str(config)).replace('/usr/local/sbin/camera-exposure-manual.sh', str(helper)))
            called = root / 'called'
            for mode, exposure, expected in (('paxx12', 'auto', False), ('snapmaker', 'manual', False), ('paxx12-ai', 'manual', False), ('paxx12', 'manual', True)):
                called.unlink(missing_ok=True)
                env = dict(os.environ, CAMERA_MODE=mode, EXPOSURE_MODE=exposure, CALLED=str(called))
                subprocess.run(['sh', str(script), 'start'], env=env, check=True)
                self.assertEqual(called.exists(), expected)

    def test_manual_tuning_and_failed_mount_rollback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            iq = root / 'iq'
            iq.mkdir()
            for name in ('a.json', 'b.json'):
                (iq / name).write_text('{"AecOpType":"RK_AIQ_OP_MODE_AUTO"}')
            commands = root / 'bin'
            commands.mkdir()
            log = root / 'log'
            for name, body in {
                'pidof': 'exit 1',
                'mount': '[ "${FAIL_MOUNT:-}" != "yes" ] || case "$3" in */b.json) exit 1;; esac\necho "mount $3" >> "$LOG"',
                'umount': 'echo "umount $1" >> "$LOG"',
                'rkaiq': 'echo "$1" >> "$LOG"',
            }.items():
                path = commands / name
                path.write_text('#!/bin/sh\n' + body + '\n')
                path.chmod(0o755)
            mounts = root / 'mounts'
            mounts.write_text('')
            source = OVERLAY / 'root/usr/local/sbin/camera-exposure-manual.sh'
            text = source.read_text().replace('IQ_DIR=/etc/iqfiles', f'IQ_DIR={iq}').replace('/proc/mounts', str(mounts)).replace('/tmp/camera-iq-manual.', str(root / 'manual.')).replace('/etc/init.d/S40rkaiq_3A', str(commands / 'rkaiq')).replace('/tmp/.rkaiq_3A', str(root / 'pid'))
            script = root / 'run.sh'
            script.write_text(text)
            env = dict(os.environ, PATH=f'{commands}:' + os.environ['PATH'], LOG=str(log))
            subprocess.run(['sh', str(script)], env=env, check=True)
            files = list(root.glob('manual.*/*.json'))
            self.assertEqual(len(files), 2)
            self.assertTrue(all('RK_AIQ_OP_MODE_MANUAL' in f.read_text() for f in files))
            self.assertEqual(log.read_text().splitlines(), ['stop', f'mount {iq}/a.json', f'mount {iq}/b.json', 'start'])
            log.unlink()
            result = subprocess.run(['sh', str(script)], env=dict(env, FAIL_MOUNT='yes'))
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(log.read_text().splitlines(), ['stop', f'mount {iq}/a.json', f'umount {iq}/a.json', 'start'])


if __name__ == '__main__':
    unittest.main()
