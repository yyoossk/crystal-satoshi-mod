#!/usr/bin/env python3
"""Phase 139 (Tyo's report on Ver.1.4.8):
 parts (p139_*.py):
  misc  : Poké Flute plays its tune, Route 15 gate 2F left binoculars (Articuno), the aide's Exp. Share text,
          Route 23 guards (the Tower's hidden item flag AF0 -> ADD, old saves mended)
  follow: Pokémon Center: the follower goes into its ball with the ball animation; Gary (Tower 2F) leaves without stepping on the follower
  dex   : the Pokédex page shown from a script (Fuchsia signs, Dojo balls): centred whatever the scroll, the map restored cleanly
  gate  : Route 22 gate: Boulder Badge check for Route 23 (as in Red), the way to Route 26 shut until Johto is reached
usage: build_phase139.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p139_misc', 'p139_follow', 'p139_dex', 'p139_gate']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P139_ONLY')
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
