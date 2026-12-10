"""Phase 140 part: the house on Route 19's beach, just south of Fuchsia City, could not be entered.
Route 19's blocks are the Pikachu version's (phase 36: the Pikachu full-color hack), with its Summer Beach House
(Yellow: SUMMER_BEACH_HOUSE, warp (5,9)), but the map had no door there (Red's events: no warps).
 * The door: block (2,4) -> 0x82 (the same picture, its bottom-right tile a door, as Fuchsia's houses), warp (5,9).
 * The house: Crystal's Vermilion fishing house (12:04, no door leads there any more) becomes the beach house:
   the Pikachu version's surfin' dude (no surfing Pikachu: 「ラーメン　やきソバ　いかがですかー？」) and its poster
   「うみの　いえ　ポケモン　だいかんげい！」 (on the photo's place); its map name and music are Route 19's.
   (Yellow's Pikachu there is left out: the MOD draws the Pokémon sprite $8E as a person.)
 * Route 19's carpet at (13,0) into Crystal's Route 19 gate (phase 36, before Fuchsia City became Red's in phase 38;
   the gate's doors lead to warps Fuchsia no longer has): Red's fence block again, no warp (the path goes on north
   into Fuchsia City as in Red).
"""
from lib import *

ROUTE19, HOUSE = (6, 5), (12, 4)
DOOR_BLOCK, DOOR_AT = 0x82, (2, 4)            # tileset 40: block 0x02 with a door (0x7A) at the bottom right
GATE_BLOCK, GATE_AT = (0xA4, 0x1B), (6, 0)    # Route 19 (13,0): carpet -> Red's block
BANK = 0x94
SPRITE_FISHING_GURU = 0x3B
# the Pikachu version's texts (Pikachu full-color hack's ROM, pkfc.gbc 3C:6283 / 3C:636B)
T_DUDE = bytes.fromhex('00a5e3a0ab7fd4b78e194fb2b62633bdb6e3e657')     # ラーメン　やきソバ<LINE>いかがですかー？
T_POSTER = bytes.fromhex('00b3d0c97fb2b44f547f30b2b6de29b2e757')        # うみの　いえ<LINE><POKE>　だいかんげい！


def hdr_of(rom, gm):
    from build_phase17 import US
    G = US.get().groups()
    return G[gm[0] - 1] + 9 * (gm[1] - 1)


def apply(rom, log):
    h19, hh = hdr_of(rom, ROUTE19), hdr_of(rom, HOUSE)
    a19, ah = attrs(rom, h19), attrs(rom, hh)
    assert rom[h19 + 1] == 40 and (a19['w'], a19['h']) == (10, 27)
    ev19 = parse_events(rom, a19['scbank'], a19['events'])
    evh = parse_events(rom, ah['scbank'], ah['events'])
    assert [w for _, w in evh['warps']] == [bytes([7, 2, 1, 12, 3]), bytes([7, 3, 1, 12, 3])]     # its door in Vermilion is gone
    # ---- Route 19: blocks
    blk = fo(a19['blkbank'], a19['blk'])
    def setb(at, old, new):
        o = blk + at[1] * a19['w'] + at[0]; assert rom[o] == old, (at, hex(rom[o])); rom[o] = new
    setb(DOOR_AT, 0x02, DOOR_BLOCK); setb(GATE_AT, *GATE_BLOCK)
    # ---- Route 19: events (warps: the gate carpet out, the beach house in; the rest as it is now)
    old_w = [w for _, w in ev19['warps']]
    assert old_w == [bytes([0, 13, 3, 6, 3])], [w.hex() for w in old_w]
    body = bytes(rom[ev19['start']:ev19['start'] + 2]) + bytes([1]) + bytes([9, 5, 1, *HOUSE]) + \
        bytes(rom[ev19['start'] + 3 + 5 * len(old_w):ev19['end']])
    s = bank_free_tail(rom, a19['scbank'])[0] + 2
    assert s + len(body) <= (a19['scbank'] + 1) * 0x4000
    rom[s:s + len(body)] = body
    e19 = 0x4000 + s % 0x4000
    o = a19['attr_off']; rom[o + 9] = e19 & 0xFF; rom[o + 10] = e19 >> 8
    # ---- the house: scripts, events, texts in BANK
    a = Asm(0x4000 + (bank_free_tail(rom, BANK)[0] + 2) % 0x4000)
    a.label('ms'); a.db(0, 0)
    a.label('ev'); a.db(0, 0)
    a.db(2); a.raw(bytes([7, 2, 1, *ROUTE19]) + bytes([7, 3, 1, *ROUTE19]))
    a.db(0)
    a.db(1); a.db(0, 3, 0); a.dw('poster')                                   # the picture on the wall (3,0)
    a.db(1)
    a.db(SPRITE_FISHING_GURU, 4 + 4, 2 + 4, 0x06, 0x00, 0xFF, 0xFF, 0xA0, 0x00); a.dw('dude'); a.dw(0xFFFF)   # PAL_NPC_GREEN
    a.label('dude'); a.jumptextfaceplayer('t_dude')
    a.label('poster'); a.jumptext('t_poster')
    a.label('t_dude'); a.raw(T_DUDE)
    a.label('t_poster'); a.raw(T_POSTER)
    blob = a.done(); s = fo(BANK, a.base)
    assert s + len(blob) <= (BANK + 1) * 0x4000 and not any(rom[s:s + len(blob)])
    rom[s:s + len(blob)] = blob
    o = ah['attr_off']
    rom[o + 6] = BANK
    rom[o + 7] = a.labels['ms'] & 0xFF; rom[o + 8] = a.labels['ms'] >> 8
    rom[o + 9] = a.labels['ev'] & 0xFF; rom[o + 10] = a.labels['ev'] >> 8
    rom[hh + 5] = rom[h19 + 5]; rom[hh + 6] = rom[h19 + 6]                    # map name, music: Route 19's
    log.append("Route 19's beach house: door (5,9) (block 0x82), warp -> 12:04 (Crystal's Vermilion fishing house: "
               "the Pikachu version's surfin' dude and poster; events %02X:%04X); Route 19 events %02X:%04X, "
               "the old gate carpet (13,0) gone" % (BANK, a.labels['ev'], a19['scbank'], e19))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
