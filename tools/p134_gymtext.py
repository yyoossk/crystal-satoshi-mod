"""Phase 134 part: the Kanto gym leaders' words about their TM (report from Tyo, Ver.1.4.3):
 - Misty, talked to after the gym, still explained Crystal's TM11 (Sunny Day): her after-text (2E:6A64) is now about
   BubbleBeam, the move she taught (phase 132).
 - Phase 132's 「わざマシンNNの ○○を おしえて あげよう！」 named Red's TM number (Lt. Surge: 「わざマシン24は … 10まんボルト」)
   though the bag's TM of that number holds another move in this game: the six leaders' offers no longer say a number
   (Brock / Misty / Lt. Surge / Erika / Sabrina / Giovanni; the texts are in bank $8E, rewritten there and repointed).
 Koga (TM06 Toxic) and Blaine (TM38 Fire Blast) give Crystal's TM of the same move: unchanged."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail
from jpchar import encode

FREE_BANK = 0x8E

# old start of the offer text (bank $8E, after the 00 text_start) -> new offer text
OFFERS = [
    ('タケシ', '{5C}34の　がまんを<LINE>おしえて　あげよう！',
     'がまんを<LINE>おしえて　あげよう！<PARA>こうげき　されてる　とき<LINE>じっと　たえて<……>　あとで'
     '<CONT>いっきに　2ばいにして　かえす！<CONT>おもしろい　わざだ！<PARA>がまんを<LINE>おぼえさせるかい？'),
    ('カスミ', '{5C}11の　バブルこうせんを',
     'バブルこうせんを<LINE>おしえて　あげる！<PARA>みずに　すむ　<POKEMON>に<LINE>つかって　あげて！'
     '<PARA>バブルこうせんを<LINE>おぼえさせる？'),
    ('マチス', '{5C}24は<LINE>でんき　ビりビり',
     'でんき　ビりビり<LINE>10まんボルトを　おしえマース！<PARA>エレクトりック　<POKEMON>に<LINE>ぴったり　ネ！'
     '<PARA>10まんボルト<LINE>おぼえさせマスか？'),
    ('エリカ', '{5C}21の　なかは<LINE>メガドレイン',
     'メガドレインを<LINE>おしえて　さしあげますわ<PARA>あたえた　ダメージの　はんぶんが<LINE><POKEMON>の　えいように　なる'
     '<CONT>すばらしい　わざ　です<PARA>メガドレインを<LINE>おぼえさせますか？'),
    ('ナツメ', '{5C}46は　サイコウェーブ！',
     'サイコウェーブを<LINE>おしえて　あげる！<PARA>きょうりょくな　ねんぱが<LINE>おおきな　ダメージを　あたえるわ！'
     '<PARA>サイコウェーブを<LINE>おぼえさせる？'),
    ('サカキ', '{5C}27は　じわれ　だ！',
     'じわれを<LINE>おしえて　やろう！<PARA>じわれに　さそいこまれた　てきは<LINE>いちげきで　ダウン　する！'
     '<CONT>さいきょうの　わざだ！<PARA>じわれを<LINE>おぼえさせるか？'),
]
MISTY_AFTER = (0x2E, 0x6A64)
MISTY_OLD = '{5C}11は　にほんばれを'
MISTY_NEW = ('バブルこうせんは<LINE>あわで　こうげき　する<CONT>みずの　わざよ！'
             '<PARA>みずに　すむ　<POKEMON>に<LINE>つかって　あげてね！')


def T(s): return b'\x00' + encode(s + '<DONE>')


def apply(rom, log):
    b0 = fo(FREE_BANK, 0x4000); bank = rom[b0:b0 + 0x4000]
    f, n = bank_free_tail(rom, FREE_BANK)
    p = f + 16
    for who, old, new in OFFERS:
        ob = b'\x00' + encode(old)
        i = bytes(bank).find(ob); assert i >= 0 and bytes(bank).find(ob, i + 1) < 0, who
        oa = 0x4000 + i
        ref = bytes([0x4C, oa & 0xFF, oa >> 8])
        j = bytes(bank).find(ref); assert j >= 0 and bytes(bank).find(ref, j + 1) < 0, who
        t = T(new); na = 0x4000 + p % 0x4000
        assert p + len(t) <= FREE_BANK * 0x4000 + 0x4000
        rom[p:p + len(t)] = t; p += len(t)
        rom[b0 + j + 1:b0 + j + 3] = bytes([na & 0xFF, na >> 8])
        log.append('  %s: offer text %02X:%04X -> %02X:%04X (no TM number)' % (who, FREE_BANK, oa, FREE_BANK, na))
    o = fo(*MISTY_AFTER)
    old = b'\x00' + encode(MISTY_OLD)
    assert rom[o:o + len(old)] == old, rom[o:o + 12].hex()
    end = rom.index(encode('<DONE>'), o) + len(encode('<DONE>'))
    t = T(MISTY_NEW); assert len(t) <= end - o, (len(t), end - o)
    rom[o:o + len(t)] = t
    log.append('  Misty after the gym: BubbleBeam instead of Sunny Day (%02X:%04X, %d/%d bytes)'
               % (MISTY_AFTER[0], MISTY_AFTER[1], len(t), end - o))
    log.append('Kanto gym leaders\' TM words fixed (offers at %02X:%04X-)' % (FREE_BANK, 0x4000 + (f + 16) % 0x4000))


if __name__ == '__main__':
    from lib import fix_checksum
    src, out = sys.argv[1:3]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom); open(out, 'wb').write(rom); print('\n'.join(log))
