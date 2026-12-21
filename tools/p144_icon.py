"""Phase 144 part: Fuchsia City's Lapras (the map Pokémon) faced sideways when seen from the front.
Phase 132 copied the follower kit's pictures into bank 93 for the Pokémon on Kanto's maps ($B2-, colours remapped);
Lapras's front frames there were still the kit's head icon (side view).  Phase 142 gave the follower Lapras the kit's
real front frames, so the map Lapras ($BB, 93:54AE) gets that same front (standing and walking: 32-byte chunks 0, 1,
6 and 7), remapped as in phase 132.  Its back / side frames are kept (phase 137 / 142 made the follower's side eyes
transparent for a white underlay the map sprites don't have).  Of the other map Pokémon from the kit, none had a
front that wasn't a front view (only Lapras, Gyarados and Porygon did, and only Lapras is on a map)."""
from lib import fo
import p132_mons as M

BANK, LAPRAS_AT, LAPRAS = 0x93, 0x54AE, 131
CHUNKS = (0, 1, 6, 7)


def apply(rom, log):
    i = LAPRAS - 1
    src = fo(0x80 + i // 42, 0x4000 + (i % 42) * 384)
    cur = M.remap(rom[src:src + 384], M.PICS['LAPRAS'][2])
    o = fo(BANK, LAPRAS_AT)
    old = rom[o:o + 384]
    assert old[64:192] == cur[64:192], 'map Lapras (phase 132) not at 93:%04X' % LAPRAS_AT   # back frames match
    for k in CHUNKS:
        rom[o + 32 * k:o + 32 * k + 32] = cur[32 * k:32 * k + 32]
    log.append('map Lapras ($BB, %02X:%04X): front frames = the follower Lapras\'s front (phase 142)' % (BANK, LAPRAS_AT))
