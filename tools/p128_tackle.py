#!/usr/bin/env python3
"""Phase 128 part: tackle-type battle effects (asm/tackle_tiles.asm), and Tackle's anim_call (32:6282 -> 7C37).
 The player's / enemy's pictures share tile row 6; phase 126 left the overlapping lines out of the SCX range, so the
 top of a tall back picture (Nidoking ...) stayed behind while the rest moved.  Now row 6 is out of the SCX range for
 both sides and the attacker's row-6 tiles are redrawn shifted (HBlank DMA) every frame; a spare VRAM bank-1 tile
 ($70) is put in the blank cell beside the picture for what moves out of it; all is put back when the effect ends.
 Hooks: 32:4E6D / 32:4E83 (BattleBGEffect_SetLCDStatCustoms1 / 2, phase 126 jumps) -> NT_Customs1 / 2 (bank $32);
        33:417E (call PushLYOverrides; call BattleAnimRequestPals in the animation frame loop) -> farcall TT_Hook.
 RAM: WRAM bank 5 $D1A0-$D1FF and $D2A0-$D2E5 (unused gaps; wLYOverrides / wLYOverridesBackup are cleared only to
 $D190 / $D290, the animation objects start at $D300)."""
import os, sys, re, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail
from build_phase52 import rgbds

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E


def _w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    o1, o2, oh = fo(0x32, 0x4E6D), fo(0x32, 0x4E83), fo(0x33, 0x417E)
    assert rom[o1] == 0xC3 and rom[o2] == 0xC3, (rom[o1:o1 + 3].hex(), rom[o2:o2 + 3].hex())
    old1 = rom[o1 + 1] | rom[o1 + 2] << 8; old2 = rom[o2 + 1] | rom[o2 + 2] << 8
    assert rom[oh:oh + 6] == bytes.fromhex('cd993acdd341'), rom[oh:oh + 6].hex()
    f32 = bank_free_tail(rom, 0x32)[0] + 2; fm = bank_free_tail(rom, MAIN_BANK)[0] + 2
    a32 = 0x4000 + f32 - 0x32 * 0x4000; am = 0x4000 + fm - MAIN_BANK * 0x4000
    with tempfile.TemporaryDirectory() as d:
        open(d + '/in.gbc', 'wb').write(rom)
        defs = dict(CODE32=a32, CODEM=am, BANKM=MAIN_BANK, OLD1=old1, OLD2=old2)
        args = [rgbds('rgbasm')]
        if os.environ.get('TT_DEBUG'): defs['DEBUG'] = 1
        if os.environ.get('TT_NOUPD'): defs['NOUPD'] = 1
        if os.environ.get('TT_NOHDMA'): defs['NOHDMA'] = 1
        for k, v in defs.items(): args += ['-D', '%s=$%X' % (k, v)]
        subprocess.run(args + ['-o', d + '/a.o', os.path.join(HERE, 'asm', 'tackle_tiles.asm')], check=True)
        subprocess.run([rgbds('rgblink'), '-O', d + '/in.gbc', '-o', d + '/out.gbc', '-n', d + '/out.sym', d + '/a.o'],
                       check=True)
        new = open(d + '/out.gbc', 'rb').read()
        sym = {l.split()[1]: int(l.split()[0].split(':')[1], 16) for l in open(d + '/out.sym')
               if re.match(r'[0-9a-f]+:[0-9a-f]+ ', l)}
    for i in (i for i in range(len(rom)) if rom[i] != new[i]):
        assert f32 <= i < 0x33 * 0x4000 or fm <= i < (MAIN_BANK + 1) * 0x4000, hex(i)
    rom[:] = new
    rom[o1 + 1:o1 + 3] = _w16(sym['NT_Customs1']); rom[o2 + 1:o2 + 3] = _w16(sym['NT_Customs2'])
    rom[oh:oh + 6] = bytes([0x3E, MAIN_BANK, 0x21]) + _w16(sym['TT_Hook']) + bytes([0xCF])
    # Tackle's script: phase 120 meant to call BattleAnim_TargetObj_1Row (32:7C37, the documented Crystal fix) but
    # called BattleAnim_ShowMon_0 (32:7C47): the target's feet row was not made into the shaking object and the rest of
    # its picture stayed behind while it was hit.
    ot = 0xCA27F
    assert rom[ot:ot + 7] == bytes.fromhex('d101fe477cf024'), rom[ot:ot + 7].hex()
    assert rom[fo(0x32, 0x7C37):fo(0x32, 0x7C37) + 8] == bytes.fromhex('d9f011000000' '06ff')
    rom[ot + 3] = 0x37
    if os.environ.get('TT_SYM'): log.append(repr({k: hex(v) for k, v in sym.items()}))
    log.append('tackle tiles: 32:%04X (NT_Customs1/2), %02X:%04X (TT_Setup %04X, TT_Hook %04X)' %
               (a32, MAIN_BANK, am, sym['TT_Setup'], sym['TT_Hook']))


if __name__ == '__main__':
    import zlib
    src, dst = sys.argv[1], sys.argv[2]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log)
    from lib import fix_checksum
    fix_checksum(rom)
    open(dst, 'wb').write(rom); print('\n'.join(log))
