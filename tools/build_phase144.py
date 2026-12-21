#!/usr/bin/env python3
"""Phase 144 (Tyo's report on Ver.1.4.12):
 parts (p144_*.py):
  silph  : Silph Co.: bank 7A copied to E8 (room for events); 11F Giovanni faces Ash and fades out; hidden Ether (5F) / Full Restore (9F);
           the president's PC; Red's Silph Co. and Power Plant music (bank E9, songs $5B / $5A)
  copycat: Copycat's house: hidden Nugget; asks for the Poké Doll and teaches Mimic on the spot (no Crystal TM31)
  badge  : trainer card Kanto page: Koga's / Sabrina's badge pictures swapped back
  icon   : Fuchsia's Lapras (map Pokémon) front frames = the follower's front
  status : status cells after a ball from the bag, and after curing a status in the party list (asm/partycells.asm)
  speed  : rooms with many people: a step no slower than elsewhere
usage: build_phase144.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p144_silph', 'p144_copycat', 'p144_badge', 'p144_icon', 'p144_status', 'p144_speed']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P144_ONLY')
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
