#!/usr/bin/env python3
"""Phase 142 part: Silph Co. (phase 14, ported from the Pikachu full-color hack), Tyo's report on Ver.1.4.11.
 (a) Stairs and elevator doors on every floor (the top row, y 0): phase 14 gave the warp tiles on a map's edge the
     collision of a door mat facing the edge (Facility blocks $24 / $7C / $7D, Interior blocks $1D / $1E: $78, warp
     carpet up), so the player changed floors only by pushing up against the wall, standing on the stairs.  In Red they
     are warp tiles: stepping onto them is enough.  Now staircases ($7A, as the Rocket Hideout's).  These blocks are used
     only by Silph Co. 1F-11F.
 (b) 9F nurse (rest here): HealParty only, nothing seen or heard.  Now as the Pokémon Tower's purified zone (phase 138):
     the healing jingle, a fade to white and back, the music again, then her second line.
 (c) 7F Gary: after the battle he vanished where he stood.  As in Red, he walks away first: around the player
     (left, up, up, right, right, right, down) when the player is on (3,2); when on (3,3), Red's two steps right
     lead onto (4,4)/(5,4), a desk (wall) on this map, so he goes down two and right two.  If the
     following Pokémon stands on his way, it goes into its ball first (phase 139's FwOnTiles and ball sequence).
 (d) 5F Pokémon report 3 (「こうかん ケーブルを とおすと しんかする ポケモンが 4しゅるい」): in this game those four
     evolve at level 37 instead.  The report now says so.
 (e) 6F scientist (trainer class 20, #11) was named タケシ, as the Pewter Gym leader: now タクヤ (not used by another
     scientist).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from jpchar import encode
import mapdb_jp
import portmaps as PM
from portlib import Space

FACILITY, INTERIOR = 34, 36
COLL_CARPET_UP, COLL_STAIRCASE = 0x78, 0x7A
BANK = 0x8E
SB_SILPH, SB_MUSIC = 0x7A, 0x7B
F9, F7, F5 = (26, 33), (26, 31), (26, 29)
W_Y = 0xDC7D
RIVAL, RIVAL_FLAG = 0x0A, 0x062D
SP_HEAL, SP_FADE_OUT_WHITE, SP_FADE_IN_WHITE, SP_RESTART_MUSIC = 27, 0x2E, 0x31, 0x3D
MUS_HEAL = 0x0D
OBJ_STRUCTS, OBJ_LEN, FW_SPRITE = 0xD4C9, 0x28, 0xE2
OPTIONS2 = 0xCFC5
U, D, L, R = 0x0D, 0x0C, 0x0E, 0x0F


def w16(v): return bytes([v & 0xFF, v >> 8])


def find1(rom, bank, pat):
    b = bytes(rom[bank * 0x4000:(bank + 1) * 0x4000])
    i = b.find(pat)
    assert i >= 0 and b.find(pat, i + 1) < 0, pat.hex()
    return 0x4000 + i


def put(rom, bank, data, margin=2):
    o = bank_free_tail(rom, bank)[0] + margin
    assert o + len(data) <= (bank + 1) * 0x4000, (hex(bank), len(data))
    rom[o:o + len(data)] = data
    return 0x4000 + o - bank * 0x4000


def stairs(rom, log):
    TS = PM.Tilesets(rom, Space(rom))
    n = 0
    for ts, blocks, q in ((FACILITY, (0x24, 0x7C, 0x7D), 0), (INTERIOR, (0x1D, 0x1E), 1)):
        co = TS.coll_off(ts)
        for b in blocks:
            assert rom[co + 4 * b + q] == COLL_CARPET_UP, (ts, hex(b), hex(rom[co + 4 * b + q]))
            rom[co + 4 * b + q] = COLL_STAIRCASE; n += 1
    # every Silph floor's top-row warp now stands on a staircase
    for m in [None] + list(range(26, 37)):
        h = hdr_index('SilphCo1F') if m is None else mapdb_jp.header(rom, 26, m)
        at = attrs(rom, h); ev = parse_events(rom, at['scbank'], at['events'])
        co = TS.coll_off(rom[h + 1]); bo = fo(at['blkbank'], at['blk'])
        for _, w in ev['warps']:
            y, x = w[0], w[1]
            if y: continue
            blk = rom[bo + (y // 2) * at['w'] + x // 2]
            assert rom[co + 4 * blk + (y % 2) * 2 + x % 2] == COLL_STAIRCASE, (m, x, y)
    log.append('Silph Co. stairs / elevator doors (top row): staircases ($7A) instead of door mats facing up '
               '(Facility blocks 24/7C/7D, Interior 1D/1E; %d quadrants)' % n)


def follow_routines(rom):
    upd2 = find1(rom, BANK, bytes([0x3E, 0x25, 0x21, 0xE0, 0x7F, 0xCF, 0x21]) + w16(OBJ_STRUCTS + OBJ_LEN))
    hide_on2 = find1(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xFE, 0xC3]) + w16(upd2))
    hide_off = find1(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xBE, 0xC9]))
    chk = find1(rom, BANK, bytes([0xE5, 0x11]) + w16(OBJ_LEN) + bytes([0x21]) + w16(OBJ_STRUCTS + OBJ_LEN) +
                bytes([0x06, 12, 0x7E, 0xFE, FW_SPRITE, 0x28, 0x08]))
    return upd2, hide_on2, hide_off, chk


def path(x, y, steps):
    t = []
    for d in steps:
        x += {R: 1, L: -1}.get(d, 0); y += {D: 1, U: -1}.get(d, 0)
        t.append((x, y))
    return t


def nurse_and_rival(rom, log):
    # ---- 9F nurse: faceplayer opentext writetext t1 waitbutton closetext special HealParty opentext writetext t2 ...
    h = mapdb_jp.header(rom, *F9); at = attrs(rom, h); assert at['scbank'] == SB_SILPH
    ev = parse_events(rom, SB_SILPH, at['events'])
    nurse = [o for _, o in ev['objs'] if o[0] == 0x37]
    assert len(nurse) == 1
    ns = nurse[0][9] | nurse[0][10] << 8
    o = fo(SB_SILPH, ns)
    assert rom[o:o + 3] == bytes([0x6A, 0x47, 0x4C]) and rom[o + 5:o + 10] == bytes([0x53, 0x49, 0x0F, SP_HEAL, 0]) \
        and rom[o + 10:o + 12] == bytes([0x47, 0x4C]) and rom[o + 14:o + 17] == bytes([0x53, 0x49, 0x90]), rom[o:o + 17].hex()
    t2 = rom[o + 12] | rom[o + 13] << 8

    # ---- 7F Gary: after the battle (7B: playmusic / opentext / farwritetext / waitbutton / closetext /
    #      disappear 0A / setevent 062D / playmapmusic / end)
    tail = bytes([0x6D, RIVAL, 0x33]) + w16(RIVAL_FLAG) + bytes([0x81, 0x90])
    b0 = SB_MUSIC * 0x4000
    i = rom.find(bytes([0x53, 0x49]) + tail, b0, b0 + 0x4000)
    assert i >= 0 and rom.find(bytes([0x53, 0x49]) + tail, i + 1, b0 + 0x4000) < 0
    assert rom[i - 8:i - 3] == bytes([0x7E, 0xF1, 0x00, 0x47, 0x4B]), rom[i - 8:i + 9].hex()
    after = i + 2

    upd2, hide_on2, hide_off, chk = follow_routines(rom)

    def stub(tiles):
        lst = b''.join(bytes([x + 4, y + 4]) for x, y in tiles) + b'\xff'
        l = put(rom, BANK, lst, 0)
        return put(rom, BANK, bytes([0x21]) + w16(l) + bytes([0xC3]) + w16(chk), 0)

    WALK, RIGHT2 = [L, U, U, R, R, R, D], [D, D, R, R]
    sW = stub(path(3, 3, WALK)); sR = stub(path(3, 4, RIGHT2))

    f, room = bank_free_tail(rom, BANK); f += 4
    a = Asm(0x4000 + f % 0x4000)
    # nurse
    a.label('nurse')
    a.special(SP_HEAL); a.playmusic(MUS_HEAL)
    a.special(SP_FADE_OUT_WHITE); a.pause(16); a.special(SP_FADE_IN_WHITE)
    a.pause(90); a.special(SP_RESTART_MUSIC)
    a.opentext(); a.db(0x4B, SB_SILPH); a.dw(t2); a.waitbutton(); a.closetext(); a.end()

    def ball(go):
        a.callasm(BANK, hide_on2)
        lp = 'lp%d' % len(a.labels)
        a.label(lp); a.pause(1); a.callasm(BANK, upd2); a.iftrue(lp)
        a.callasm(BANK, hide_off)
        a.sjump(go)

    # rival
    a.label('rival')
    a.readmem(W_Y); a.ifequal(3, 'r3')
    a.callasm(BANK, sW); a.iffalse('w2'); ball('w2')
    a.label('w2'); a.applymovement(RIVAL, 'mw'); a.sjump('gone')
    a.label('r3')
    a.callasm(BANK, sR); a.iffalse('r4'); ball('r4')
    a.label('r4'); a.applymovement(RIVAL, 'mr')
    a.label('gone'); a.raw(tail)
    a.label('mw'); a.db(*WALK, 0x47)
    a.label('mr'); a.db(*RIGHT2, 0x47)
    code = a.done()
    assert len(code) + 4 < room, (len(code), room)
    rom[f:f + len(code)] = code

    # hooks: nurse 9F (over the special HealParty) and 7F rival (over the disappear)
    rom[o + 7:o + 11] = bytes([0x04, BANK]) + w16(a.labels['nurse'])
    rom[after:after + 4] = bytes([0x04, BANK]) + w16(a.labels['rival'])
    log.append('Silph Co. 9F nurse: jingle + white fade (8E:%04X); 7F Gary walks away (around the player / right, '
               'the follower into its ball when on his way) before he disappears (8E:%04X)'
               % (a.labels['nurse'], a.labels['rival']))


def report(rom, log):
    h = mapdb_jp.header(rom, *F5); at = attrs(rom, h); assert at['scbank'] == SB_SILPH
    ev = parse_events(rom, SB_SILPH, at['events'])
    old = encode('{00}<……>　<POKEMON>　レポートだ！<PARA>こうかん　ケーブルを　とおすと<LINE>しんかする　<POKEMON>が<CONT>4しゅるい　かくにん　された<DONE>')
    new = encode('{00}<……>　<POKEMON>　レポートだ！<PARA>こうかん　ケーブルを　とおすと<LINE>しんかする　といわれた<CONT><POKEMON>　4しゅるいが'
                 '<CONT>レベル37で　しんか　する<CONT>ことが　わかった！<DONE>')
    hit = []
    for off, ob in ev['objs']:
        sc = ob[9] | ob[10] << 8
        p = fo(SB_SILPH, sc)
        if rom[p] != 0x51: continue
        t = rom[p + 1] | rom[p + 2] << 8
        if bytes(rom[fo(SB_SILPH, t):fo(SB_SILPH, t) + len(old)]) == old: hit.append((off, t))
    assert len(hit) == 1
    off, t = hit[0]
    # bank 7A is full: the old text's first bytes become a farjump to a script in 8E, the clipboard's script pointer
    # points there (the text was used by this jumptext only)
    assert rom.count(bytes([0x51]) + w16(t), SB_SILPH * 0x4000, (SB_SILPH + 1) * 0x4000) == 1
    ta = put(rom, BANK, new, 2)
    sc = put(rom, BANK, bytes([0x47, 0x4C]) + w16(ta) + bytes([0x53, 0x49, 0x90]), 0)
    rom[fo(SB_SILPH, t):fo(SB_SILPH, t) + 4] = bytes([0x04, BANK]) + w16(sc)
    rom[off + 9:off + 11] = w16(t)
    log.append('Silph Co. 5F Pokémon report: the trade evolutions happen at level 37 (8E:%04X)' % sc)


def scientist(rom, log):
    b0 = 0x7E * 0x4000
    pat = encode('タケシ@') + bytes.fromhex('001964196d19521951196dff')
    i = rom.find(pat, b0, b0 + 0x4000)
    assert i >= 0 and rom.find(pat, i + 1, b0 + 0x4000) < 0
    new = encode('タクヤ@')
    assert len(new) == len(encode('タケシ@'))
    rom[i:i + len(new)] = new
    log.append('Silph Co. 6F scientist (class 20 #11): タケシ -> タクヤ')


def apply(rom, log):
    stairs(rom, log)
    nurse_and_rival(rom, log)
    report(rom, log)
    scientist(rom, log)


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
