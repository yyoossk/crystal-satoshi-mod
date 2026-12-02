#!/usr/bin/env python3
"""Phase 132 (report 2026-12-02, Ver.1.4.1):
 parts (p132_*.py):
  mons    : Pokémon sprites on the maps (S.S. Anne Machoke / Wigglytuff, Vermilion Machop / Spearow ...) and facing
  maps    : S.S. Anne chef's text, Route 11/12 gate 2F stairs, roof colors across the Route 11/12 border, Route 23 badge
            check flicker
  trades  : in-game trades as in Red (Route 2, Route 11 gate ...), gender shown, colors in the trade scene
  status  : battle status colors (darkening moves, timing) and the level flicker
  vslide  : vertical (SCY) move animations move the whole picture
  tmoves  : Kanto trainers' Pokémon know Red's moves (Misty's Starmie had Recover)
  gymtm   : Kanto gym leaders give Red's TM moves (taught on the spot)
  tpics   : trainer battle pictures / colors as in the Red full-color hack (Engineer)
  r23     : Route 23's roof palette (the gate's roof at the bottom looked like a grey floor)
usage: build_phase132.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p132_mons', 'p132_maps', 'p132_trades', 'p132_status', 'p132_vslide', 'p132_tmoves', 'p132_gymtm', 'p132_tpics', 'p132_r23']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P132_ONLY')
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
