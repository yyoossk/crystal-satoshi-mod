#!/usr/bin/env python3
"""Phase 139 part: the Victory Road Gate (Crystal's, between Routes 22 / 23 / 26 / 28).
 Its only check was the guard's coord event (10,11) between the Route 22 door and the south exit (Route 26): the
 Boulder Badge (phase 31, Red's Route 22 gate) let the player walk down Routes 26 / 27 into Johto (and with Surf to
 New Bark Town) before the Kanto Hall of Fame, while the way north to Route 23 was not checked at all.
 * North (rows to Route 23): Red's check - a new guard at (11,2); stepping onto row 3 going up without the Boulder
   Badge: Red's lines and one step back down; talking to him: Red's lines (with / without the badge).
 * South (to Route 26, (10,11)): until the player has reached Johto by the ship (EV_ARRIVED $34C) the guard stops
   him: 「ここから さきは ジョウトちほうへ つづく みちだ！」 (after the Kanto Hall of Fame: go by the ship from Vermilion
   to New Bark Town).  Once $34C is set, nothing (as before).  (The west way to Route 28 is still blocked by Crystal's
   own man at (7,5) until Mt. Silver is opened.)
 * The coord events are there for scene 0 and 1 (phase 31 set scene 1 after the first pass; old saves).
 The gate's events are rebuilt in bank $72 (the scripts' bank; Red's texts 72:5093 / 72:50CC are used there).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from jpchar import encode
from evedit import MapEvents

BANK = 0x72
GNO, GYES = 0x5093, 0x50CC          # Red's Route 22 gate lines (phase 31)
ENGINE_BOULDER = 0x23
EV_ARRIVED, EV_KANTO_HOF = 0x34C, 0x34A
SPRITE_OFFICER = 0x43
DOWN, UP, RIGHT = 0, 1, 3
ST_LEFT = 8                         # SPRITEMOVEDATA_STANDING_LEFT


class Free:
    def __init__(s, rom, bank, margin=4):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
        s.end = (bank + 1) * 0x4000
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        assert s.o + len(data) <= s.end, (hex(s.bank), len(data))
        a = s.addr(); s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


def T(s): return b'\x00' + encode(s + '<DONE>')


TEXTS = {
    'tj1': 'ここから　さきは　ジョウトちほうへ<LINE>つづく　みちだ！<PARA>いまは　まだ<LINE>とおす　わけには　いかないな！',
    'tj2': 'ここから　さきは　ジョウトちほうへ<LINE>つづく　みちだ！<PARA>ジョウトへ　いくなら<LINE>クチバから　でている　ふねで<CONT>ワカバタウンへ　わたると　いい！',
    'tgate': 'ここは　チャンピオンロードの　ゲート！<LINE>つよい　トレーナーが　とおるんだ！',
}


def apply(rom, log):
    gate = MapEvents(rom, 'VictoryRoadGate')
    assert [c[:3] for c in gate.coords] == [(0, 11, 10)], gate.coords
    assert len(gate.objs) == 3 and gate.objs[0][0][0] == SPRITE_OFFICER
    f = Free(rom, BANK)
    a = Asm(f.addr()); a.bank = BANK
    readfacing = lambda: a.db(0x1C, 0x09)

    # ---- north: Red's Boulder Badge check (new guard, object 4)
    a.label('cn'); readfacing(); a.ifnotequal(UP, 'nop')
    a.checkflag(ENGINE_BOULDER); a.iftrue('nop')
    a.turnobject(4, DOWN); a.opentext(); a.writetext(GNO); a.waitbutton(); a.closetext()
    a.applymovement(0, 'mv_down'); a.end()
    a.label('tn'); a.faceplayer(); a.opentext(); a.checkflag(ENGINE_BOULDER); a.iftrue('tn_y')
    a.writetext(GNO); a.waitbutton(); a.closetext(); a.end()
    a.label('tn_y'); a.writetext(GYES); a.waitbutton(); a.closetext(); a.end()
    # ---- south (Route 26): not before the player has reached Johto by the ship
    a.label('cs'); readfacing(); a.ifnotequal(DOWN, 'nop')
    a.checkevent(EV_ARRIVED); a.iftrue('nop')
    a.turnobject(1, RIGHT); a.opentext(); a.scall('jt'); a.closetext()
    a.applymovement(0, 'mv_up'); a.end()
    a.label('jt'); a.checkevent(EV_KANTO_HOF); a.iftrue('jt2')
    a.writetext('tj1'); a.waitbutton(); a.end()
    a.label('jt2'); a.writetext('tj2'); a.waitbutton(); a.end()
    # ---- talking to the south guard (object 1)
    a.label('ts'); a.faceplayer(); a.opentext(); a.checkevent(EV_ARRIVED); a.iftrue('ts_y')
    a.scall('jt'); a.closetext(); a.end()
    a.label('ts_y'); a.writetext('tgate'); a.waitbutton(); a.closetext(); a.end()
    a.label('nop'); a.end()
    a.label('mv_up'); a.db(0x0D, 0x47)
    a.label('mv_down'); a.db(0x0C, 0x47)
    for k, t in TEXTS.items():
        a.label(k); a.raw(T(t))

    # ---- the events: guards and coord events (scenes 0 and 1)
    gate.objs[0][1] = 'ts'
    gate.add_object(SPRITE_OFFICER, 11, 2, ST_LEFT, 'tn')        # object 4: north (Red's check)
    coords = [(3, x, 'cn') for x in range(8, 12)] + [(11, 10, 'cs')]
    gate.coords = [(sc, y, x, l) for sc in (0, 1) for y, x, l in coords]
    gate.write(a, None)
    blob = a.done(); base = f.put(blob); assert base == a.base
    gate.install(a)
    log.append('VictoryRoadGate: north Boulder Badge check (guard (11,2)), south closed until $34C (guard (8,11)), '
               'events %X:%04X' % (BANK, a.labels['events']))


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
