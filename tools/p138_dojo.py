"""Phase 138 part: the Saffron Fighting Dojo again (Tyo's report on Ver.1.4.7).
 (a) Phase 137's line for a ball checked before the Karate Master is beaten (「からておうに　かたないと　もらえない
     みたいだ！」) made the Pokémon a prize, while the master himself, when beaten, hands one over in place of the dojo's
     sign.  Red's balls show their Pokémon's Pokédex page whatever: now the page is shown first (as in Red), then, the
     master not beaten yet, 「しはんの　だいじな　かくとう　ポケモン　みたいだ」 (his own words later: 「わしの　だいじな
     かくとう　ポケモンを　わたす！」), and no 「とるか？」.  Beaten: Red's flow as before.
     The ball script's head, 6 + 4 + 4 bytes, is reordered: loadmem species / callasm page / checkevent 9D2, iffalse.
 (b) The page was drawn in Crystal's Pokédex entry frame, rows 0-16, row 17 (Crystal's menu row: ぶんぷ …) left blank
     below it, so it sat 4 pixels high, not in the middle of the screen.  While the page is shown hSCY = -4 (4 black
     lines above it, 4 below) and the BG map's last row, which comes into view above it, is filled with the black blank
     tile; hSCY is put back after the page.  The page is phase 42's DisplayPokedex (65:6A1C) done again here with that
     around Crystal's dex entry (3E:7A09).
"""
from lib import fo, bank_free_tail, Asm
from jpchar import encode

DOJO_BANK = 0x65
BEAT_MASTER = 0x9D2
W_SCRIPT_VAR = 0xC2DD
DEX = 0x6A1C
SET_SEEN, FADE_TO_MENU, EXIT_ALL_MENUS = 0x3357, 0x2AFB, 0x2B1F
W_DEX_MON = 0xD296
H_SCY = 0xD0
MSG = 'しはんの　だいじな\nかくとう　ポケモン　みたいだ'


def _text(s):
    lines = s.split('\n'); b = b'\x00' + encode(lines[0])
    for l in lines[1:]: b += b'\x4F' + encode(l)
    return b + b'\x57'


def apply(rom, log):
    def r16(o): return rom[o] | rom[o + 1] << 8
    o = fo(DOJO_BANK, DEX)
    exp = bytes([0xFA, 0xDD, 0xC2, 0x3D, 0xCD, 0x57, 0x33, 0xCD, 0xFB, 0x2A, 0xFA, 0xDD, 0xC2, 0xEA, 0x96, 0xD2,
                 0x3E, 0x3E, 0x21, 0x09, 0x7A, 0xCF, 0xCD, 0x1F, 0x2B, 0xC9])
    assert rom[o:o + len(exp)] == exp, rom[o:o + 26].hex()
    s = bank_free_tail(rom, DOJO_BANK)[0] + 1
    A = Asm(0x4000 + s % 0x4000)
    A.label('notyet'); A.jumptext('t')
    A.label('t'); A.raw(_text(MSG))
    A.label('dexc')
    code = [0xFA, 0xDD, 0xC2, 0x3D, 0xCD, SET_SEEN & 0xFF, SET_SEEN >> 8,             # ld a, [wScriptVar] ; dec a ; call SetSeenMon
            0xCD, FADE_TO_MENU & 0xFF, FADE_TO_MENU >> 8,                            # call FadeToMenu (the screen is white now)
            0xF0, H_SCY, 0xF5,                                                       # ldh a, [hSCY] ; push af
            0x21, 0xE0, 0x9B, 0x0E, 0x20,                                            # ld hl, $9BE0 (row 31) ; ld c, 32
            # .tiles: VRAM bank 0 = $7F
            0xF0, 0x41, 0xE6, 0x02, 0x20, 0xFA,                                      # ldh a, [rSTAT] ; and 2 ; jr nz, -6
            0x3E, 0x7F, 0x22, 0x0D, 0x20, 0xF4,                                      # ld a, $7F ; ld [hli], a ; dec c ; jr nz, .tiles
            0x3E, 0x01, 0xE0, 0x4F,                                                  # ld a, 1 ; ldh [rVBK], a
            0x21, 0xE0, 0x9B, 0x0E, 0x20,                                            # ld hl, $9BE0 ; ld c, 32
            # .attrs: VRAM bank 1 = 0
            0xF0, 0x41, 0xE6, 0x02, 0x20, 0xFA,
            0xAF, 0x22, 0x0D, 0x20, 0xF5,                                            # xor a ; ld [hli], a ; dec c ; jr nz, .attrs
            0xAF, 0xE0, 0x4F,                                                        # xor a ; ldh [rVBK], a
            0x3E, 0xFC, 0xE0, H_SCY,                                                 # ld a, -4 ; ldh [hSCY], a
            0xFA, 0xDD, 0xC2, 0xEA, W_DEX_MON & 0xFF, W_DEX_MON >> 8,                # ld a, [wScriptVar] ; ld [wNamedObjectIndex], a
            0x3E, 0x3E, 0x21, 0x09, 0x7A, 0xCF,                                      # farcall 3E:7A09 (the dex entry)
            0xF1, 0xE0, H_SCY,                                                       # pop af ; ldh [hSCY], a
            0xCD, EXIT_ALL_MENUS & 0xFF, EXIT_ALL_MENUS >> 8, 0xC9]                  # call ExitAllMenus ; ret
    A.raw(bytes(code))
    blob = A.done(); assert rom[s:s + len(blob)] == bytes(len(blob)); rom[s:s + len(blob)] = blob
    nt, dexc = A.labels['notyet'], A.labels['dexc']
    # phase 137's "caught bit for the while" routine calls DEX: now dexc
    p = fo(DOJO_BANK, 0x7800); q = rom.find(bytes([0xB6, 0x77, 0xCD, DEX & 0xFF, DEX >> 8, 0xE1, 0xF1, 0x77, 0xC9]), p, fo(DOJO_BANK, 0x7FFF))
    assert q > 0
    rom[q + 3:q + 5] = bytes([dexc & 0xFF, dexc >> 8])
    from evedit import MapEvents
    me = MapEvents(rom, 'FightingDojo'); nb = 0
    for ob, ref in me.objs:
        if ob[0] != 0x79 or ref[0] != 'far': continue           # the dojo's Poké Balls
        q = fo(DOJO_BANK, ref[2])
        head = rom[q:q + 14]
        assert head[0] == 0x31 and r16(q + 1) == BEAT_MASTER and head[3] == 0x08, head.hex()   # phase 137: checkevent / iffalse
        assert head[6] == 0x1B and head[10] == 0x0E and head[11] == DOJO_BANK, head.hex()       # loadmem species / callasm page
        rom[q:q + 14] = head[6:10] + head[10:14] + bytes([0x31, BEAT_MASTER & 0xFF, BEAT_MASTER >> 8, 0x08, nt & 0xFF, nt >> 8])
        nb += 1
    assert nb == 2, nb
    log.append('Fighting Dojo: the ball shows its page first, master not beaten -> %02X:%04X 「しはんの だいじな…」; '
               'the page 4 lines down (hSCY -4, BG row 31 blank) %02X:%04X' % (DOJO_BANK, nt, DOJO_BANK, dexc))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
