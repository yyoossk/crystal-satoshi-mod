#!/usr/bin/env python3
"""Phase 141 part: the Victory Road Gate's guards and the map name sign (Tyo's report on Ver.1.4.10).
 (1) South guard (8,11) (phase 139: the way to Route 26 shut until Johto is reached): the player was stopped facing
     down, his back to the guard.  He now turns left to the guard first.
 (2) North guard (11,2) (phase 139: Red's Boulder Badge check): with the badge the player walked through without a word.
     In Red the guard speaks on the first pass with the badge too (「おお！ グレーバッジ！ とおって よし！」) and then
     never again.  Now the same: with the badge his line, then the map's scene 2 (scene 2 has only the south guard's
     coord event, so the north one is done for good; scenes 0 / 1 as before, phase 31 / old saves).
 (3) The map name sign (「２３ばんどうろ」) and a script's text box: the text box's ReanchorBGMap hides the window
     and fills the window's tilemap, but the sign's timer was not stopped (Route 23's first guard: a scene script),
     so after the script the window came back for the rest of the sign's time with the reanchor's leftovers (a
     broken strip at the bottom).  Now the sign's step sees that hWY was changed under it and puts the sign away.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from evedit import MapEvents

BANK = 0x72
GYES = 0x50CC                       # Red's Route 22 gate line with the badge (phase 31)
ENGINE_BOULDER = 0x23
UP, LEFT = 1, 2
SIGN_SHOWN, SIGN_GONE = 0x40B3, 0x40BC  # PlaceMapNameSign's .already_initialized / .disappear (the kit's farcall)


class Free:
    def __init__(s, rom, bank, margin=4):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
        s.end = (bank + 1) * 0x4000
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        assert s.o + len(data) <= s.end, (hex(s.bank), len(data))
        a = s.addr(); s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


def apply(rom, log):
    gate = MapEvents(rom, 'VictoryRoadGate')
    assert gate.sb == BANK
    # phase 139: scenes 0 / 1 x (row 3 x 8..11 north, (10,11) south)
    assert len(gate.coords) == 10 and [c[:3] for c in gate.coords[4:5]] == [(0, 11, 10)], gate.coords
    cn = gate.coords[0][3][2]; cs = gate.coords[4][3][2]
    o = fo(BANK, cn)
    # cn: readfacing (1C 09) ; ifnotequal UP, nop (07 01 lo hi) ; checkflag BOULDER (34 23 00) ; iftrue nop (09 lo hi)
    assert rom[o:o + 4] == bytes([0x1C, 0x09, 0x07, UP]) and rom[o + 6:o + 9] == bytes([0x34, ENGINE_BOULDER, 0x00]) \
        and rom[o + 9] == 0x09, rom[o:o + 12].hex()
    nop = rom[o + 4] | rom[o + 5] << 8
    o2 = fo(BANK, cs)
    assert rom[o2:o2 + 2] == bytes([0x1C, 0x09]), rom[o2:o2 + 16].hex()

    f = Free(rom, BANK)
    a = Asm(f.addr()); a.bank = BANK
    # north, with the badge: the guard's line once, then scene 2
    a.label('cn_y'); a.opentext(); a.writetext(GYES); a.waitbutton(); a.closetext(); a.setscene(2); a.end()
    # south: face the guard first, then phase 139's script
    # (phase 139's cs: readfacing ; ifnotequal DOWN, nop ; checkevent $34C ; iftrue nop ; turnobject 1, RIGHT ...)
    assert rom[o2 + 2] == 0x07 and rom[o2 + 6] == 0x31 and rom[o2 + 9] == 0x09 and rom[o2 + 12:o2 + 15] == bytes([0x75, 1, 3])
    a.label('cs2'); a.raw(bytes(rom[o2:o2 + 12])); a.turnobject(0, LEFT); a.sjump(cs + 12)
    blob = a.done(); base = f.put(blob); assert base == a.base
    cn_y, cs2 = a.labels['cn_y'], a.labels['cs2']
    rom[o + 10] = cn_y & 0xFF; rom[o + 11] = cn_y >> 8                # iftrue nop -> iftrue cn_y

    # events: the south coord event -> cs2; scene 2 (north passed): the south one only
    gate.coords = [(sc, y, x, ('far', BANK, cs2) if r[2] == cs else r) for sc, y, x, r in gate.coords]
    gate.coords.append((2, 11, 10, ('far', BANK, cs2)))
    while len(gate.scenes) < 3: gate.scenes.append(gate.scenes[-1])
    a2 = Asm(f.addr()); a2.bank = BANK
    gate.write(a2, None)
    blob = a2.done(); base = f.put(blob); assert base == a2.base
    gate.install(a2)

    # (3) the map name sign: a text box during the sign (ReanchorBGMap hides the window, $90 to hWY, and uses the
    #     window's tilemap) left it with the sign's timer still running: after the script the window came back ($70)
    #     showing what the reanchor left there.  PlaceMapNameSign's "already shown" step (2E:40B3) now goes to a few
    #     bytes in bank 2E: right after the sign was drawn (timer 58) or while hWY is still $70, as before; if hWY was
    #     changed meanwhile (a text box came up), the timer is stopped and the sign put away (2E:40BC).
    o = fo(0x2E, SIGN_SHOWN)
    assert rom[o:o + 9] == bytes([0x3E, 0x80, 0x3E, 0x70, 0xE0, 0x4A, 0xE0, 0xD2, 0xC9]), rom[o:o + 9].hex()
    assert rom[fo(0x2E, SIGN_GONE):fo(0x2E, SIGN_GONE) + 7] == bytes([0x3E, 0x9C, 0x21, 0x00, 0x40, 0xCF, 0xC9])
    s = bank_free_tail(rom, 0x2E)[0] + 4
    n = 0x4000 + s % 0x4000
    body = bytes([0xFA, 0xDA, 0xC2, 0xFE, 58, 0x28, 0x0B,          # ld a, [wLandmarkSignTimer] ; cp 58 ; jr z, .set
                  0xF0, 0xD2, 0xFE, 0x70, 0x28, 0x05,             # ldh a, [hWY] ; cp $70 ; jr z, .set
                  0xAF, 0xEA, 0xDA, 0xC2,                         # xor a ; ld [wLandmarkSignTimer], a
                  0xC3, SIGN_GONE & 0xFF, SIGN_GONE >> 8,         # jp .disappear
                  0x3E, 0x70, 0xE0, 0x4A, 0xE0, 0xD2, 0xC9])      # .set: ld a, $70 ; ldh [rWY], a ; ldh [hWY], a ; ret
    # fix the jr offsets: .set is at index 20
    body = bytearray(body); body[6] = 20 - 7; body[12] = 20 - 13; body = bytes(body)
    assert rom[s:s + len(body)] == bytes(len(body))
    rom[s:s + len(body)] = body
    rom[o:o + 9] = bytes([0xC3, n & 0xFF, n >> 8]) + bytes(6)
    log.append('VictoryRoadGate: south guard faced (%02X:%04X), north first pass with the badge: Red\'s line then scene 2 '
               '(%02X:%04X; events %02X:%04X); map name sign put away when a text box came up during it (2E:40B3 -> 2E:%04X)'
               % (BANK, cs2, BANK, cn_y, BANK, a2.labels['events'], n))


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
