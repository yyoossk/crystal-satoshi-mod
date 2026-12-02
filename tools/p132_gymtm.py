"""Phase 132 part: the Kanto gym leaders' TMs hold Red's moves (report: 「ジムの報酬でジムと関係のないわざマシンを
もらうのは違和感がある」, e.g. Misty giving Crystal's TM11 Sunny Day).
 The leaders whose Red TM move differs from Crystal's TM of the same number no longer give Crystal's TM: right after
 the badge they teach Red's move on the spot, like the Kanto TM balls (p131_tms): 「わざマシンNNの ○○を おしえて
 あげよう！」 + Red's description of the move + 「○○を おぼえさせるかい？」 (yes: the move tutor's party menu).
   Brock TM34 Bide (Crystal: Swagger) / Misty TM11 BubbleBeam (Sunny Day) / Lt. Surge TM24 Thunderbolt (DragonBreath) /
   Erika TM21 Mega Drain (Frustration) / Sabrina TM46 Psywave (Thief) / Giovanni TM27 Fissure (Return).
   Koga TM06 Toxic and Blaine TM38 Fire Blast are the same moves: unchanged (they give the TM).
 Saying no (or a Pokémon that can't learn it): the gym guide teaches it any time (phase 122, kept).
 The guide no longer stops the player on the way out (the leader already offered the move): phase 122's 12 coord
 scripts (phase 127's facing check in bank $8E) now end at once.
 Who can learn: phase 122's tables (the six moves are already there).
 Script hooks: the 4 bytes at each leader's 「giveitem TM / iffalse」 (bank $2E) and Giovanni's 「verbosegiveitem TM27」
 (bank $62, phase 17) become a farsjump to bank $8E."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from jpchar import encode

FREE_BANK = 0x8E
SPECIAL_MOVE_TUTOR = 131
GYMS_DOORS = ('PewterGym', 'CeruleanGym', 'VermilionGym', 'CeladonGym', 'SaffronGym', 'ViridianGym')


def tm_item(n): return 0xBE + n + (1 if n >= 5 else 0) + (1 if n >= 29 else 0)


def move_ids():
    d = {}; i = 0
    for l in open(PC + '/constants/move_constants.asm'):
        s = l.strip()
        if s.startswith('const_def'): i = 0
        m = re.match(r'const (\w+)', s)
        if m: d[m.group(1)] = i; i += 1
    return d


def T(s): return b'\x00' + encode(s + '<DONE>')


# leader, Red TM, move constant, (bank, address of giveitem / verbosegiveitem), where to go afterwards (None: end)
LEADERS = [
    ('タケシ', 34, 'BIDE', (0x2E, 0x6388), None,
     '{5C}34の　がまんを<LINE>おしえて　あげよう！<PARA>こうげき　されてる　とき<LINE>じっと　たえて<……>　あとで'
     '<CONT>いっきに　2ばいにして　かえす！<CONT>おもしろい　わざだ！<PARA>がまんを<LINE>おぼえさせるかい？',
     'そうか<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　ひとに<CONT>はなしかけて　くれ！',
     'これで　がまんも<LINE>ばっちりだ！'),
    ('カスミ', 11, 'BUBBLEBEAM', (0x2E, 0x63F3), None,
     '{5C}11の　バブルこうせんを<LINE>おしえて　あげる！<PARA>みずに　すむ　<POKEMON>に<LINE>つかって　あげて！'
     '<PARA>バブルこうせんを<LINE>おぼえさせる？',
     'そう<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　ひとに<CONT>はなしかけてね！',
     'これで　バブルこうせんも<LINE>ばっちりね！'),
    ('マチス', 24, 'THUNDERBOLT', (0x2E, 0x6461), None,
     '{5C}24は<LINE>でんき　ビりビり　10まんボルト<PARA>エレクトりック　<POKEMON>に<LINE>おしえて　あげマース！'
     '<PARA>10まんボルト<LINE>おぼえさせマスか？',
     'オーケー<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　ガイに<CONT>はなしかけて　くだサーイ！',
     'グレート！<LINE>10まんボルト　ばっちりネ！'),
    ('エリカ', 21, 'MEGA_DRAIN', (0x2E, 0x64DE), None,
     '{5C}21の　なかは<LINE>メガドレイン　です<PARA>あたえた　ダメージの　はんぶんが<LINE><POKEMON>の　えいように　なる'
     '<CONT>すばらしい　わざ　です<PARA>メガドレインを<LINE>おぼえさせますか？',
     'そうですか<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　かたに<CONT>おはなし　くださいね',
     'これで　メガドレインも<LINE>ばっちり　です'),
    ('ナツメ', 46, 'PSYWAVE', (0x2E, 0x655B), None,
     '{5C}46は　サイコウェーブ！<LINE>きょうりょくな　ねんぱが<CONT>おおきな　ダメージを　あたえるわ！'
     '<PARA>サイコウェーブを<LINE>おぼえさせる？',
     'そう<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　ひとに<CONT>はなしかけなさい',
     'これで　サイコウェーブも<LINE>ばっちりよ'),
    ('サカキ', 27, 'FISSURE', (0x62, 0x556D), (0x62, 0x557E),
     '{5C}27は　じわれ　だ！<LINE>じわれに　さそいこまれた　てきは<CONT>いちげきで　ダウン　する！<CONT>さいきょうの　わざだ！'
     '<PARA>じわれを<LINE>おぼえさせるか？',
     'ふん<……><PARA>おぼえさせたく　なったら<LINE>ジムの　いりぐちの　おとこに<CONT>はなしかけろ',
     '<……>　じわれを<LINE>うまく　つかうんだな'),
]


def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    MV = move_ids()
    sp = Space(rom)
    f, n = bank_free_tail(rom, FREE_BANK); sp.set_area(FREE_BANK, f + 16, FREE_BANK * 0x4000 + 0x4000)
    a = Asm(sp.here(FREE_BANK)); a.bank = FREE_BANK
    hooks = []
    for k, (who, tm, mv, (b, p), after, ask, no, ok) in enumerate(LEADERS):
        o = fo(b, p)
        if after is None:                                   # giveitem TM, 1 / iffalse full / setevent GOT
            assert rom[o:o + 3] == bytes([0x1F, tm_item(tm), 0x01]) and rom[o + 3] == 0x08 and rom[o + 6] == 0x33, \
                (who, rom[o:o + 10].hex(' '))
            got = rom[o + 7] | rom[o + 8] << 8
        else:                                               # verbosegiveitem TM, 1 / iffalse full
            assert rom[o:o + 3] == bytes([0x9D, tm_item(tm), 0x01]) and rom[o + 3] == 0x08, (who, rom[o:o + 10].hex(' '))
            got = None
        L = 'g%d' % k
        a.label(L)
        if got is not None: a.setevent(got)
        a.writetext(L + 'ask'); a.yesorno(); a.iffalse(L + 'no')
        a.db(0x15, MV[mv]); a.special(SPECIAL_MOVE_TUTOR); a.ifequal(0, L + 'ok')
        a.label(L + 'no'); a.writetext(L + 'tno'); a.waitbutton(); a.sjump(L + 'end')
        a.label(L + 'ok'); a.writetext(L + 'tok'); a.waitbutton()
        a.label(L + 'end')
        if after is None: a.closetext(); a.end()
        else: a.farsjump(*after)
        a.label(L + 'ask'); a.raw(T(ask))
        a.label(L + 'tno'); a.raw(T(no))
        a.label(L + 'tok'); a.raw(T(ok))
        hooks.append((o, L, who, tm, mv, got))
    base = a.base; blob = a.done(); assert sp.put(FREE_BANK, blob) == base
    for o, L, who, tm, mv, got in hooks:
        rom[o:o + 4] = bytes([0x04, FREE_BANK]) + w16(a.labels[L])
        log.append('  %s TM%02d %s: %02X:%04X -> %02X:%04X%s' % (who, tm, mv, o // 0x4000, 0x4000 + o % 0x4000, FREE_BANK,
                   a.labels[L], '' if got is None else ' (event %X)' % got))
    # the guides no longer stop the player at the doors (phase 122 coords, phase 127 facing check in bank $8E)
    from evedit import MapEvents
    nd = 0
    for g in GYMS_DOORS:
        me = MapEvents(rom, g)
        for c in me.coords:
            ref = c[3]
            p = ref[2] if isinstance(ref, tuple) and ref[0] == 'far' else ref[1] if isinstance(ref, tuple) else ref
            sb = ref[1] if isinstance(ref, tuple) and ref[0] == 'far' else me.sb
            o = fo(sb, p)
            if rom[o] == 0x04 and rom[o + 1] == FREE_BANK:
                t = fo(FREE_BANK, rom[o + 2] | rom[o + 3] << 8)
                if rom[t:t + 2] == bytes([0x1C, 0x09]):
                    rom[o] = 0x90; nd += 1
    assert nd == 12, nd
    log.append('Kanto gym leaders teach Red\'s TM move (%d leaders, %02X:%04X, %d bytes); guides no longer stop the '
               'player at the doors (%d coord scripts end)' % (len(LEADERS), FREE_BANK, base, len(blob), nd))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom); open(out, 'wb').write(rom); print('\n'.join(log))
