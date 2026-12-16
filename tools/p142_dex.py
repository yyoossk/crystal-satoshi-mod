#!/usr/bin/env python3
"""Phase 142 part (report on Ver.1.4.11):
 * Pokédex evolution page (kit's dexinfo, bank 96): before the player has reached Johto (EV_ARRIVED $34C), evolutions
   into Gen II Pokémon (species >= 152: Scizor, Porygon2, Steelix, Crobat, ...) are left out (a Pokémon left with
   none says 「しんかしない」).  The two calls of DI_ReadEvo (96:7C13, from 96:7BC8 / 7C5C) go to a 15-byte stub in
   bank 96's tail, which calls DI_ReadEvo and asks 8F whether to skip the evolution (then reads the next one).
 * Trainer card, Kanto page (phase 134): the badges are drawn with Crystal's Johto OAM table, where bits 4 and 5
   (Mineral / Storm) sit at the bottom row's 2nd / 1st places (Chuck before Jasmine).  For Kanto bit 4 is Koga's Soul
   Badge and bit 5 Sabrina's Marsh Badge, while the faces are Koga 1st, Sabrina 2nd: the pink Soul Badge showed
   under Sabrina.  When page 3 is loaded the Kanto badges are copied with bits 4 / 5 swapped into
   wTrainerCardBadgeAttributes + 1 ($CF5B, free while the card is shown), and the badge animation reads that byte.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space

NEW = 0x8F
DIB = 0x96
READ_EVO = 0x7C13
CALLERS = (0x7BC8, 0x7C5C)
TMP5 = 0xD077                    # DI_TMP + 5: the evolution's species
EV_ARRIVED = 0x34C
FLAG = 0xDA65 + EV_ARRIVED // 8
MASK = 1 << (EV_ARRIVED % 8)
W_KANTO = 0xD84B
SCRATCH = 0xCF5B                 # wTrainerCardBadgeAttributes + 1


def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    sp = Space(rom)
    f, n = bank_free_tail(rom, NEW); sp.set_area(NEW, f + 16, NEW * 0x4000 + 0x4000)
    # ---- 8F: skip a Gen II evolution before Johto.  in: c = rows (0 = end); out (through FarCall): a = c, Z = skip
    chk_at = sp.here(NEW)
    chk = (b'\x79\xa7\x20\x03' + b'\xf6\x01\xc9'                                   # ld a,c / and a / jr nz / or 1 / ret
           + b'\xfa' + w16(TMP5) + b'\xfe\x98\x38\x07'                             # ld a,[species] / cp 152 / jr c keep
           + b'\xfa' + w16(FLAG) + bytes([0xE6, MASK]) + b'\xc8'                  # ld a,[flag] / and mask / ret z (skip)
           + b'\x79\xa7\xc9')                                                     # keep: ld a,c / and a / ret
    assert sp.put(NEW, chk) == chk_at
    # ---- bank 96 stub
    s, fr = bank_free_tail(rom, DIB)
    stub_at = 0x4000 + s % 0x4000
    stub = (b'\xcd' + w16(READ_EVO) + b'\xe5\x4f' + bytes([0x3E, NEW, 0x21]) + w16(chk_at) + b'\xcf\xe1')
    stub += b'\x28' + bytes([(-(len(stub) + 2)) & 0xFF]) + b'\xc9'
    assert len(stub) <= fr, (len(stub), fr)
    assert set(rom[s:s + len(stub)]) <= {0, 0xFF}
    rom[s:s + len(stub)] = stub
    for c in CALLERS:
        o = fo(DIB, c); assert rom[o:o + 3] == b'\xcd' + w16(READ_EVO), rom[o:o + 3].hex()
        rom[o + 1:o + 3] = w16(stub_at)
    log.append('Pokédex evolutions: Gen II ones hidden before Johto (stub %02X:%04X, check %02X:%04X)' % (DIB, stub_at, NEW, chk_at))

    # ---- trainer card Kanto page: bits 4 / 5 swapped for the badge animation
    B = 9
    seg = bytes(rom[B * 0x4000:B * 0x4000 + 0x4000])
    kan = bytes.fromhex('f09be607c0fa58cf3ce607ea58cf') + b'\xfa' + w16(W_KANTO) + b'\x4f\x21'
    i = seg.find(kan); assert i >= 0 and seg.find(kan, i + 1) < 0
    ka = 0x4000 + i
    o = B * 0x4000 + i + 15; assert rom[o:o + 2] == w16(W_KANTO)
    rom[o:o + 2] = w16(SCRATCH)
    wrap = bytes([0x3E, NEW, 0x21])                                               # page 3 load wrapper: farcall 8F:kp
    j = seg.find(wrap, i + len(kan)); assert 0 < j - i < 40, j - i
    kp = seg[j + 3] | seg[j + 4] << 8
    sw_at = sp.here(NEW)
    sw = (b'\xfa' + w16(W_KANTO) + b'\x47'                                        # ld a,[kanto] / ld b,a
          + b'\xe6\xcf\x4f'                                                       # and $CF / ld c,a
          + b'\x78\xe6\x10\x07\xb1\x4f'                                           # bit4 -> bit5
          + b'\x78\xe6\x20\x0f\xb1'                                               # bit5 -> bit4
          + b'\xea' + w16(SCRATCH) + b'\xc3' + w16(kp))
    assert sp.put(NEW, sw) == sw_at
    o = B * 0x4000 + j + 3; rom[o:o + 2] = w16(sw_at)
    log.append('Trainer card Kanto page: badges bits 4/5 swapped for the Johto OAM places ($CF5B, 8F:%04X, anim 9:%04X)' % (sw_at, ka))
