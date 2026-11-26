"""Phase 128 part: Pewter Museum 1F fossils (Aerodactyl / Kabutops pictures, phase 26).
The fossil signs run `callasm fossil_pic` with no `opentext` before it.  The overworld keeps its own scrolled BG map
(hSCY / wBGMapAnchor follow the walking, wTilemap is not kept up to date), and only opentext (OpenText ->
ReanchorBGMap) puts the screen back to an anchored, freshly drawn tilemap; Pokepic draws its box into that tilemap.
After walking from one fossil to the other (3 rows), the picture box and the room were drawn with the old anchor:
seen shifted up (Aerodactyl -> Kabutops) or down (Kabutops -> Aerodactyl).
Fix: each fossil routine first calls RefreshScreen (JP 00:2D8C: ClearWindowData, ReanchorBGMap_NoOAMUpdate,
HDMA transfer, LoadFonts — OpenText without the empty speech box), then runs as before.
"""
from lib import fo, attrs, parse_events, bank_free_tail

REFRESH_SCREEN = 0x2D8C
MUSEUM = (0x1A, 0x4F)                       # Museum1F (phase 26)
CALLASM = 0x0E


def _hdr(rom, g, m):
    gp = rom[0x94000 + 2 * (g - 1)] | rom[0x94001 + 2 * (g - 1)] << 8
    return fo(0x25, gp) + 9 * (m - 1)


def apply(rom, log):
    assert rom[REFRESH_SCREEN:REFRESH_SCREEN + 15] == bytes.fromhex('cd821ff09df53e01d7cd9c65cdf22d')
    a = attrs(rom, _hdr(rom, *MUSEUM)); sb = a['scbank']
    ev = parse_events(rom, sb, a['events'])
    n = 0
    for _, bg in ev['bgs']:
        o = fo(sb, bg[3] | bg[4] << 8)
        if rom[o] != CALLASM: continue
        cb, ca = rom[o + 1], rom[o + 2] | rom[o + 3] << 8
        r = fo(cb, ca)
        if rom[r] != 0x3E or rom[r + 1] not in (0x8D, 0x8E): continue       # ld a, KABUTOPS / AERODACTYL
        if rom[r + 2:r + 5] != bytes([0xEA, 0xC8, 0xD0]): continue
        st = bank_free_tail(rom, cb)[0] + 2
        stub = bytes([0xCD, REFRESH_SCREEN & 0xFF, REFRESH_SCREEN >> 8, 0xC3, ca & 0xFF, ca >> 8])
        assert st + len(stub) <= (cb + 1) * 0x4000
        rom[st:st + len(stub)] = stub
        sa = 0x4000 + st - cb * 0x4000
        rom[o + 2] = sa & 0xFF; rom[o + 3] = sa >> 8
        log.append('museum fossil sign %02X:%04X: callasm %02X:%04X -> RefreshScreen stub %02X:%04X'
                   % (sb, bg[3] | bg[4] << 8, cb, ca, cb, sa))
        n += 1
    assert n == 2, n
