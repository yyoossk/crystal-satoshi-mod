"""Phase 133 part: the row boundaries of the LY-table battle effects (phase 132's SCY slide: Splash, Withdraw, Body Slam;
phase 128's SCX: Tackle ...) were drawn with the last line's value for a frame now and then: the LCD interrupt that
writes the next line's value in the h-blank was held back, nearly always by the timer interrupt (00:0050 -> 3E20, which
only does mobile-adapter work, nothing while hFFE9 = 0).  While such an effect runs (hLCDCPointer != 0) and the mobile
adapter is not in use, the timer is stopped (rTAC bit 2), and started again when the effect is over (asm/vtimer.asm).
33:417E's farcall (phase 132: VY_Hook) -> VT_Hook = VT_Check, VY_Hook, VT_Check."""
import os
from lib import fo, bank_free_tail
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E


def apply(rom, log):
    oh = fo(0x33, 0x417E)
    assert rom[oh:oh + 3] == bytes([0x3E, MAIN_BANK, 0x21]) and rom[oh + 5] == 0xCF, rom[oh:oh + 9].hex()
    vy = rom[oh + 3] | rom[oh + 4] << 8
    s = bank_free_tail(rom, MAIN_BANK)[0] + 16
    code = 0x4000 + s % 0x4000
    new, sym = _asm(os.path.join(HERE, 'asm', 'vtimer.asm'), {'CODEM': code, 'BANKM': MAIN_BANK, 'VY_HOOK': vy}, bytes(rom))
    e = s + 0x80
    rom[s:e] = new[s:e]
    h = sym['VT_Hook']
    rom[oh + 3:oh + 5] = bytes([h & 0xFF, h >> 8])
    log.append('LY-table effects: timer stopped while they run (asm/vtimer.asm, 8E:%04X; 33:417E -> VT_Hook)' % h)
