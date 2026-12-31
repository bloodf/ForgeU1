# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'root/home/lava/klipper/klippy/extras'))
from print_start_no_purge import PrintStartNoPurge


def read_start(gcode):
    with tempfile.NamedTemporaryFile('w', suffix='.gcode', delete=False) as f:
        f.write(gcode)
    try:
        return PrintStartNoPurge._read_start(None, f.name)
    finally:
        Path(f.name).unlink()


if __name__ == '__main__':
    # Stock shape: heat, purge, cool down, home Z, reheat
    stock = 'M104 S140\nM109 S220\nSM_PRINT_PREEXTRUDE_FILAMENT INDEX=0\nM109 S130\nG28 Z\nM109 S220\n'
    end, top = read_start(stock)
    assert end == stock.index('G28 Z') and top == 220

    # Homes hot with no cool-down: the heat must not be lowered
    hot = 'M109 S220\nSM_PRINT_PREEXTRUDE_FILAMENT INDEX=0\nG28 Z\nG1 X10 E1\n'
    assert read_start(hot)[0] == 0

    # No purge command before Z homing
    assert read_start('M109 S220\nM109 S130\nG28 Z\n')[0] == 0

    # Homes all axes first
    assert read_start('G28\nM109 S220\nSM_PRINT_PREEXTRUDE_FILAMENT\nM109 S130\nG28 Z\n')[0] == 0

    print('print start no purge checks passed')
