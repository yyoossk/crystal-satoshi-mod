"""Phase 138 part: the Pokémon Tower as in Red / Pikachu.
 * 7F: Jessie and James (phase 11: standing at (10,8) / (11,8), only fighting when talked to) now come down to the player
   when he reaches (10,12) or (11,12), as in Pikachu (Jessie 3 / 4 steps, James 4 / 3 steps by the side he came up),
   with their encounter music, then phase 11's battle script (hides them, sets 0x5E1 = Mr. Fuji rescued).
   Mr. Fuji: until they are beaten talking to him starts their battle; afterwards he warps the player home as before and
   gets a hide flag of his own, set before the warp, so he is no longer in the tower (his house shows him from 0x5E1).
 * 5F: Red's hidden Elixer at (4,12) (new flag).  The purified zone (phase 11: text and HealParty only, nothing seen
   or heard) now heals with the healing jingle and a fade to white and back, then the text (Red fades to white);
   the ring of coord events that re-arms it is cut to the 8 tiles one can leave the zone to (room for the hidden item).
"""
from lib import *
from portlib import parse_events

SB = 0x7B
T5F, T7F = (26, 18), (26, 20)
EV_JJ = 0x5E1                         # phase 11: Jessie & James beaten (= Mr. Fuji rescued, phases 35 / 39 / 42)
EV_ZONE = 0x5E2                       # phase 11: in the purified zone
EV_FUJI_GONE = 0xAEF                  # new: Mr. Fuji left the tower
EV_ELIXER = 0xAF0                     # new: 5F hidden Elixer
ELIXER = 0x41
MUS_ROCKET, MUS_HEAL = 0x39, 0x0D
SP_HEAL, SP_FADE_OUT_WHITE, SP_FADE_IN_WHITE, SP_RESTART_MUSIC = 27, 0x2E, 0x31, 0x3D
JJ, FUJI_OLD = 0x7CB9, 0x7CAC          # phase 11's scripts (bank 7B)
ZONE_TEXT = 0x7954
JESSIE, JAMES = 2, 3                  # object ids (1 = the follower)
DOWN, UP, LEFT, RIGHT = 0, 1, 2, 3
STEP_DOWN, END = 0x0C, 0x47


def map_attr(rom, gm):
    from build_phase17 import US
    G = US.get().groups()
    hd = G[gm[0] - 1] + 9 * (gm[1] - 1)
    at = fo(rom[hd], rom[hd + 3] | rom[hd + 4] << 8)
    assert rom[at + 6] == SB
    return at


def apply(rom, log):
    f, n = bank_free_tail(rom, SB); f += 4
    a = Asm(0x4000 + f % 0x4000)

    # ---------------- 7F
    at7 = map_attr(rom, T7F)
    ev_a = rom[at7 + 9] | rom[at7 + 10] << 8
    ev = parse_events(rom, SB, ev_a)
    assert ev['coords'] == [] and ev['bgs'] == [] and len(ev['objs']) == 3
    objs = [bytearray(o) for _, o in ev['objs']]
    assert objs[0][0] == 0x75 and objs[1][0] == 0x76 and objs[2][0] == 0x2F
    assert (objs[2][9] | objs[2][10] << 8) == FUJI_OLD and objs[2][11:13] == b'\xff\xff'
    assert rom[fo(SB, JJ):fo(SB, JJ) + 4] == bytes([0x47, 0x4C, rom[fo(SB, JJ) + 2], rom[fo(SB, JJ) + 3]])
    for lab, jess, jam, jface, mface in (('cL', 'm3', 'm4', DOWN, LEFT),      # player at x=10: Jessie above, James right
                                         ('cR', 'm4', 'm3', RIGHT, DOWN)):     # player at x=11: Jessie left, James above
        a.label(lab)
        a.checkevent(EV_JJ); a.iftrue('ce')
        a.playmusic(MUS_ROCKET); a.turnobject(0, UP)
        a.applymovement(JESSIE, jess); a.applymovement(JAMES, jam)
        a.turnobject(JESSIE, jface); a.turnobject(JAMES, mface)
        if lab == 'cR': a.turnobject(0, LEFT)
        else: a.turnobject(0, UP)
        a.sjump(JJ)
    a.label('ce'); a.end()
    a.label('m4'); a.db(STEP_DOWN)
    a.label('m3'); a.db(STEP_DOWN, STEP_DOWN, STEP_DOWN, END)
    a.label('fuji')
    a.checkevent(EV_JJ); a.iffalse(JJ)
    a.setevent(EV_FUJI_GONE); a.sjump(FUJI_OLD)
    a.label('ev7')
    raw = bytes(rom[ev['start']:ev['end']])
    nw = len(ev['warps']); cpos = 2 + 1 + 5 * nw
    assert raw[cpos] == 0 and raw[cpos + 1] == 0 and raw[cpos + 2] == 3
    a.raw(raw[:cpos]); a.db(2)
    for (x, y, lab) in ((10, 12, 'cL'), (11, 12, 'cR')):
        a.db(0xFF, y, x, 0); a.dw(lab); a.db(0, 0)
    a.db(0, 3)
    for o in objs[:2]: a.raw(bytes(o))
    a.raw(bytes(objs[2][:9])); a.dw('fuji'); a.dw(EV_FUJI_GONE)

    # ---------------- 5F: the purified zone script
    zo = fo(SB, 0x7846)
    assert rom[zo:zo + 23] == bytes.fromhex('31e20509587833e205474c547953490f1b009032e20590'), rom[zo:zo + 23].hex()
    a.label('zone')
    a.checkevent(EV_ZONE); a.iftrue('ze'); a.setevent(EV_ZONE)
    a.special(SP_HEAL); a.playmusic(MUS_HEAL)
    a.special(SP_FADE_OUT_WHITE); a.pause(16); a.special(SP_FADE_IN_WHITE)
    a.pause(90); a.special(SP_RESTART_MUSIC)
    a.opentext(); a.writetext(ZONE_TEXT); a.waitbutton(); a.closetext()
    a.label('ze'); a.end()
    code = a.done()
    assert len(code) + 4 < n, (len(code), n)
    rom[f:f + len(code)] = code
    e7 = a.labels['ev7']; rom[at7 + 9] = e7 & 0xFF; rom[at7 + 10] = e7 >> 8
    log.append('Pokémon Tower 7F: Jessie & James come down at (10,12) / (11,12), Mr. Fuji hides with %X once he is talked to '
               '(events %02X:%04X)' % (EV_FUJI_GONE, SB, e7))

    # ---------------- 5F events, in place: ring of 8 re-arm tiles, the hidden Elixer
    at5 = map_attr(rom, T5F)
    ev5_a = rom[at5 + 9] | rom[at5 + 10] << 8
    ev5 = parse_events(rom, SB, ev5_a)
    assert len(ev5['coords']) == 16 and ev5['bgs'] == []
    zone = a.labels['zone']
    out = bytearray(rom[ev5['start']:ev5['start'] + 2 + 1 + 5 * len(ev5['warps'])])
    coords = [(x, y, zone) for (x, y) in ((10, 8), (11, 8), (10, 9), (11, 9))] + \
             [(x, y, 0x7859) for (x, y) in ((10, 7), (11, 7), (9, 8), (9, 9), (12, 8), (12, 9), (10, 10), (11, 10))]
    out.append(len(coords))
    for x, y, p in coords:
        out += bytes([0xFF, y, x, 0, p & 0xFF, p >> 8, 0, 0])
    out.append(1)
    bg_at = len(out); out += bytes([12, 4, 7, 0, 0])               # y, x, BGEVENT_ITEM, data pointer (below)
    objs5 = rom[ev5['objs'][0][0] - 1:ev5['end']]
    assert objs5[0] == len(ev5['objs'])
    out += objs5
    dpos = len(out); out += bytes([EV_ELIXER & 0xFF, EV_ELIXER >> 8, ELIXER])
    assert len(out) <= ev5['end'] - ev5['start'], (len(out), ev5['end'] - ev5['start'])
    d = ev5_a + dpos
    out[bg_at + 3] = d & 0xFF; out[bg_at + 4] = d >> 8
    st = ev5['start']
    rom[st:ev5['end']] = bytes(out) + bytes(ev5['end'] - st - len(out))
    assert st == fo(SB, ev5_a)
    log.append('Pokémon Tower 5F: purified zone heals with the jingle and a white fade (%02X:%04X); hidden Elixer at (4,12) '
               '(flag %X); re-arm ring of 8 tiles' % (SB, zone, EV_ELIXER))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
