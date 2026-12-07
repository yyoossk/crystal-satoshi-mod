"""Phase 135 part (people / Pokémon pictures), Tyo's report on Ver.1.4.4:
 (a) Route 12 / 16 Snorlax still drawn as Satoshi when talked to, with a game saved there under Ver.1.4.2 / 1.4.3:
     those saves keep phase 132's sprite id ($BC) in the map objects, and phase 134 put $9F back in the map group's
     sprite list instead of $BC -> $BC was not loaded (player's tiles).  Now both ids are in the lists of groups 18
     and 21 (a repeated id of the list gives its place); both give the Snorlax picture (phase 134's table).
 (b) S.S. Anne 2F rooms, the gentleman's Snorlax: registered as seen in the Pokédex, as in Red (and as Bill's
     Pokémon, phase 131).  His script (bank 61, no room left there) jumps to a new one in bank 8E with
     `callasm` -> ld a, SNORLAX - 1 / call SetSeenMon ($3357) before the picture.
 (c) Saffron Fighting Dojo: the karate master and the four black belts used SPRITE_POKEFAN_M ($2D, the fat man)
     -> SPRITE_BLACK_BELT ($41), Crystal's own Dojo sprite.
 (d) Celadon hotel (26:125): the child on the bench (tiles $25 / $35 of tileset 41) used BG palette 7, which the text
     box takes for its own colors -> after talking to him his face was white.  The tiles now use palette 3 (unused by
     tileset 41) with the colors palette 7 had in that room.
 (e) Gyarados following the player: its front (down) frames were the party icon (a head seen from the side, the
     icon shared by the sea serpents); now the follow kit's own front frames of Gyarados (gfxdata/follow/
     130_gyarados.2bpp, the same graphics its back / side frames come from), with the white underlay remade.
"""
import os
from lib import *
import mapdb_jp

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_ID, NEW_ID = 0x9F, 0xBC
GROUPS = (18, 21)

ROOMS_2F = (26, 49)
GENT = (1, 2)
SNORLAX = 0x8F
SET_SEEN = 0x3357
FB = 0x8E

DOJO = 'FightingDojo'
POKEFAN_M, BLACK_BELT = 0x2D, 0x41

HOTEL_TS = 41
KID_TILES = (0x25, 0x35)
KID_PAL = bytes.fromhex('ff43ff432e010000')      # palette 7's colors in the hotel
FREE_PAL = 3

GYARADOS = 129                                   # follower picture number (species - 1)
FW_GFX, FW_MASK = 0x80, 0x87
KIT = os.path.join(HERE, '..', 'kitfx', 'クリスタル追加機能キット（全機能・60fps・バグ修正）', 'gfxdata', 'follow',
                   '130_gyarados.2bpp')


def w16(v): return bytes([v & 0xFF, v >> 8])


def vtile_alias(rom, log):
    """GetSpriteVTile (00:17D9): an object's sprite id not among the loaded ones -> the player's tiles.  Its
    not-found exit (6 bytes) now farcalls a search for the other Snorlax id; when that one is loaded, the routine's
    return address (17F6 .nope) is moved to .done (17FE) with its tile in c (FarCall returns a = c, flags kept)."""
    g = 0x17D9
    exp = bytes.fromhex('e5c52187d10e1f47f0affe00280f78be28102323 0d20f8fa86d1371808fa86d1180323af7ec1e1c9'.replace(' ', ''))
    assert rom[g:g + len(exp)] == exp, rom[g:g + len(exp)].hex(' ')
    nf = g + 0x17F0 - 0x17D9
    f, _ = bank_free_tail(rom, FB); f += 2
    base = 0x4000 + f % 0x4000
    code = bytes([
        0x78, 0xFE, OLD_ID, 0x28, 0x08, 0xFE, NEW_ID, 0x20, 0x13, 0x3E, OLD_ID, 0x18, 0x02,
        0x3E, NEW_ID,                                   # .bc
        0x21, 0x87, 0xD1, 0x0E, 0x1F,                   # .s
        0xBE, 0x28, 0x07, 0x23, 0x23, 0x0D, 0x20, 0xF8,  # .l
        0x37, 0xC9,                                     # .no
        0x23, 0x4E, 0xF8, 0x04, 0x36, 0xFE, 0x23, 0x36, 0x17, 0xAF, 0xC9])   # .f
    # jr targets: .bc 13, .s 15, .l 20, .no 28, .f 30
    assert code[13] == 0x3E and code[15] == 0x21 and code[20] == 0xBE and code[28] == 0x37 and code[30] == 0x23
    assert 5 + 8 == 13 and 9 + 0x13 == 28 and 13 + 2 == 15 and 23 + 7 == 30 and 28 - 8 == 20
    rom[f:f + len(code)] = code
    rom[nf:nf + 6] = bytes([0x3E, FB, 0x21]) + w16(base) + bytes([0xCF])
    log.append('Route 12 / 16 Snorlax: sprite $%02X / $%02X stand for each other when one is not loaded '
               '(saves of 1.4.2-1.4.3; 00:17F0 -> %02X:%04X)' % (OLD_ID, NEW_ID, FB, base))


def gentleman_seen(rom, log):
    at = attrs(rom, mapdb_jp.header(rom, *ROOMS_2F)); bank = at['scbank']
    ev = parse_events(rom, bank, at['events'])
    x, y = GENT
    off = [o for o, ob in ev['objs'] if ob[1] == y + 4 and ob[2] == x + 4]; assert len(off) == 1; off = off[0]
    sc = fo(bank, rom[off + 9] | rom[off + 10] << 8)
    # phase 134: 6A 47 4C ta 53 4C empty 55 8F 83 8F 00 53 56 49 90
    s = bytes(rom[sc:sc + 21])
    assert s[:3] == bytes([0x6A, 0x47, 0x4C]) and s[5:7] == bytes([0x53, 0x4C]) and s[9:11] == bytes([0x55, SNORLAX]), s.hex(' ')
    ta = s[3] | s[4] << 8; tp = fo(bank, ta); te = rom.index(0x57, tp)
    txt = bytes(rom[tp:te + 1])
    f, _ = bank_free_tail(rom, FB); f += 2
    base = 0x4000 + f % 0x4000
    code = bytes([0x3E, SNORLAX - 1, 0xCD]) + w16(SET_SEEN) + bytes([0xC9])
    t1 = base + len(code); t2 = t1 + len(txt)
    sa = t2 + 2
    script = (bytes([0x6A, 0x47, 0x4C]) + w16(t1) + bytes([0x53, 0x4C]) + w16(t2) + bytes([0x0E, FB]) + w16(base)
              + bytes([0x55, SNORLAX, 0x83]) + w16(SNORLAX) + bytes([0x53, 0x56, 0x49, 0x90]))
    blob = code + txt + b'\x00\x57' + script
    assert f + len(blob) <= (FB + 1) * 0x4000
    rom[f:f + len(blob)] = blob
    rom[sc:sc + 4] = bytes([0x04, FB]) + w16(sa)                  # farsjump
    log.append('S.S. Anne 2F gentleman: Snorlax registered as seen (script %02X:%04X, SetSeenMon)' % (FB, sa))


def dojo(rom, log):
    h = hdr_index(DOJO); at = attrs(rom, h); ev = parse_events(rom, at['scbank'], at['events'])
    n = 0
    for off, ob in ev['objs']:
        if rom[off] == POKEFAN_M: rom[off] = BLACK_BELT; n += 1
    assert n == 5, n
    log.append('Fighting Dojo: %d people SPRITE_POKEFAN_M -> SPRITE_BLACK_BELT' % n)


def hotel_kid(rom, log):
    import portmaps as PM
    from portlib import Space
    TS = PM.Tilesets(rom, Space(rom)); e = TS.entry(HOTEL_TS)
    po = fo(0x13, e[13] | e[14] << 8)
    pals = []
    for b in rom[po:po + 0x70]: pals += [b & 0xF, b >> 4]
    assert [t for t, p in enumerate(pals) if p == 7] == list(KID_TILES)
    assert all((p & 7) != FREE_PAL for p in pals)
    for t in KID_TILES:
        o = po + t // 2
        rom[o] = (rom[o] & 0xF0) | FREE_PAL if t % 2 == 0 else (rom[o] & 0x0F) | FREE_PAL << 4
    # the tileset's palettes (loaded by its hook in bank $12: fe 29 28 03 c3 .. .. 21 lo hi)
    b = 0x12 * 0x4000
    i = rom.find(bytes([0xFE, HOTEL_TS, 0x28, 0x03, 0xC3]), b, b + 0x4000); assert i > 0
    assert rom[i + 7] == 0x21
    pa = fo(0x12, rom[i + 8] | rom[i + 9] << 8)
    rom[pa + 8 * FREE_PAL:pa + 8 * FREE_PAL + 8] = KID_PAL
    log.append('Celadon hotel: the bench child (tiles $25 / $35) palette 7 -> %d (text box no longer recolors him)' % FREE_PAL)


def gyarados(rom, log):
    A = open(KIT, 'rb').read(); assert len(A) == 384
    o = (FW_GFX + GYARADOS // 42) * 0x4000 + (GYARADOS % 42) * 384
    m = (FW_MASK + GYARADOS // 42) * 0x4000 + (GYARADOS % 42) * 384
    T = 64
    rom[o:o + T] = A[0:T]                 # standing, down
    rom[o + 3 * T:o + 4 * T] = A[3 * T:4 * T]   # walking, down
    for f in (0, 3):
        rom[m + f * T:m + (f + 1) * T] = mask(bytes(rom[o + f * T:o + (f + 1) * T]))
    log.append('Gyarados follower: front frames from the follow kit (%02X:%04X), underlay remade'
               % (o // 0x4000, 0x4000 + o % 0x4000))


def mask(d):
    """follow_gen.py's make_mask for one frame: color 1 where color 0 is enclosed (not reached from the border)"""
    px = [[0] * 16 for _ in range(16)]
    for k, (ox, oy) in enumerate(((0, 0), (8, 0), (0, 8), (8, 8))):
        t = d[k * 16:k * 16 + 16]
        for y in range(8):
            for x in range(8): px[oy + y][ox + x] = ((t[y * 2] >> (7 - x)) & 1) | (((t[y * 2 + 1] >> (7 - x)) & 1) << 1)
    seen = set(); st = [(x, y) for x in range(16) for y in (0, 15)] + [(x, y) for y in range(16) for x in (0, 15)]
    st = [q for q in st if px[q[1]][q[0]] == 0]
    while st:
        x, y = st.pop()
        if (x, y) in seen: continue
        seen.add((x, y))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < 16 and 0 <= b < 16 and px[b][a] == 0 and (a, b) not in seen: st.append((a, b))
    mm = [[1 if (px[y][x] == 0 and (x, y) not in seen) else 0 for x in range(16)] for y in range(16)]
    out = bytearray()
    for (ox, oy) in ((0, 0), (8, 0), (0, 8), (8, 8)):
        for y in range(8):
            lo = 0
            for x in range(8): lo |= mm[oy + y][ox + x] << (7 - x)
            out += bytes([lo, 0])
    return bytes(out)


def apply(rom, log):
    vtile_alias(rom, log)
    gentleman_seen(rom, log)
    dojo(rom, log)
    hotel_kid(rom, log)
    gyarados(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r)
    open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
