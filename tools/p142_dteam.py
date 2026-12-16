"""Phase 142 part: Double Team's afterimages left the top of the player's back picture (its tile row 6, lines 48-55)
and the enemy's feet (row 6) in one piece: phase 128 redraws the attacker's row-6 tiles (the row both pictures share,
kept out of the per-line SCX range) with one shift, taken from one line, while Double Team moves every other line the
other way.  Now every pixel row of that strip is shifted by its own line's amount (asm/dteam.asm, called from phase
128's TT_Hook instead of its one-value redraw); one-shift effects (Tackle ...) draw the same as before."""
import os
from lib import *
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E


def tt_symbols(rom):
    """phase 128's code in bank 8E: found by its Kern0 (16 x ld a,[bc] / ld [hli],a / inc bc), checked by re-assembly"""
    _, s0 = _asm(os.path.join(HERE, 'asm', 'tackle_tiles.asm'),
                 dict(CODE32=0x7000, CODEM=0x4000, BANKM=MAIN_BANK, OLD1=0x4000, OLD2=0x4000), bytes(0x8000 * 0x40))
    pat = bytes([0x0A, 0x22, 0x03]) * 16 + b'\xC9'
    B = MAIN_BANK * 0x4000
    i = rom.find(pat, B, B + 0x4000); assert i >= 0 and rom.find(pat, i + 1, B + 0x4000) < 0
    base = 0x4000 + (i - B) - (s0['Kern0'] - 0x4000)
    s = {k: v - 0x4000 + base for k, v in s0.items()}
    return s


def apply(rom, log):
    s = tt_symbols(rom)
    h = fo(MAIN_BANK, s['TT_Hook'])
    blk = bytes.fromhex('fae0d2fe012005fa37d21803fa2ed22f3c21e1d2be28')
    j = rom.find(blk, h, h + 0x60); assert j >= 0, 'TT_Hook block'
    done = j + len(blk) + 1 + rom[j + len(blk)]          # jr z, .done
    assert rom[j + len(blk) + 1] == 0x77 and rom[j + len(blk) + 2] == 0xCD
    f = bank_free_tail(rom, MAIN_BANK)[0] + 16; code = 0x4000 + f % 0x4000
    d = dict(CODEM=code, BANKM=MAIN_BANK, SIDEINFO=s['SideInfo'], SLOTPTR=s['SlotPtr'], GETDEST=s['GetDest'],
             HDMAOUT=s['HDMAOut'], WAITLY=s['WaitLY'])
    new, sym = _asm(os.path.join(HERE, 'asm', 'dteam.asm'), d, bytes(rom))
    diff = [i for i in range(len(rom)) if rom[i] != new[i]]
    assert diff and min(diff) >= f and max(diff) < (f // 0x4000 + 1) * 0x4000
    e = max(diff) + 1
    assert not any(rom[f:e]) or rom[f:e] == b'\xff' * (e - f)
    rom[f:e] = new[f:e]
    # .notfirst: call DT_Rows / jr .done (the rest of the old block: nop)
    end = j + len(blk) + 5                              # rel / ld [hl], a / call TT_Update -> jr .done
    assert rom[end] == 0x18
    end += 2
    c = bytes([0xCD, sym['DT_Rows'] & 0xFF, sym['DT_Rows'] >> 8])
    jr_at = j + 3
    rel = done - (jr_at + 2); assert -128 <= rel < 128
    rom[j:end] = c + bytes([0x18, rel & 0xFF]) + bytes(end - j - 5)
    log.append('Double Team etc.: the attacker\'s row-6 strip shifted row by row (asm/dteam.asm %02X:%04X, from TT_Hook %02X:%04X)'
               % (MAIN_BANK, code, MAIN_BANK, s['TT_Hook']))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
