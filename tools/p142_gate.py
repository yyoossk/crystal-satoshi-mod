#!/usr/bin/env python3
"""Phase 142 part: the Victory Road Gate's north guard (Tyo's report on Ver.1.4.11).
 Phase 139 put Red's Boulder Badge check (guard at (11,2), facing left) on row 3 (x 8..11): the player was stopped one
 step south of the guard.  In Red the check is on the guard's own row (Route22Gate: guard (6,2), coords (4,2) / (5,2)),
 so the player is stopped beside him.  The coord events (scenes 0 / 1) move up to row 2, x 8..10 (x 11 is the guard);
 without the badge the push-back step down still leaves the player on row 3, as in Red.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *


def apply(rom, log):
    a = attrs(rom, hdr_index('VictoryRoadGate'))
    ev = parse_events(rom, a['scbank'], a['events'])
    moved = []
    for off, c in ev['coords']:
        sc, y, x = c[0], c[1], c[2]
        if y == 3 and 8 <= x <= 11:
            assert sc in (0, 1), c.hex()
            if x == 11:
                rom[off + 1] = 2; rom[off + 2] = 10        # (the guard's own tile is never stepped on): a 2nd (10,2)
            else:
                rom[off + 1] = 2
            moved.append((sc, x))
    assert len(moved) == 8, moved
    log.append('VictoryRoadGate: the north Boulder Badge check on the guard\'s row (row 2, x 8..10; was row 3)')


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
