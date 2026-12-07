#!/usr/bin/env python3
"""Phase 135 (Tyo's second report on Ver.1.4.4):
 parts (p135_*.py):
  colors   : town / building colours (Lavender, Saffron edges, Celadon Mansion roof, dept. store roof desk), Fly's Pokémon colour
  sprites  : Gyarados's front frames, dojo black belts, Celadon hotel bench kid's colour, Route 12/16 Snorlax with old saves, S.S. Anne Snorlax seen
  celadon  : Celadon Mansion blackboard / notebook / Eevee text, hotel PC, Game Corner hidden coins / slot side / gym guide, gym guides' "future champion"
  dept     : Celadon Dept. Store 5F Max Up, 2F TM counter (Red's TMs taught), 3F / roof TMs taught, roof drink girl's texts
  hideout  : Rocket Hideout hidden items, spinner tiles (also Viridian Gym), Giovanni's fade out
  dig2     : Dig on the player's side (the head was cut)
  gymtext2 : Misty's texts that still assumed a TM
usage: build_phase135.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p135_colors', 'p135_sprites', 'p135_celadon', 'p135_dept', 'p135_hideout', 'p135_dig2', 'p135_gymtext2']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P135_ONLY')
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
