#!/usr/bin/env python3
"""Phase 149 (gifts to the box):
 parts (p149_giftbox.py):
  giftbox: Pokémon and eggs given to the player go to the box when the party is full ("no room" only when the box is
           full too): gift / prize party checks, the Togepi and Day-Care eggs, the fossils, the Celadon Eevee (also given
           again and again), the MOD's gift results, Prof. Elm's three balls
usage: build_phase149.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p149_giftbox']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P149_ONLY')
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
