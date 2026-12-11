"""Phase 141 part: the Pokédex page shown from a script (phase 139's routine in bank 8F) (Tyo's report on Ver.1.4.10).
 After the page, phase 139 put the overworld's hSCX / hSCY back (16 / 0 at the dojo's right ball), but the screen comes
 back through ExitAllMenus, which copies the saved screen to the BG map's top left ($9800) - that needs hSCX = hSCY = 0.
 So the map stood 16 pixels off for some frames (from the fade-in until the next text box reanchored the map: the dojo,
 after looking at the other ball first).  Now the routine leaves the screen as a reanchor does: hSCX = hSCY = 0 and
 wBGMapAnchor = $9800 (the map then draws its next rows / columns where they belong).
"""
from lib import fo, bank_free_tail

BANK = 0x8F
H_SCX, H_SCY = 0xCF, 0xD0
W_BGMAP_ANCHOR = 0xD183
FARCALL_PAGE = bytes([0x3E, 0x3E, 0x21, 0x09, 0x7A, 0xCF])        # farcall 3E:7A09 (the page)
PUT_BACK = bytes([0xF1, 0xE0, H_SCY, 0xF1, 0xE0, H_SCX])


def apply(rom, log):
    lo, hi = fo(BANK, 0x4000), fo(BANK, 0x7FFF)
    j = rom.find(FARCALL_PAGE + PUT_BACK, lo, hi)
    assert j > 0 and rom.find(FARCALL_PAGE + PUT_BACK, j + 1, hi) < 0
    k = j + len(FARCALL_PAGE)
    helper = bytes([0xE1,                                          # pop hl (the return address)
                    0xF1, 0xF1,                                    # pop af ; pop af (the saved hSCY / hSCX)
                    0xAF, 0xE0, H_SCX, 0xE0, H_SCY,                # hSCX = hSCY = 0
                    0xEA, W_BGMAP_ANCHOR & 0xFF, W_BGMAP_ANCHOR >> 8,
                    0x3E, 0x98, 0xEA, (W_BGMAP_ANCHOR + 1) & 0xFF, (W_BGMAP_ANCHOR + 1) >> 8,   # wBGMapAnchor = $9800
                    0xE9])                                         # jp hl
    s = bank_free_tail(rom, BANK)[0] + 2
    assert rom[s:s + len(helper)] == bytes(len(helper))
    rom[s:s + len(helper)] = helper
    a = 0x4000 + s % 0x4000
    rom[k:k + 6] = bytes([0xCD, a & 0xFF, a >> 8, 0x00, 0x00, 0x00])
    log.append('Pokédex page from scripts: after the page hSCX = hSCY = 0 and wBGMapAnchor = $9800 (%02X:%04X, called from %02X:%04X)'
               % (BANK, a, BANK, 0x4000 + k % 0x4000))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
