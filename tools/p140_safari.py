"""Phase 140 part: the Safari Zone gate's worker stopped nobody again (Red: ¥500 for 30 Safari Balls and 500 steps).
Phase 28 keeps the gate's scene in $DA5E (scene 0: the coord events at (3,2) / (4,2) that stop the player; 1: in the
game) -- the last bytes of the extended event flags' WRAM, so flags 0xAE0.. must stay unused.  Phase 136 (the Viridian
Forest trainers only the Pikachu version has: 0xAED / 0xAEE) and phase 138 (Mr. Fuji left the Pokémon Tower: 0xAEF)
used flags in $DA5E: once one of them was set the gate's scene was no longer 0 and its coord events never ran.
 * The three flags move to free ones: 0xADA / 0xADB / 0xADC ($DA5C bits 2-4).
 * Old saves: on Continue (phase 54's farcall 01:5D4E -> ContinueLoad) $DA5E bits 5-7 move to $DA5C bits 2-4.
"""
import os
from lib import *

OLD_NEW = {0xAED: 0xADA, 0xAEE: 0xADB, 0xAEF: 0xADC}
# where phases 136 / 138 wrote the flags: (bank, address of the flag word, bytes before it)
SITES = [(0x69, 0x4866, 0xAED, b''),          # Viridian Forest lass: trainer header
         (0x69, 0x48CA, 0xAEE, b''),          # Viridian Forest bug catcher: trainer header
         (0x7B, 0x7F6E, 0xAEF, b'\x33'),      # Tower 7F: setevent (Mr. Fuji leaves)
         (0x7B, 0x7FB3, 0xAEF, b'')]          # Tower 7F: Mr. Fuji's object event flag
CONT_HOOK = (0x01, 0x5D4E)                     # phase 54: ld a, CODE_BANK ; ld hl, ContinueLoad ; rst FarCall
EXT = 0xDA01


def flag_byte(f): return EXT + ((f - 0x800) >> 3), f & 7


def apply(rom, log):
    for b, a, old, pre in SITES:
        o = fo(b, a)
        assert rom[o:o + 2] == bytes([old & 0xFF, old >> 8]), (hex(b), hex(a), rom[o - 2:o + 3].hex())
        if pre: assert rom[o - len(pre):o] == pre
        new = OLD_NEW[old]; rom[o:o + 2] = bytes([new & 0xFF, new >> 8])
    # the new flags are in one byte, the old ones too, in the same order
    ob, obit = flag_byte(0xAED); nb, nbit = flag_byte(0xADA)
    assert (ob, obit) == (0xDA5E, 5) and (nb, nbit) == (0xDA5C, 2)
    assert flag_byte(0xAEF) == (0xDA5E, 7) and flag_byte(0xADC) == (0xDA5C, 4)
    # Continue: mend old saves, then phase 54's ContinueLoad
    o = fo(*CONT_HOOK); assert rom[o] == 0x3E and rom[o + 2] == 0x21 and rom[o + 5] == 0xCF, rom[o:o + 6].hex()
    cbank, caddr = rom[o + 1], rom[o + 3] | rom[o + 4] << 8
    B = 0x8F
    s = bank_free_tail(rom, B)[0] + 16
    at = 0x4000 + s % 0x4000
    mend = bytes([0x21, 0x5E, 0xDA,          # ld hl, $DA5E
                  0x7E,                      # ld a, [hl]
                  0xE6, 0xE0,                # and %11100000 (old flags 0xAED-0xAEF)
                  0x28, 0x0F,                # jr z, .done
                  0x0F, 0x0F, 0x0F,          # rrca x3: bits 5-7 -> 2-4
                  0x21, 0x5C, 0xDA,          # ld hl, $DA5C
                  0xB6, 0x77,                # or [hl] ; ld [hl], a
                  0x21, 0x5E, 0xDA,          # ld hl, $DA5E
                  0x7E, 0xE6, 0x1F, 0x77])   # ld a, [hl] ; and %00011111 ; ld [hl], a  (the gate's scene)
    assert mend[7] == len(mend) - 8
    # the save is loaded by ContinueLoad: mend after it (not when it failed: carry), in WRAM bank 1
    code = bytes([0x3E, cbank, 0x21, caddr & 0xFF, caddr >> 8, 0xCF,   # farcall ContinueLoad
                  0xD8,                                              # ret c
                  0xF5, 0xF0, 0x70, 0xF5, 0x3E, 0x01, 0xE0, 0x70])  # push af ; ldh a, [rSVBK] ; push af ; ld a, 1 ; ldh [rSVBK], a
    code += mend + bytes([0xF1, 0xE0, 0x70, 0xF1, 0xC9])            # pop af ; ldh [rSVBK], a ; pop af ; ret
    assert s + len(code) <= (B + 1) * 0x4000 and not any(rom[s:s + len(code)])
    rom[s:s + len(code)] = code
    rom[o + 1] = B; rom[o + 3] = at & 0xFF; rom[o + 4] = at >> 8
    log.append('Safari Zone gate scene $DA5E freed: flags AED/AEE/AEF -> ADA/ADB/ADC (69:4866, 69:48CA, 7B:7F6E, 7B:7FB3); '
               'old saves mended on Continue (%02X:%04X, then %02X:%04X)' % (B, at, cbank, caddr))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
