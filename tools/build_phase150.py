#!/usr/bin/env python3
"""Phase 150 (the feature kit's Ver.1.8.1 fixes that also happened in this MOD):
 parts (p150_*.py):
  icons  : Farfetch'd's follower (side beak, back feet); the Pokémon on Kanto's maps (phase 132): white holes filled
  sprites: Pewter's Silver Wing old man and Route 14's trade were missing from their groups' sprite lists (not shown)
usage: build_phase150.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p150_icons', 'p150_sprites']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P150_ONLY')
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
