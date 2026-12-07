#!/usr/bin/env python3
"""Phase 135 part (Tyo's report on Ver.1.4.4): Celadon City as in Red.
 1. Mansion roof house: the man says to read the blackboard, but it had no event.  Red's blackboard (3,0)/(4,0)
    (facing up: the link cable lesson -- Red's menu "ケーブルで あそぶには / コロシアム / トレード センター / よむ の
    やめる", each item's text, back to the menu) and the TM pamphlet on the table (3,4) (Red's text; Crystal's HMs: 7).
 2. The Eevee ball: "<PLAYER>は イーブイを てにいれた！" (Red, with the jingle) before the nickname question; the
    gift nickname question (03:59CD, all gift Pokémon) no longer says 「もらった」: 「イーブイに ニックネームを
    つけますか？」 as in Red.
 3. Hotel: the PC event at (13,3) (Red's Pokémon Center map; no PC stands there) removed.
 4. Game Corner: Red's 12 hidden coins (pokered hidden_events: 9 were missing, the 100 coins at (15,8) too).
 5. Game Corner: the slot machines are played from the side only (BGEVENT_LEFT / RIGHT; from below the bottom row
    started a game); (12,15) -- also Red's hidden 10 coins -- from the side: the machine, from below: the coins.
 6. Game Corner gym guide: Red's line after Erika is beaten ("rare Pokémon ... can't win"), and he teaches Mega Drain
    then (the Celadon Gym guide that phase 122 added is no longer shown: one guide in the city, as in Red; Erika's
    "talk to the person at the gym's entrance" -> "the person in the Game Corner").
 7. The gym guides call the player 「みらいの チャンピオン」 (as in Red) instead of the player's name when they offer
    the move.
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from evedit import MapEvents, copy_text
from jpchar import encode
from p128_mtmoon import map_events
import redmap as RM

BANK = 0x94
ROOF_HOUSE, HOTEL = (26, 137), (26, 125)
EEVEE, COIN_CASE = 133, None
SFX_CAUGHT_MON = 0x02
W_PLAYER_DIR = 0xD4D1                      # 0 down, 4 up, 8 left, 12 right
EV_BEAT_ERIKA_BADGE = 0x26                 # engine flag: Rainbow Badge
COIN_FLAGS = list(range(0xAD0, 0xAD9))      # extended event flags (unused)
RED_COINS = [(0, 8, 10), (1, 16, 10), (3, 11, 20), (3, 14, 10), (4, 12, 10), (9, 12, 20), (9, 15, 10), (16, 14, 10),
             (10, 16, 10), (11, 7, 40), (15, 8, 100), (12, 15, 10)]
GIFT_NICK = 0x4D9CD                         # "{00}もらった　@{01}wStringBuffer{00}に<LINE>ニックネームを　つけますか？"
ERIKA_NO_OLD = 'ジムの　いりぐちの　かたに<CONT>おはなし　くださいね'
ERIKA_NO_NEW = 'ゲームコーナーの　かたに<CONT>おはなし　くださいね'
GUIDE_MOVES = ['がまん', 'バブルこうせん', '10まんボルト', 'メガドレイン', 'サイコウェーブ', 'じわれ']
GUIDE_BANK = 0x21


def w16(v): return bytes([v & 0xFF, v >> 8])
def T(s): return b'\x00' + encode(s + '<DONE>')


def r16(rom, o): return rom[o] | rom[o + 1] << 8


def gift_nickname(rom, log):
    o = GIFT_NICK
    old = b'\x00' + encode('もらった　') + b'\x50\x01\x5b\xd0\x00' + encode('に<LINE>ニックネームを　つけますか？') + b'\x57'
    assert rom[o:o + len(old)] == old, rom[o:o + 30].hex(' ')
    new = b'\x01\x5b\xd0\x00' + encode('に<LINE>ニックネームを　つけますか？') + b'\x57'
    rom[o:o + len(old)] = new + b'\x00' * (len(old) - len(new))
    log.append('gift nickname question: 「<MON>に ニックネームを つけますか？」 (no 「もらった」, 13:59CD)')


def guide_texts(rom, sp, log):
    """the guides' offer: 「みらいの チャンピオン！」 instead of <PLAYER> (writetext ask2 / scall teach -> farsjump)"""
    a = Asm(sp.here(BANK)); a.bank = BANK
    jumps = []
    for k, mv in enumerate(GUIDE_MOVES):
        old = b'\x00\x52' + encode('！<LINE>' + mv + 'を　おぼえさせるかい？')
        hits = [m.start() for m in re.finditer(re.escape(old), rom)]
        assert len(hits) == 1 and hits[0] // 0x4000 == GUIDE_BANK, (mv, hits)
        ta = 0x4000 + hits[0] % 0x4000
        ws = [m.start() for m in re.finditer(re.escape(b'\x4c' + w16(ta) + b'\x00'), rom[GUIDE_BANK * 0x4000:(GUIDE_BANK + 1) * 0x4000])]
        assert len(ws) == 1, (mv, ws)
        w = GUIDE_BANK * 0x4000 + ws[0]
        teach = r16(rom, w + 4)
        L = 'ga%d' % k
        a.label(L); a.writetext(L + 't'); a.farsjump(GUIDE_BANK, teach)
        a.label(L + 't'); a.raw(T('みらいの　チャンピオン！<LINE>' + mv + 'を　おぼえさせるかい？'))
        jumps.append((w, L, mv))
    base = a.base; blob = a.done(); assert sp.put(BANK, blob) == base
    for w, L, mv in jumps:
        rom[w:w + 6] = bytes([0x04, BANK]) + w16(a.labels[L]) + b'\x90\x90'
    log.append('gym guides: 「みらいの チャンピオン！」 (%d offers, %02X:%04X)' % (len(jumps), BANK, base))


def erika_no(rom, log):
    old = encode(ERIKA_NO_OLD + '<DONE>'); new = encode(ERIKA_NO_NEW + '<DONE>')
    hits = [m.start() for m in re.finditer(re.escape(old), rom)]
    assert len(hits) == 1, hits
    rom[hits[0]:hits[0] + len(old)] = new + b'\x00' * (len(old) - len(new))
    log.append('Erika (declined): 「ゲームコーナーの かたに」')


def apply(rom, log):
    global COIN_CASE
    ITEM = load_consts(PC + '/constants/item_constants.asm'); COIN_CASE = ITEM['COIN_CASE']
    sp = Space(rom)
    f, n = bank_free_tail(rom, BANK); sp.set_area(BANK, f + 16, BANK * 0x4000 + 0x4000)
    gift_nickname(rom, log)
    erika_no(rom, log)

    # ---- the gym guides' offer; Celadon Gym's guide no longer shown
    gym = MapEvents(rom, 'CeladonGym')
    (go, gr), = [(o, r) for o, r in gym.objs if o[0] == 0x48]
    gscript = fo(gr[1], gr[2])
    assert rom[gscript:gscript + 5] == bytes([0x34, EV_BEAT_ERIKA_BADGE, 0x00, 0x6A, 0x47]), rom[gscript:gscript + 8].hex(' ')
    after_open = gr[2] + 5                                  # setevent called / writetext ask2 / scall teach
    hide = r16(go, 11)
    (t_, cb), = gym.callbacks
    q = fo(cb[1], cb[2])
    assert rom[q:q + 7] == bytes([0x34, EV_BEAT_ERIKA_BADGE, 0x00, 0x08]) + w16(cb[2] + 10)[:2] + b'\x32', rom[q:q + 12].hex(' ')
    assert r16(rom, q + 7) == hide
    rom[q + 6] = 0x33                                       # clearevent hide -> setevent hide
    log.append('Celadon Gym: the guide (phase 122) stays hidden (callback %02X:%04X)' % (cb[1], cb[2]))
    guide_texts(rom, sp, log)

    # ---- Game Corner
    gc = MapEvents(rom, 'CeladonGameCorner')
    a = Asm(sp.here(BANK)); a.bank = BANK
    from collections import Counter
    slot = Counter(r for y, x, t, r in gc.bgs).most_common(1)[0][0]
    old_coins = set(); bgs = []
    for y, x, t, r in gc.bgs:
        if r != slot:
            if (x, y) in {(cx, cy) for cx, cy, c in RED_COINS}: old_coins.add((x, y))
            bgs.append((y, x, t, r)); continue
        assert t == 0 and x in (1, 6, 7, 12, 13, 18) and 10 <= y <= 15, (x, y, t)
        if (x, y) == (12, 15): bgs.append((y, x, 0, 'm1215')); continue
        bgs.append((y, x, 4 if x in (1, 7, 13) else 3, r))
    assert slot and old_coins == {(0, 8), (1, 16), (3, 11)}, old_coins
    # the no-coin-case text: from the first old coin's script (checkevent / iftrue / opentext / checkitem / iffalse n)
    (r0,) = [r for y, x, t, r in gc.bgs if (x, y) == (0, 8)]
    s0 = fo(r0[1], r0[2])
    assert rom[s0] == 0x31 and rom[s0 + 3] == 0x09 and rom[s0 + 6] == 0x47 and rom[s0 + 7] == 0x21 and rom[s0 + 9] == 0x08
    nb = fo(r0[1], r16(rom, s0 + 10)); assert rom[nb] == 0x4C
    nocase = copy_text(rom, fo(r0[1], r16(rom, nb + 1)))
    k = 0
    for x, y, c in RED_COINS:
        if (x, y) in old_coins: continue
        L = 'hc%d_%d' % (x, y); fl = COIN_FLAGS[k]; k += 1
        a.label(L); a.checkevent(fl); a.iftrue(L + 'e'); a.opentext(); a.checkitem(COIN_CASE); a.iffalse('hcn')
        a.givecoins(c); a.setevent(fl); a.writetext(L + 't'); a.waitbutton(); a.closetext()
        a.label(L + 'e'); a.end()
        a.label(L + 't'); a.raw(T('<PLAYER>は　コインを<LINE>%dまい　みつけた！' % c))
        if (x, y) != (12, 15): bgs.append((y, x, 0, L))
    a.label('hcn'); a.writetext('hcnt'); a.waitbutton(); a.closetext(); a.end()
    a.label('hcnt'); a.raw(nocase)
    # (12,15): from the side the machine, from below Red's coins
    a.label('m1215'); a.readmem(W_PLAYER_DIR); a.ifequal(4, 'hc12_15'); a.ifequal(12, 'm1215s'); a.end()
    a.label('m1215s'); a.farsjump(slot[1], slot[2])
    gc.bgs = bgs
    # the gym guide: Red's line after Erika, then Mega Drain (the Celadon Gym guide's script, after opentext)
    (gi,) = [i for i, (o, r) in enumerate(gc.objs) if o[0] == 0x48]
    pre = gc.objs[gi][1]
    import build_phase12 as P12
    post = P12.asm_texts(0x87, 7)[1]
    a.label('gguide'); a.checkflag(EV_BEAT_ERIKA_BADGE); a.iffalse('gg_pre')
    a.faceplayer(); a.opentext(); a.writetext('gg_post'); a.promptbutton(); a.farsjump(GUIDE_BANK, after_open)
    a.label('gg_pre'); a.farsjump(pre[1], pre[2])
    a.label('gg_post'); a.raw(bytes(post) + b'\x57')
    gc.objs[gi][1] = 'gguide'
    gc.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(BANK, blob) == base
    gc.install(a)
    log.append('Game Corner: Red\'s hidden coins (%d new, flags %X-%X), slots from the side, the guide after Erika; '
               'events %02X:%04X' % (k, COIN_FLAGS[0], COIN_FLAGS[k - 1], BANK, base))

    # ---- Mansion roof house: blackboard, pamphlet, the Eevee ball
    rh = map_events(rom, ROOF_HOUSE)
    assert not rh.bgs
    a = Asm(sp.here(BANK)); a.bank = BANK
    texts = {'bb_intro': RM.crystal_text(0x17, 0x7A6E), 'bb_which': RM.crystal_text(0x17, 0x7A94),
             'bb_1': RM.crystal_text(0x17, 0x7AD0), 'bb_2': RM.crystal_text(0x17, 0x7B12),
             'bb_3': RM.crystal_text(0x17, 0x7B34), 'tm_note': RM.crystal_text(0x14, 0x7D84)}
    o5, o7 = encode('ぜんぶで　5しゅるい'), encode('ぜんぶで　7しゅるい')
    assert o5 in texts['tm_note']; texts['tm_note'] = texts['tm_note'].replace(o5, o7)
    a.label('bb'); a.opentext(); a.writetext('bb_intro')
    a.label('bb_l'); a.writetext('bb_which')
    a.db(0x4F); a.dw('bb_h'); a.db(0x58); a.db(0x50)                 # loadmenu / verticalmenu / closewindow
    for j in range(3): a.ifequal(j + 1, 'bb_s%d' % j)
    a.closetext(); a.end()
    for j in range(3):
        a.label('bb_s%d' % j); a.writetext('bb_%d' % (j + 1)); a.sjump('bb_l')
    a.label('bb_h'); a.db(0x40, 0, 0, 9, 14); a.dw('bb_d'); a.db(1)
    a.label('bb_d'); a.db(0x80, 4)
    a.raw(b''.join(encode(s + '@') for s in ('ケーブルで　あそぶには', 'コロシアム', 'トレード　センター', 'よむ　の　やめる')))
    a.label('note'); a.jumptext('tm_note')
    rh.bgs = [(0, 3, 1, 'bb'), (0, 4, 1, 'bb'), (4, 3, 0, 'note')]
    (ei,) = [i for i, (o, r) in enumerate(rh.objs) if o[0] == 0x79]
    eo, er = rh.objs[ei]; eflag = r16(eo, 11); eid = ei + 2
    a.label('eevee'); a.opentext(); a.writetext('ev_got'); a.playsound(SFX_CAUGHT_MON); a.waitsfx(); a.promptbutton()
    a.givepoke(EEVEE, 25); a.iffalse('ev_f'); a.closetext(); a.disappear(eid); a.setevent(eflag); a.end()
    a.label('ev_f'); a.closetext(); a.end()
    texts['ev_got'] = T('<PLAYER>は　イーブイを<LINE>てにいれた！')[:-1] + b'\x50\x50'
    rh.objs[ei][1] = 'eevee'
    for l_, v in texts.items(): a.label(l_); a.raw(v)
    rh.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(BANK, blob) == base
    rh.install(a)
    log.append('Mansion roof house: blackboard (Red\'s link cable lesson), TM pamphlet, Eevee 「てにいれた！」; '
               'events %02X:%04X' % (BANK, base))

    # ---- Hotel: no PC
    ht = map_events(rom, HOTEL)
    n0 = len(ht.bgs); ht.bgs = [b for b in ht.bgs if (b[1], b[0]) != (13, 3)]; assert len(ht.bgs) == n0 - 1
    a = Asm(sp.here(BANK)); a.bank = BANK
    ht.write(a, sp)
    base = a.base; blob = a.done(); assert sp.put(BANK, blob) == base
    ht.install(a)
    log.append('Hotel: the PC event (13,3) removed; events %02X:%04X' % (BANK, base))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(out, 'wb').write(rom); print('\n'.join(log))
