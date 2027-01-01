"""Phase 151 part (report 2027-01-01): closing the menu from the trainer card's Kanto badge page broke the screen
 (the menu's letters and the map's tiles) until the next map load, when the player had Kanto badges.
 Phase 142 kept the Kanto badges with bits 4 / 5 swapped in $CF5B as "wTrainerCardBadgeAttributes + 1, free while
 the card is shown", but in this ROM $CF5B is wRequested2bppSize (home 0EA4 Request2bpp: $CF5B size, $CF5C source,
 $CF5E destination): with badges the VBlank took the value as a pending 2bpp transfer and, when the card closed and
 the map's tiles were being loaded again, copied up to 255 tiles of code (from the last request's source) over them.
 Now the byte is $D2FE (wOTPartyMon2: used only in battles and links; phase 149's gift code uses $D2B1-$D2FD).
 The two places: the writer 8F:4D9A (phase 142's swap, on loading page 3) and the reader 9:7FEA (the Kanto badge
 animation).  No other MOD code writes $CF5B-$CF5F (the only other read, 8E:5F6B, waits for a real request)."""
from lib import fo

OLD, NEW = 0xCF5B, 0xD2FE
SITES = [((0x8F, 0x4D9A), 0xEA), ((0x09, 0x7FEA), 0xFA)]


def apply(rom, log):
    for (b, a), op in SITES:
        o = fo(b, a)
        assert rom[o:o + 3] == bytes([op, OLD & 0xFF, OLD >> 8]), ('%02X:%04X' % (b, a), rom[o:o + 3].hex())
        rom[o + 1:o + 3] = bytes([NEW & 0xFF, NEW >> 8])
    log.append('trainer card Kanto page: the swapped badges kept in $%04X (was $%04X, wRequested2bppSize)' % (NEW, OLD))
