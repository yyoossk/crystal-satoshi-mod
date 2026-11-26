#!/usr/bin/env python3
"""Phase 129 (2026-11-26):
 1. Dragon's Den: the elder gives Dratini again, as in Crystal (phase 60 had made it Larvitar).  With Dratini, the
    elder's quiz reward (Extreme Speed when every answer was right) works again.
 2. Larvitar instead: wild in Mt. Mortar B1F (before the Johto League), morning / day / night, in the 4% and 1% slots
    (phase 60's Furret, Lv 18) as Lv 17 / 18.  Wild Larvitar at Mt. Silver stays as in Crystal.
usage: build_phase129.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from jpchar import encode

DRATINI, LARVITAR = 0x93, 0xF6
ELDER_GIVEPOKE = 0x714F1
WILD_BANK, JOHTO_GRASS = 0x0A, 0x660C
MORTAR_B1F = (3, 60)
FURRET = 0xA2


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
    # 2. Mt. Mortar B1F: Larvitar in slots 6 / 7 of each time of day
    o = fo(WILD_BANK, JOHTO_GRASS)
    while rom[o] != 0xFF and (rom[o], rom[o + 1]) != MORTAR_B1F: o += 47
    assert (rom[o], rom[o + 1]) == MORTAR_B1F
    for t in range(3):
        for slot, lv in ((5, 17), (6, 18)):
            p = o + 5 + 2 * (7 * t + slot)
            assert rom[p + 1] == FURRET, (t, slot, rom[p:p + 2].hex())
            rom[p] = lv; rom[p + 1] = LARVITAR
    log.append('Mt. Mortar B1F: wild Larvitar Lv 17 (4%%) / 18 (1%%), %02X:%04X' % (WILD_BANK, 0x4000 + o % 0x4000))
    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
