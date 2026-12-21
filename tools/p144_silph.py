#!/usr/bin/env python3
"""Phase 144 part: Silph Co. and the Power Plant as in Red (Tyo's report on Ver.1.4.13).
 (a) Room for the new events: bank 7A (Silph Co.'s and the Rocket Hideout's scripts, phases 12 / 14) has no free
     byte left, and a map's event table must lie in its script bank.  Bank 7A is copied as is into the empty bank
     SILPH_BANK (every pointer inside stays right), and 5F, 9F and 11F use that bank as their script bank.  In the copy,
     the event tables of other maps (the Rocket Hideout B1F / B2F / B3F's, Silph 7F's: dead there) are overwritten by 5F / 9F /
     11F's new tables and the new scripts.
 (b) Hidden items (Red's hidden_events): 5F (12,3) Elixer, 9F (2,15) Max Potion (BGEVENT_ITEM, flags A43 / A44).
 (c) 11F, the president's PC (Red: (10,12), facing up, OpenPokemonCenterPC): opentext / special PokemonCenterPC /
     closetext.
 (d) 11F Giovanni (object 4): after walking down to the player he turns to him when the player stands on his right
     (7,12) (he talked facing down), again after the battle; then the screen fades to black, he disappears, and it
     fades back in (as phase 135's Rocket Hideout Giovanni) instead of his vanishing at once.
 (e) Music (Red's songs, converted to Crystal's engine by tools/gen1audio.py as phases 102 / 137):
     Silph Co. 1F-11F and the elevator: Red's Music_SilphCo -> music $5B (MUSIC_PRINTER: only the Game Boy Printer
     played it); the Power Plant: Red's Music_Dungeon1 -> music $5A (MUSIC_LAKE_OF_RAGE_ROCKET_RADIO: only one radio
     programme during the Rockets' signal played it).  Both were Crystal's MUSIC_VIRIDIAN_CITY ($15) here.  Red's drums 9-14 = Crystal's drum kit 1 entries 2-7.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import parse_events, attrs
import mapdb_jp
import portmaps as PM
from gen1audio import Song

SB, SILPH_BANK, MUS_BANK2 = 0x7A, 0xE8, 0xE9
F5, F9, F11 = (26, 29), (26, 33), (26, 35)
FLAG_ELIXER, FLAG_MAXPOT = 0xA43, 0xA44
BG_UP, BG_ITEM = 1, 7
SP_PC, SP_FADEOUT, SP_FADEIN, SP_RELOADSPR = 28, 48, 50, 51
# dead regions of the copy (event tables of maps that keep bank 7A)
DEAD = [(0x4906, 0x4ABE), (0x6B01, 0x6C00), (0x4754, 0x481D), (0x4C5C, 0x4CFB)]
GIO, GIO_FLAG, GIO_SCRIPT, GIO_MOVE = 4, 0x0606, 0x7345, 0x736B
TXT_BEFORE, TXT_AFTER, TXT_WIN = 0x7587, 0x75F2, 0x7662
W_X = 0xDC7E
LEFT, RIGHT = 2, 3

FC = SC + '/akafc/akafc.gbc'
MUSIC_TABLE = 0x506E
RED3_HEADERS = 0x6EBF
RED_SILPH, RED_DUNGEON1 = 0xF3, 0xE0
MUS_SILPH, MUS_PLANT = 0x5B, 0x5A
MUS_OLD = 0x15


def w16(v): return bytes([v & 0xFF, v >> 8])


class Space:
    def __init__(s, rom, bank, regions):
        s.rom, s.bank, s.r = rom, bank, [list(x) for x in regions]

    def put(s, data):
        for reg in s.r:
            if reg[0] + len(data) <= reg[1]:
                a = reg[0]; o = fo(s.bank, a)
                s.rom[o:o + len(data)] = data; reg[0] += len(data)
                return a
        raise AssertionError('no room for %d bytes' % len(data))


def table(rom, ev, add_bgs=(), coord_ptr=None):
    """the event table again, with bg events added (and coord scripts replaced)"""
    raw = bytearray(rom[ev['start']:ev['end']])
    s = ev['start']
    if coord_ptr:
        for (o, c) in ev['coords']:
            p = c[4] | c[5] << 8
            if p in coord_ptr:
                raw[o - s + 4:o - s + 6] = w16(coord_ptr[p])
    bgc = 2 + 1 + 5 * len(ev['warps']) + 1 + 8 * len(ev['coords'])   # the bg count byte
    n = raw[bgc]; assert n == len(ev['bgs'])
    ins = b''.join(bytes([y, x, t]) + w16(p) for (x, y, t, p) in add_bgs)
    end = bgc + 1 + 5 * n
    return bytes(raw[:bgc]) + bytes([n + len(add_bgs)]) + bytes(raw[bgc + 1:end]) + ins + bytes(raw[end:])


def scripts_maps(rom, log):
    X = SILPH_BANK
    assert not any(rom[X * 0x4000:(X + 1) * 0x4000]), hex(X)
    rom[X * 0x4000:(X + 1) * 0x4000] = rom[SB * 0x4000:(SB + 1) * 0x4000]
    sp = Space(rom, X, DEAD)
    hd = {k: mapdb_jp.header(rom, *k) for k in (F5, F9, F11)}
    at = {k: attrs(rom, h) for k, h in hd.items()}
    for k in at:
        assert at[k]['scbank'] == SB, k
    ev = {k: parse_events(rom, SB, at[k]['events']) for k in at}

    # (b) hidden items
    d5 = sp.put(w16(FLAG_ELIXER) + bytes([PM.item_id('ELIXER')]))
    d9 = sp.put(w16(FLAG_MAXPOT) + bytes([PM.item_id('MAX_POTION')]))
    # (c) the PC
    pc = sp.put(bytes([0x47, 0x0F, SP_PC, 0x00, 0x49, 0x90]))
    # (d) Giovanni
    o = fo(SB, GIO_SCRIPT)
    assert rom[o:o + 38] == bytes.fromhex('310606096a73474c8775534968046b73636276' '00005d47025e5f474cf27553496d04330606' '90'), rom[o:o + 38].hex()
    def gio(base):
        a = Asm(base)
        a.checkevent(GIO_FLAG); a.iftrue('done')
        a.opentext(); a.writetext(TXT_BEFORE); a.waitbutton(); a.closetext()
        a.applymovement(GIO, GIO_MOVE)
        a.scall('face')
        a.db(0x63); a.dw(TXT_WIN); a.dw(0)                                  # winlosstext
        a.loadtrainer(0x47, 0x02); a.startbattle(); a.reloadmapafterbattle()
        a.scall('face')
        a.opentext(); a.writetext(TXT_AFTER); a.waitbutton(); a.closetext()
        a.special(SP_FADEOUT); a.special(SP_RELOADSPR)
        a.disappear(GIO); a.setevent(GIO_FLAG)
        a.pause(15); a.special(SP_FADEIN)
        a.label('done'); a.end()
        a.label('face')                                                     # the player on his right: face each other
        a.readmem(W_X); a.ifnotequal(7, 'fe')
        a.turnobject(0, LEFT); a.turnobject(GIO, RIGHT)
        a.label('fe'); a.end()
        return a
    n = len(gio(0x4000).done())
    reg = [r for r in sp.r if r[0] + n <= r[1]][0]
    g = gio(reg[0]); code = g.done(); assert len(code) == n
    ga = sp.put(code); assert ga == g.base

    t5 = table(rom, ev[F5], [(12, 3, BG_ITEM, d5)])
    t9 = table(rom, ev[F9], [(2, 15, BG_ITEM, d9)])
    t11 = table(rom, ev[F11], [(10, 12, BG_UP, pc)], {0x733F: ga, 0x7342: ga})
    for k, t in ((F5, t5), (F9, t9), (F11, t11)):
        e = sp.put(t)
        ao = at[k]['attr_off']
        rom[ao + 6] = X
        rom[ao + 9:ao + 11] = w16(e)
        assert parse_events(rom, X, e)['end'] - fo(X, e) == len(t)
    log.append('Silph Co. 5F / 9F / 11F: script bank 7A copied to %02X (their scripts there), new event tables in the '
               'copy\'s dead event tables' % X)
    log.append('Silph Co. hidden items: 5F (12,3) Elixer (flag %03X), 9F (2,15) Max Potion (flag %03X)' % (FLAG_ELIXER, FLAG_MAXPOT))
    log.append('Silph Co. 11F: the president\'s PC at (10,12) (%02X:%04X)' % (X, pc))
    log.append('Silph Co. 11F: Giovanni turns to the player beside him, fades out after the battle (%02X:%04X)' % (X, ga))


def music(rom, log):
    F = open(FC, 'rb').read()
    songs = [(MUS_SILPH, 'Music_SilphCo', Song(F, 0x1F, RED3_HEADERS + 3 * RED_SILPH, {}, 0)),
             (MUS_PLANT, 'Music_Dungeon1', Song(F, 0x1F, RED3_HEADERS + 3 * RED_DUNGEON1,
                                                {9: 2, 10: 3, 11: 4, 12: 5, 13: 6, 14: 7}, 1))]
    assert not any(rom[MUS_BANK2 * 0x4000:(MUS_BANK2 + 1) * 0x4000]), hex(MUS_BANK2)
    f = MUS_BANK2 * 0x4000 + 16
    for mid, name, s in songs:
        base = 0x4000 + f % 0x4000
        h, data = s.build(base)
        assert f + len(data) < (MUS_BANK2 + 1) * 0x4000
        rom[f:f + len(data)] = data
        t = fo(0x3A, MUSIC_TABLE) + 3 * mid
        rom[t:t + 3] = bytes([MUS_BANK2, h & 0xFF, h >> 8])
        log.append('%s -> music $%02X (%02X:%04X, %d bytes)' % (name, mid, MUS_BANK2, h, len(data)))
        f += len(data) + 1
    silph = [hdr_index('SilphCo1F')] + [mapdb_jp.header(rom, 26, m) for m in range(26, 37)]
    for h in silph:
        assert rom[h + 6] == MUS_OLD, (hex(h), rom[h + 6])
        rom[h + 6] = MUS_SILPH
    h = hdr_index('PowerPlant')
    assert rom[h + 6] == MUS_OLD
    rom[h + 6] = MUS_PLANT
    log.append('Silph Co. 1F-11F + elevator: music $%02X; Power Plant: music $%02X' % (MUS_SILPH, MUS_PLANT))


def apply(rom, log):
    scripts_maps(rom, log)
    music(rom, log)


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
