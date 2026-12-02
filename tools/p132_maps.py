"""Phase 132 part (maps):
 (a) S.S. Anne kitchen: the head chef (bottom right) stopped at 「きょうの メイン ディッシュは」.  The port kept only
     Red's first text (and turned its <PROMPT> into <DONE>).  As in Red: the main-course text, then one of the three
     dishes at random (Red: 1/2 したびらめの ムニエル, 1/4 さんまの しおやき, 1/4 ぎゅう フィレの ステーキ), texts from JP Red.
 (b) Route 11 / 12 / 15 / 16 / 18 gates, 2F: the stairs tile (bottom-right corner, phase 35 / 36) had the collision of a
     door mat facing down ($70, phase 25's warp_override: a warp on the map's bottom row), so the player warped only when
     pushing down against the wall below the stairs.  Now Crystal's staircase ($7A): the player warps on stepping onto
     it, as in Red.  (Gate tileset 47, blocks $94 / $9B, used only there.)
 (c) Route 11 / Route 12: Crystal loads the roof palette by map group (Route 11 = Vermilion's group, orange; Route 12 =
     Lavender's, purple), so the Route 11 gate building (at the border) changed color when crossing.  Now Route 11 uses
     Route 12's roof palette in its east half (x >= 30) and Vermilion's in the west half; no building is in view when
     crossing x = 29/30, where coord events reload the roof palette.
"""
from lib import *
from portlib import Space
import evedit
from evedit import MapEvents

FREE_BANK = 0x8E


def w16(v): return bytes([v & 0xFF, v >> 8])


class Free:
    def __init__(s, rom, bank, margin=2):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
        s.end = (bank + 1) * 0x4000
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        assert s.o + len(data) <= s.end, (hex(s.bank), len(data))
        a = s.addr(); s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


RED = '/home/claude/w/aka/Pocket Monsters - Aka (Japan) (SGB Enhanced).gb'
RED_CHEF = 0x6261E                 # JP Red: "{00}おっほん！ ... メイン ディッシュは<PROMPT>" + the three dishes
KITCHEN = (26, 46)
CHEF_SCRIPT = (0x61, 0x46A7)       # jumptextfaceplayer 4799 (the truncated text)


def red_texts():
    import os
    p = RED if os.path.exists(RED) else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'aka',
                                                         'Pocket Monsters - Aka (Japan) (SGB Enhanced).gb')
    r = open(p, 'rb').read(); o = RED_CHEF; out = []
    for k in range(4):
        assert r[o] == 0x00
        e = o + 1
        while r[e] not in (0x57, 0x58): e += 1
        out.append(bytes(r[o:e + 1])); o = e + 1
    assert out[0].endswith(b'\x58') and all(t.endswith(b'\x57') for t in out[1:])
    return out


def chef(rom, log):
    main, d1, d2, d3 = red_texts()
    b, a = CHEF_SCRIPT
    assert rom[fo(b, a):fo(b, a) + 3] == bytes([0x51, 0x99, 0x47]), rom[fo(b, a):fo(b, a) + 3].hex(' ')
    f = Free(rom, FREE_BANK)
    t0 = f.put(main); t1 = f.put(d1); t2 = f.put(d2); t3 = f.put(d3)
    base = f.addr()
    # faceplayer / opentext / text / random 4 / 0,1 -> d1, 2 -> d2, 3 -> d3 / waitbutton / closetext / end
    L = {}
    code = bytearray()
    def at(): return base + len(code)
    code += bytes([0x6A, 0x47, 0x4B, FREE_BANK]) + w16(t0) + bytes([0x17, 0x04])
    j1 = len(code); code += bytes([0x0B, 0x02, 0, 0])            # ifless 2 -> .d1
    j2 = len(code); code += bytes([0x06, 0x02, 0, 0])            # ifequal 2 -> .d2
    code += bytes([0x4B, FREE_BANK]) + w16(t3); j3 = len(code); code += bytes([0x03, 0, 0])
    L['d1'] = at(); code += bytes([0x4B, FREE_BANK]) + w16(t1); j4 = len(code); code += bytes([0x03, 0, 0])
    L['d2'] = at(); code += bytes([0x4B, FREE_BANK]) + w16(t2)
    L['fin'] = at(); code += bytes([0x53, 0x49, 0x90])
    code[j1 + 2:j1 + 4] = w16(L['d1']); code[j2 + 2:j2 + 4] = w16(L['d2'])
    code[j3 + 1:j3 + 3] = w16(L['fin']); code[j4 + 1:j4 + 3] = w16(L['fin'])
    assert f.put(bytes(code)) == base
    # the object's script: a farsjump stub in the map's script bank ($61)
    f61 = Free(rom, b)
    stub = f61.put(bytes([0x04, FREE_BANK]) + w16(base))
    G = US.get().groups(); h = G[KITCHEN[0] - 1] + 9 * (KITCHEN[1] - 1)
    at_ = attrs(rom, h); ev = parse_events(rom, at_['scbank'], at_['events'])
    n = 0
    for off, ob in ev['objs']:
        if (ob[9] | ob[10] << 8) == a: rom[off + 9:off + 11] = w16(stub); n += 1
    assert n == 1, n
    log.append('S.S. Anne kitchen chef: Red\'s main course + a random dish (%02X:%04X, stub %02X:%04X)'
               % (FREE_BANK, base, b, stub))


GATES_2F = [(26, 105), (26, 107), (26, 109), (26, 112), (26, 115)]   # Route 11 / 12 / 15 / 16 / 18 gates, 2F
COLL_STAIRCASE, COLL_CARPET_DOWN = 0x73, 0x70   # $73: immediate warp, no step-down on arrival ($7A steps down)


def gate_stairs(rom, log):
    import portmaps as PM
    TS = PM.Tilesets(rom, Space(rom)); G = US.get().groups(); done = set()
    for g, n in GATES_2F:
        h = G[g - 1] + 9 * (n - 1); a = attrs(rom, h); ts = rom[h + 1]
        assert ts == 47, (g, n, ts)
        bo = fo(a['blkbank'], a['blk']); w, hh = a['w'], a['h']
        blk = rom[bo + (hh - 1) * w + (w - 1)]                          # the bottom-right block holds the stairs
        co = TS.coll_off(ts) + 4 * blk + 3                               # its bottom-right tile
        if co in done: continue
        assert rom[co] == COLL_CARPET_DOWN, (g, n, hex(blk), hex(rom[co]))
        rom[co] = COLL_STAIRCASE; done.add(co)
        log.append('gate 2F stairs: tileset %d block %02X -> staircase ($73)' % (ts, blk))


ROUTE11 = (12, 2)
SPLIT_X = 30                       # Route 11: x >= 30 -> Route 12's roof palette (group 18)
GROUP_VERMILION, GROUP_LAVENDER = 12, 18
ROOF_LOADER = (0x02, 0x7206)       # LoadRoofPalette (ld a, [wEnvironment] ... RoofPals + 8 * group)
ROOF_GROUP_READ = (0x02, 0x7210)   # ld a, [wMapGroup] in it
W_MAP_GROUP, W_MAP_NUMBER, W_XCOORD = 0xDC7B, 0xDC7C, 0xDC7E
W_BGPALS1_ROOF, W_BGPALS2_ROOF = 0xD032, 0xD0B2      # WRAM bank 5: palette 6 (roof), color 1
H_CGB_PAL_UPDATE = 0xE5


def roofs(rom, log):
    p = fo(*ROOF_GROUP_READ)
    assert rom[p:p + 3] == bytes([0xFA]) + w16(W_MAP_GROUP), rom[p:p + 3].hex(' ')
    assert rom[fo(*ROOF_LOADER):fo(*ROOF_LOADER) + 3] == bytes([0xFA, 0xCB, 0xD1])
    f2 = Free(rom, 0x02, margin=0)
    rg = f2.put(bytes([0xFA]) + w16(W_MAP_GROUP) + bytes([0xFE, ROUTE11[0], 0xC0,          # not Route 11's group: as is
                       0xFA]) + w16(W_MAP_NUMBER) + bytes([0xFE, ROUTE11[1], 0x3E, GROUP_VERMILION, 0xC0,
                       0xFA]) + w16(W_XCOORD) + bytes([0xFE, SPLIT_X, 0x3E, GROUP_VERMILION, 0xD8,
                       0x3E, GROUP_LAVENDER, 0xC9]))
    rom[p:p + 3] = bytes([0xCD]) + w16(rg)
    # coord-event routine: reload the roof palette; if it changed, copy it to the live palettes
    f = Free(rom, FREE_BANK)
    lb, la = ROOF_LOADER
    code = bytes([
        0xF0, 0x70, 0xF5, 0x3E, 0x05, 0xE0, 0x70,                          # ldh a,[rSVBK] / push af / bank 5
        0x21]) + w16(W_BGPALS1_ROOF) + bytes([0x2A, 0x47, 0x2A, 0x4F, 0x2A, 0x57, 0x5E,   # bcde = old colors
        0xF1, 0xE0, 0x70,                                                  # pop af / restore
        0xC5, 0xD5, 0x3E, lb, 0x21]) + w16(la) + bytes([0xCF, 0xD1, 0xC1,  # farcall the loader
        0xF0, 0x70, 0xF5, 0x3E, 0x05, 0xE0, 0x70,
        0x21]) + w16(W_BGPALS1_ROOF) + bytes([0x2A, 0xB8, 0x20, 0x0C, 0x2A, 0xB9, 0x20, 0x08, 0x2A, 0xBA, 0x20, 0x04,
        0x7E, 0xBB, 0x28, 0x10,                                            # same -> .done
        0x21]) + w16(W_BGPALS1_ROOF) + bytes([0x11]) + w16(W_BGPALS2_ROOF) + bytes([0x06, 0x04,
        0x2A, 0x12, 0x13, 0x05, 0x20, 0xFA,                                # copy 4 bytes
        0x3E, 0x01, 0xE0, H_CGB_PAL_UPDATE,
        0xF1, 0xE0, 0x70, 0xC9])                                           # .done: restore bank
    rc = f.put(code)
    # Route 11: coord events on x = 29 and 30 (every walkable row), scene $FF = any
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'play'))
    from bot import grid_of, WALK
    h = hdr_index('Route11'); g_ = grid_of(rom, h)
    me = MapEvents(rom, 'Route11')
    assert not me.coords
    rows = [y for y in range(len(g_)) if g_[y][SPLIT_X - 1] in WALK and g_[y][SPLIT_X] in WALK]
    assert rows, rows
    sb = me.sb
    sp = Space(rom); fo_, n_ = bank_free_tail(rom, sb); sp.set_area(sb, fo_ + 2, sb * 0x4000 + 0x4000)
    a = Asm(sp.here(sb)); a.bank = sb
    a.label('roof'); a.db(0x0E, FREE_BANK); a.dw(rc); a.end()                 # callasm / end
    for y in rows:
        for x in (SPLIT_X - 1, SPLIT_X): me.coords.append((0xFF, y, x, 'roof'))
    me.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(sb, blob) == base
    me.install(a)
    log.append('Route 11 roof palette: x >= %d -> group %d (RG 02:%04X), coord events on rows %s -> %02X:%04X'
               % (SPLIT_X, GROUP_LAVENDER, rg, rows, FREE_BANK, rc))


def apply(rom, log):
    chef(rom, log)
    gate_stairs(rom, log)
    roofs(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
