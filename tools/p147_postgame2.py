"""Phase 147 part: more of Crystal's Kanto after Johto, on Red's maps (the user's choices on 2026-12-30).
 (a) The power plant manager (Route 10 Pokémon Center, (8,4)), after the Johto Hall of Fame when Kanto's power is back
     (EVENT_RESTORED_POWER_TO_KANTO $0CD, set by phase 86; hidden before by flag A46): gives TM07 (Zap Cannon) as
     Crystal's other Kanto people after Johto give Crystal's TMs (EVENT_GOT_TM07_ZAP_CANNON $0DF).  New lines: Red's
     Route 10 has no working plant to return a part to, so he only talks of the train and the plant at full power.
 (b) The Trainer House: Red's Viridian has no building for it (the school stands there), so its receptionist is in
     the Viridian Pokémon Center ((8,4), after the Johto League $44; hidden before by flag A47): once a day
     (ENGINE_FOUGHT_IN_TRAINER_HALL_TODAY) a battle with Crystal's Trainer House trainer CAL 3, in the Pokémon Center
     itself.  Not the Mystery Gift trainer (special TrainerHouse / CAL 2): its save area (sMysteryGiftTrainerHouseFlag)
     is never cleared on a new game, so on an emulator's fresh save (all $FF) it read as "there is one" and a trainer of
     garbage data was fought.
 (c) Celadon diner: Crystal's Leftovers from the café's trash can, as a plain hidden item on the counter's top end (6,1)
     (EVENT_FOUND_LEFTOVERS_IN_CELADON_CAFE $0F9), at any time.
 (d) Route 25: Crystal's Cooltrainer Kevin at Crystal's place (37,8), after reaching Johto ($34C; flag A45 as phase 146):
     the Nugget for crossing the bridge (a new line: the Rockets gave it out in Red's days), then his battle (Crystal's
     COOLTRAINERM 17, his lines)."""
from lib import fo, bank_free_tail, Asm
from portlib import Space
from jpchar import encode
import evedit
from evedit import MapEvents, copy_text
import mapdb_jp as MJ

R10_PC, VIRIDIAN_PC, DINER, ROUTE25 = (7, 8), (23, 9), (26, 123), (7, 16)
FREE = 0x8F
CB_OBJECTS = 2

EV_POWER = 0x0CD                 # EVENT_RESTORED_POWER_TO_KANTO (JP), phase 86
EV_BEAT_E4 = 0x044
EV_REACHED_JOHTO = 0x34C
EV_TM07 = 0x0DF                  # EVENT_GOT_TM07_ZAP_CANNON (JP)
EV_LEFTOVERS = 0x0F9             # EVENT_FOUND_LEFTOVERS_IN_CELADON_CAFE (JP)
EV_NUGGET_BRIDGE = 0x0D8         # EVENT_CLEARED_NUGGET_BRIDGE (JP)
EV_BEAT_KEVIN = 0x558            # EVENT_BEAT_COOLTRAINERM_KEVIN (JP)
HIDE_MANAGER, HIDE_RECEPT, HIDE_JOHTO = 0xA46, 0xA47, 0xA45
ENGINE_TRAINER_HALL = 0x57
CAL, CAL3 = 0x0C, 3
TM07, LEFTOVERS, NUGGET = 0xC6, 0x92, 0x24
STRBUF3 = 0xD071                 # JP wStringBuffer3 (Crystal's Trainer House text)
KEVIN_BANK = 0x26                # Crystal's Kevin (26:75D6): texts
K_SEEN, K_BEATEN, K_AFTER = 0x7904, 0x793E, 0x7953
TH_BANK, TH_BEATEN, TH_BEFORE = 0x1E, 0x707B, 0x7088
S_GENTLEMAN, S_RECEPTIONIST, S_COOLTRAINER_M = 0x40, 0x42, 0x23


def T(s): return encode('{00}' + s) + b'\x57'


M_INTRO = T('わしは　カントーの　でんきを<LINE>まもる　はつでんしょの<CONT>しょちょう　じゃ！'
            '<PARA>きみが　ジョウトの<LINE>チャンピオンの<CONT><PLAYER>くん　か！'
            '<PARA>ジョウトとの　あいだに<LINE>リニアが　はしるように<CONT>なってな'
            '<PARA>はつでんしょも<LINE>フル　かいてん！<CONT>わしは　きげんが　いいんじゃ！'
            '<PARA>そうじゃ！<LINE>きみに　これを　やろう！')
M_TM07 = T('わざマシン07は<LINE>でんじほう！<CONT>あたると　かならず　まひする<CONT>でんきの　わざ　じゃ！'
           '<PARA>めいちゅうは　ひくいが<LINE>いりょくは<CONT>ばつぐん　じゃぞ！')
M_AFTER = T('はつでんしょが<LINE>うごいて　いれば<CONT>カントーは　あんしん　じゃ！')

R_INTRO = T('ここは　トレーナーハウスの<LINE>うけつけ　です！'
            '<PARA>つよい　トレーナーと<LINE>1にち　1かい<CONT>しょうぶ　できますよ！')
R_NAME = T('きょうの　あいては<LINE>とても　つよい　トレーナー！<CONT>しょうぶ　しますか？')
R_GO = T('それでは　はじめましょう！')
R_NO = T('また　きて　くださいね！')
R_DONE = T('きょうの　しょうぶは<LINE>もう　おわりました！<CONT>また　あした　どうぞ！')

K_NUGGET = T('ゴールデンブリッジを<LINE>わたりきったね！'
             '<PARA>むかしは　ロケットだんが<LINE>ここで　ほうびを<CONT>くばって　いたらしいけど<……>'
             '<PARA>いまは　ぼくが　かわりに<LINE>わたして　いるんだ！')


def me_of(rom, mapid):
    old = evedit.hdr_index
    evedit.hdr_index = lambda name: MJ.header(rom, *name)
    try:
        return MapEvents(rom, mapid)
    finally:
        evedit.hdr_index = old


def hide_callback(a, me, label, ev, flag):
    """objects callback: show `flag`'s objects once `ev` is set; then the map's old objects callback, if any"""
    old = [i for i, (t, r) in enumerate(me.callbacks) if t == CB_OBJECTS]
    assert len(old) <= 1
    a.label(label); a.checkevent(ev); a.iftrue(label + '_on'); a.setevent(flag); a.sjump(label + '_go')
    a.label(label + '_on'); a.clearevent(flag)
    a.label(label + '_go')
    if old:
        r = me.callbacks[old[0]][1]
        if isinstance(r, str): a.sjump(r)
        else: assert r[0] == 'far'; a.farsjump(r[1], r[2])
        me.callbacks[old[0]] = (CB_OBJECTS, label)
    else:
        a.endcallback(); me.callbacks.append((CB_OBJECTS, label))


def place(rom, me, a, sp, bank):
    me.write(a, sp)
    base = a.base; blob = a.done()
    assert sp.put(bank, blob) == base
    me.install(a)
    return base


def manager(rom, sp, log):
    me = me_of(rom, R10_PC)
    a = Asm(sp.here(FREE)); a.bank = FREE
    a.label('m'); a.faceplayer(); a.opentext(); a.checkevent(EV_TM07); a.iftrue('m_after')
    a.writetext('m_intro'); a.promptbutton(); a.verbosegiveitem(TM07); a.iffalse('m_end')
    a.setevent(EV_TM07); a.writetext('m_tm'); a.waitbutton(); a.closetext(); a.end()
    a.label('m_after'); a.writetext('m_aft'); a.waitbutton()
    a.label('m_end'); a.closetext(); a.end()
    a.label('m_intro'); a.raw(M_INTRO); a.label('m_tm'); a.raw(M_TM07); a.label('m_aft'); a.raw(M_AFTER)
    hide_callback(a, me, 'cb_m', EV_POWER, HIDE_MANAGER)
    me.add_object(S_GENTLEMAN, 8, 4, 0x06, 'm', flag=HIDE_MANAGER, pal_type=0x90)
    base = place(rom, me, a, sp, FREE)
    log.append('Route 10 Pokémon Center: the power plant manager (8,4), TM07 after $%03X (flag %03X), %02X:%04X' % (
        EV_POWER, HIDE_MANAGER, FREE, base))


def receptionist(rom, sp, log):
    me = me_of(rom, VIRIDIAN_PC)
    a = Asm(sp.here(FREE)); a.bank = FREE
    a.label('r'); a.faceplayer(); a.opentext(); a.checkflag(ENGINE_TRAINER_HALL); a.iftrue('r_done')
    a.writetext('r_intro'); a.promptbutton()
    a.writetext('r_nm'); a.yesorno(); a.iffalse('r_no')
    a.setflag(ENGINE_TRAINER_HALL); a.writetext('r_go'); a.waitbutton(); a.closetext()
    a.winlosstext('r_beaten', 0); a.loadtrainer(CAL, CAL3); a.startbattle(); a.reloadmapafterbattle(); a.end()
    a.label('r_no'); a.writetext('r_n'); a.waitbutton(); a.closetext(); a.end()
    a.label('r_done'); a.writetext('r_dn'); a.waitbutton(); a.closetext(); a.end()
    a.label('r_intro'); a.raw(R_INTRO); a.label('r_nm'); a.raw(R_NAME); a.label('r_go'); a.raw(R_GO)
    a.label('r_n'); a.raw(R_NO); a.label('r_dn'); a.raw(R_DONE)
    a.label('r_beaten'); a.raw(copy_text(rom, fo(TH_BANK, TH_BEATEN)))
    hide_callback(a, me, 'cb_r', EV_BEAT_E4, HIDE_RECEPT)
    me.add_object(S_RECEPTIONIST, 8, 4, 0x06, 'r', flag=HIDE_RECEPT, pal_type=0x90)
    base = place(rom, me, a, sp, FREE)
    log.append('Viridian Pokémon Center: the Trainer House receptionist (8,4), once a day after $%03X (flag %03X), %02X:%04X' % (
        EV_BEAT_E4, HIDE_RECEPT, FREE, base))


def diner(rom, sp, log):
    me = me_of(rom, DINER)
    assert not any(t == 7 for _, _, t, _ in me.bgs)
    me.bgs.append((1, 6, 7, ('data', bytes([EV_LEFTOVERS & 0xFF, EV_LEFTOVERS >> 8, LEFTOVERS]))))
    a = Asm(sp.here(FREE)); a.bank = FREE
    base = place(rom, me, a, sp, FREE)
    log.append('Celadon diner: hidden Leftovers on the counter (6,1) (flag %03X), events %02X:%04X' % (EV_LEFTOVERS, FREE, base))


def kevin(rom, sp, log):
    me = me_of(rom, ROUTE25)
    bank = me.sb
    f, n = bank_free_tail(rom, bank); sp.set_area(bank, f + 16, bank * 0x4000 + 0x4000)
    a = Asm(sp.here(bank)); a.bank = bank
    a.label('k'); a.faceplayer(); a.opentext(); a.checkevent(EV_BEAT_KEVIN); a.iftrue('k_after')
    a.checkevent(EV_NUGGET_BRIDGE); a.iftrue('k_seen')
    a.writetext('k_ng'); a.promptbutton(); a.verbosegiveitem(NUGGET); a.iffalse('k_end'); a.setevent(EV_NUGGET_BRIDGE)
    a.label('k_seen'); a.farwritetext(KEVIN_BANK, K_SEEN); a.waitbutton(); a.closetext()
    a.winlosstext('k_beaten', 0); a.loadtrainer(0x1B, 0x11); a.startbattle(); a.reloadmapafterbattle()
    a.setevent(EV_BEAT_KEVIN); a.opentext()
    a.label('k_after'); a.farwritetext(KEVIN_BANK, K_AFTER); a.waitbutton()
    a.label('k_end'); a.closetext(); a.end()
    a.label('k_ng'); a.raw(K_NUGGET); a.label('k_beaten'); a.raw(copy_text(rom, fo(KEVIN_BANK, K_BEATEN)))
    hide_callback(a, me, 'cb_k', EV_REACHED_JOHTO, HIDE_JOHTO)
    me.add_object(S_COOLTRAINER_M, 37, 8, 0x08, 'k', flag=HIDE_JOHTO, pal_type=0xA0)
    base = place(rom, me, a, sp, bank)
    log.append('Route 25: Crystal\'s Cooltrainer Kevin (37,8): Nugget, then his battle, after $%03X (flag %03X), %02X:%04X' % (
        EV_REACHED_JOHTO, HIDE_JOHTO, bank, base))


GTN = 0x7E * 0x4000 + (0x596A - 0x4000)   # bank 7E GetTrainerName: "ld a,c / cp CAL" .. its Mystery Gift name path
GTN_OLD = bytes.fromhex('79fe0c201c' '3e00cd9d2ffa6baba7cdad2f280e' '3e00cd9d2f216cabcda259c3ad2f')


def cal_name_fix(rom, log):
    """GetTrainerName takes the Mystery Gift partner's name for every CAL while sMysteryGiftTrainerHouseFlag is on,
    and that save area is never cleared (a fresh save is all $FF): CAL 3 was shown as garbage.  Rewritten in place
    (same 33 bytes, bank 7E is full): only CAL 2, the Mystery Gift trainer, reads it."""
    assert bytes(rom[GTN:GTN + 33]) == GTN_OLD, bytes(rom[GTN:GTN + 33]).hex()
    normal = GTN + 33                                                   # the class's own name
    c = bytearray()
    c += bytes([0x79, 0xFE, CAL, 0x20, 0])                              # ld a,c / cp CAL / jr nz,normal
    j1 = len(c) - 1
    c += bytes([0x78, 0xFE, 0x02, 0x20, 0])                             # ld a,b / cp 2 / jr nz,normal
    j2 = len(c) - 1
    c += bytes.fromhex('afcd9d2f' 'fa6baba7' '2809')                    # OpenSRAM 0 / flag / jr z,.close
    c += bytes.fromhex('216cabcda259c3ad2f')                            # partner's name / jp CloseSRAM
    c += bytes.fromhex('cdad2f')                                        # .close: CloseSRAM
    c += bytes(33 - len(c))
    for k in (j1, j2): c[k] = (33 - (k + 1)) & 0xFF
    assert len(c) == 33
    rom[GTN:GTN + 33] = c
    log.append('GetTrainerName (7E:596A): the Mystery Gift partner\'s name only for CAL 2')


def apply(rom, log):
    sp = Space(rom)
    f, n = bank_free_tail(rom, FREE); sp.set_area(FREE, f + 16, FREE * 0x4000 + 0x4000)
    manager(rom, sp, log)
    receptionist(rom, sp, log)
    diner(rom, sp, log)
    kevin(rom, sp, log)
    cal_name_fix(rom, log)
