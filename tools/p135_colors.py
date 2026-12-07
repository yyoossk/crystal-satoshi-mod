"""Phase 135 part (colors, Tyo's report on Ver.1.4.4):
 (a) Roofs at the town borders: Crystal loads the roof palette (BG palette 6, colors 1-2) by map group, so a building
     at a border changed color when the player crossed it -- Lavender Town / Route 10 (Route 10 = Cerulean's group,
     the Pokémon Center's roof blue <-> Lavender's purple), Saffron's gates on Routes 5 / 6 / 7 / 8 (each route = the
     group of the town at its other end).  Phase 132 split Route 11 by x (02:7FBE); now a table: a route takes the
     roof of the town on its side of the gate (the two sides meet only through the gate building, a warp), Route 5's
     north part Cerulean's; Route 10 Lavender's south of y = 36 (no building in view there; coord events on rows 35 /
     36 reload the palette, as phase 132's Route 11 on x = 29 / 30).
 (b) Celadon Mansion roof (Red's map, tileset 50): the building's top-left corner tile ($4E, only there) had palette 5
     (brown), so its 3 left pixels (outside the wall) showed as a brown spot; now palette 3 like the wall tiles below.
 (c) Celadon Dept. Store roof (Red's map, tileset 35): the tables' inside is the floor tile $37 (solid color 1), which
     has the floor's palette 6 (blue), so the tables' tops were blue in the middle.  A copy of $37 in the unused (blank) tile
     $5A with the table's palette 5 (brown), used for the tables' inside (blocks $1D, $2D, $31).
"""
from lib import *
from portlib import Space
from evedit import MapEvents


def w16(v): return bytes([v & 0xFF, v >> 8])

ROOF_GROUP_CALL = (0x02, 0x7210)      # call RG (phase 132), in LoadRoofPalette instead of ld a, [wMapGroup]
OLD_RG = (0x02, 0x7FBE)
OLD_RG_BYTES = bytes.fromhex('fa7bdcfe0cc0fa7cdcfe023e0cc0fa7edcfe1e3e0cd83e12c9')
RC = (0x8E, 0x5D48)                   # phase 132: coord-event routine, reload the roof palette (and the live one)
RC_HEAD = bytes.fromhex('f070f53e05e0702132d0')
W_MAP_GROUP, W_MAP_NUMBER, W_YCOORD, W_XCOORD = 0xDC7B, 0xDC7C, 0xDC7D, 0xDC7E
CERULEAN, VERMILION, LAVENDER, CELADON, SAFFRON = 7, 12, 18, 21, 25
X, Y = 0, 0x80
# (map, axis | split, roof group below the split, roof group from the split on)
SPLITS = [('Route11', X | 30, VERMILION, LAVENDER),        # phase 132
          ('Route5', Y | 31, CERULEAN, SAFFRON),           # gate doors y 29 / 33
          ('Route6', Y | 4, SAFFRON, VERMILION),           # gate doors y 1 / 7
          ('Route7', X | 15, CELADON, SAFFRON),            # gate doors x 11 / 18
          ('Route8', X | 4, SAFFRON, LAVENDER),            # gate doors x 1 / 8
          ('Route10North', Y | 36, CERULEAN, LAVENDER)]    # coord events
CODE_BANK = 0x8F


def roofs(rom, log):
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'play'))
    from mapdb import crystal_names
    ids = {v: k for k, v in crystal_names().items()}
    o = fo(*OLD_RG)
    assert rom[o:o + len(OLD_RG_BYTES)] == OLD_RG_BYTES, rom[o:o + 26].hex()
    p = fo(*ROOF_GROUP_CALL)
    assert rom[p:p + 3] == bytes([0xCD]) + w16(OLD_RG[1])
    assert rom[fo(*RC):fo(*RC) + len(RC_HEAD)] == RC_HEAD
    # the routine (bank 8F): b = the roof group (b, c survive a farcall)
    s = bank_free_tail(rom, CODE_BANK)[0] + 16
    base = 0x4000 + s % 0x4000
    c = bytearray()
    c += bytes([0xFA]) + w16(W_MAP_GROUP) + bytes([0x47, 0xFA]) + w16(W_MAP_NUMBER) + bytes([0x4F, 0x21, 0, 0])  # hl = table
    loop = len(c)
    c += bytes([0x2A, 0xFE, 0xFF, 0x28, 0])          # ld a,[hl+] / cp $FF / jr z, .done
    j_done = len(c) - 1
    c += bytes([0xB8, 0x2A, 0x20, 0, 0xB9, 0x20, 0])  # cp b / ld a,[hl+] / jr nz,.skip / cp c / jr nz,.skip
    j_s1, j_s2 = len(c) - 4, len(c) - 1
    c += bytes([0x2A, 0x57, 0xFA]) + w16(W_XCOORD) + bytes([0xCB, 0x7A, 0x28, 0x03, 0xFA]) + w16(W_YCOORD) + \
        bytes([0xCB, 0xBA, 0xBA, 0x38, 0x01, 0x23, 0x46, 0xC9])   # split; x or y; cp d; c -> low; ld b,[hl]; ret
    skip = len(c)
    c += bytes([0x23, 0x23, 0x23, 0x18, 0])
    c[-1] = (loop - len(c)) & 0xFF
    done = len(c)
    c += bytes([0xC9])                                # .done: b = wMapGroup
    c[j_done] = done - (j_done + 1); c[j_s1] = skip - (j_s1 + 1); c[j_s2] = skip - (j_s2 + 1)
    tab = base + len(c); c[9:11] = w16(tab)
    for name, sp, lo, hi in SPLITS:
        g, m = ids[name]; c += bytes([g, m, sp, lo, hi])
    c += b'\xff'
    rom[s:s + len(c)] = c
    # bank 2: the old routine -> a farcall stub
    stub = bytes([0x3E, CODE_BANK, 0x21]) + w16(base) + bytes([0xCF, 0x78, 0xC9])
    rom[o:o + len(OLD_RG_BYTES)] = stub + bytes(len(OLD_RG_BYTES) - len(stub))
    # Route 10: coord events on rows 35 / 36 where both are walkable or water
    from bot import grid_of, WALK
    h = hdr_index('Route10North'); G = grid_of(rom, h); sy = 36
    ok = lambda v: v in WALK or (v & 0xF0) == 0x20
    cols = [x for x in range(len(G[0])) if ok(G[sy - 1][x]) and ok(G[sy][x])]
    assert cols, cols
    me = MapEvents(rom, 'Route10North'); sb = me.sb
    spc = Space(rom); fo_, n_ = bank_free_tail(rom, sb); spc.set_area(sb, fo_ + 2, sb * 0x4000 + 0x4000)
    a = Asm(spc.here(sb)); a.bank = sb
    a.label('roof'); a.db(0x0E, RC[0]); a.dw(RC[1]); a.end()
    for x in cols:
        for y in (sy - 1, sy): me.coords.append((0xFF, y, x, 'roof'))
    me.write(a, spc)
    b0 = a.base; blob = a.done(); assert spc.put(sb, blob) == b0
    me.install(a)
    log.append('roof palettes by side: %s (8F:%04X, table 8F:%04X); Route 10 coord events y %d/%d x %s'
               % (', '.join(n for n, *_ in SPLITS), base, tab, sy - 1, sy, cols))


MANSION_TS, MANSION_CORNER = 50, 0x4E
MART_TS, FLOOR1, TOP_TILE, TABLE_PAL = 35, 0x37, 0x5A, 5
TABLE_CELLS = {0x1D: (5, 6, 9, 10), 0x2D: (13, 14), 0x31: (1, 2)}
GFX_BANK = 0x93


def _palmap(rom, ts):
    from portmaps import Tilesets
    e = Tilesets(rom, Space(rom)).entry(ts)
    return fo(0x13, e[13] | e[14] << 8)


def _setpal(rom, ts, tile, pal, old):
    p = _palmap(rom, ts) + tile // 2; sh = 4 * (tile & 1)
    assert (rom[p] >> sh) & 7 == old, (ts, hex(tile), rom[p] >> sh & 15)
    rom[p] = (rom[p] & ~(0xF << sh) & 0xFF) | (pal << sh)


def mansion_corner(rom, log):
    _setpal(rom, MANSION_TS, MANSION_CORNER, 3, 5)
    log.append('Celadon Mansion roof: tile $4E palette 5 -> 3 (tileset %d)' % MANSION_TS)


def mart_tables(rom, log):
    from portmaps import Tilesets
    from gsclz import unlz
    from portlib import lz
    T = Tilesets(rom, Space(rom)); e = bytearray(T.entry(MART_TS))
    g = unlz(rom, fo(e[0], e[1] | e[2] << 8)); g = bytearray(g[0] if isinstance(g, tuple) else g)
    assert len(g) == 0x600 and not any(g[16 * TOP_TILE:16 * TOP_TILE + 16])
    mb = fo(e[3], e[4] | e[5] << 8); nb = (fo(e[6], e[7] | e[8] << 8) - mb) // 16
    assert TOP_TILE not in rom[mb:mb + 16 * nb]
    g[16 * TOP_TILE:16 * TOP_TILE + 16] = g[16 * FLOOR1:16 * FLOOR1 + 16]
    for b, cells in TABLE_CELLS.items():
        for c in cells:
            assert rom[mb + 16 * b + c] == FLOOR1, (hex(b), c); rom[mb + 16 * b + c] = TOP_TILE
    _setpal(rom, MART_TS, TOP_TILE, TABLE_PAL, rom[_palmap(rom, MART_TS) + TOP_TILE // 2] >> 4 * (TOP_TILE & 1) & 7)
    sp = Space(rom); s = bank_free_tail(rom, GFX_BANK)[0] + 16; sp.set_area(GFX_BANK, s, (GFX_BANK + 1) * 0x4000)
    a = sp.put(GFX_BANK, lz(bytes(g)))
    i = T.tab + 15 * MART_TS; rom[i:i + 3] = bytes([GFX_BANK, a & 0xFF, a >> 8])
    log.append('Celadon Dept. Store roof: tables\' inside -> tile $%02X (a copy of $%02X, palette %d), gfx %02X:%04X'
               % (TOP_TILE, FLOOR1, TABLE_PAL, GFX_BANK, a))


FLY_BANK = 0x23
FLY_ICON_FARCALL = 0x4BBD            # FlyFunction_InitGFX: farcall FlyFunction_GetMonIcon (23:69BC)
ICON_PAL = (0x93, 0x4818)            # the kit's icon colors: d = species, e = OBJ palette, hl = mon struct or 0
W_TEMP_ICON_SPECIES = 0xD296
FLY_TO_EXIT = 0x4B7A                 # FlyToAnim: pop af / ld [wStateFlags], a / call 4B82 / ret
FLY_STUB = 0x7FF0                    # bank 23's last free bytes (the kit's code ends at 7FEB)
MAP_OBJ_PALS = 0x71ED                # LoadMapPals: ld a, [wTimeOfDayPal] ... MapObjectPals -> wOBPals1 (+ follower) ... roof


def fly_colors(rom, log):
    o = fo(FLY_BANK, FLY_ICON_FARCALL)
    assert rom[o:o + 6] == bytes([0x3E, 0x23, 0x21, 0xBC, 0x69, 0xCF]), rom[o:o + 6].hex()
    s = bank_free_tail(rom, CODE_BANK)[0] + 16; a = 0x4000 + s % 0x4000
    c = bytes([0x3E, 0x23, 0x21, 0xBC, 0x69, 0xCF,                       # farcall FlyFunction_GetMonIcon
               0xC5, 0xD5, 0xFA]) + w16(W_TEMP_ICON_SPECIES) + bytes([0x57, 0x1E, 0x00, 0x21, 0x00, 0x00,
               0x3E, ICON_PAL[0], 0x21]) + w16(ICON_PAL[1]) + bytes([0xCF, 0xD1, 0xC1, 0xC9])
    rom[s:s + len(c)] = c
    rom[o:o + 6] = bytes([0x3E, CODE_BANK, 0x21]) + w16(a) + bytes([0xCF])
    # after the landing (FlyToAnim's end): the map's object palettes again (02:71ED, as LoadMapPals; then the
    # follower's, 99:418A), wOBPals1 -> wOBPals2, update
    s2 = s + len(c); a2 = 0x4000 + s2 % 0x4000
    c2 = bytes([0x3E, 0x02, 0x21]) + w16(MAP_OBJ_PALS) + bytes([0xCF,
                0xF0, 0x70, 0xF5, 0x3E, 0x05, 0xE0, 0x70,
                0x21, 0x40, 0xD0, 0x11, 0xC0, 0xD0, 0x0E, 0x40,
                0x2A, 0x12, 0x13, 0x0D, 0x20, 0xFA,
                0xF1, 0xE0, 0x70, 0x3E, 0x01, 0xE0, 0xE5, 0xC9])
    rom[s2:s2 + len(c2)] = c2
    ox = fo(FLY_BANK, FLY_TO_EXIT)
    assert rom[ox:ox + 8] == bytes.fromhex('f1eaadd0cd824bc9'), rom[ox:ox + 8].hex()
    assert rom[fo(0x02, MAP_OBJ_PALS):fo(0x02, MAP_OBJ_PALS) + 3] == bytes([0xFA, 0x34, 0xD8])
    st = fo(FLY_BANK, FLY_STUB)
    assert rom[st - 5] == 0xC9 and not any(rom[st - 4:fo(FLY_BANK, 0x8000)])
    rom[st:st + 9] = bytes([0x3E, CODE_BANK, 0x21]) + w16(a2) + bytes([0xCF, 0xC3, 0x82, 0x4B])
    rom[ox + 4:ox + 8] = bytes([0xC3]) + w16(FLY_STUB) + b'\x00'
    log.append('Fly: the flying Pokémon in its own icon colors (OBJ palette 0 while flying; 23:%04X -> %02X:%04X; landing: palettes again %02X:%04X, stub 23:%04X)'
               % (FLY_ICON_FARCALL, CODE_BANK, a, CODE_BANK, a2, FLY_STUB))


TOWNMAP_MON_TAIL = (0x24, 0x60C7)     # TownMapMon: ld hl, ANIM_SEQ_ID / add hl, bc / ld [hl], NULL / ret
FLYMAP_PALS = (0x24, 0x5C3D)          # _FlyMap: ld b, SCGB_POKEGEAR_PALS / call GetSGBLayout / call SetDefaultBGPAndOBP
FLYMAP_OBP = 1


def flymap_colors(rom, log):
    o1 = fo(*TOWNMAP_MON_TAIL); o2 = fo(*FLYMAP_PALS)
    assert rom[o1:o1 + 7] == bytes.fromhex('210200093600c9'), rom[o1:o1 + 7].hex()
    assert rom[o2:o2 + 8] == bytes.fromhex('0602cd0c33cdc532'), rom[o2:o2 + 8].hex()
    s = bank_free_tail(rom, CODE_BANK)[0] + 16; a = 0x4000 + s % 0x4000
    # the icon's sprite: the kit's palette field (SPRITEANIMSTRUCT_VAR4 = $80 | palette, party-mon framesets)
    c = bytes([0x21, 0x02, 0x00, 0x09, 0x36, 0x00, 0x21, 0x0F, 0x00, 0x09, 0x36, 0x80 | FLYMAP_OBP, 0xC9])
    b = a + len(c)
    c += bytes([0x06, 0x02, 0xCD, 0x0C, 0x33,                            # GetSGBLayout (Pokégear)
                0xFA]) + w16(W_TEMP_ICON_SPECIES) + bytes([0x57, 0x1E, FLYMAP_OBP, 0x21, 0x00, 0x00,
                0x3E, ICON_PAL[0], 0x21]) + w16(ICON_PAL[1]) + bytes([0xCF,
                0xCD, 0xC5, 0x32, 0xC9])                                  # SetDefaultBGPAndOBP
    rom[s:s + len(c)] = c
    rom[o1:o1 + 7] = bytes([0x3E, CODE_BANK, 0x21]) + w16(a) + bytes([0xCF, 0xC9])
    rom[o2:o2 + 8] = bytes([0x3E, CODE_BANK, 0x21]) + w16(b) + bytes([0xCF, 0x00, 0x00])
    log.append('Fly map: the Pokémon icon in its own colors (OBJ palette %d; %02X:%04X / %04X)' % (FLYMAP_OBP, CODE_BANK, a, b))


def apply(rom, log):
    roofs(rom, log)
    fly_colors(rom, log)
    flymap_colors(rom, log)
    mansion_corner(rom, log)
    mart_tables(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
