#!/usr/bin/env python3
"""Phase 131 (report 2026-11-30, Ver.1.4.0):
 parts (p131_*.py):
  fossil : Mt. Moon B2F fossil nerd says Red's 「1こ ずつ」 text (also right after the battle)
  bill   : Bill's house (Sea Cottage) as in Red: the PC (monitor text / cell separator / favorite Pokémon list), 「いいえ」
           continues, Bill does not jump back after the ticket, Bill's own sprite (as in Johto)
  cgym   : Cerulean Gym: the statues (no "Misty is away" note), the swimmers walk up to the player
  misc   : Pewter museum guide faces the player, Cerulean badge-house list fits its frame, Pokémon in houses face the player
  tms    : Kanto TM balls hold Red's moves (taught on pickup, as Mt. Moon's Water Gun)
usage: build_phase131.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p131_fossil', 'p131_bill', 'p131_cgym', 'p131_misc', 'p131_tms']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P131_ONLY')
    orig = open(JP_BASE, 'rb').read()
    rom = bytearray(open(src, 'rb').read()); log = []
    for p in PARTS:
        if only and p not in only: continue
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), p + '.py')):
            importlib.import_module(p).apply(rom, log)
        else:
            log.append('(missing part %s)' % p)
    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
