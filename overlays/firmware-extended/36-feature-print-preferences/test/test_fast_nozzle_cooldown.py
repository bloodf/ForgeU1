# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'root/home/lava/klipper/klippy/extras'))
from fast_nozzle_cooldown import cooling_cutoff


if __name__ == '__main__':
    assert cooling_cutoff(130, 170, 5) == 135
    assert cooling_cutoff(130, 136, 8) is None
    assert cooling_cutoff(130, 135, 5) is None
    assert cooling_cutoff(130, 120, 5) is None
    print('fast nozzle cooldown checks passed')
