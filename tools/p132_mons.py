#!/usr/bin/env python3
"""Phase 132 (part): Kanto's Pokémon on the maps (report 2026-12-02)
 Pokémon on Kanto's maps that still had old pictures: Crystal's icon sprites (one picture, no directions: the Fan
 Club's Oddish, Pewter's Jigglypuff, ...) or the generic MONSTER / BIRD / FAIRY sprites (the S.S. Anne's Machoke,
 Vermilion's Machop, the Pidgey house, ...) and the S.S. Anne's Wigglytuff drawn as a Jigglypuff.
  * Where the Pikachu full-color hack has a picture of that very Pokémon in that place (Pewter's Jigglypuff,
    Fuchsia's and the Copycat's Chansey, the Snorlax of Routes 12 / 16), that picture (standing as there; Snorlax
    one picture as in Red).  The Fan Club's Oddish: phase 131's $E5 (PKFC's Oddish, turning at random).
  * The others: the follower kit's picture of the species (4 directions, walking), colors remapped for an NPC
    palette, as phase 126 did for Pewter's Nidoran.
  * New sprite ids $B2.. : GetMonSprite's hook chain (05:7E6B -> 7FDB ($E3) -> 7FE9) - phase 131's 23 bytes at
    05:7FE9 ($E4 / $E5) are rewritten in place as one range check calling a table-driven routine (bank of
    bank_free_tail) that also serves $E4 / $E5.
  * Pokémon that turn to the player in Red but had no faceplayer: added.
usage: p132_mons.py IN.gbc OUT.gbc
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mapdb_jp

FREE_BANK = 0x93
PKFC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pkfc', 'pkfc.gbc')
FIRST_ID = 0xB2
WALKING, STANDING, STILL = 1, 2, 3
RED, BLUE, GREEN, BROWN, PINK = 8, 9, 0xA, 0xB, 0xC
STANDING_DOWN, SPINRANDOM_SLOW = 0x06, 0x03

# picture name: ('fw', species, remap of colors 0-3)  /  ('pk', PKFC offset, bytes, sprite type)
PICS = {
    'MACHOP': ('fw', 66, '0223'), 'MACHOKE': ('fw', 67, '0223'), 'WIGGLYTUFF': ('fw', 40, '0123'),
    'PIDGEY': ('fw', 16, '0123'), 'PIDGEOT': ('fw', 18, '0123'), 'SPEAROW': ('fw', 21, '0123'),
    'FEAROW': ('fw', 22, '0123'), 'RATTATA': ('fw', 19, '0123'), 'ABRA': ('fw', 63, '0123'),
    'POLIWRATH': ('fw', 62, '0123'), 'PSYDUCK': ('fw', 54, '0113'), 'NIDORINO': ('fw', 33, '0223'),
    'CUBONE': ('fw', 104, '0123'), 'MEOWTH': ('fw', 52, '0123'), 'CLEFAIRY': ('fw', 35, '0123'),
    'NIDORAN_F': ('fw', 29, '0223'), 'DODUO': ('fw', 84, '0123'), 'KANGASKHAN': ('fw', 115, '0123'),
    'SLOWPOKE': ('fw', 79, '0123'), 'LAPRAS': ('fw', 131, '0123'), 'ARTICUNO': ('fw', 144, '0123'),
    'ZAPDOS': ('fw', 145, '0113'), 'MOLTRES': ('fw', 146, '0123'), 'MEWTWO': ('fw', 150, '0123'),
    'PK_JIGGLYPUFF': ('pk', 0xFEBD1, 192, STANDING), 'PK_CHANSEY': ('pk', 0xFED51, 192, STANDING),
    'PK_SNORLAX': ('pk', 0x13BD0, 64, STILL),
}
# (group, map, x, y, old sprite, picture or sprite id, palette or None, movement or None, what)
OBJS = [
    (26, 48, 3, 11, 0x6E, 'WIGGLYTUFF', PINK, None, 'S.S. Anne 1F rooms: Wigglytuff'),
    (26, 50, 11, 12, 0x4C, 'MACHOKE', BLUE, None, 'S.S. Anne B1F rooms: Machoke'),
    (12, 3, 29, 9, 0x4C, 'MACHOP', BLUE, None, 'Vermilion: Machop'),
    (26, 116, 3, 5, 0x4E, 'PIDGEY', BROWN, None, 'Vermilion Pidgey house: Pidgey'),
    (12, 7, 7, 3, 0x85, 0xE5, BLUE, SPINRANDOM_SLOW, 'Fan Club: Oddish'),
    (14, 6, 1, 3, 0x94, 'PK_JIGGLYPUFF', PINK, STANDING_DOWN, 'Pewter Pokémon Center: Jigglypuff'),
    (16, 2, 0, 9, 0x91, 'ABRA', BROWN, STANDING_DOWN, 'Indigo Plateau Pokémon Center: Abra'),
    (17, 5, 31, 5, 0x4D, 'PK_CHANSEY', PINK, STANDING_DOWN, 'Fuchsia: Chansey'),
    (17, 5, 12, 6, 0x4C, 'KANGASKHAN', BROWN, None, 'Fuchsia: Kangaskhan'),
    (17, 5, 30, 12, 0x4C, 'SLOWPOKE', PINK, None, 'Fuchsia: Slowpoke'),
    (17, 5, 8, 17, 0x9C, 'LAPRAS', BLUE, None, 'Fuchsia: Lapras'),
    (18, 2, 10, 62, 0x9F, 'PK_SNORLAX', BLUE, None, 'Route 12: Snorlax'),
    (21, 2, 26, 10, 0x9F, 'PK_SNORLAX', BLUE, None, 'Route 16: Snorlax'),
    (23, 5, 5, 2, 0x9E, 'SPEAROW', BROWN, STANDING_DOWN, 'Viridian nickname house: Spearow'),
    (23, 5, 6, 3, 0x82, 'RATTATA', BLUE, STANDING_DOWN, 'Viridian nickname house: Rattata'),
    (26, 113, 6, 4, 0x4E, 'FEAROW', BROWN, None, 'Route 16 house: Fearow'),
    (26, 121, 6, 4, 0x4C, 'PSYDUCK', BROWN, None, 'Mr. Fuji\'s house: Psyduck'),
    (26, 121, 1, 3, 0x4C, 'NIDORINO', BLUE, None, 'Mr. Fuji\'s house: Nidorino'),
    (26, 122, 3, 5, 0x4C, 'CUBONE', BROWN, None, 'Lavender Cubone house: Cubone'),
    (26, 133, 0, 5, 0x4C, 'MEOWTH', BROWN, None, 'Celadon Mansion 1F: Meowth'),
    (26, 133, 1, 8, 0x4D, 'CLEFAIRY', PINK, None, 'Celadon Mansion 1F: Clefairy'),
    (26, 133, 4, 4, 0x4C, 'NIDORAN_F', BLUE, None, 'Celadon Mansion 1F: Nidoran F'),
    (21, 4, 30, 12, 0x4C, 'POLIWRATH', BLUE, None, 'Celadon: Poliwrath'),
    (25, 2, 31, 12, 0x4E, 'PIDGEOT', BROWN, None, 'Saffron: Pidgeot'),
    (26, 138, 0, 4, 0x4E, 'PIDGEY', BROWN, None, 'Saffron Pidgey house: Pidgey'),
    (26, 145, 1, 4, 0x4D, 'PK_CHANSEY', PINK, STANDING_DOWN, 'Copycat 1F: Chansey'),
    (26, 146, 4, 6, 0x4E, 'DODUO', BROWN, None, 'Copycat 2F: Doduo'),
    (26, 62, 4, 9, 0x4E, 'ZAPDOS', BROWN, None, 'Power Plant: Zapdos'),
    (26, 67, 6, 1, 0x4E, 'ARTICUNO', BLUE, None, 'Seafoam Islands: Articuno'),
    (26, 69, 11, 5, 0x4E, 'MOLTRES', RED, None, 'Victory Road: Moltres'),
    (26, 78, 27, 13, 0x4C, 'MEWTWO', BLUE, None, 'Cerulean Cave: Mewtwo'),
]
# outdoor maps (environment town / route) show only their map group's sprite list (05:44A9, 23 ids each): the
# replaced ids there (used by no other outdoor map of the group) become the new ones; 'dup' = a repeated id
OUTDOOR = {12: [(0x4C, 'MACHOP')], 17: [(0x4C, 'KANGASKHAN'), (0x4D, 'PK_CHANSEY'), (0x9C, 'LAPRAS'), (None, 'SLOWPOKE')],
           18: [(0x9F, 'PK_SNORLAX')], 21: [(0x4C, 'POLIWRATH'), (0x9F, 'PK_SNORLAX')], 25: [(0x4E, 'PIDGEOT')]}
# scripts that start "opentext / writetext" (Pokémon that turn to the player in Red): faceplayer first
FACE = [(0x1D, 0x5A42, 'Fan Club Oddish'), (0x26, 0x7E2F, 'Pewter Jigglypuff'), (0x1D, 0x65BF, 'Indigo Abra'),
        (0x1E, 0x6C19, 'Viridian Spearow'), (0x1E, 0x6C23, 'Viridian Rattata'), (0x63, 0x59AD, 'Zapdos'),
        (0x63, 0x5F1D, 'Articuno'), (0x63, 0x68BF, 'Moltres'), (0x65, 0x5F09, 'Mewtwo')]


def w16(v): return bytes([v & 0xFF, v >> 8])


def expect(rom, o, hexs):
    want = bytes.fromhex(hexs)
    assert bytes(rom[o:o + len(want)]) == want, '%X: %s != %s' % (o, rom[o:o + len(want)].hex(' '), hexs)


class Free:
    def __init__(s, rom, bank, margin=2):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        a = s.addr(); assert s.o + len(data) <= (s.bank + 1) * 0x4000, 'bank %02X full' % s.bank
        s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


def remap(pic, rm):
    pic = bytearray(pic); m = [int(c) for c in rm]
    for i in range(0, len(pic), 2):
        lo, hi = pic[i], pic[i + 1]; nlo = nhi = 0
        for x in range(8):
            v = m[((lo >> x) & 1) | (((hi >> x) & 1) << 1)]
            nlo |= (v & 1) << x; nhi |= (v >> 1) << x
        pic[i], pic[i + 1] = nlo, nhi
    return bytes(pic)


def apply(rom, log):
    pk = open(PKFC, 'rb').read()
    f = Free(rom, FREE_BANK)
    # ---- the hook at 05:7FE9 (phase 131: $E4 / $E5 -> 8E routines, else jp 4252)
    h = fo(5, 0x7FE9)
    expect(rom, fo(5, 0x7FDB), 'fe e3 c2 e9 7f')
    expect(rom, h, 'fe e4 28 0c fe e5 c2 52 42 3e 8e 21')
    r_odd, r_bul = rom[h + 12] | rom[h + 13] << 8, rom[h + 19] | rom[h + 20] << 8
    expect(rom, h + 14, 'cf c9 3e 8e 21'); expect(rom, h + 21, 'cf c9')
    pk131 = {}
    for sid, ra in ((0xE5, r_odd), (0xE4, r_bul)):           # their routines: ld b,$8E / ld de,pic / c 12 / l 2
        o = fo(0x8E, ra); expect(rom, o, '06 8e 11'); expect(rom, o + 5, '0e 0c 2e 02 26 00 37 c9')
        pk131[sid] = (0x8E, rom[o + 3] | rom[o + 4] << 8, 12, STANDING)
    # ---- the pictures
    used = []
    for ob in OBJS:
        if isinstance(ob[5], str) and ob[5] not in used: used.append(ob[5])
    ids, entries = {}, []
    for k, name in enumerate(used):
        p = PICS[name]
        if p[0] == 'fw':
            i = p[1] - 1; src = fo(0x80 + i // 42, 0x4000 + (i % 42) * 384)
            a = f.put(remap(rom[src:src + 384], p[2])); ent = (FREE_BANK, a, 12, WALKING)
        else:
            a = f.put(pk[p[1]:p[1] + p[2]]); ent = (FREE_BANK, a, p[2] // 16, p[3])
        ids[name] = FIRST_ID + k; entries.append((FIRST_ID + k,) + ent)
    last = FIRST_ID + len(used) - 1
    assert last < 0xE0
    for sid in (0xE4, 0xE5): entries.append((sid,) + pk131[sid])
    # table: id, bank, addr lo, addr hi, tiles, type ... $00
    tbl = b''.join(bytes([s, b, a & 0xFF, a >> 8, c, t]) for s, b, a, c, t in entries) + b'\x00'
    ta = f.put(tbl)
    # routine (e = sprite id): find it; b = bank, de = picture, c = tiles, l = type, h = 0, carry
    code = bytes([0x21]) + w16(ta) + bytes([
        0x2A,             # 03 .loop  ld a,[hli]
        0xB7,             # 04        or a
        0x28, 0x17,       # 05        jr z,.none (1E)
        0xBB,             # 07        cp e
        0x28, 0x07,       # 08        jr z,.found (11)
        0x23, 0x23, 0x23, 0x23, 0x23,   # 0A inc hl x5
        0x18, 0xF2,       # 0F        jr .loop (03)
        0x46, 0x23,       # 11 .found ld b,[hl] / inc hl
        0x5E, 0x23,       # 13        ld e,[hl] / inc hl
        0x56, 0x23,       # 15        ld d,[hl] / inc hl
        0x4E, 0x23,       # 17        ld c,[hl] / inc hl
        0x6E,             # 19        ld l,[hl]
        0x26, 0x00, 0x37, 0xC9,         # 1A ld h,0 / scf / ret
        0x21]) + w16(ta + 1) + bytes([0x18, 0xEE])   # 1E .none: the first picture (never happens)
    assert code[0x11] == 0x46 and code[0x1E] == 0x21 and 0x23 + (0xEE - 0x100) == 0x11
    ra = f.put(code)
    # bank 5 (23 bytes, in place): cp $B2 / jr c,orig / cp $E0 / jr c,ours / cp $E4 / jr c,orig /
    #   ours: ld e,a / ld a,BANK / ld hl,routine / rst $08 / ret / orig: jp $4252
    hook = bytes([0xFE, FIRST_ID, 0x38, 0x10, 0xFE, 0xE0, 0x38, 0x04, 0xFE, 0xE4, 0x38, 0x08,
                  0x5F, 0x3E, FREE_BANK, 0x21]) + w16(ra) + bytes([0xCF, 0xC9, 0xC3, 0x52, 0x42])
    assert len(hook) == 23
    rom[h:h + 23] = hook
    log.append('map Pokémon: sprites $%02X-$%02X (%d pictures, %02X:%04X-), routine %02X:%04X, hook 05:7FE9 (in place)'
               % (FIRST_ID, last, len(used), FREE_BANK, entries[0][2], FREE_BANK, ra))
    # ---- the objects
    done = []
    for g, m, x, y, old, pic, pal, mv, what in OBJS:
        at = attrs(rom, mapdb_jp.header(rom, g, m))
        ev = parse_events(rom, at['scbank'], at['events'])
        hit = [off for off, o in ev['objs'] if o[0] == old and o[1] == y + 4 and o[2] == x + 4]
        assert len(hit) == 1, (what, [(o[0], o[1] - 4, o[2] - 4) for _, o in ev['objs']])
        off = hit[0]
        rom[off] = ids[pic] if isinstance(pic, str) else pic
        if pal is not None: rom[off + 7] = (rom[off + 7] & 0x0F) | pal << 4
        if mv is not None: rom[off + 3] = mv
        done.append(what)
    expect(rom, 0x141DF, 'fa 7b dc 3d 4f 06 00 21 a9 44 09 09 2a 66 6f 0e 17')
    for g, subs in OUTDOOR.items():
        t = fo(5, 0x44A9) + 2 * (g - 1); lst = fo(5, rom[t] | rom[t + 1] << 8)
        for old, pic in subs:
            cur = list(rom[lst:lst + 23])
            if old is None:
                k = next(i for i in range(23) if cur.count(cur[i]) > 1 and cur.index(cur[i]) != i)
            else:
                assert cur.count(old) == 1, (g, hex(old), bytes(cur).hex(' ')); k = cur.index(old)
            rom[lst + k] = ids[pic]
    log.append('map Pokémon: outdoor sprite lists (05:44A9) of groups %s' % ', '.join(map(str, OUTDOOR)))
    log.append('map Pokémon: new pictures for %d (%s)' % (len(done), ', '.join(done)))
    # ---- faceplayer
    for b, a, what in FACE:
        p = fo(b, a)
        assert rom[p] == 0x47 and rom[p + 1] == 0x4C, (what, rom[p:p + 6].hex(' '))
        n = f.put(bytes([0x6A, 0x47, 0x4B, b]) + bytes(rom[p + 2:p + 4]) + bytes([0x04, b]) + w16(a + 4))
        rom[p:p + 4] = bytes([0x04, FREE_BANK]) + w16(n)
    log.append('map Pokémon: faceplayer for %d (%s), %02X:-%04X' % (len(FACE), ', '.join(w for _, _, w in FACE),
                                                                    FREE_BANK, f.addr()))


if __name__ == '__main__':
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
