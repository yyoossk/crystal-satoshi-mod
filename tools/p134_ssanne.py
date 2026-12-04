"""Phase 134 part (S.S. Anne / Snorlax), report 2026-12-04:
 (a) S.S. Anne 3F (the corridor to the deck): the stairs down (x 19, y 3, the map's right edge) had the collision of a
     door mat facing right ($7E, a warp on the map's edge), so the player went down only when pushing right against the
     wall beside the stairs.  Now a staircase ($73: warp on stepping onto it, no step on arrival), as in Red.
     (Ship tileset 38, block $1C: used only there.)
 (b) S.S. Anne 2F rooms, top-left room: the gentleman who "found one that only sleeps" stopped at 「こんな ポケモン
     だった」 (the port kept the text only; Red then shows Snorlax).  Now: faceplayer / opentext / writetext / pokepic
     SNORLAX / cry SNORLAX / waitbutton / closepokepic / closetext / end (bank 61's free tail).  The text is copied
     there with <POKEMON> spelt out: the picture covers that glyph's tiles.
 (c) Route 12 / 16 Snorlax: phase 132 gave them a new sprite id ($BC, the Pikachu hack's Snorlax).  A game saved on
     those routes before that keeps the old id ($9F) in its map objects, which is no longer in the map group's sprite
     list -> drawn with the player's tiles (Satoshi).  Now the Snorlax objects and the group lists use $9F again, and
     $9F itself gives the Snorlax picture: the map-Pokémon table (phase 132, bank 93) gets a $9F entry, and the hook
     at 05:7FE9 asks the table for every id >= $9F, falling back to Crystal's routine (05:4252) when it is not there.
"""
from lib import *
import mapdb_jp

STAIRS_TS, STAIRS_BLK = 38, 0x1C
SSANNE_3F = (26, 43)
COLL_CARPET_RIGHT, COLL_STAIRCASE = 0x7E, 0x73

ROOMS_2F = (26, 49)
GENT = (1, 2, 0x4D67)          # x, y, script (jumptextfaceplayer 4EA1)
SNORLAX = 0x8F

OLD_ID = 0x9F
SNORLAX_OBJS = [((18, 2), 10, 62), ((21, 2), 26, 10)]
GROUPS = (18, 21)


def w16(v): return bytes([v & 0xFF, v >> 8])


def stairs(rom, log):
    import portmaps as PM
    from portlib import Space
    TS = PM.Tilesets(rom, Space(rom)); G = US.get().groups()
    g, n = SSANNE_3F
    h = G[g - 1] + 9 * (n - 1); a = attrs(rom, h)
    assert rom[h + 1] == STAIRS_TS, rom[h + 1]
    bo = fo(a['blkbank'], a['blk'])
    assert rom[bo + 1 * a['w'] + a['w'] - 1] == STAIRS_BLK
    co = TS.coll_off(STAIRS_TS) + 4 * STAIRS_BLK + 3
    assert rom[co] == COLL_CARPET_RIGHT, hex(rom[co])
    rom[co] = COLL_STAIRCASE
    log.append('S.S. Anne 3F stairs: tileset %d block %02X -> staircase ($73)' % (STAIRS_TS, STAIRS_BLK))


def gentleman(rom, log):
    at = attrs(rom, mapdb_jp.header(rom, *ROOMS_2F)); bank = at['scbank']
    ev = parse_events(rom, bank, at['events'])
    x, y, sc = GENT
    hit = [off for off, o in ev['objs'] if o[1] == y + 4 and o[2] == x + 4]
    assert len(hit) == 1
    off = hit[0]; assert rom[off + 9] | rom[off + 10] << 8 == sc
    p = fo(bank, sc); assert rom[p] == 0x51, rom[p:p + 3].hex(' ')
    tp = fo(bank, rom[p + 1] | rom[p + 2] << 8); te = rom.index(0x57, tp)
    txt = bytes(rom[tp:te + 1]); assert txt.count(0x54) == 1
    txt = txt.replace(b'\x54', bytes([0x43, 0x88, 0xA1, 0xAB]))     # <POKEMON> -> ポケモン (its tiles are under the picture)
    s = bank_free_tail(rom, bank)[0] + 2
    ta = 0x4000 + s % 0x4000
    # JP command numbers (lib.py): faceplayer 6A, opentext 47, writetext 4C, pokepic 55, cry 83, waitbutton 53,
    # closepokepic 56, closetext 49, end 90
    empty = ta + len(txt)                                            # "{00}<DONE>": clears the box
    script = (bytes([0x6A, 0x47, 0x4C]) + w16(ta) + bytes([0x53, 0x4C]) + w16(empty) + bytes([0x55, SNORLAX, 0x83])
              + w16(SNORLAX) + bytes([0x53, 0x56, 0x49, 0x90]))
    blob = txt + b'\x00\x57' + script
    assert s + len(blob) <= (bank + 1) * 0x4000, len(blob)
    rom[s:s + len(blob)] = blob
    a = ta + len(txt) + 2
    rom[off + 9:off + 11] = w16(a)
    log.append('S.S. Anne 2F rooms gentleman: shows Snorlax (pokepic + cry), script %02X:%04X' % (bank, a))


def snorlax(rom, log):
    h = fo(5, 0x7FE9)
    assert rom[h:h + 4] == bytes([0xFE, 0xB2, 0x38, 0x10]), rom[h:h + 23].hex(' ')
    fb = rom[h + 14]; ra = rom[h + 16] | rom[h + 17] << 8
    assert rom[h + 15] == 0x21 and rom[h + 18] == 0xCF
    rp = fo(fb, ra); assert rom[rp] == 0x21
    ta = rom[rp + 1] | rom[rp + 2] << 8; t = fo(fb, ta)
    ents = []
    while rom[t]: ents.append(bytes(rom[t:t + 6])); t += 6
    # the Snorlax id now on Route 12
    objs = []
    for (g, m), x, y in SNORLAX_OBJS:
        at = attrs(rom, mapdb_jp.header(rom, g, m)); ev = parse_events(rom, at['scbank'], at['events'])
        hit = [off for off, o in ev['objs'] if o[1] == y + 4 and o[2] == x + 4]
        assert len(hit) == 1; objs.append(hit[0])
    new_id = rom[objs[0]]; assert all(rom[o] == new_id for o in objs) and new_id != OLD_ID
    snor = next(e for e in ents if e[0] == new_id)
    ents.append(bytes([OLD_ID]) + snor[1:])
    tbl = b''.join(ents) + b'\x00'
    s = bank_free_tail(rom, fb)[0] + 2
    nta = 0x4000 + s % 0x4000
    code_at = nta + len(tbl)
    # e = sprite id: carry + b/de/c/l/h as phase 132's routine when found; else a = e, carry clear
    code = bytes([0x21]) + w16(nta) + bytes([
        0x2A, 0xB7, 0x28, 0x17, 0xBB, 0x28, 0x07, 0x23, 0x23, 0x23, 0x23, 0x23, 0x18, 0xF2,
        0x46, 0x23, 0x5E, 0x23, 0x56, 0x23, 0x4E, 0x23, 0x6E, 0x26, 0x00, 0x37, 0xC9,
        0x7B, 0xB7, 0xC9])                                   # 1E .none: ld a,e / or a (no carry) / ret
    assert code[0x1E] == 0x7B
    blob = tbl + code
    assert s + len(blob) <= (fb + 1) * 0x4000
    rom[s:s + len(blob)] = blob
    # hook (16 of the 23 bytes): cp $9F / jr c,orig / ld e,a / farcall table / ret c / ld a,e / orig: jp $4252
    hook = bytes([0xFE, OLD_ID, 0x38, 0x09, 0x5F, 0x3E, fb, 0x21]) + w16(code_at) + bytes([0xCF, 0xD8, 0x7B,
                                                                                        0xC3, 0x52, 0x42])
    assert len(hook) == 16
    rom[h:h + 23] = hook + bytes(7)
    for o in objs: rom[o] = OLD_ID
    for g in GROUPS:
        tp = fo(5, 0x44A9) + 2 * (g - 1); lst = fo(5, rom[tp] | rom[tp + 1] << 8)
        cur = list(rom[lst:lst + 23]); assert cur.count(new_id) == 1 and OLD_ID not in cur, (g, bytes(cur).hex(' '))
        rom[lst + cur.index(new_id)] = OLD_ID
    log.append('Route 12 / 16 Snorlax: id $%02X again (old saves), $9F -> the Snorlax picture (table %02X:%04X, '
               'routine %02X:%04X, hook 05:7FE9)' % (OLD_ID, fb, nta, fb, code_at))


def apply(rom, log):
    stairs(rom, log)
    gentleman(rom, log)
    snorlax(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r)
    open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
