#!/usr/bin/env python3
"""Phase 143 part (2026-12-16 「初代と同じにする」): the Celadon Game Corner prize room's TM counter as in Red.
 Crystal's counter (1A:73F0) gave TM32 Double Team 1500 / TM29 Psychic 3500 / TM15 Hyper Beam 7500 coins, and TM32
 is sold at the Celadon Mart 2F too (phase 135).  Red (pokered data/events/prizes.asm): TM23 Dragon Rage 3300,
 TM15 Hyper Beam 5500, TM50 Substitute 7700.
 * Hyper Beam is Crystal's TM15 as well: the TM is given (5500 coins), as before.
 * Dragon Rage and Substitute are not Crystal's TM23 / TM50 (Iron Tail / Nightmare): like the Mart 2F clerk
   (phase 135) the vendor teaches the move on the spot, through Crystal's move tutor (phase 122's wrapper; who can
   learn = Red's TM23 / TM50 lists, added to its table here), and the coins are taken only once the move is learned.
 The bg event's script (1A:73F0) starts with a farsjump to the new script; the Pokémon counter (phase 59) is not
 changed.  Crystal's texts in bank 1A are used for the intro, the coin case, the question, "not enough coins",
 "no room" and "come again".
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from jpchar import encode

SB = 0x1A
VENDOR = 0x73F0
INTRO, ASK, HERE = 0x75FC, 0x762F, 0x7649
ASKBUY, NOT_ENOUGH, NO_ROOM, CANCEL, NO_CASE = 0x7469, 0x7479, 0x747F, 0x7485, 0x748B
COIN_CASE = 0x36
SPECIAL_COINS = 0x004F
SPECIAL_MOVE_TUTOR = 131
SFX_TRANSACTION = 0x0022
TM_HYPER_BEAM = 0xCE
NEW = 0x8F
TUTOR_BANK = 0x20
WRAP_PTR = 0x8595
# menu order as in Red: TM23, TM15, TM50
PRIZES = (('teach', 'DRAGON_RAGE', 'りゅうのいかり', 3300),
          ('give', TM_HYPER_BEAM, 'わざマシン15', 5500),
          ('teach', 'SUBSTITUTE', 'みがわり', 7700))


def T(s): return b'\x00' + encode(s + '<DONE>')
def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    import build_phase122 as P122
    MV = P122.move_ids()
    v = fo(SB, VENDOR)
    assert rom[v:v + 16] == bytes.fromhex('6a474cfc75532136088b744c2f760f4f'), rom[v:v + 16].hex()

    # ---- who can learn Dragon Rage / Substitute: phase 122's tutor table (+ Red's TM23 / TM50 lists)
    sp = Space(rom)
    f, n = bank_free_tail(rom, TUTOR_BANK); sp.set_area(TUTOR_BANK, f + 16, TUTOR_BANK * 0x4000 + 0x4000)
    assert rom[WRAP_PTR + 2] == TUTOR_BANK
    wrap = fo(TUTOR_BANK, rom[WRAP_PTR] | rom[WRAP_PTR + 1] << 8)
    assert rom[wrap:wrap + 2] == b'\xd5\xfa' and rom[wrap + 5] == 0x21
    mt = fo(TUTOR_BANK, rom[wrap + 6] | rom[wrap + 7] << 8)
    ents = []
    while rom[mt]: ents.append(bytes(rom[mt:mt + 3])); mt += 3
    have = {e[0] for e in ents}; added = []
    for kind, mv, nm, coins in PRIZES:
        if kind != 'teach' or MV[mv] in have: continue
        lst = bytes(P122.red_learners(mv)) + b'\xff'
        assert len(lst) > 1, mv
        ents.append(bytes([MV[mv]]) + w16(sp.put(TUTOR_BANK, lst))); have.add(MV[mv]); added.append((mv, len(lst) - 1))
    if added:
        ta = sp.put(TUTOR_BANK, b''.join(ents) + b'\x00')
        rom[wrap + 6:wrap + 8] = w16(ta)
        log.append('tutor table %02X:%04X: + %s' % (TUTOR_BANK, ta, ', '.join('%s(%d)' % a for a in added)))

    # ---- the counter's script
    f, n = bank_free_tail(rom, NEW); sp.set_area(NEW, f + 16, NEW * 0x4000 + 0x4000)
    a = Asm(sp.here(NEW)); a.bank = NEW; tx = {}
    def far(op, l): a.db(op, SB); a.dw(l)
    a.label('v'); a.faceplayer(); a.opentext(); far(0x4B, INTRO); a.waitbutton()
    a.checkitem(COIN_CASE); a.iftrue('ask'); far(0x04, NO_CASE)
    a.label('ask'); far(0x4B, ASK)
    a.label('loop'); a.special(SPECIAL_COINS)
    a.db(0x4F); a.dw('mh'); a.db(0x58, 0x50)                                   # loadmenu / verticalmenu / closewindow
    for i in range(3): a.ifequal(i + 1, 'p%d' % i)
    far(0x04, CANCEL)
    for i, (kind, what, nm, coins) in enumerate(PRIZES):
        a.label('p%d' % i)
        a.db(0x27); a.dw(coins); a.ifequal(2, 'ne')                           # checkcoins / HAVE_LESS
        if kind == 'give':
            a.db(0x41, what, 0x00)                                             # getitemname item, STRING_BUFFER_3
            far(0x01, ASKBUY); a.iffalse('cn')
            a.db(0x1F, what, 0x01); a.iffalse('nr')                            # giveitem
            a.db(0x26); a.dw(coins)                                            # takecoins
            a.waitsfx(); a.playsound(SFX_TRANSACTION); far(0x4B, HERE); a.waitbutton(); a.sjump('ask')
        else:
            a.writetext('q%d' % i); a.yesorno(); a.iffalse('cn')
            a.db(0x15, MV[what]); a.special(SPECIAL_MOVE_TUTOR); a.ifnotequal(0, 'cn')
            a.db(0x26); a.dw(coins)                                            # takecoins, only once learned
            a.waitsfx(); a.playsound(SFX_TRANSACTION); a.writetext('thx'); a.waitbutton(); a.sjump('ask')
            tx['q%d' % i] = T('%sを　%dまいで<LINE>おしえて　もらいますか？' % (nm, coins))
    a.label('ne'); far(0x04, NOT_ENOUGH)
    a.label('nr'); far(0x04, NO_ROOM)
    a.label('cn'); far(0x04, CANCEL)
    tx['thx'] = T('まいど　ありがとう<LINE>ございます！')
    items = [nm + '　' * (7 - len(nm)) + '　' + str(c) for k, w, nm, c in PRIZES] + ['やめる']
    width = max(len(encode(s)) for s in items) + 2
    a.label('mh'); a.db(0x40, 0x02, 0x00, 0x0B, width); a.dw('md'); a.db(0x01)
    a.label('md'); a.db(0x80, len(items)); a.raw(b''.join(encode(s) + b'\x50' for s in items))
    for k, t in tx.items(): a.label(k); a.raw(t)
    base = a.base; blob = a.done(); assert sp.put(NEW, blob) == base
    lv = a.labels['v']; rom[v:v + 4] = bytes([0x04, NEW]) + w16(lv)
    log.append('Celadon prize room TM counter as in Red: Dragon Rage 3300 (taught), TM15 Hyper Beam 5500, '
               'Substitute 7700 (taught) (%02X:%04X, %d bytes; 1A:%04X -> farsjump)' % (NEW, base, len(blob), VENDOR))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(out, 'wb').write(rom); print('\n'.join(log))
