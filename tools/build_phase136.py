#!/usr/bin/env python3
"""Phase 136 (Pikachu version additions):
 parts (p136_*.py):
  persian: Giovanni in the Rocket Hideout has the Pikachu version's party (Onix, Rhyhorn, Persian)
  yellow : the trainers only the Pikachu version has (Viridian Forest: a lass and a bug catcher)
usage: build_phase136.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p136_persian', 'p136_yellow']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P136_ONLY')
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
