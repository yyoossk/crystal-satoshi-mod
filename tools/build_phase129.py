#!/usr/bin/env python3
"""Phase 129 (2026-11-26):
 1. Dragon's Den: the elder gives Dratini again, as in Crystal (phase 60 had made it Larvitar).  With Dratini, the
    elder's quiz reward (Extreme Speed when every answer was right) works again.
 2. Larvitar instead: a Goldenrod Game Corner prize (the 800-coin Lv 15 slot, phase 60's Phanpy; Phanpy is wild on
    Johto's routes).  Wild Larvitar at Mt. Silver stays as in Crystal.
usage: build_phase129.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from jpchar import encode

DRATINI, LARVITAR, PHANPY = 0x93, 0xF6, 0xE7
ELDER_GIVEPOKE = 0x714F1
PRIZE_SCRIPT = (0x15, 0x62DF, 0x6305)
PRIZE_MENU = 0x56340


def e(s): return encode(s).rstrip(b'\x50')


def main():
    src, outrom, outips = sys.argv[1:4]
    orig = open(JP_BASE, 'rb').read()
    rom = bytearray(open(src, 'rb').read()); log = []
    # 1. the elder's Dratini
    o = ELDER_GIVEPOKE
    assert rom[o] == 0x2D and rom[o + 1] == LARVITAR, rom[o:o + 5].hex(' ')
    rom[o + 1] = DRATINI
    s0 = 0x1C * 0x4000; ka, kb = e('ヨーギラス'), e('ミニりュウ'); assert len(ka) == len(kb)
    blob = bytes(rom[s0:s0 + 0x4000]); k = 0; i = blob.find(ka)
    while i >= 0: rom[s0 + i:s0 + i + len(ka)] = kb; k += 1; i = blob.find(ka, i + 1)
    assert k == 2, k
    log.append('Dragon\'s Den elder: Dratini again (givepoke %X, %d texts)' % (o, k))
    # 2. Goldenrod Game Corner: Phanpy -> Larvitar
    b, a0, a1 = PRIZE_SCRIPT; k = 0
    for p in range(fo(b, a0), fo(b, a1) + 1):
        if rom[p] == 0x40 and rom[p + 1] == PHANPY and rom[p + 2] == 0: rom[p + 1] = LARVITAR; k += 1
        if rom[p] == 0x2D and rom[p + 1] == PHANPY: rom[p + 1] = LARVITAR; k += 1
    assert k == 2, k
    old = e('ゴマゾウ　'); new = e('ヨーギラス'); assert len(old) == len(new)
    i = rom.find(old, PRIZE_MENU, PRIZE_MENU + 0x40); assert i > 0
    rom[i:i + len(old)] = new
    log.append('Goldenrod Game Corner: Larvitar (Lv 15, 800 coins) instead of Phanpy')
    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
