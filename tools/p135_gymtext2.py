"""Phase 135 part: Misty's words still spoke of the TM as an item to use (「みずに すむ ポケモンに つかって あげて（ね）！」)
though she teaches BubbleBeam herself (phase 132 / 134): her offer (phase 134's text in bank $8E) and her words after the
gym (2E:6A64) now speak of the move.  The other leaders' offers / words after the gym were checked: none speaks of
using a TM (Koga / Blaine give real TMs)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail
from jpchar import encode

OFFER_OLD = 'バブルこうせんを<LINE>おしえて　あげる！<PARA>みずに　すむ　<POKEMON>に<LINE>つかって　あげて！' \
            '<PARA>バブルこうせんを<LINE>おぼえさせる？'
OFFER_NEW = 'バブルこうせんを<LINE>おしえて　あげる！<PARA>あわを　ふきつけて<LINE>こうげき　する' \
            '<CONT>みずの　わざよ！<PARA>バブルこうせんを<LINE>おぼえさせる？'
AFTER = (0x2E, 0x6A64)
AFTER_OLD = 'バブルこうせんは<LINE>あわで　こうげき　する<CONT>みずの　わざよ！' \
            '<PARA>みずに　すむ　<POKEMON>に<LINE>つかって　あげてね！'
AFTER_NEW = 'バブルこうせんは<LINE>あわで　こうげき　する<CONT>みずの　わざよ！' \
            '<PARA>みずの　<POKEMON>なら<LINE>うまく　つかえる　はず！'


def T(s): return b'\x00' + encode(s + '<DONE>')


def apply(rom, log):
    old = T(OFFER_OLD); new = T(OFFER_NEW)
    b0 = fo(0x8E, 0x4000)
    i = bytes(rom[b0:b0 + 0x4000]).find(old); assert i >= 0
    oa = 0x4000 + i; ref = bytes([0x4C, oa & 0xFF, oa >> 8])
    j = bytes(rom[b0:b0 + 0x4000]).find(ref); assert j >= 0 and bytes(rom[b0:b0 + 0x4000]).find(ref, j + 1) < 0
    f = bank_free_tail(rom, 0x8E)[0] + 16; na = 0x4000 + f % 0x4000
    rom[f:f + len(new)] = new
    rom[b0 + j + 1:b0 + j + 3] = bytes([na & 0xFF, na >> 8])
    log.append('  Misty offer: no "use it" (8E:%04X -> 8E:%04X)' % (oa, na))
    o = fo(*AFTER); old = T(AFTER_OLD); new = T(AFTER_NEW)
    assert bytes(rom[o:o + len(old)]) == old, rom[o:o + 16].hex()
    assert len(new) <= len(old), (len(new), len(old))
    rom[o:o + len(old)] = new + bytes(len(old) - len(new))
    log.append('  Misty after the gym: no "use it" (%02X:%04X, %d/%d bytes)' % (AFTER[0], AFTER[1], len(new), len(old)))
