#!/usr/bin/env python3
"""Phase 135 part: Celadon Dept. Store (report on Ver.1.4.4).
 * 5F: HP Up (マックスアップ) sold again, as in Blue / Pikachu (HP UP, PROTEIN, IRON, CARBOS, CALCIUM).
 * 2F TM counter: Crystal's TM of Red's number (TM33 Ice Punch for Red's Reflect, ...) was sold for 8 of Red's 9 TMs.
   Now only TM32 Double Team (the same move) is sold; the clerk teaches the other 8 Red moves on the spot for Red's
   TM price (Mega Punch 3000, Razor Wind 2000, Mega Kick 3000, Horn Drill 2000, Take Down 3000, Submission 3000,
   Reflect 1000, Egg Bomb 2000 yen; paid only once the move is learned), through Crystal's move tutor
   (the lists of who can learn: phase 122 / p131_tms).  Menu: buy a TM / be taught a move / quit.
 * 3F clerk: gave Crystal's TM18 (Rain Dance) and then offered to teach Counter.  He now teaches Counter at once
   (like the Kanto gym leaders, p132_gymtm); afterwards phase 122's script teaches it any time.
 * Roof girl: gave Crystal's TM13 / TM48 / TM49 (Snore / Fire Punch / Fury Cutter) and then offered Red's move; the
   explanation after the TM ran on into the next drink's lines (water -> 「サイコソーダ くれるの？」, lemonade -> broken
   box).  She now teaches Red's move (Ice Beam / Rock Slide / Tri Attack) for the drink, with the right lines.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from jpchar import encode

BANK = 0x68                            # phase 41's Celadon events
NEW = 0x8F
SPECIAL_MOVE_TUTOR = 131
MART_TABLE = 0x164C3
HP_UP, PROTEIN, IRON, CARBOS, CALCIUM = 0x1A, 0x1B, 0x1C, 0x1D, 0x1F
TM_DOUBLE_TEAM = 0xBE + 32 + 2
FL_TM18, FL_DRINK = 0x09C8, (0x09C9, 0x09CA, 0x09CB)
DRINKS = ((0x2E, 'おいしいみず', 'ごちそう　さま！', 'ICE_BEAM', 'れいとうビーム', 'こおらせる'),
          (0x2F, 'サイコソーダ', 'ごちそうさま！', 'ROCK_SLIDE', 'いわなだれ', 'ひるませる'),
          (0x30, 'ミックスオレ', 'ごちそうさま！', 'TRI_ATTACK', 'トライアタック', 'まひ　させる'))
TEACH = (('MEGA_PUNCH', 'メガトンパンチ', 3000), ('RAZOR_WIND', 'かまいたち', 2000), ('MEGA_KICK', 'メガトンキック', 3000),
         ('HORN_DRILL', 'つのドリル', 2000), ('TAKE_DOWN', 'とっしん', 3000), ('SUBMISSION', 'じごくぐるま', 3000),
         ('REFLECT', 'リフレクター', 1000), ('EGG_BOMB', 'タマゴばくだん', 2000))


def T(s): return b'\x00' + encode(s + '<DONE>')
def E(s): return encode(s)
def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    import build_phase122 as P122
    MV = P122.move_ids()
    def r16(o): return rom[o] | rom[o + 1] << 8
    # ---- marts: 24 (2F TMs) -> Double Team only; 28 (5F vitamins) + HP Up.  Both in mart 24's old list.
    m24, m28 = r16(MART_TABLE + 48), r16(MART_TABLE + 56)
    o24 = fo(5, m24); assert rom[o24] == 9 and rom[o24 + 10] == 0xFF, rom[o24:o24 + 11].hex()
    assert rom[fo(5, m28)] == 4
    new24 = bytes([1, TM_DOUBLE_TEAM, 0xFF]); new28 = bytes([5, HP_UP, PROTEIN, IRON, CARBOS, CALCIUM, 0xFF])
    assert rom[fo(5, m24) + 1] == TM_DOUBLE_TEAM
    rom[o24:o24 + 11] = new24 + new28 + b'\x00'
    rom[MART_TABLE + 56:MART_TABLE + 58] = w16(m24 + 3)
    log.append('marts: 2F TMs = TM32 only, 5F + HP Up (5:%04X)' % m24)

    sp = Space(rom)
    f, n = bank_free_tail(rom, NEW); sp.set_area(NEW, f + 16, NEW * 0x4000 + 0x4000)
    a = Asm(sp.here(NEW)); a.bank = NEW; tx = {}
    B = rom[BANK * 0x4000:BANK * 0x4000 + 0x4000]
    def find(pat):
        i = bytes(B).find(pat); assert i >= 0 and bytes(B).find(pat, i + 1) < 0, pat.hex(' '); return BANK * 0x4000 + i
    hooks = []

    # ---- 2F TM clerk
    o2 = find(bytes([0x6A, 0x47, 0x93, 0x00, 24, 0x00, 0x49, 0x90])) + 2
    hooks.append((o2, 'tm2'))
    menus = {}
    def M(lab, items):
        a.db(0x4F); a.dw(lab + 'h'); a.db(0x58); a.db(0x50)                          # loadmenu ; verticalmenu ; closewindow
        menus[lab] = items
    a.label('tm2'); a.writetext('tm_hi')
    a.label('tm_top'); M('m_top', ['わざマシンを　かう', 'わざを　おしえてもらう', 'やめる'])
    a.ifequal(1, 'tm_buy'); a.ifequal(2, 'tm_teach'); a.sjump('tm_bye')
    a.label('tm_buy'); a.db(0x93, 0x00); a.dw(24); a.closetext(); a.end()
    a.label('tm_teach'); a.writetext('tm_which')
    a.label('tm_p1'); M('m_p1', [t[1] for t in TEACH[:4]] + ['つぎへ'])
    for k in range(4): a.ifequal(k + 1, 'mv%d' % k)
    a.ifequal(5, 'tm_p2'); a.sjump('tm_bye')
    a.label('tm_p2'); M('m_p2', [t[1] for t in TEACH[4:]] + ['もどる'])
    for k in range(4): a.ifequal(k + 1, 'mv%d' % (k + 4))
    a.ifequal(5, 'tm_p1'); a.sjump('tm_bye')
    for k, (mv, nm, pr) in enumerate(TEACH):
        a.label('mv%d' % k); a.writetext('pr%d' % k); a.yesorno(); a.iffalse('tm_bye')
        a.db(0x24, 0); a.raw(pr.to_bytes(3, 'big')); a.ifequal(2, 'tm_poor')         # checkmoney YOUR_MONEY ; HAVE_LESS
        a.db(0x15, MV[mv]); a.special(SPECIAL_MOVE_TUTOR); a.ifnotequal(0, 'tm_bye')
        a.db(0x23, 0); a.raw(pr.to_bytes(3, 'big')); a.sjump('tm_thx')               # takemoney
        tx['pr%d' % k] = T('%sは　%d円です<LINE>おしえて　もらいますか？' % (nm, pr))
    a.label('tm_poor'); a.writetext('tm_poor_t'); a.waitbutton(); a.closetext(); a.end()
    a.label('tm_thx'); a.writetext('tm_thx_t'); a.waitbutton(); a.closetext(); a.end()
    a.label('tm_bye'); a.writetext('tm_bye_t'); a.waitbutton(); a.closetext(); a.end()
    tx['tm_hi'] = T('いらっしゃいませ！<LINE>わざマシン　うりば　です<PARA>わざマシンに　ない　わざは<LINE>この　ばで　おしえて<CONT>さしあげます！')
    tx['tm_which'] = T('どの　わざを　おしえて<LINE>もらいますか？')
    tx['tm_poor_t'] = T('おかねが　たりない<LINE>ようですね<……>')
    tx['tm_thx_t'] = T('まいど　ありがとう<LINE>ございます！')
    tx['tm_bye_t'] = T('また　どうぞ！')

    # ---- 3F clerk: teach Counter instead of giving TM18
    o3 = find(b'\x54\x9d\xd1\x01\x08') - 3
    assert rom[o3] == 0x4C
    hooks.append((o3, 'c3'))
    a.label('c3'); a.writetext('c3_a'); a.setevent(FL_TM18)
    a.writetext('c3_q'); a.yesorno(); a.iffalse('c3_no')
    a.db(0x15, MV['COUNTER']); a.special(SPECIAL_MOVE_TUTOR); a.ifnotequal(0, 'c3_no')
    a.writetext('c3_ok'); a.waitbutton(); a.closetext(); a.end()
    a.label('c3_no'); a.writetext('t_later'); a.waitbutton(); a.closetext(); a.end()
    tx['c3_a'] = T('いらっしゃい！<LINE>いやあー！<CONT>ポケモン　やっと　おわったよ！<PARA>きみは　まだ　なの？<LINE>それじゃあ<CONT>いい　わざを　おしえて　あげよう<PARA>てんいんの　プレゼント　だけに<LINE>その　わざは<……><CONT>カウンター！　だよ！')
    tx['c3_q'] = T('カウンターを<LINE>おぼえさせる？')
    tx['c3_ok'] = T('それじゃ　がんばってね！')
    tx['t_later'] = T('そうか<……><PARA>おぼえさせたく　なったら<LINE>いつでも　はなしかけてね！')

    # ---- roof girl: teach Red's move for the drink
    for k, (it, dn, gs, mv, nm, eff) in enumerate(DRINKS):
        o_ = find(bytes([0x53, 0x20, it, 0x01, 0x9D])) - 3
        assert rom[o_] == 0x4C
        hooks.append((o_, 'g%d' % k))
        a.label('g%d' % k); a.writetext('g%dy' % k); a.db(0x20, it, 1); a.setevent(FL_DRINK[k])       # takeitem
        a.writetext('g%dq' % k); a.yesorno(); a.iffalse('g_no')
        a.db(0x15, MV[mv]); a.special(SPECIAL_MOVE_TUTOR); a.ifnotequal(0, 'g_no')
        a.writetext('g_ok'); a.waitbutton(); a.closetext(); a.end()
        tx['g%dy' % k] = T('わーい！<PARA>%s　くれるの？<PARA>%s<PARA>おれいに　わたしの　とっておきの<LINE>わざを　おしえて　あげるね！<PARA>%sは　たまに　あいてを<LINE>%s　ことが　あるの！'
                           % (dn, gs, nm, eff))
        tx['g%dq' % k] = T('%sを<LINE>おぼえさせる？' % nm)
    a.label('g_no'); a.writetext('g_no_t'); a.waitbutton(); a.closetext(); a.end()
    tx['g_ok'] = T('よかった！<LINE>たいせつに　してね！')
    tx['g_no_t'] = T('えー<……><PARA>おぼえさせたく　なったら<LINE>また　はなしかけてね！')

    for lab, items in menus.items():
        w = max(len(E(s)) for s in items) + 2
        a.label(lab + 'h'); a.db(0x40, 0, 0, 2 * len(items) + 1, w); a.dw(lab + 'd'); a.db(1)
        a.label(lab + 'd'); a.db(0x80, len(items)); a.raw(b''.join(E(s) + b'\x50' for s in items))
    for kk, v in tx.items(): a.label(kk); a.raw(v)
    base = a.base; blob = a.done(); assert sp.put(NEW, blob) == base
    for o, lab in hooks:
        rom[o:o + 4] = bytes([0x04, NEW]) + w16(a.labels[lab])
    log.append('Celadon Mart: 2F TM clerk teaches Red\'s 8 moves, 3F Counter, roof girl Ice Beam / Rock Slide / Tri Attack '
               '(%02X:%04X, %d bytes)' % (NEW, base, len(blob)))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(out, 'wb').write(rom); print('\n'.join(log))
