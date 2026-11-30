#!/usr/bin/env python3
"""Phase 131 part (2026-11-30 「カントーのボールを全部初代の中身に」): the Kanto TM balls hold Red's TM moves.
 Crystal's TM of Red's number was in each Kanto ball; where Red's TM move differs (pokered data/maps/objects), the
 ball now holds "the Red TM": picking it up says 「わざマシンを みつけた！ なかには ○○が はいっている！ ○○を
 おぼえさせますか？」 and teaches Red's move to a Pokémon that can learn Red's TM (pokered tmhm lists, through
 phase 122's tutor wrapper: entries added to its table), with Crystal's move tutor (party menu, forgetting a move).
 Taught: the ball is gone (disappear LAST_TALKED sets its flag).  No / cancelled: the ball stays, to be used later.
 Mt. Moon 1F's Water Gun (phase 128) works the same way already (its own script).
 How: the item balls stay item balls (item = Crystal's TM item).  FindItemInBallScript (04:6136, every ball) starts
 with a farsjump to bank CODE: callasm Lookup (map group/number + the ball's item, wItemBallItemID $D034) -> a Red
 move (wScriptVar) and its name (wStringBuffer3 $D071); no entry: Crystal's `callasm TryReceiveItem` and back.
 Red TM balls that are the same move as Crystal's TM of that number (Silph 10F Earthquake, S.S. Anne B1F Rest,
 Mansion B1F Blizzard / SolarBeam, Power Plant Thunder, Safari West Double Team) are not changed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from jpchar import encode

CODE = 0x8E
WRAP_PTR = 0x8595                                     # predef CanLearnTMHMMove -> phase 122's wrapper (bank $20)
TUTOR_BANK = 0x20
SPECIAL_MOVE_TUTOR = 131
FIND_BALL = (0x04, 0x6136)                            # FindItemInBallScript: callasm TryReceiveItem (04:6182) ...
W_MAP_GROUP, W_MAP_NUMBER = 0xDC7B, 0xDC7C
W_ITEMBALL_ITEM = 0xD034
W_SCRIPT_VAR = 0xC2DD
W_SB3 = 0xD071

# (map group, number), (x, y), Crystal TM item number, Red move, Red TM number, place
BALLS = [
    ((7, 12), (57, 3), 4, 'WHIRLWIND', 4, '4ばんどうろ'),
    ((7, 13), (10, 15), 30, 'TELEPORT', 30, '9ばんどうろ'),
    ((7, 15), (10, 5), 45, 'THUNDER_WAVE', 45, '24ばんどうろ'),
    ((7, 16), (22, 2), 19, 'SEISMIC_TOSS', 19, '25ばんどうろ'),
    ((17, 3), (18, 5), 20, 'RAGE', 20, '15ばんどうろ'),
    ((18, 2), (14, 35), 16, 'PAY_DAY', 16, '12ばんどうろ'),
    ((26, 22), (6, 12), 7, 'HORN_DRILL', 7, 'ロケットだんのアジト B2F'),
    ((26, 23), (26, 17), 10, 'DOUBLE_EDGE', 10, 'ロケットだんのアジト B3F'),
    ((26, 24), (9, 4), 2, 'RAZOR_WIND', 2, 'ロケットだんのアジト B4F'),
    ((26, 29), (2, 13), 9, 'TAKE_DOWN', 9, 'シルフカンパニー 5F'),
    ((26, 31), (24, 11), 3, 'SWORDS_DANCE', 3, 'シルフカンパニー 7F'),
    ((26, 39), (29, 5), 1, 'MEGA_PUNCH', 1, 'おつきみやま B2F'),
    ((26, 48), (12, 15), 8, 'BODY_SLAM', 8, 'サントアンヌごう 1Fの へや'),
    ((26, 62), (20, 32), 33, 'REFLECT', 33, 'むじんはつでんしょ'),
    ((26, 68), (11, 0), 43, 'SKY_ATTACK', 43, 'チャンピオンロード 1F'),
    ((26, 69), (27, 5), 17, 'SUBMISSION', 17, 'チャンピオンロード 2F'),
    ((26, 69), (9, 11), 5, 'MEGA_KICK', 5, 'チャンピオンロード 2F'),
    ((26, 70), (7, 7), 47, 'EXPLOSION', 47, 'チャンピオンロード 3F'),
    ((26, 90), (15, 12), 37, 'EGG_BOMB', 37, 'サファリゾーン ひがし'),
    ((26, 92), (19, 7), 40, 'SKULL_BASH', 40, 'サファリゾーン きた'),
]
NAMES = {'WHIRLWIND': 'ふきとばし', 'TELEPORT': 'テレポート', 'THUNDER_WAVE': 'でんじは', 'SEISMIC_TOSS': 'ちきゅうなげ',
         'RAGE': 'いかり', 'PAY_DAY': 'ネコにこばん', 'HORN_DRILL': 'つのドリル', 'DOUBLE_EDGE': 'すてみタックル',
         'RAZOR_WIND': 'かまいたち', 'TAKE_DOWN': 'とっしん', 'SWORDS_DANCE': 'つるぎのまい', 'MEGA_PUNCH': 'メガトンパンチ',
         'BODY_SLAM': 'のしかかり', 'REFLECT': 'リフレクター', 'SKY_ATTACK': 'ゴッドバード', 'SUBMISSION': 'じごくぐるま',
         'MEGA_KICK': 'メガトンキック', 'EXPLOSION': 'だいばくはつ', 'EGG_BOMB': 'タマゴばくだん', 'SKULL_BASH': 'ロケットずつき'}


def w16(v): return bytes([v & 0xFF, v >> 8])
def E(s): return encode(s).rstrip(b'\x50')


def tm_items():
    import re
    d = {}; n = 0
    for l in open(PC + '/constants/item_constants.asm'):
        m = re.match(r'\s*add_tm\s+(\w+)\s*;\s*([0-9a-f]+)', l)
        if m: n += 1; d[n] = int(m.group(2), 16)
    return d


def ball_check(rom, TMI):
    import mapdb_jp as MJ
    for key, (x, y), tm, mv, rtm, place in BALLS:
        at = attrs(rom, MJ.header(rom, *key))
        ev = parse_events(rom, at['scbank'], at['events'])
        hit = [o for p, o in ev['objs'] if (o[2] - 4, o[1] - 4) == (x, y)]
        assert len(hit) == 1, (key, x, y)
        o = hit[0]
        assert o[7] & 0x0F == 1, (key, x, y, 'not an item ball')
        assert rom[fo(at['scbank'], o[9] | o[10] << 8)] == TMI[tm], (key, x, y, tm)


def apply(rom, log):
    import build_phase122 as P122
    MV = P122.move_ids()
    TMI = tm_items()
    ball_check(rom, TMI)
    sp = Space(rom)
    f, n = bank_free_tail(rom, TUTOR_BANK); sp.set_area(TUTOR_BANK, f + 16, TUTOR_BANK * 0x4000 + 0x4000)

    # ---- who can learn: extend the tutor wrapper's table (phase 122 / 128) with Red's TM lists
    assert rom[WRAP_PTR + 2] == TUTOR_BANK
    wrap = fo(TUTOR_BANK, rom[WRAP_PTR] | rom[WRAP_PTR + 1] << 8)
    assert rom[wrap:wrap + 2] == b'\xd5\xfa' and rom[wrap + 5] == 0x21
    mt = fo(TUTOR_BANK, rom[wrap + 6] | rom[wrap + 7] << 8)
    ents = []
    while rom[mt]: ents.append(bytes(rom[mt:mt + 3])); mt += 3
    have = {e[0] for e in ents}
    added = []
    for key, xy, tm, mv, rtm, place in BALLS:
        m = MV[mv]
        if m in have: continue
        lst = bytes(P122.red_learners(mv)) + b'\xff'
        assert len(lst) > 1, mv
        la = sp.put(TUTOR_BANK, lst)
        ents.append(bytes([m]) + w16(la)); have.add(m); added.append((mv, len(lst) - 1))
    ta = sp.put(TUTOR_BANK, b''.join(ents) + b'\x00')
    rom[wrap + 6:wrap + 8] = w16(ta)
    log.append('tutor table %02X:%04X: + %s' % (TUTOR_BANK, ta, ', '.join('%s(%d)' % a for a in added)))

    # ---- bank CODE: the table, the lookup and the script
    sp.set_area(CODE, bank_free_tail(rom, CODE)[0] + 16, CODE * 0x4000 + 0x4000)
    a = Asm(sp.here(CODE)); a.bank = CODE
    # Lookup: wScriptVar = Red move (0: none); the move's name -> wStringBuffer3
    a.label('lookup')
    a.raw(bytes([0xFA]) + w16(W_MAP_GROUP) + b'\x47' + bytes([0xFA]) + w16(W_MAP_NUMBER) + b'\x4F' +
          bytes([0xFA]) + w16(W_ITEMBALL_ITEM) + b'\x57' + b'\x21'); a.dw('tab')
    a.label('lp'); a.raw(b'\x2A\xA7\x28'); a.raw(b'\x00'); i_none = len(a.b) - 1        # ld a,[hli]; and a; jr z,.none
    a.raw(b'\xB8\x20'); a.raw(b'\x00'); i_s3 = len(a.b) - 1                               # cp b; jr nz,.s3
    a.raw(b'\x2A\xB9\x20'); a.raw(b'\x00'); i_s2 = len(a.b) - 1                           # ld a,[hli]; cp c; jr nz,.s2
    a.raw(b'\x2A\xBA\x20'); a.raw(b'\x00'); i_s1 = len(a.b) - 1                           # ld a,[hli]; cp d; jr nz,.s1
    a.raw(b'\x2A\xEA' + w16(W_SCRIPT_VAR))                                                # ld a,[hli]; ld [wScriptVar],a
    a.raw(b'\x2A\x66\x6F\x11' + w16(W_SB3))                                               # ld a,[hli]; ld h,[hl]; ld l,a; ld de,SB3
    p_cp = len(a.b); a.raw(b'\x2A\x12\x13\xFE\x50\x20'); a.raw(bytes([(p_cp - (len(a.b) + 1)) & 0xFF])); a.raw(b'\xC9')
    p_s3 = len(a.b); a.raw(b'\x23'); p_s2 = len(a.b); a.raw(b'\x23'); p_s1 = len(a.b); a.raw(b'\x23\x23\x23\x18')
    a.raw(bytes([(a.labels['lp'] - a.base - (len(a.b) + 1)) & 0xFF]))
    p_none = len(a.b); a.raw(b'\xAF\xEA' + w16(W_SCRIPT_VAR) + b'\xC9')
    for i_, p_ in ((i_none, p_none), (i_s3, p_s3), (i_s2, p_s2), (i_s1, p_s1)):
        a.b[i_] = (p_ - (i_ + 1)) & 0xFF
    a.label('tab')
    for k, (key, xy, tm, mv, rtm, place) in enumerate(BALLS):
        a.db(key[0], key[1], TMI[tm], MV[mv]); a.dw('nm_' + mv)
    a.db(0)
    for mv in sorted({b[3] for b in BALLS}): a.label('nm_' + mv); a.raw(E(NAMES[mv]) + b'\x50')
    # the script (FindItemInBallScript's first 4 bytes jump here)
    fb, fa = FIND_BALL
    o = fo(fb, fa)
    assert rom[o:o + 4] == bytes([0x0E, 0x04, 0x82, 0x61]), rom[o:o + 8].hex(' ')
    a.label('ball'); a.callasm(CODE, 'lookup'); a.iftrue('tm')
    a.callasm(0x04, 0x6182); a.farsjump(fb, fa + 4)
    a.label('tm'); a.opentext(); a.writetext('t_find'); a.yesorno(); a.iffalse('no')
    a.callasm(CODE, 'lookup'); a.special(SPECIAL_MOVE_TUTOR); a.ifequal(0, 'ok')
    a.label('no'); a.writetext('t_keep'); a.waitbutton(); a.closetext(); a.end()
    a.label('ok'); a.closetext(); a.disappear(0xFE); a.end()
    ram = b'\x50' + bytes([0x01]) + w16(W_SB3)   # (end the text segment, then text_ram)
    a.label('t_find'); a.raw(b'\x00' + E('<PLAYER>は　わざマシンを　みつけた！<PARA>なかには　') + ram + b'\x00' +
                             E('が<LINE>はいっている！<PARA>') + ram + b'\x00' + E('を<LINE>おぼえさせますか？') + b'\x57')
    a.label('t_keep'); a.raw(b'\x00' + E('<PLAYER>は　わざマシンを<LINE>そのまま　のこしておいた') + b'\x57')
    base = a.base; blob = a.done(); assert sp.put(CODE, blob) == base
    rom[o:o + 4] = bytes([0x04, CODE]) + w16(a.labels['ball'])
    log.append('Kanto TM balls -> Red moves (%d balls): FindItemInBallScript %02X:%04X -> %02X:%04X (%d bytes)'
               % (len(BALLS), fb, fa, CODE, a.labels['ball'], len(blob)))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(out, 'wb').write(rom); print('\n'.join(log))
