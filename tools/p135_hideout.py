"""Phase 135 part: Rocket Hideout (phase 12's maps) as in Red.
 * the hidden items (Red: B1F PP Up (21, 15), B3F Nugget (27, 17), B4F Super Potion (25, 1)) were missing: bg events
   BGEVENT_ITEM added.  The events blocks grow, and bank 7A is full: phase 12's spinner scripts on B2F / B3F become
   4-byte farsjump stubs (the scripts and movements move to bank A0), and the space they leave holds B3F's events;
   B3F's old block holds B4F's, B4F's old block holds B1F's.
 * the spinner arrows slid the player as on ice (slide_step only): every tile now turns the player first
   (turn_head down / left / up / right, as Red's spin), here and in phase 112's Viridian Gym.
 * Giovanni (B4F) vanished at once after the battle: the screen fades to black and back (special FadeOutToBlack /
   ReloadSpritesNoPalettes ... pause / FadeInFromBlack, as phase 103's Jessie & James)."""
from lib import fo, bank_free_tail, hdr_index
from portlib import parse_events, attrs
import portmaps as PM

SB = 0x7A                       # phase 12's script bank
NB = 0xA0                       # new scripts / movements
EV = {'B1F': 0x4612, 'B2F': 0x4906, 'B3F': 0x4C5C, 'B4F': 0x4F84}       # events pointers (phase 12, map attributes)
ATTR_SCRIPTS = {'B1F': 0x460D, 'B2F': 0x4904, 'B3F': 0x4C5A, 'B4F': 0x4F7F}
HIDDEN = {'B1F': (21, 15, 'PP_UP', 0xA40), 'B3F': (27, 17, 'NUGGET', 0xA41), 'B4F': (25, 1, 'SUPER_POTION', 0xA42)}
SPIN = (0, 2, 1, 3)             # turn_head down, left, up, right
SP_FADEOUT, SP_FADEIN, SP_RELOADSPR = 48, 50, 51
GIO_TAIL = bytes.fromhex('496d0233f4056e0990')     # closetext / disappear 2 / setevent 05F4 / appear 9 / end


def apply(rom, log):
    def r16(o): return rom[o] | rom[o + 1] << 8
    f0 = bank_free_tail(rom, NB)[0] + 1
    nb = [f0]

    def put(b):
        o = nb[0]; assert o + len(b) <= NB * 0x4000 + 0x4000
        rom[o:o + len(b)] = b; nb[0] += len(b); return 0x4000 + o % 0x4000

    def spin(mv):
        out = bytearray()
        for i, m in enumerate(mv[:-1]):
            assert 0x18 <= m <= 0x1B, hex(m)
            out += bytes([SPIN[i % 4], m])
        return bytes(out) + b'\x47'

    # find each map's attributes (by its events pointer, bank 7A)
    attr = {}
    for k, e in EV.items():
        pat = bytes([SB, ATTR_SCRIPTS[k] & 0xFF, ATTR_SCRIPTS[k] >> 8, e & 0xFF, e >> 8])
        o = rom.find(pat); assert o > 0 and rom.find(pat, o + 1) < 0, k
        attr[k] = o + 3                                 # -> events pointer
    ev = {k: parse_events(rom, SB, e) for k, e in EV.items()}

    # ---- spinners: B2F / B3F -> stubs, freed regions
    free = {}
    for k in ('B2F', 'B3F'):
        stubs = []; lo = 1 << 30; hi = 0
        for (o, c) in ev[k]['coords']:
            p = fo(SB, c[4] | c[5] << 8)
            assert rom[p] == 0x68 and rom[p + 1] == 0 and rom[p + 4] == 0x90, rom[p:p + 5].hex()
            m = fo(SB, r16(p + 2)); e_ = rom.index(0x47, m) + 1
            lo = min(lo, p, m); hi = max(hi, p + 5, e_)
            mv = put(spin(bytes(rom[m:e_])))
            s = put(bytes([0x68, 0, mv & 0xFF, mv >> 8, 0x90]))
            stubs.append((o, s))
        rom[lo:hi] = bytes(hi - lo)
        q = lo
        for (o, s) in stubs:
            rom[q:q + 4] = bytes([0x04, NB, s & 0xFF, s >> 8])
            a = 0x4000 + q % 0x4000; rom[o + 4] = a & 0xFF; rom[o + 5] = a >> 8
            q += 4
        free[k] = (q, hi)
        log.append('RocketHideout%s: %d spinner arrows spin (stubs 7A:%04X, scripts %X)' % (k, len(stubs), 0x4000 + lo % 0x4000, NB))

    # Viridian Gym (phase 112): its spinner scripts are in A0 already (applymovement 0, mv ; end)
    va = attrs(rom, hdr_index('ViridianGym'))
    vn = 0
    for (o, c) in parse_events(rom, va['scbank'], va['events'])['coords']:
        p = fo(va['scbank'], c[4] | c[5] << 8)
        if rom[p] != 0x04: continue
        q = fo(rom[p + 1], r16(p + 2))
        if rom[q] != 0x68 or rom[q + 1] != 0: continue
        m = fo(rom[p + 1], r16(q + 2)); e_ = rom.index(0x47, m) + 1
        mv = bytes(rom[m:e_])
        if not all(0x18 <= x <= 0x1B for x in mv[:-1]): continue
        assert rom[p + 1] == NB
        a = put(spin(mv)); rom[q + 2] = a & 0xFF; rom[q + 3] = a >> 8; vn += 1
    log.append('ViridianGym: %d spinner arrows spin' % vn)

    # ---- hidden items: B3F's block -> B2F's freed region, B4F's -> B3F's old block, B1F's -> B4F's old block
    def rebuild(k):
        e = ev[k]; s, end = e['start'], e['end']
        blk = bytearray(rom[s:end])
        bg_off = e['obj_count_off'] - 5 * len(e['bgs']) - 1 - s          # bg count byte
        x, y, item, flag = HIDDEN[k]
        return blk, bg_off, (x, y, PM.item_id(item), flag)

    order = [('B3F', free['B2F']), ('B4F', None), ('B1F', None)]
    old = {}
    for k, place in order:
        blk, bgc, (x, y, it, fl) = rebuild(k)
        if place is None:
            place = old[{'B4F': 'B3F', 'B1F': 'B4F'}[k]]
        q, hi = place
        need = len(blk) + 5 + 3
        assert q + need <= hi, (k, need, hi - q)
        data = 0x4000 + (q + len(blk) + 5) % 0x4000
        nbk = blk[:bgc] + bytes([blk[bgc] + 1]) + blk[bgc + 1:bgc + 1 + 5 * blk[bgc]] + \
            bytes([y, x, 7, data & 0xFF, data >> 8]) + blk[bgc + 1 + 5 * blk[bgc]:]
        s0 = ev[k]['start']
        old[k] = (s0, ev[k]['end'])
        rom[s0:ev[k]['end']] = bytes(ev[k]['end'] - s0)
        rom[q:q + len(nbk)] = nbk
        rom[q + len(nbk):q + len(nbk) + 3] = bytes([fl & 0xFF, fl >> 8, it])
        a = 0x4000 + q % 0x4000
        rom[attr[k]] = a & 0xFF; rom[attr[k] + 1] = a >> 8
        log.append('RocketHideout%s: hidden item %02X at (%d, %d) flag %03X, events 7A:%04X' % (k, it, x, y, fl, a))

    # ---- Giovanni: fade out / in when he leaves
    e = parse_events(rom, SB, r16(attr['B4F']))
    gio = [c for (o, c) in e['objs'] if c[0] == 0x3F][0]
    p = fo(SB, gio[9] | gio[10] << 8)
    t = rom.find(GIO_TAIL, p, p + 64); assert t > 0
    sc = put(bytes([0x49, 0x0F, SP_FADEOUT, 0, 0x0F, SP_RELOADSPR, 0]) + GIO_TAIL[1:-1] +
             bytes([0x8A, 15, 0x0F, SP_FADEIN, 0, 0x90]))
    rom[t:t + len(GIO_TAIL)] = bytes([0x04, NB, sc & 0xFF, sc >> 8]) + bytes(len(GIO_TAIL) - 4)
    log.append('RocketHideoutB4F: Giovanni fades out (%X:%04X)' % (NB, sc))
