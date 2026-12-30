"""Phase 145 part: the old man who gives the Silver Wing in Pewter City, after the Johto Hall of Fame.
 Crystal's Pewter City has an old man (PewterCityGrampsScript, $28:$58FD: gives SILVER_WING, EVENT_GOT_SILVER_WING
 $79) who is the only way to get the Silver Wing (Lugia, Whirl Islands).  This MOD's Pewter City is Red's town, so he
 was gone and Lugia could not be met.  He is added back on Red's map (walks left/right on the road below the
 Pokémon Center), shown only after the Johto League (EVENT_BEAT_ELITE_FOUR $44) by a MAPCALLBACK_OBJECTS with a
 free event flag; his script and lines are Crystal's own (still in bank 28)."""
from lib import fo, bank_free_tail, Asm
from portlib import Space
from evedit import MapEvents

EV_BEAT_E4 = 0x44
HIDE = 0x7FC                     # free (not in any script, object, trainer or hidden item of phase 144)
SCRIPT = (0x28, 0x58FD)
FREE_BANK = 0x66
AT = (18, 27)                    # x, y: the road below the Pokémon Center


def apply(rom, log):
    o = fo(*SCRIPT)
    assert rom[o:o + 6] == bytes([0x6A, 0x47, 0x31, 0x79, 0x00, 0x09]), rom[o:o + 6].hex()
    me = MapEvents(rom, 'PewterCity')
    assert not any(ob[0][0] == 0x2F for ob in me.objs)
    sp = Space(rom)
    f, n = bank_free_tail(rom, FREE_BANK); sp.set_area(FREE_BANK, f + 16, FREE_BANK * 0x4000 + 0x4000)
    a = Asm(sp.here(FREE_BANK)); a.bank = FREE_BANK
    me.add_object(0x2F, AT[0], AT[1], 0x05, ('far',) + SCRIPT, flag=HIDE, pal_type=0x90, rng=0x02)
    # MAPCALLBACK_OBJECTS: only the first one of a type runs, and phase 127 has one (the gym guy) -> run it after ours
    old = [i for i, (t, r) in enumerate(me.callbacks) if t == 2]
    assert len(old) <= 1
    a.label('cb_wing'); a.checkevent(EV_BEAT_E4); a.iftrue('cb_show'); a.setevent(HIDE); a.sjump('cb_next')
    a.label('cb_show'); a.clearevent(HIDE)
    a.label('cb_next')
    if old:
        r = me.callbacks[old[0]][1]; assert r[0] == 'far'
        a.farsjump(r[1], r[2])
        me.callbacks[old[0]] = (2, 'cb_wing')
    else:
        a.endcallback(); me.callbacks.append((2, 'cb_wing'))
    me.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(FREE_BANK, blob) == base
    me.install(a)
    log.append('Pewter City: the Silver Wing old man after the Johto League (flag %X), events %02X:%04X' % (HIDE, FREE_BANK, base))
