#!/usr/bin/env python3
"""Phase 131 part: Cerulean Gym.
 (a) The two gym statues (77:5EB5 / 77:5EC2) first checked event $076F (Crystal's EVENT_TRAINERS_IN_CERULEAN_GYM:
     Misty away) and showed Crystal's 「るすにしています」 note.  This MOD's Cerulean Gym works as in Red, so both go
     straight to the statue script (77:5ECF -> phase 128's Kanto statue: Shigeru before the badge, Shigeru and the
     player after it).
 (b) The swimmer did not come to the player.  The gym's pool is wall collision ($07) and phase 127's trainer sight
     (asm/trainer_sight.asm) stops at walls.  asm/trainer_sight2.asm: the same, but a trainer standing on a wall tile
     (in the pool) is not stopped by the walls between (ledges still stop everyone).  00:3675 farcalls TSight2.
usage (alone): p131_cgym.py IN.gbc OUT.gbc
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from build_phase127 import assemble

FREE_BANK = 0x8E


def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    # (a) statues
    for a in (0x5EB5, 0x5EC2):
        o = fo(0x77, a)
        assert rom[o] == 0x31 and rom[o + 1:o + 3] == w16(0x076F) and rom[o + 3] == 0x08 and \
            rom[o + 4:o + 6] == w16(0x5ECF), rom[o:o + 8].hex(' ')
        rom[o:o + 3] = bytes([0x03]) + w16(0x5ECF)                       # sjump the statue
    log.append('Cerulean Gym statues: no Misty-away note (77:5EB5 / 77:5EC2 -> 5ECF)')
    # (b) trainer sight: swimmers in a wall-collision pool
    old = rom[0x3675:0x367D]
    assert old[:3] == bytes([0x3E, FREE_BANK, 0x21]) and old[5:] == bytes([0xCF, 0xC9, 0x00]), old.hex(' ')
    sym = assemble(rom, 'trainer_sight2.asm', FREE_BANK, {})
    rom[0x3678:0x367A] = w16(sym['TSight2'])
    log.append('trainer sight 2 (a trainer in a pool sees over its walls): %02X:%04X' % (FREE_BANK, sym['TSight2']))


if __name__ == '__main__':
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
