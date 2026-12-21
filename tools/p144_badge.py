"""Phase 144 part: the trainer card's Kanto page showed the Gold Badge under Koga.
Phase 142 swapped bits 4 / 5 of the Kanto badges for Crystal's Johto OAM table (bit 4 is drawn 2nd on the lower row,
bit 5 1st), so Koga's bit now lands on the 1st place, but that OAM entry draws tile $14, badge picture 5 (Sabrina's
Gold Badge); Sabrina's lands on the 2nd place with tile $10, picture 4 (Koga's Soul Badge).  The Kanto badge sheet
(9:6318, BadgeGFX2, written by phase 134 from Red's gfx) gets pictures 4 and 5 swapped to match."""
from lib import fo

B = 9
BADGE_GFX2 = 0x6318
SZ = 64                     # one badge = 4 tiles


def apply(rom, log):
    o = fo(B, BADGE_GFX2)
    p4 = bytes(rom[o + 4 * SZ:o + 5 * SZ]); p5 = bytes(rom[o + 5 * SZ:o + 6 * SZ])
    assert p4 != p5 and rom[o:o + SZ] != rom[fo(B, 0x6058):fo(B, 0x6058) + SZ], 'Kanto badge sheet (phase 134) not found'
    rom[o + 4 * SZ:o + 5 * SZ] = p5
    rom[o + 5 * SZ:o + 6 * SZ] = p4
    log.append('Trainer card Kanto page: badge pictures 4 / 5 swapped (9:%04X) to follow phase 142\'s bit swap' % BADGE_GFX2)
