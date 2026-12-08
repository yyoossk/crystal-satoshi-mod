#!/usr/bin/env python3
"""Phase 138 (Tyo's report on Ver.1.4.7):
 parts (p138_*.py):
  tower: Pokémon Tower 7F Jessie & James block the way (come up like the Pikachu version), Mr. Fuji leaves the tower,
         5F hidden Ether, the 5F purified zone flashes and plays the heal music
  heal : Pokémon Center: the following Pokémon goes away while the heal animation is watched, a heal sound when it isn't
  fix  : Game Corner hidden coins silent after picked up, spinner tiles: the follower waits behind without one more spin
  dojo : Fighting Dojo's ball before the master is beaten (no clash with his words), the Pokédex page centred
usage: build_phase138.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p138_tower', 'p138_heal', 'p138_fix', 'p138_dojo']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P138_ONLY')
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
