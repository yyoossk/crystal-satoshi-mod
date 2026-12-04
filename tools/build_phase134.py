#!/usr/bin/env python3
"""Phase 134 (Tyo's report on Ver.1.4.3):
 parts (p134_*.py):
  ssanne : S.S. Anne 3F stairs (went down by bumping the wall to the right), 2F left room gentleman shows Snorlax to the end,
           Route 12 / 16 Snorlax shown as Satoshi with a save from an older version
  gymtext: Misty after the gym talked about Sunny Day; the gym leaders' offers said Crystal TM numbers (Surge "TM24 is Thunderbolt")
  johto  : before reaching Johto the trainer card shows the Kanto badges page and the Pokégear's today line shows no Johto event
  dig    : Dig (and the other SCY effects) left the top line (line 0) of the enemy's picture
usage: build_phase134.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p134_ssanne', 'p134_gymtext', 'p134_johto', 'p134_dig']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P134_ONLY')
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
