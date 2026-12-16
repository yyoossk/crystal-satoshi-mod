"""Phase 142 part (Pokémon icons / followers), Tyo's report on Ver.1.4.11.
 The follower's back / side frames are the follow kit's walking graphics (gfxdata/follow/), with their own colors
 (the kit's FollowerWalkPals, 9B:67E0).  They are made again from the kit's graphics:
  - eyes (phase 137: small color-1 spots in the head touching black and color 2 -> white) only in the front half of the
    head (the side frames face left: x < 9); the other spots it whitened (Charizard's arm, Pikachu's / Raichu's tail
    and 50-odd more) were no eyes ("white dots");
  - Geodude / Graveler / Golem draw the eye's white in the rock color (color 2 inside the color-1 face): white;
  - Porygon: body and parts swapped (blue body with red parts against its red front: "colors inverted");
  - phase 137's gaps (6 pixels or more see-through) kept.
 Porygon, Lapras: the front frames (and their party / Fly icons) were a slanted / sideways icon -> the kit's own front
 frames (as Gyarados in phase 135).
 Fly: the Fly map's and the flying scene's icon (the party mini icon) draws white as see-through (the party screen's
 background is white), so its eyes etc. showed the map behind: a white underlay is drawn behind it there too
 (asm/flyunder.asm).
"""
import os, csv
from lib import *
from p137_icons import unpack, pack, comps, outside, T, BIG
from p132_vslide import _asm

FW_GFX, FW_MASK = 0x80, 0x87
MINI_BANK, MINIPAL_BANK = 0x91, 0x93
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kitfx',
                   'クリスタル追加機能キット（全機能・60fps・バグ修正）', 'gfxdata', 'follow')
GYARADOS = 130
NEW_FRONT = (130, 131, 137)                 # species whose front frames are the kit's (Gyarados since phase 135)
BACK_MODE = {137: 'swap'}          # Porygon's back / side: body in color 1 (red) as its front, parts in color 2 (blue)
FRONT_MODE = {}
EYES_IN_BODY_COLOR = (74, 75, 76)  # Geodude, Graveler, Golem: the eye's white drawn in the rock color


def kit_names():
    rows = list(csv.reader(open(os.path.join(KIT, '一覧.csv'), encoding='utf-8-sig')))[1:]
    by = {r[0]: r[1] for r in rows}
    return {n: by['%03d' % n] for n in range(1, 252)}


def eyes(px):
    res = []
    for c in comps(px, 1):
        if len(c) > 2 or max(y for x, y in c) >= 10 or max(x for x, y in c) >= 9: continue
        nb = set()
        for x, y in c:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < 16 and 0 <= b < 16: nb.add(px[b][a])
        if 3 in nb and 2 in nb: res += c
    return res


def eyes2(px):
    """small color-2 spots (1-2 pixels) in the front of the head with only color 1 and black around (Golem's eye)"""
    res = []
    for c in comps(px, 2):
        if len(c) > 2 or max(y for x, y in c) >= 12 or max(x for x, y in c) >= 9: continue
        nb = set()
        for x, y in c:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < 16 and 0 <= b < 16 and (a, b) not in c: nb.add(px[b][a])
        if nb == {1, 3}: res += c
    return res


def enclosed(px):
    out = outside(px)
    return [[1 if px[y][x] == 0 and (x, y) not in out else 0 for x in range(16)] for y in range(16)]


def count(frames):
    c = [0, 0, 0, 0]
    for px in frames:
        for row in px:
            for v in row: c[v] += 1
    return c


def apply(rom, log):
    names = kit_names(); eyed = []; gapped = []
    for sp in range(1, 252):
        idx = sp - 1
        o = (FW_GFX + idx // 42) * 0x4000 + (idx % 42) * 384
        m = (FW_MASK + idx // 42) * 0x4000 + (idx % 42) * 384
        A = open(os.path.join(KIT, names[sp] + '.2bpp'), 'rb').read(); assert len(A) == 384
        kit = [unpack(A[f * T:(f + 1) * T]) for f in range(6)]
        mi = MINI_BANK * 0x4000 + sp * 128
        mi = (MINI_BANK + sp // 128) * 0x4000 + (sp % 128) * 128
        front = [unpack(rom[mi:mi + T]), unpack(rom[mi + T:mi + 2 * T])]
        if sp in NEW_FRONT:
            front = [kit[0], kit[3]]
        frames = (0, 1, 2, 3, 4, 5) if sp in NEW_FRONT else (1, 2, 4, 5)
        for f in frames:
            px = [row[:] for row in kit[f]]
            wh = [[0] * 16 for _ in range(16)]
            mode = FRONT_MODE.get(sp, 'keep') if f in (0, 3) else BACK_MODE.get(sp, 'keep')
            if mode == 'swap':
                for y in range(16):
                    for x in range(16):
                        if px[y][x] in (1, 2): px[y][x] = 3 - px[y][x]
            if f in (2, 5):
                e = eyes(px) + (eyes2(px) if sp in EYES_IN_BODY_COLOR else [])
                for x, y in e: px[y][x] = 0; wh[y][x] = 1
                if e and sp not in eyed: eyed.append(sp)
            mk = enclosed(px)
            q = [[1 if wh[y][x] else px[y][x] for x in range(16)] for y in range(16)]
            out = outside(q)
            for c in comps(q, 0, out):
                if len(c) >= BIG:
                    for x, y in c: mk[y][x] = 0
                    if sp not in gapped: gapped.append(sp)
            for y in range(16):
                for x in range(16):
                    if wh[y][x]: mk[y][x] = 1
            rom[o + f * T:o + (f + 1) * T] = pack(px)
            rom[m + f * T:m + (f + 1) * T] = pack([[c & 1 for c in row] for row in mk])
        if sp in NEW_FRONT:
            # party / Fly icon = the follower's front frames (white parts see-through, as the icons draw white)
            rom[mi:mi + T] = rom[o:o + T]
            rom[mi + T:mi + 2 * T] = rom[o + 3 * T:o + 4 * T]
    log.append('follower back / side frames made again from the kit (Porygon\'s colors swapped)')
    log.append('follower side eyes (front half of the head only): %d kinds; gaps of %d pixels or more see-through: %s'
               % (len(eyed), BIG, ' '.join(map(str, gapped))))
    log.append('Porygon, Lapras (and Gyarados): front frames and party / Fly icons = the kit\'s front frames')
    fly_underlay(rom, log)


FLY_INIT = (0x23, 0x4BBD)        # FlyFunction_InitGFX: farcall (phase 135: icon + colors)
MAP_TAIL = (0x24, 0x60C7)        # TownMapMon's tail: farcall (phase 135: palette field) / ret
FLY_LOOPS = ((0x23, 0x4B20), (0x23, 0x4B6C))   # FlyFromAnim / FlyToAnim: farcall DoNextFrameForAllSprites
MAP_LOOP = (0x24, 0x5C5B)        # _FlyMap's loop: farcall PlaySpriteAnimations
PLAY_ANIMS, NEXT_FRAME = 0x4F69, 0x4F7A


def fly_underlay(rom, log):
    o1 = fo(*FLY_INIT); o2 = fo(*MAP_TAIL)
    assert rom[o1] == 0x3E and rom[o1 + 2] == 0x21 and rom[o1 + 5] == 0xCF, rom[o1:o1 + 6].hex()
    assert rom[o2] == 0x3E and rom[o2 + 2] == 0x21 and rom[o2 + 5:o2 + 7] == bytes([0xCF, 0xC9]), rom[o2:o2 + 7].hex()
    assert rom[o1 + 1] == rom[o2 + 1]
    for b, a in FLY_LOOPS:
        o = fo(b, a); assert rom[o:o + 6] == bytes([0x21, 0x7A, 0x4F, 0x3E, 0x23, 0xCF]), rom[o:o + 6].hex()
    om = fo(*MAP_LOOP); assert rom[om:om + 6] == bytes([0x3E, 0x23, 0x21, 0x69, 0x4F, 0xCF]), rom[om:om + 6].hex()
    bank = rom[o1 + 1]
    s = bank_free_tail(rom, bank)[0] + 16; code = 0x4000 + s % 0x4000
    d = {'CODEM': code, 'BANKM': bank, 'BANK_P135': bank, 'P135_FLY': rom[o1 + 3] | rom[o1 + 4] << 8,
         'P135_MAP': rom[o2 + 3] | rom[o2 + 4] << 8, 'PLAY_ANIMS': PLAY_ANIMS, 'NEXT_FRAME': NEXT_FRAME}
    new, sym = _asm(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'asm', 'flyunder.asm'), d, bytes(rom))
    diff = [i for i in range(len(rom)) if rom[i] != new[i]]
    assert diff and min(diff) >= s and max(diff) < (s // 0x4000 + 1) * 0x4000
    e = max(diff) + 1
    assert not any(rom[s:e]) or rom[s:e] == b'\xff' * (e - s)
    rom[s:e] = new[s:e]
    rom[o1 + 3:o1 + 5] = bytes([sym['FU_FlyInit'] & 0xFF, sym['FU_FlyInit'] >> 8])
    rom[o2 + 3:o2 + 5] = bytes([sym['FU_MapInit'] & 0xFF, sym['FU_MapInit'] >> 8])
    for b, a in FLY_LOOPS:
        o = fo(b, a); f = sym['FU_FlyFrame']; rom[o:o + 6] = bytes([0x21, f & 0xFF, f >> 8, 0x3E, bank, 0xCF])
    f = sym['FU_MapFrame']; rom[om:om + 6] = bytes([0x3E, bank, 0x21, f & 0xFF, f >> 8, 0xCF])
    log.append('Fly map / flying: a white underlay behind the icon (asm/flyunder.asm %02X:%04X; OBJ palette 7 white, '
               'mask tiles $18 / $8C)' % (bank, code))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
