"""Phase 134 part: Dig (and the other SCY effects on the enemy's picture, which start at line 0) left the top line of a
tall picture behind (Nidoking's horn): line 0 is drawn with what the LCD handler writes during VBlank (table entries 144-153), not with the effect's table:
those entries now follow entry 0 (asm/dig0.asm).  33:417E's farcall (phase 133: VT_Hook) -> DZ_Hook, then VT_Hook."""
import os
from lib import fo, bank_free_tail
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E


def apply(rom, log):
    oh = fo(0x33, 0x417E)
    assert rom[oh:oh + 3] == bytes([0x3E, MAIN_BANK, 0x21]) and rom[oh + 5] == 0xCF, rom[oh:oh + 9].hex()
    vt = rom[oh + 3] | rom[oh + 4] << 8
    s = bank_free_tail(rom, MAIN_BANK)[0] + 16
    code = 0x4000 + s % 0x4000
    new, sym = _asm(os.path.join(HERE, 'asm', 'dig0.asm'), {'CODEM': code, 'BANKM': MAIN_BANK, 'VT_HOOK': vt}, bytes(rom))
    e = s + 0x40
    assert sym['DZ_Hook'] == code
    rom[s:e] = new[s:e]
    h = sym['DZ_Hook']
    rom[oh + 3:oh + 5] = bytes([h & 0xFF, h >> 8])
    log.append('SCY effects from line 0: table entries 144-153 follow entry 0 (asm/dig0.asm, 8E:%04X; 33:417E -> DZ_Hook)' % h)
