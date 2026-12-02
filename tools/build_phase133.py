#!/usr/bin/env python3
"""Phase 133 (report 2026-12-03, Ver.1.4.2):
 parts (p133_*.py):
  lvbox : the level-up stats box: a colored status (PAR ...) showed on the box's text (Sp.Def) for a few frames while
          it closed - the status cells stay blank until the whole screen has been sent
  vline : Splash's bounce (and the other per-line SCY / SCX battle effects): the line at a picture's border was
          one frame off now and then (the timer interrupt held back the LCD interrupt) - the timer is stopped
          while such an effect runs (asm/vtimer.asm)
usage: build_phase133.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p133_vline', 'p133_lvbox']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P133_ONLY')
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
