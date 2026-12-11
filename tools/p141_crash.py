"""Phase 141 part: after a trainer battle the game froze or went back to the title screen (Tyo, Ver.1.4.10, a save
from Ver.1.4.8 continued).  The extended event flags' WRAM ends at $DA5B: phase 54 keeps the win/loss text's bank in
$DA5C (WINLOSS_BANK, cleared after every battle by phase 74), phase 28 the Safari Zone's scenes in $DA5D / $DA5E and
phase 24 Route 23's scene in $DA5F.  Flags 0xAD8.. therefore are no flags at all, but phases 135-140 used some:
  0xAD8 (Game Corner hidden coin, phase 135), 0xADA / 0xADB / 0xADC (Viridian Forest lass and bug catcher, Mr. Fuji left
  the Tower: phase 140 moved them there from $DA5E), 0xADD (Tower 5F hidden Elixer, phase 139), 0xADE (Fuchsia's
  Janine impersonator hidden, phase 140)
-- all bits of $DA5C.  Setting one made the next trainer's win/loss text come from a wrong bank (the freeze / the
reset); every battle cleared them again.  Phase 140's Continue mend even moved an old save's flags into $DA5C, so the
first trainer battle after Continue crashed (a wild battle first cleared $DA5C: no crash).
 * The flags move to 0xAC8-0xACD ($DA5A bits 0-5, unused): AD8->AC8, ADA->AC9, ADB->ACA, ADC->ACB, ADD->ACC, ADE->ACD.
 * Continue (phase 140's hook): $DA5E bits 5-7 (Ver.1.4.6-1.4.9's AED-AEF) -> $DA5A bits 1-3, $DA5C's flag bits
   (Ver.1.4.9 / 1.4.10) -> $DA5A, then $DA5C = 0 (no battle is running when the game is saved).
"""
from lib import *

MOVE = {0xAD8: 0xAC8, 0xADA: 0xAC9, 0xADB: 0xACA, 0xADC: 0xACB, 0xADD: 0xACC, 0xADE: 0xACD}
SITES = {0xAD8: [(0x94, 0x5FC2), (0x94, 0x5FD1)],
         0xADA: [(0x69, 0x4866)], 0xADB: [(0x69, 0x48CA)],
         0xADC: [(0x7B, 0x7F6E), (0x7B, 0x7FB3)],
         0xADD: [(0x64, 0x78A4), (0x7B, 0x7A4D), (0x7B, 0x7FE6)],
         0xADE: [(0x8F, 0x4A5D), (0x8F, 0x4A61), (0x8F, 0x4A9A)]}
CONT_HOOK = (0x01, 0x5D4E)
OLD_MEND = bytes.fromhex('cfd8f5f070f53e01e070215eda7ee6e0280f0f0f0f215cdab677215eda7ee61f77f1e070f1c9')


def flag_byte(f): return 0xDA01 + ((f - 0x800) >> 3), f & 7


def apply(rom, log):
    for old, sites in SITES.items():
        new = MOVE[old]
        for b, a in sites:
            o = fo(b, a)
            assert rom[o:o + 2] == bytes([old & 0xFF, old >> 8]), (hex(old), hex(b), hex(a), rom[o - 3:o + 3].hex())
            rom[o:o + 2] = bytes([new & 0xFF, new >> 8])
    assert flag_byte(0xAC8) == (0xDA5A, 0) and flag_byte(0xACD) == (0xDA5A, 5)
    # Continue: the hook (phase 140) -> new mend
    o = fo(*CONT_HOOK); assert rom[o] == 0x3E and rom[o + 2] == 0x21 and rom[o + 5] == 0xCF
    p = fo(rom[o + 1], rom[o + 3] | rom[o + 4] << 8)
    assert rom[p] == 0x3E and rom[p + 2] == 0x21 and rom[p + 5:p + 5 + len(OLD_MEND)] == OLD_MEND, rom[p:p + 48].hex()
    cbank, caddr = rom[p + 1], rom[p + 3] | rom[p + 4] << 8
    code = bytes([0x3E, cbank, 0x21, caddr & 0xFF, caddr >> 8, 0xCF,      # farcall ContinueLoad
                  0xD8,                                                 # ret c (no save)
                  0xF5, 0xF0, 0x70, 0xF5, 0x3E, 0x01, 0xE0, 0x70])     # push af ; push rSVBK ; WRAM bank 1
    code += bytes([0x21, 0x5E, 0xDA, 0x7E, 0xE6, 0xE0, 0x47,             # ld hl,$DA5E ; ld a,[hl] ; and $E0 ; ld b,a
                   0x7E, 0xE6, 0x1F, 0x77,                               # ld a,[hl] ; and $1F ; ld [hl],a (the gate's scene)
                   0x78, 0x0F, 0x0F, 0x0F, 0x0F, 0x47,                   # ld a,b ; rrca x4 (bits 5-7 -> 1-3) ; ld b,a
                   0x21, 0x5C, 0xDA, 0x7E, 0x36, 0x00, 0x4F,             # ld hl,$DA5C ; ld a,[hl] ; ld [hl],0 ; ld c,a
                   0xE6, 0x01, 0xB0, 0x47,                               # and 1 ; or b ; ld b,a       (AD8 -> AC8)
                   0x79, 0xE6, 0x7C, 0x0F, 0xB0,                         # ld a,c ; and $7C ; rrca ; or b (ADA-ADE -> AC9-ACD)
                   0x21, 0x5A, 0xDA, 0xB6, 0x77,                         # ld hl,$DA5A ; or [hl] ; ld [hl],a
                   0xF1, 0xE0, 0x70, 0xF1, 0xC9])                        # pop rSVBK ; pop af ; ret
    B = 0x8F
    s = bank_free_tail(rom, B)[0] + 16
    at = 0x4000 + s % 0x4000
    assert s + len(code) <= (B + 1) * 0x4000 and not any(rom[s:s + len(code)])
    rom[s:s + len(code)] = code
    rom[p:p + 5 + len(OLD_MEND)] = bytes(5 + len(OLD_MEND))            # phase 140's mend: gone
    rom[o + 1] = B; rom[o + 3] = at & 0xFF; rom[o + 4] = at >> 8
    log.append('event flags out of $DA5C (the win/loss text bank): AD8/ADA/ADB/ADC/ADD/ADE -> AC8-ACD ($DA5A); '
               'Continue mends old saves ($DA5E bits 5-7, $DA5C -> $DA5A, $DA5C = 0) %02X:%04X' % (B, at))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
