# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware

from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'root/home/lava/klipper/klippy/extras'))
from smart_toolchange_prime import SmartToolchangePrime, prime_length


def check():
    def length(parked_at, first=False):
        return prime_length(parked_at, 40, first, 10, 20, 30, 10)

    assert length(35) == 0
    assert length(30) == 10
    assert length(20) == 15
    assert length(10) == 20
    assert length(0) == 20
    assert length(None) == 20
    assert length(None, first=True) == 0

    events = {}
    gcode = SimpleNamespace(register_command=lambda *args, **kwargs: None)
    printer = SimpleNamespace(
        get_reactor=lambda: None,
        lookup_object=lambda name: gcode,
        register_event_handler=events.__setitem__,
    )
    prime = SmartToolchangePrime(SimpleNamespace(get_printer=lambda: printer))
    for event in ('print_stats:paused', 'print_stats:new_task_start', 'print_stats:stop'):
        prime.parked_at[1] = 35
        assert length(prime.parked_at.get(1)) == 0
        events[event]()
        assert length(prime.parked_at.get(1)) == 20


if __name__ == '__main__':
    check()
    print('smart toolchange prime checks passed')
