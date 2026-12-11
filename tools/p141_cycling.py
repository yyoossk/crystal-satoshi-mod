#!/usr/bin/env python3
"""Phase 141 part: the Cycling Road.
 * The brake: Red (home/overworld.asm) forces a DOWN press on the Cycling Road only when no direction, A or B is held
   ("hold B to stop" as the sign says).  Crystal's DoPlayerMovement.GetDPad (20:4018) looked at the directions only
   (and PAD_CTRL_PAD $F0), so holding B did nothing.  -> and $F3 (directions, A and B), as in Red.
 * The gates of Routes 16 and 18 (phase 36): the guard's coord events (4 rows each) stopped the player without a
   Bicycle whichever way he was walking.  With the menu's PC (the kit) the Bicycle could be put away after passing
   them, the Cycling Road side then put him on a bicycle anyway (always on the bike), and on his way back he was
   scolded for having no Bicycle while riding one.  Now the check is made only when walking west (facing left,
   towards the Cycling Road); coming back he walks through.  Each coord script's head (checkitem BICYCLE / iftrue)
   jumps to a small wrapper in the same bank: readvar VAR_FACING, ifnotequal LEFT -> end, then the old check.
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

BANK = 0x5B
BICYCLE = 0x07
LEFT = 2
BRAKE = 0x80023                     # 20:4023  and PAD_CTRL_PAD


def apply(rom, log):
    # ---- the brake
    assert rom[BRAKE - 1:BRAKE + 6] == bytes.fromhex('4FE6F0C079F680'), rom[BRAKE - 1:BRAKE + 6].hex()
    rom[BRAKE + 1] = 0xF3
    # ---- the gates' coord events
    s, e = BANK * 0x4000, (BANK + 1) * 0x4000
    heads = [m.start() for m in re.finditer(rb'\x21\x07\x09..\x47\x4C', bytes(rom[s:e]), re.S)]
    assert len(heads) == 8, len(heads)
    o = bank_free_tail(rom, BANK)[0] + 4
    for h in heads:
        h += s
        end = rom[h + 3] | rom[h + 4] << 8
        back = 0x4000 + (h + 5 - s)
        w = 0x4000 + (o - s)
        code = bytes([0x1C, 0x09, 0x07, LEFT, end & 0xFF, end >> 8,          # readvar VAR_FACING; ifnotequal LEFT, end
                      0x21, BICYCLE, 0x09, end & 0xFF, end >> 8,             # checkitem BICYCLE; iftrue end
                      0x03, back & 0xFF, back >> 8])                         # sjump (the stop)
        assert o + len(code) <= e
        rom[o:o + len(code)] = code; o += len(code)
        rom[h:h + 3] = bytes([0x03, w & 0xFF, w >> 8])                       # sjump wrapper
    log.append('Cycling Road: hold B (or A) to stop going downhill (20:4024 $F0 -> $F3); Route 16 / 18 gates: the '
               'Bicycle check only walking west (8 coord scripts -> wrappers %X:%04X-)' % (BANK, 0x4000 + (o - s) - 14 * 8))


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
