#!/usr/bin/env python3
"""Phase 147 (Kanto after Johto, the user's choices):
 parts (p147_*.py):
  postgame2: the power plant manager's TM07 (Route 10 Pokémon Center), the Trainer House receptionist (Viridian Pokémon
             Center, once a day), the Celadon diner's hidden Leftovers, Route 25's Cooltrainer Kevin (Nugget, battle)
usage: build_phase147.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p147_postgame2']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P147_ONLY')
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
