#!/usr/bin/env python3
"""Phase 148 (status cells under battle windows):
 parts (p148_status.py):
  status: the player's coloured status cells (VRAM bank 1 tiles, phases 128 / 132) left their attributes under windows drawn
          over them in battle (yes / no for learning a move and for a nickname, the forget-a-move list's frame):
          after ApplyTilemap (tiles only) and the move list window, row 8 x10-19 attributes put back and the cells rewritten
usage: build_phase148.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p148_status']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P148_ONLY')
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
