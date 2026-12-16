#!/usr/bin/env python3
"""Phase 143 (the user's choices on Tyo's notes):
 parts (p143_*.py):
  evo  : no evolution into a Gen II Pokémon before Johto ($34C), whatever the kind (level 37, happiness, stones ...)
  prize: Game Corner TM prizes as in Red: Dragon Rage 3300 / TM15 Hyper Beam 5500 / Substitute 7700 (the two taught on the spot)
  surf : the surfing sprite drawn in blue (Lapras), not in Ash's red
usage: build_phase143.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p143_evo', 'p143_prize', 'p143_surf']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P143_ONLY')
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
