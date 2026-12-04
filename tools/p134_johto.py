"""Phase 134 part: before the player has reached Johto (EV_ARRIVED $34C, phase 47), Johto stays hidden.
 * Trainer card (bank 9): Crystal's page 1 -> A / right opened page 2, Johto's leaders and badges; page 3 (Kanto's
   leaders, LeaderGFX2 / BadgeGFX2) was never reached.  Now page 1 -> page 3 (Kanto) before Johto, page 2 (Johto) after.
   Page 2: right -> page 3 (new).  Page 3: left -> page 2 after Johto / page 1 before, right -> page 1 (as Crystal);
   its badges are drawn from wKantoBadges (Crystal's page 3 animated the Johto badge bits: KAnim below).
 * Pokégear clock card: the kit's 「今日のできごと」 (gearday, 96:6800: Johto's weekday siblings, the Bug-Catching
   Contest, Union Cave) only after Johto; before, Crystal's own line 「ボタンを おすと ポケギアを しゅうりょうします」."""
from lib import fo, bank_free_tail

EV_ARRIVED = 0x34C
FLAG = 0xDA65 + EV_ARRIVED // 8
MASK = 1 << (EV_ARRIVED % 8)
B = 9
W_JT = 0xCF57                                       # wJumptableIndex
W_KANTO = 0xD84B
P1_RIGHT = 0x51F1                                   # ld a, PAGE2 / ld [wJumptableIndex], a / ret + dead KantoBadgeCheck
P2 = 0x522F
P3 = 0x5287
P3_LOAD = 0x525A
JT = 0x51AB                                         # the trainer card's jumptable (Page3_LoadGFX = entry 4)
CLEARSPRITES = 0x2FD7


def _rgb(*cs): return b"".join(bytes([(r | g << 5 | b << 10) & 0xFF, (r | g << 5 | b << 10) >> 8]) for r, g, b in cs)


KANTO_PALS = b''.join(_rgb((31, 31, 31), skin, hair, (0, 0, 0)) for skin, hair in [
    ((29, 21, 17), (31, 13, 3)),      # 2 Misty: orange hair
    ((27, 19, 13), (31, 27, 6)),      # 3 Lt. Surge: blond
    ((30, 22, 19), (7, 6, 11)),       # 4 Erika: black hair
    ((27, 18, 13), (15, 7, 19)),      # 5 Koga: purple
    ((30, 22, 19), (6, 5, 9)),        # 6 Sabrina: black hair
    ((28, 19, 15), (22, 22, 22)),     # 7 Blaine: skin, white
])
ANIM, OAMUPD = 0x544D, 0x545D                       # TrainerCard_Page2_3_AnimateBadges / _OAMUpdate
JOHTO_OAM = 0x54DE
PRINTTEXT = 0x1041
GD_HOOK = 0x4E92                                     # 24: ld a, $96 / ld hl, $6800 / rst $08 (kit gearday)
GD_ADDR, GD_BANK = 0x6800, 0x96
PRESS_TEXT = 0x5486                                  # 24: PokegearPressButtonText (inline, 26 bytes)
NEWBANK = 0x8F


def w(v): return bytes([v & 0xFF, v >> 8])


# page 3's graphics (Crystal's LeaderGFX2 9:5AF8 / BadgeGFX2 9:6318 are copies of Johto's, used by page 3 only):
# Kanto's leaders -- names in the sheet's small kana, faces and badges from Red's gfx/trainer_card/badges.png
LEADER_GFX2, BADGE_GFX2, LEADER_GFX, BADGE_GFX = 0x5AF8, 0x6318, 0x5598, 0x6058
KANTO_NAMES = ['タケシ', 'カスミ', 'マチス', 'エリカ', 'キョウ', 'ナツメ', 'カツラ', 'サカキ']
JOHTO_NAMES = ['ハヤト', 'ツクシ', 'アカネ', 'マツバ', 'シジマ', 'ミカン', 'ヤナギ', 'イブキ']
GLYPHS = {   # 8x8, the sheet's style (rows 1-6, colour 3)
    'タ': '........ ..#..... ..#####. .#....#. #.##.#.. ....#... ..##.... ........',
    'ケ': '........ .#...... .######. #...#... ....#... ...#.... .##..... ........',
    'ス': '........ .#####.. .....#.. ....#... ...##... ..#..#.. ##....#. ........',
    'チ': '........ ....##.. .###.... ...#.... #######. ...#.... ..#..... ........',
    'エ': '........ ........ .#####.. ...#.... ...#.... ...#.... #######. ........',
    'リ': '........ .#...#.. .#...#.. .#...#.. .....#.. ....#... ..##.... ........',
    'ョ': '........ ........ ..####.. .....#.. ..####.. .....#.. ..####.. ........',
    'ウ': '........ ...#.... .######. .#....#. ......#. .....#.. ..###... ........',
    'メ': '........ .....#.. .....#.. .##.#... ...#.... ..#.##.. ##...... ........',
    'ラ': '........ .#####.. ........ .######. ......#. .....#.. ..###... ........',
    'サ': '........ ..#..#.. #######. ..#..#.. ..#..#.. ....#... ..##.... ........',
}


# page 3 sets its own leader colours (BG palettes 2-7, KANTO_PALS); palette 1 (Brock, Giovanni) is the border's
REMAP = {0: {2: 3}}       # Brock: palette 1 is the card border's too (Falkner's blue hair): his hair black


def _glyph(s):
    out = b''
    for row in s.split():
        v = sum(1 << (7 - x) for x, c in enumerate(row) if c == '#')
        out += bytes([v, v])
    return out


def _tile(px):        # px: 8 rows of 8 colour indexes 0-3
    out = b''
    for row in px:
        lo = sum((c & 1) << (7 - x) for x, c in enumerate(row)); hi = sum((c >> 1) << (7 - x) for x, c in enumerate(row))
        out += bytes([lo, hi])
    return out


def _red_gfx():
    from PIL import Image
    import os
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ref', 'pokered', 'gfx', 'trainer_card',
                                 'badges.png')).convert('L')
    px = [[3 - im.getpixel((x, y)) // 85 for x in range(16)] for y in range(im.size[1])]
    faces, badges = [], []
    for i in range(8):
        f = px[32 * i:32 * i + 16]; b = px[32 * i + 16:32 * i + 32]
        f = [[REMAP.get(i, {}).get(c, c) for c in r] for r in f]
        wide = [[0] * 4 + r + [0] * 4 for r in f]                       # 16x16 face centred in the sheet's 24x16
        faces.append([_tile([r[8 * tx:8 * tx + 8] for r in wide[8 * ty:8 * ty + 8]]) for ty in range(2) for tx in range(3)])
        badges.append(b''.join(_tile([r[8 * tx:8 * tx + 8] for r in b[8 * ty:8 * ty + 8]]) for ty in range(2) for tx in range(2)))
    return faces, badges


def kanto_gfx(rom):
    sheet = bytearray(rom[fo(B, LEADER_GFX):fo(B, LEADER_GFX) + 86 * 16])
    have = {}
    for i, n in enumerate(JOHTO_NAMES):
        for j, ch in enumerate(n):
            have.setdefault(ch, bytes(sheet[(10 * i + 1 + j) * 16:(10 * i + 2 + j) * 16]))
    faces, badges = _red_gfx()
    for i, n in enumerate(KANTO_NAMES):
        for j, ch in enumerate(n):
            t = have.get(ch) or _glyph(GLYPHS[ch])
            sheet[(10 * i + 1 + j) * 16:(10 * i + 2 + j) * 16] = t
        for k in range(6):
            sheet[(10 * i + 4 + k) * 16:(10 * i + 5 + k) * 16] = faces[i][k]
    bad = bytearray(rom[fo(B, BADGE_GFX):fo(B, BADGE_GFX) + 44 * 16])
    for i in range(8):
        bad[64 * i:64 * i + 64] = badges[i]
    return bytes(sheet), bytes(bad)


def apply(rom, log):
    at = lambda a: fo(B, a)
    def put(a, old, new):
        o = at(a); assert rom[o:o + len(old)] == old, (hex(a), rom[o:o + len(old)].hex())
        assert len(new) <= len(old); rom[o:o + len(new)] = new
    flag = b'\xfa' + w(FLAG) + bytes([0xE6, MASK])

    # page 1: A / right -> page 2 (Johto) after arriving there, page 3 (Kanto) before
    put(P1_RIGHT, bytes.fromhex('3e02ea57cfc9 fa4bd8a7c83e04ea57cfc9'),
        flag + bytes.fromhex('3e02 2002 3e04') + b'\xea' + w(W_JT) + b'\xc9')
    # page 2: left -> page 1 (as before); right -> page 3 (in the dead KantoBadgeCheck)
    put(P2 + 0x11, bytes.fromhex('2001c9 3e00ea57cfc9 fa4bd8a7c83e04ea57cfc9'),
        bytes.fromhex('2807 00 3e00ea57cfc9 7ee610c83e04ea57cfc9'))
    # bank 8F: page 3's leader colours (BG palettes 2-7 of wBGPals2, WRAM bank 5) and the way out of page 3
    s8, n8 = bank_free_tail(rom, NEWBANK)
    s8 += 16
    c8 = 0x4000 + s8 % 0x4000
    def copy_pals(src):          # rSVBK 5, 48 bytes src -> wBGPals2 palette 2, back, hCGBPalUpdate
        return (bytes.fromhex('f070 f5 3e05e070 21') + w(src) + bytes.fromhex('1190d0 0e30 2a12130d20fa f1e070 3e01e0e5'))
    kp_at = c8
    restore_at = kp_at + len(copy_pals(0)) + 3
    restore = (copy_pals(0xD010) + bytes.fromhex('f0a9 e610 3e00 200a') + flag + bytes.fromhex('3e02 2001 af')
               + b'\xea' + w(W_JT) + b'\xc9')
    pals_at = restore_at + len(restore)
    blob8 = copy_pals(pals_at) + b'\xc3' + w(CLEARSPRITES) + restore + KANTO_PALS
    assert len(copy_pals(pals_at)) + 3 == restore_at - kp_at and len(KANTO_PALS) == 48
    assert set(rom[s8:s8 + len(blob8)]) <= {0}
    rom[s8:s8 + len(blob8)] = blob8
    # bank 9: KAnim (AnimateBadges with the Kanto badge bits; +5 = draw now) and page 3's LoadGFX wrapper
    s, n = bank_free_tail(rom, B)
    assert rom[at(ANIM):at(ANIM) + 14] == bytes.fromhex('f09be607c0fa58cf3ce607ea58cf')
    assert rom[at(OAMUPD):at(OAMUPD) + 6] == bytes.fromhex('2a5f2a571a4f')
    ka = 0x4000 + s % 0x4000
    kanim = rom[at(ANIM):at(ANIM) + 14] + b'\xfa' + w(W_KANTO) + b'\x4f\x21' + w(JOHTO_OAM + 2) + b'\xc3' + w(OAMUPD + 6)
    p3load = ka + len(kanim)
    wrap = b'\xcd' + w(P3_LOAD) + bytes([0x3E, NEWBANK, 0x21]) + w(kp_at) + b'\xcf\xc3' + w(ka + 5)
    assert len(kanim) + len(wrap) <= n, (len(kanim) + len(wrap), n)
    rom[s:s + len(kanim) + len(wrap)] = kanim + wrap
    put(JT + 8, w(P3_LOAD), w(p3load))
    # page 3: Kanto badges; left / right -> 8F: Johto's colours back, then page 1 / page 2 (after Johto, left)
    p3 = b'\xcd' + w(ka) + bytes.fromhex('21a9ff 7ee630c8') + bytes([0x3E, NEWBANK, 0x21]) + w(restore_at) + b'\xcf\xc9'
    old3 = bytes.fromhex('21de54cd4d54 21a9ff 7ee6202006 7ee6102007 c9 3e02ea57cfc9 3e00ea57cfc9')
    put(P3, old3, p3 + b'\x00' * (len(old3) - len(p3)))

    l2, b2 = fo(B, LEADER_GFX2), fo(B, BADGE_GFX2)
    assert rom[l2:l2 + 86 * 16] == rom[fo(B, LEADER_GFX):fo(B, LEADER_GFX) + 86 * 16]
    assert rom[b2:b2 + 44 * 16] == rom[fo(B, BADGE_GFX):fo(B, BADGE_GFX) + 44 * 16]
    sheet, bad = kanto_gfx(rom)
    rom[l2:l2 + len(sheet)] = sheet; rom[b2:b2 + len(bad)] = bad

    # Pokégear clock card: today's events only after Johto
    h = fo(0x24, GD_HOOK)
    assert rom[h:h + 6] == bytes([0x3E, GD_BANK, 0x21]) + w(GD_ADDR) + b'\xcf', rom[h:h + 6].hex()
    t0 = fo(0x24, PRESS_TEXT); te = rom.index(b'\x57', t0) + 1
    text = bytes(rom[t0:te])
    s, n = bank_free_tail(rom, NEWBANK)
    s += 16
    code_at = 0x4000 + s % 0x4000
    code = flag + b'\x28\x07' + bytes([0x3E, GD_BANK, 0x21]) + w(GD_ADDR) + b'\xcf\xc9'
    code += b'\x21' + w(code_at + len(code) + 6) + b'\xc3' + w(PRINTTEXT)
    blob = code + text
    assert rom[s:s + len(blob)] == b'\x00' * len(blob) or rom[s:s + len(blob)] == b'\xff' * len(blob)
    rom[s:s + len(blob)] = blob
    rom[h + 1] = NEWBANK; rom[h + 3:h + 5] = w(code_at)
    log.append('Johto hidden before arriving: trainer card page 1 -> Kanto badges (9:%04X), Pokégear today line (%02X:%04X)'
               % (ka, NEWBANK, code_at))
