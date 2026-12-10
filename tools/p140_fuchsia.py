#!/usr/bin/env python3
"""Phase 140 part: Fuchsia City (Tyo's report on Ver.1.4.8).
 * Fuchsia Pokémon Center: the girl who plays Janine (Crystal's 「アンズおねえちゃんだぞ」) stood there before the Johto
   League too, while Koga is still the gym leader; and Crystal's script spins object 5 (her place in Crystal's list),
   which in this map (Red's people: nurse, her, the rocker, the cooltrainer) is the cooltrainer, not her.
   She is hidden until the Johto Elite Four are beaten (new flag ADE, set / cleared by a map callback), and the spins
   move her (map object 2; Crystal's 5 is the follower's slot here).
 * Fuchsia Gym statue: phase 128's statue names Janine (class JANINE); until the Johto League the leader is Koga:
   the statue reads Koga's name (class KOGA) before, Janine's after.
 * Route 19: the blocks are the Pikachu version's (phase 36: its beach has one more row), the people and the sign Red's:
   the swimmer (9,11) stood on the sand.  Moved as in the Pikachu version: cooltrainers (8,7) -> (9,7) facing right,
   (13,7) -> (12,9); the swimmer (9,11) -> (9,13); the sign (11,9) -> (11,11).  (The rest are where Yellow has them.)
   Apply after p140_safari / p140_house (the same map's events).
usage: p140_fuchsia.py IN.gbc OUT.gbc
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from evedit import MapEvents

EV_BEAT_E4 = 0x44                 # Johto Elite Four beaten (phase 55)
FLAG_IMP_HIDE = 0xADE             # new: the Janine impersonator hidden (unused anywhere; AE0.. share bytes with map scenes)
SPR_IMP = 0xFC                    # SPRITE_JANINE_IMPERSONATOR (variable sprite)
IMP_SCRIPT = (0x1E, 0x5D90)       # Crystal's FuchsiaPokecenter1FJanineImpersonatorScript
STATUE = (0x77, 0x5A13)           # FuchsiaGym statue -> farsjump to phase 128's stub
JANINE_CLS, KOGA_CLS = 0x1A, 0x0F
BANK = 0x8F


def apply(rom, log):
    sp = Space(rom); f, n = bank_free_tail(rom, BANK); sp.set_area(BANK, f + 2, BANK * 0x4000 + 0x4000)
    a = Asm(sp.here(BANK)); a.bank = BANK

    # ---- the statue: Koga's name until the Johto League
    so = fo(*STATUE)
    assert rom[so] == 0x04, rom[so:so + 4].hex()
    sb, sa = rom[so + 1], rom[so + 2] | rom[so + 3] << 8
    st = fo(sb, sa)
    assert rom[st:st + 4] == bytes([0x43, JANINE_CLS, 0x01, 0x01]) and rom[st + 4] == 0x34, rom[st:st + 8].hex()
    a.label('statue'); a.checkevent(EV_BEAT_E4); a.iftrue('statue_j')
    a.db(0x43, KOGA_CLS, 0x01, 0x01); a.farsjump(sb, sa + 4)
    a.label('statue_j'); a.db(0x43, JANINE_CLS, 0x01, 0x01); a.farsjump(sb, sa + 4)

    # ---- the Pokémon Center: the impersonator after the Johto League only, the spins on her
    me = MapEvents(rom, 'FuchsiaPokecenter1F')
    ii = [i for i, (o, r) in enumerate(me.objs) if o[0] == SPR_IMP]
    assert len(ii) == 1, [o.hex() for o, r in me.objs]
    imp = ii[0]; imp_id = imp + 1                         # (map object index: the player is 0)
    me.objs[imp][0][11] = FLAG_IMP_HIDE & 0xFF; me.objs[imp][0][12] = FLAG_IMP_HIDE >> 8
    a.label('pc_cb'); a.checkevent(EV_BEAT_E4); a.iftrue('pc_cb_j')
    a.setevent(FLAG_IMP_HIDE); a.endcallback()
    a.label('pc_cb_j'); a.clearevent(FLAG_IMP_HIDE); a.endcallback()
    me.callbacks.append((2, 'pc_cb'))                      # MAPCALLBACK_OBJECTS
    me.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(BANK, blob) == base
    me.install(a)
    t = a.labels['statue']; rom[so:so + 4] = bytes([0x04, BANK, t & 0xFF, t >> 8])
    o = fo(*IMP_SCRIPT); spins = 0
    for k in range(60):
        if rom[o + k] == 0x68 and rom[o + k + 1] == 0x05:      # applymovement 5, SpinMovement
            rom[o + k + 1] = imp_id; spins += 1
    assert spins == 2, spins
    log.append('Fuchsia Pokémon Center: the Janine impersonator hidden until the Johto E4 (flag %X, callback), '
               'her spins on map object %d; events %02X:%04X' % (FLAG_IMP_HIDE, imp_id, BANK, a.labels['events']))
    log.append('Fuchsia Gym statue: Koga (class %X) until the Johto E4, then Janine (%02X:%04X)' % (KOGA_CLS, BANK, t))

    # ---- Route 19: the people and the sign as in the Pikachu version (its blocks)
    at = attrs(rom, hdr_index('Route19'))
    ev = parse_events(rom, at['scbank'], at['events'])
    MOVES = [((0x23, 8, 7), (9, 7, 0x09)), ((0x23, 13, 7), (12, 9, 0x08)), ((0x31, 9, 11), (9, 13, None))]
    done = []
    for p, ob in ev['objs']:
        for (spr, x, y), (nx, ny, mv) in MOVES:
            if ob[0] == spr and ob[2] - 4 == x and ob[1] - 4 == y:
                rom[p + 1] = ny + 4; rom[p + 2] = nx + 4
                if mv is not None: rom[p + 3] = mv
                done.append((x, y))
    assert len(done) == 3, done
    sg = [p for p, bg in ev['bgs'] if bg[0] == 9 and bg[1] == 11]
    assert len(sg) == 1; rom[sg[0]] = 11
    log.append('Route 19 (the Pikachu version\'s blocks): cooltrainers (8,7)->(9,7) right, (13,7)->(12,9), '
               'swimmer (9,11)->(9,13), sign (11,9)->(11,11)')

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
