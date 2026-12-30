"""Phase 146 part: Kanto after reaching Johto (report 2026-12-30; phase 145 put back the Silver Wing old man and Blaine's rematch).
 (a) Crystal's Kanto people who give things, whose maps the MOD no longer uses (Red's maps instead), stand in Red's
     maps once Ash has reached Johto ($34C; hidden before by flag A45, set / cleared by each map's objects callback, which then
     goes on to the map's own one): Silph Co. 1F officer (Up-Grade), Pewter Pokémon Center trade 4, Route 14 trade 5,
     the Power Plant's trade 6 (in the Route 10 Pokémon Center), Vermilion's HP Up man, the Cleanse Tag granny (Route 5
     Day-Care), the Nugget man (Route 2 trade house), the TM03 Curse girl (Celadon Mansion roof house).  Their own
     Crystal scripts (far jumps).  Maps whose script bank is full (Silph 1F, both Pokémon Centers, Vermilion, the
     Day-Care, the trade house) get their map scripts and events in bank 8F; their old scripts are reached by far jumps
     (objects, signs, coord events, callbacks).
 (b) Fan Club: after Johto the chairman tells Crystal's Rapidash talk and gives the Rare Candy (a new first line)."""
from lib import fo, bank_free_tail, Asm
from portlib import parse_events, attrs
from jpchar import encode
import mapdb_jp as MJ

EV_REACHED_JOHTO = 0x34C
HIDE_FLAG = 0xA45                       # $DA01 + (0xA45-0x800)/8 ... below $DA5B; unused (A40-A44: phases 135 / 144)
CB_OBJECTS = 2



def T(s): return encode('{00}' + s) + b'\x57'


def add_people(rom, mapid, people, log, name, rebank=None):
    """people: [(sprite, x, y, movement, radius, pal|type, (bank, script))], shown once Ash has reached Johto
    (hide flag HIDE_FLAG set / cleared by the map's objects callback; one flag for every map, as each map's callback
    sets it again before its objects are loaded).  Each one far-jumps to Crystal's own script."""
    at = attrs(rom, MJ.header(rom, *mapid)); sb = at['scbank']
    ev = parse_events(rom, sb, at['events'])
    so = fo(sb, at['scripts'])
    ns = rom[so]; co = so + 1 + 4 * ns; nc = rom[co]
    cbs = [(rom[co + 1 + 3 * i], rom[co + 2 + 3 * i] | rom[co + 3 + 3 * i] << 8) for i in range(nc)]
    old_obj_cb = [p for t, p in cbs if t == CB_OBJECTS]
    oid = len(ev['objs']) + 1
    nb = rebank or sb
    if rebank:
        # the map's own script bank is full: its map scripts and events move to bank `rebank`; its objects (plain
        # scripts only), scenes and callbacks far-jump to their scripts in the old bank
        assert all(o[7] & 0x0F == 0 for _, o in ev['objs']), name
        assert all(b[2] <= 7 for _, b in ev['bgs']), name
    f = bank_free_tail(rom, nb)[0] + 16
    a = Asm(0x4000 + f % 0x4000); a.bank = nb
    if rebank:
        cbs_ = []
        for t, p in cbs:
            a.label('ocb%d' % t); a.farsjump(sb, p); cbs_.append((t, 'ocb%d' % t))
        for i, (_, o) in enumerate(ev['objs']):
            a.label('o%d' % i); a.farsjump(sb, o[9] | o[10] << 8)
        for i, (_, c) in enumerate(ev['coords']):
            a.label('c%d' % i); a.farsjump(sb, c[4] | c[5] << 8)
        for i in range(ns):
            q = so + 1 + 4 * i; a.label('s%d' % i); a.farsjump(sb, rom[q] | rom[q + 1] << 8)
        for i, (_, b) in enumerate(ev['bgs']):
            q = fo(sb, b[3] | b[4] << 8); a.label('b%d' % i)
            if b[2] <= 4: a.farsjump(sb, b[3] | b[4] << 8)                     # a script
            elif b[2] <= 6:                                                      # (flag, script)
                a.raw(bytes(rom[q:q + 2])); a.dw('bs%d' % i); a.label('bs%d' % i); a.farsjump(sb, rom[q + 2] | rom[q + 3] << 8)
            else: a.raw(bytes(rom[q:q + 3]))                                     # hidden item: item, flag
        old_obj_cb = ['ocb%d' % CB_OBJECTS] if any(t == CB_OBJECTS for t, _ in cbs) else []
        cbs = cbs_
    for i, p in enumerate(people):
        a.label('p%d' % i); a.farsjump(*p[6])
    a.label('cb'); a.checkevent(EV_REACHED_JOHTO); a.iftrue('cb_on')
    a.setevent(HIDE_FLAG); a.label('cb_go')
    if old_obj_cb: a.sjump(old_obj_cb[0])
    else: a.endcallback()
    a.label('cb_on'); a.clearevent(HIDE_FLAG); a.sjump('cb_go')
    a.label('mapscripts'); a.db(ns)
    for i in range(ns):
        q = so + 1 + 4 * i
        if rebank: a.dw('s%d' % i); a.raw(bytes(rom[q + 2:q + 4]))
        else: a.raw(bytes(rom[q:q + 4]))
    a.db(nc + (0 if old_obj_cb else 1))
    for t, p in cbs: a.db(t); a.dw('cb' if t == CB_OBJECTS else p)
    if not old_obj_cb: a.db(CB_OBJECTS); a.dw('cb')
    s, e = ev['start'], ev['end']; blk = bytes(rom[s:e]); oc = ev['obj_count_off'] - s
    assert blk[oc] + len(people) <= 16
    if rebank:
        objs = bytearray(blk[oc + 1:]); assert len(objs) == 13 * blk[oc]
        a.label('events'); a.raw(blk[:3]); w = blk[2]; a.raw(blk[3:3 + 5 * w])
        a.db(len(ev['coords']))
        for i, (_, c) in enumerate(ev['coords']): a.raw(c[:4]); a.dw('c%d' % i); a.raw(c[6:])
        a.db(len(ev['bgs']))
        for i, (_, b) in enumerate(ev['bgs']): a.raw(b[:3]); a.dw('b%d' % i)
        a.db(blk[oc] + len(people))
        for i in range(blk[oc]):
            a.raw(bytes(objs[13 * i:13 * i + 9])); a.dw('o%d' % i); a.raw(bytes(objs[13 * i + 11:13 * i + 13]))
    else:
        a.label('events'); a.raw(blk[:oc] + bytes([blk[oc] + len(people)]) + blk[oc + 1:])
    for i, (spr, x, y, mv, rad, pal, _) in enumerate(people):
        a.db(spr, y + 4, x + 4, mv, rad, 0xFF, 0xFF, pal, 0x00); a.dw('p%d' % i); a.dw(HIDE_FLAG)
    blob = a.done()
    assert f + len(blob) <= nb * 0x4000 + 0x4000, (name, hex(nb))
    rom[f:f + len(blob)] = blob
    ao = at['attr_off']
    if rebank:
        rom[ao + 6] = rebank
    m, ea = a.labels['mapscripts'], a.labels['events']
    rom[ao + 7] = m & 0xFF; rom[ao + 8] = m >> 8; rom[ao + 9] = ea & 0xFF; rom[ao + 10] = ea >> 8
    if rebank: name += ' [map scripts / events %02X -> %02X]' % (sb, nb)
    log.append('%s: %s (objects %d-%d, after Johto: $%03X / hide flag %03X; objects callback %02X:%04X%s)' % (
        name, ', '.join('(%d,%d) -> %02X:%04X' % (p[1], p[2], *p[6]) for p in people), oid, oid + len(people) - 1,
        EV_REACHED_JOHTO, HIDE_FLAG, nb, a.labels['cb'], ' -> %04X' % old_obj_cb[0] if old_obj_cb else ''))



# Crystal's people of Kanto whose maps this MOD no longer uses (Red's maps instead): put into Red's maps, their own
# Crystal scripts (still in the ROM, untouched; the trades 4-6 are used by nobody else).  (map, name, [people])
PEOPLE = [
    ((25, 10), "Silph Co. 1F (Red's): Crystal's officer, Up-Grade (EVENT_GOT_UP_GRADE 0DE)",
     [(0x43, 7, 11, 0x06, 0x00, 0x90, (0x16, 0x774A))]),
    ((14, 6), "Pewter Pokémon Center (Red's): Crystal's trade 4 (Chris: Haunter)",
     [(0x2D, 7, 2, 0x06, 0x00, 0x80, (0x26, 0x7E3C))]),
    ((17, 2), "Route 14 (Red's): Crystal's trade 5 (Kim: Chansey)",
     [(0x29, 14, 45, 0x06, 0x00, 0xA0, (0x28, 0x64A1))]),
    ((7, 8), "Route 10 Pokémon Center (Red's): Crystal's Power Plant trade 6 (Forest: Dugtrio)",
     [(0x48, 7, 2, 0x06, 0x00, 0x90, (0x1C, 0x6578))]),
    ((12, 3), "Vermilion City (Red's): Crystal's HP Up man for the 16 badges (EVENT 0E2)",
     [(0x2D, 14, 21, 0x06, 0x00, 0x80, (0x27, 0x6EC7))]),
    ((26, 150), "Route 5 Day-Care (Red's): Crystal's Cleanse Tag granny (EVENT 0DB)",
     [(0x30, 6, 4, 0x08, 0x00, 0xB0, (0x16, 0x7EDA))]),
    ((26, 82), "Route 2 trade house (Red's): Crystal's Nugget man (EVENT 0C8)",
     [(0x3A, 6, 4, 0x08, 0x00, 0x90, (0x1E, 0x727E))]),
    ((26, 137), "Celadon Mansion roof house (Red's): Crystal's TM03 Curse girl (EVENT 0DA)",
     [(0x4B, 6, 2, 0x08, 0x00, 0xA0, (0x1A, 0x6BBA))]),
]

REBANK = 0x8F                           # (12K free)

# the Fan Club chairman (phase 25: Red's story and the Bike Voucher; afterwards Red's line again): after Johto,
# Crystal's Rapidash talk and the Rare Candy (Crystal's 1D:59BA, EVENT D3 / D4), with a new first line
FANCLUB = (0x65, 0x654C)                # faceplayer ; opentext ; checkevent 341 ; iftrue again (657D)
FAN_CRYSTAL = 0x1D
FAN_INTRO = ('おお　<PLAYER>くん！<LINE>ひさしぶり　じゃのう！<PARA>3ねん　たっても<LINE>わしの　<POKEMON>あいは<CONT>'
             'かわっとらんぞ！<PARA>きみは　また　わしの<LINE><POKEMON>　じまんを<CONT>ききに　きたの　かね？')


def fanclub(rom, log):
    o = fo(*FANCLUB); assert rom[o:o + 6] == bytes([0x6A, 0x47, 0x31, 0x41, 0x03, 0x09]), rom[o:o + 8].hex()
    again = rom[o + 6] | rom[o + 7] << 8
    c = fo(FAN_CRYSTAL, 0x59BA)
    assert rom[c:c + 18] == bytes.fromhex('6a4731d40009e65931d30009d3594c525a4e'), rom[c:c + 18].hex()
    f = bank_free_tail(rom, FANCLUB[0])[0] + 16
    a = Asm(0x4000 + f % 0x4000); a.bank = FANCLUB[0]
    a.label('s'); a.checkevent(EV_REACHED_JOHTO); a.iftrue('j'); a.sjump(again)
    a.label('j'); a.checkevent(0xD4); a.iftrue('c'); a.checkevent(0xD3); a.iftrue('c')
    a.writetext('t'); a.farsjump(FAN_CRYSTAL, 0x59CB)          # yesorno ; ... Crystal's own
    a.label('c'); a.farsjump(FAN_CRYSTAL, 0x59BC)
    a.label('t'); a.raw(encode('{00}' + FAN_INTRO) + b'\x57')
    blob = a.done(); assert f + len(blob) <= FANCLUB[0] * 0x4000 + 0x4000
    rom[f:f + len(blob)] = blob
    st = a.labels['s']; rom[o + 6] = st & 0xFF; rom[o + 7] = st >> 8
    log.append('Pokémon Fan Club: after Johto the chairman tells Crystal\'s Rapidash talk, Rare Candy (%02X:%04X -> 1D:59BC)'
               % (FANCLUB[0], st))


def apply(rom, log):
    for m, name, people in PEOPLE:
        sb = attrs(rom, MJ.header(rom, *m))['scbank']
        add_people(rom, m, people, log, name, rebank=REBANK if bank_free_tail(rom, sb)[1] < 400 else None)
    fanclub(rom, log)
