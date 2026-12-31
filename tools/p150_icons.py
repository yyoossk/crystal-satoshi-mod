"""Phase 150 part (the feature kit's Ver.1.8.1 fixes, checked on this MOD; 2027-01-01):
 (a) Farfetch'd's follower (index 82): the side frames drew the beak, and the back frames the feet, in color 1 (the
     leek's green) where its front (the party icon) has a white beak and brown feet.  As the kit's PIXFIX: the side
     beak -> color 0 with the white underlay (mask 1: enclosed by the outline), the back feet -> color 2.
 (b) The Pokémon on Kanto's maps made from the follower's pictures (phase 132, bank 93, sprites $B2-: Mewtwo, Articuno,
     Zapdos, Moltres, Lapras, ...): white parts enclosed by the outline are color 0, which the follower shows white
     with its underlay, but a map sprite has no underlay, so the floor showed through them (Cerulean Cave's Mewtwo's
     body was the cave's purple).  Those holes are filled with color 1 (the people's light color): in the front frames
     all of them (as the follower's underlay does), in the back / side frames the ones under phase 137's size for a
     see-through gap (BIG)."""
import re
from lib import fo
from p137_icons import unpack, pack, comps, outside, BIG, T

FW_GFX, FW_MASK = 0x80, 0x87
FARFETCHD = 82
PIXFIX = ([(2, x, y, 0) for x, y in ((2, 8), (3, 8), (1, 9), (2, 9), (3, 9), (4, 9), (3, 10), (4, 10), (5, 10))]
          + [(5, x, y, 0) for x, y in ((2, 9), (3, 9), (1, 10), (2, 10), (3, 10), (4, 10), (3, 11), (4, 11), (5, 11))]
          + [(1, 4, 14, 2), (1, 10, 14, 2), (4, 5, 14, 2), (4, 6, 14, 2)])
MAPMON_TABLE = rb'\xb2\x93..\x0c\x01\xb3\x93'      # phase 132's table: id, bank, addr, tiles, type
FRONT = (0, 3)


def _fw(idx, base): return (base + idx // 42) * 0x4000 + (idx % 42) * 384


def apply(rom, log):
    # (a) Farfetch'd
    o, m = _fw(FARFETCHD, FW_GFX), _fw(FARFETCHD, FW_MASK)
    for f in sorted({f for f, _, _, _ in PIXFIX}):
        px = unpack(rom[o + f * T:o + (f + 1) * T]); mk = unpack(rom[m + f * T:m + (f + 1) * T])
        for ff, x, y, c in PIXFIX:
            if ff != f: continue
            assert px[y][x] == 1, (f, x, y, px[y][x])
            px[y][x] = c
        out = outside(px)
        for ff, x, y, c in PIXFIX:
            if ff == f and c == 0:
                assert (x, y) not in out, (f, x, y)
                mk[y][x] = 1
        rom[o + f * T:o + (f + 1) * T] = pack(px)
        rom[m + f * T:m + (f + 1) * T] = pack([[c & 1 for c in row] for row in mk])
    log.append('Farfetch\'d follower: side beak white (underlay), back feet brown (%d pixels)' % len(PIXFIX))
    # (b) map Pokémon
    hits = [h.start() for h in re.finditer(MAPMON_TABLE, bytes(rom), re.S)]
    assert 1 <= len(hits) <= 2, hits                          # phase 132's table and a later copy (+ $9F)
    pics = {}
    for t in hits:
        while rom[t]:
            sid, b, a, c, ty = rom[t], rom[t + 1], rom[t + 2] | rom[t + 3] << 8, rom[t + 4], rom[t + 5]; t += 6
            if b == 0x93 and c == 12 and ty == 1: pics.setdefault((b, a), sid)   # not PKFC's (their own white)
    done = []; filled = 0
    for (b, a), sid in sorted(pics.items()):
        base = fo(b, a); n = 0
        for f in range(6):
            px = unpack(rom[base + f * T:base + (f + 1) * T])
            for comp in comps(px, 0, outside(px)):
                if f in FRONT or len(comp) < BIG:
                    for x, y in comp: px[y][x] = 1
                    n += len(comp)
            rom[base + f * T:base + (f + 1) * T] = pack(px)
        if n: done.append('$%02X' % sid); filled += n
    log.append('map Pokémon (phase 132): enclosed holes filled with color 1 in %d pictures (%s; %d pixels)'
               % (len(done), ' '.join(done), filled))
