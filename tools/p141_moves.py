"""Phase 141 part: the move box of the battle menu (the kit's MovePower_Draw at 96:6200, src/movepower.asm)
  * Magnitude etc. showed no effectiveness: the kit shows it only for moves whose power byte is 2 or more, but Magnitude, Present,
    Return, Frustration, Flail / Reversal and Hidden Power keep 1 there (their power is worked out in battle).  These now show it
    (Hidden Power with its real type from the battle Pokémon's DVs; its type name too, the kit showed ノーマル).  Fixed-damage moves (Sonic Boom, Dragon Rage, Seismic Toss,
    Night Shade, Psywave, Super Fang) and the OHKO moves only check immunity in battle, so they show "×0" when the foe is immune and
    nothing otherwise; Counter / Mirror Coat / Bide nothing.
  * Dragon Rage showed "いりょく 40" (Sonic Boom 20): EFFECT_STATIC_DAMAGE keeps its damage in the power byte -> "ー".
  96:622A ld a,[c611] / cp 2 -> call MV_Power / nop / nop (a 15-byte routine in bank $96's free tail);
  96:628A ld a,[c611] / cp 2 / ret c -> farcall MV_Eff (asm/movefx.asm in bank $8F's free tail) / ret."""
import os, sys
from lib import fo, bank_free_tail
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))
BANK = 0x96
CBANK = 0x8F
# MV_Power: ld a,[c610] / cp EFFECT_STATIC_DAMAGE / jr z,.dash / ld a,[c611] / cp 2 / ret / .dash scf / ret
MV_POWER = bytes.fromhex('fa10c6fe292806fa11c6fe02c937c9')


def apply(rom, log):
    o1, o2 = fo(BANK, 0x622A), fo(BANK, 0x628A)
    assert rom[o1:o1 + 6] == bytes.fromhex('fa11c6fe0230'), rom[o1:o1 + 6].hex()
    assert rom[o2:o2 + 10] == bytes.fromhex('fa11c6fe02d8fa12c657'), rom[o2:o2 + 10].hex()
    t, n = bank_free_tail(rom, BANK)
    t += 4
    assert n >= 4 + len(MV_POWER)
    rom[t:t + len(MV_POWER)] = MV_POWER
    p = 0x4000 + t % 0x4000
    s = bank_free_tail(rom, CBANK)[0] + 16
    code = 0x4000 + s % 0x4000
    new, sym = _asm(os.path.join(HERE, 'asm', 'movefx.asm'), {'CODE': code, 'BANKM': CBANK}, bytes(rom))
    e = s + 0x140
    assert fo(CBANK, 0x8000) > e and new[e:e + 0x40] == rom[e:e + 0x40]
    rom[s:e] = new[s:e]
    q = sym['MV_Eff']
    rom[o1:o1 + 5] = bytes([0xCD, p & 0xFF, p >> 8, 0x00, 0x00])
    rom[o2:o2 + 7] = bytes([0x3E, CBANK, 0x21, q & 0xFF, q >> 8, 0xCF, 0xC9])
    log.append('move box: power "ー" for EFFECT_STATIC_DAMAGE, effectiveness for Magnitude/Present/Return/Frustration/Reversal/'
               'Hidden Power (its DV type), "×0" only for fixed-damage/OHKO (96:%04X, asm/movefx.asm 8F:%04X)' % (p, q))


if __name__ == '__main__':
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
