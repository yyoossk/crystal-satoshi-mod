#!/usr/bin/env python3
"""Phase 140 (Tyo's report on Ver.1.4.8, Fuchsia City):
 parts (p140_*.py):
  safari : the Safari Zone gate's state byte ($DA5E) was set by event flags AED/AEE/AEF (phases 136/138) -> ADA/ADB/ADC; old saves mended on Continue
  house  : Route 19's Pikachu-version map: the beach house door, warp and inside; the Crystal gate carpet at (13,0) gone
  fuchsia: Fuchsia Pokémon Center's Janine-mimic girl only after the Johto League (flag ADE) and she spins herself; the gym statues say Koga
           before then; Route 19's people and sign at the Pikachu version's places
usage: build_phase140.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p140_safari', 'p140_house', 'p140_fuchsia']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P140_ONLY')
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
