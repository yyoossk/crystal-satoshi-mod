#!/usr/bin/env python3
"""Phase 137 (Tyo's report on Ver.1.4.6):
 parts (p137_*.py):
  lavender: Red's Lavender Town and Pokémon Tower music (with Red's wave 5), Gary in the Tower 2F comes up to you
  dojo    : the Fighting Dojo's Pokémon only after beating the Karate Master, the whole Pokédex page while choosing
  party   : the following Pokémon kept right when Bill's PC's Pokémon organiser moves party Pokémon
  bag     : sorting items with SELECT swaps the two items (like moves)
  icons   : following sprites' side eyes, enclosed gaps left transparent, Gyarados's party icon = its following sprite
  fix135  : Celadon hotel bench kid's colour, spinner tiles move smoothly (60 fps)
usage: build_phase137.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p137_lavender', 'p137_dojo', 'p137_party', 'p137_bag', 'p137_icons', 'p137_fix135']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P137_ONLY')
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
