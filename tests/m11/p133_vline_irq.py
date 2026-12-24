#!/usr/bin/env python3
"""Phase 133 part: the row boundaries of the LY-table battle effects (phase 132's SCY slide: Splash, Withdraw, Body
Slam ...; phase 128's SCX: Tackle ...) were drawn wrong for a frame now and then (line 56, 47, 95/96 ...): the LCD
handler's h-blank write came too late.  See asm/vline.asm.
 ROM0 $0050 (timer vector): ei / jp Timer;  $03CD (VBlank_CutsceneCGB's tail): interrupts stay on;
 $2061-$20D1 (the game timer, only called by VBlank at $0299): GameTimer2 (same counting, LCD-safe);
 phase 132's ReadPair (bank $8E) -> jp ReadPair2 (new, bank $8E's free tail)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_BANK = 0x8E
TIMER, TAIL, GAMETIMER, GT_END = 0x3E20, 0x03CD, 0x2061, 0x20D2
READPAIR_SIG = bytes.fromhex('c547f3f04f4f78e04ff040cb7f2806f041e60220fa2a572a5f79e04f')


def _w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    # what is replaced must be what it was
    assert rom[0x50:0x58] == bytes([0xC3]) + _w16(TIMER) + bytes(5), rom[0x50:0x58].hex()
    assert rom[0x3E20:0x3E28] == bytes.fromhex('f5c5d5e5f0e9a728'), 'timer handler'
    assert rom[TAIL:TAIL + 18] == bytes.fromhex('f3f00f47f1b047afe00f3e0fe0ff78e00fc9'), 'VBlank tail'
    assert rom[0x299:0x29C] == bytes([0xCD]) + _w16(GAMETIMER), 'VBlank: call GameTimer'
    assert rom[GAMETIMER:GAMETIMER + 15] == bytes.fromhex('00f070f53e01e070cd7020f1e070c9'), 'GameTimer'
    assert rom[0x2070:0x2075] == bytes.fromhex('facdc2a7c0') and rom[0x20C9:0x20D2] == bytes.fromhex('7ceab7d47deab8d4c9')
    s, e = MAIN_BANK * 0x4000, (MAIN_BANK + 1) * 0x4000
    hits = [i for i in range(s, e) if rom[i:i + len(READPAIR_SIG)] == READPAIR_SIG]
    assert len(hits) == 1, hits
    rp = hits[0]
    fm = bank_free_tail(rom, MAIN_BANK)[0] + 2
    am = 0x4000 + fm - s
    defs = dict(CODEM=am, BANKM=MAIN_BANK, TIMER=TIMER, TAIL=TAIL, GAMETIMER=GAMETIMER)
    new, sym = _asm(os.path.join(HERE, 'asm', 'vline.asm'), defs, bytes(rom))
    assert sym['GameTimer2End'] <= GT_END, hex(sym['GameTimer2End'])
    for i in (i for i in range(len(rom)) if rom[i] != new[i]):
        assert (0x50 <= i < 0x58 or TAIL <= i < TAIL + 18 or GAMETIMER <= i < GT_END or fm <= i < e), hex(i)
    parts = os.environ.get('P133_PARTS')
    if parts is not None:                       # (testing: only some of the changes)
        keep = {'v': (0x50, 0x58), 't': (TAIL, TAIL + 18), 'g': (GAMETIMER, GT_END)}
        for k, (a, b) in keep.items():
            if k not in parts: new = new[:a] + rom[a:b] + new[b:]
        if 'r' not in parts: os.environ['P133_NORP'] = '1'
    rom[:] = new
    # the rest of the old game timer: never reached
    if rom[GAMETIMER] == 0xFB: rom[sym['GameTimer2End']:GT_END] = bytes(GT_END - sym['GameTimer2End'])
    if not os.environ.get('P133_NORP'): rom[rp:rp + 3] = bytes([0xC3]) + _w16(sym['ReadPair2'])
    log.append('LY-table effects, late h-blank writes: ROM0 0050 (timer: ei), %04X (VBlank tail), %04X-%04X '
               '(GameTimer2), %02X:%04X (ReadPair -> ReadPair2 %02X:%04X)' %
               (TAIL, GAMETIMER, sym['GameTimer2End'] - 1, MAIN_BANK, 0x4000 + rp - s, MAIN_BANK, sym['ReadPair2']))


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    rom = bytearray(open(src, 'rb').read()); log = []
    apply(rom, log)
    from lib import fix_checksum
    fix_checksum(rom)
    open(dst, 'wb').write(rom); print('\n'.join(log))
