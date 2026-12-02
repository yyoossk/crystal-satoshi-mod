#!/usr/bin/env python3
"""Phase 132 part: battle effects that move one side's picture up / down (SCY: Withdraw, Splash / Bounce Down, Dig,
Acid Armor, Night Shade ...) left the attacker's row-6 part behind (Squirtle's feet, Magikarp's crest): see
asm/vslide.asm.  Builds on phase 128 (asm/tackle_tiles.asm, already in the ROM):
 32:NT_Customs1/2 "cp LOW(rSCX) / jp nz, OLD1/2" -> jp nz, VY_Customs1/2 (bank $32; others still go to OLD1/2);
 33:417E farcall TT_Hook -> farcall VY_Hook, 33:4184 call BattleAnimDelayFrame -> nop (VY_Hook does it)."""
import os, sys, re, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail
from build_phase52 import rgbds

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E
DELAY = 0x41EC


def _w16(v): return bytes([v & 0xFF, v >> 8])


def _asm(src, defs, rom_in):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/in.gbc', 'wb').write(rom_in)
        args = [rgbds('rgbasm')]
        for k, v in defs.items(): args += ['-D', '%s=$%X' % (k, v)]
        subprocess.run(args + ['-o', d + '/a.o', src], check=True)
        subprocess.run([rgbds('rgblink'), '-O', d + '/in.gbc', '-o', d + '/out.gbc', '-n', d + '/out.sym', d + '/a.o'],
                       check=True)
        new = open(d + '/out.gbc', 'rb').read()
        sym = {l.split()[1]: int(l.split()[0].split(':')[1], 16) for l in open(d + '/out.sym')
               if re.match(r'[0-9a-f]+:[0-9a-f]+ ', l)}
    return new, sym


def _tt_symbols(rom):
    """phase 128's routines: from its farcall at 33:417E (TT_Hook) and a re-assembly of tackle_tiles.asm"""
    oh = fo(0x33, 0x417E)
    assert rom[oh:oh + 3] == bytes([0x3E, MAIN_BANK, 0x21]) and rom[oh + 5] == 0xCF, rom[oh:oh + 9].hex()
    assert rom[oh + 6:oh + 9] == bytes([0xCD]) + _w16(DELAY), rom[oh + 6:oh + 9].hex()
    hook = rom[oh + 3] | rom[oh + 4] << 8
    o1, o2 = fo(0x32, 0x4E6D), fo(0x32, 0x4E83)
    nt1 = rom[o1 + 1] | rom[o1 + 2] << 8; nt2 = rom[o2 + 1] | rom[o2 + 2] << 8
    p1, p2 = fo(0x32, nt1), fo(0x32, nt2)
    assert rom[p1:p1 + 3] == bytes([0xFE, 0x43, 0xC2]) and rom[p2:p2 + 3] == bytes([0xFE, 0x43, 0xC2])
    old1 = rom[p1 + 3] | rom[p1 + 4] << 8; old2 = rom[p2 + 3] | rom[p2 + 4] << 8
    _, s0 = _asm(os.path.join(HERE, 'asm', 'tackle_tiles.asm'),
                 dict(CODE32=0x7000, CODEM=0x4000, BANKM=MAIN_BANK, OLD1=old1, OLD2=old2), bytes(0x8000 * 0x40))
    base = hook - (s0['TT_Hook'] - 0x4000)
    new, s1 = _asm(os.path.join(HERE, 'asm', 'tackle_tiles.asm'),
                   dict(CODE32=nt1, CODEM=base, BANKM=MAIN_BANK, OLD1=old1, OLD2=old2), bytes(rom))
    a, b = fo(MAIN_BANK, base), fo(MAIN_BANK, s1['WaitLY']) + 12
    assert new[a:b] == rom[a:b], 'phase 128 code is not where expected'
    return dict(TT_HOOK=s1['TT_Hook'], TT_RESTORE=s1['TT_Restore'], HDMA_OUT=s1['HDMAOut'], WAIT_LY=s1['WaitLY'],
                OLD1=old1, OLD2=old2), (p1 + 3, p2 + 3), oh


def apply(rom, log):
    tt, (j1, j2), oh = _tt_symbols(rom)
    f32 = bank_free_tail(rom, 0x32)[0] + 2; fm = bank_free_tail(rom, MAIN_BANK)[0] + 2
    a32 = 0x4000 + f32 - 0x32 * 0x4000; am = 0x4000 + fm - MAIN_BANK * 0x4000
    defs = dict(tt, CODE32=a32, CODEM=am, BANKM=MAIN_BANK, DELAY_FRAME=DELAY)
    new, sym = _asm(os.path.join(HERE, 'asm', 'vslide.asm'), defs, bytes(rom))
    for i in (i for i in range(len(rom)) if rom[i] != new[i]):
        assert f32 <= i < 0x33 * 0x4000 or fm <= i < (MAIN_BANK + 1) * 0x4000, hex(i)
    rom[:] = new
    rom[j1:j1 + 2] = _w16(sym['VY_Customs1']); rom[j2:j2 + 2] = _w16(sym['VY_Customs2'])
    rom[oh + 3:oh + 5] = _w16(sym['VY_Hook'])
    rom[oh + 6:oh + 9] = bytes(3)
    log.append('vertical slide (SCY) effects: 32:%04X (VY_Customs1/2), %02X:%04X (VY_Setup %04X, VY_Hook %04X)' %
               (a32, MAIN_BANK, am, sym['VY_Setup'], sym['VY_Hook']))


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log)
    from lib import fix_checksum
    fix_checksum(rom)
    open(dst, 'wb').write(rom); print('\n'.join(log))
