#!/usr/bin/env python3
"""Phase 141 (Tyo's report on Ver.1.4.10):
 parts (p141_*.py):
  crash  : event flags AD8/ADA-ADE lived in $DA5C (the trainer win/lose text bank, cleared every battle) -> AC8-ACD ($DA5A);
           old saves mended on Continue (a trainer battle after Continue froze or reset)
  cycling: Cycling Road: B (and A) stop the downhill roll like Red; the gates let a bike rider out without the "no bike" scolding
  gate   : Route 22 gate: Ash faces the south guard; the north guard's first-time Boulder Badge talk; a landmark sign cut short by a
           script no longer leaves the map broken (Route 23's first guard)
  dex    : after the second Dojo ball the map isn't shifted (scroll 0 and $9800 after the page)
  moves  : effectiveness shown for variable-power moves (Magnitude, Return, Hidden Power with its real type, ...), ×0 for fixed-damage
           moves on immune targets; Dragon Rage / Sonic Boom's power shown as "ー"
  safari : 500 steps at start, the step box drawn after the font, time up at 0 steps, the follower into its ball on the gate's walks
usage: build_phase141.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p141_crash', 'p141_cycling', 'p141_gate', 'p141_dex', 'p141_moves', 'p141_safari']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P141_ONLY')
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
