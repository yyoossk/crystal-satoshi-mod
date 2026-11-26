#!/usr/bin/env python3
"""Phase 130 (2026-11-27):
 1. Pokémon Center: after talking to the nurse (healing or not), the player turns to face down, so mashing A does not
    start the nurse's talk again.  2F:4137 (pause 10 / waitbutton / closetext / end) -> bank $8E: the same, then
    turnobject PLAYER, DOWN.
 2. Options (せってい): the 「プリントの こさ」 row (Game Boy Printer darkness) becomes 「かいふく アニメ」 みる / みない.
    With みない the nurse heals at once (no turning, no healing machine, no jingle).  Stored in wOptions2 ($CFC5) bit 3
    (bit 0 = menu account; bits 1-2 used by the kit).  The printer keeps its darkness (no longer changed here).
usage: build_phase130.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from jpchar import encode

FREE_BANK = 0x8E
OPT_BANK = 0x39
OPT_TABLE = 0x7E40              # the options jumptable (kit; 8 entries)
OPT_PRINT = 4
OPTIONS2, HEAL_BIT = 0xCFC5, 3
SCRIPT_VAR = 0xC2DD
STD = 0x2F


def e(s): return encode(s).rstrip(b'\x50')
def w16(v): return bytes([v & 0xFF, v >> 8])


def expect(rom, o, hexs):
    b = bytes.fromhex(hexs.replace(' ', ''))
    assert rom[o:o + len(b)] == b, (hex(o), rom[o:o + len(b)].hex(' '), hexs)


class Free:
    def __init__(s, rom, bank, margin=2):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
        s.end = (bank + 1) * 0x4000
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        assert s.o + len(data) <= s.end, (hex(s.bank), len(data))
        a = s.addr(); s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


def main():
    src, outrom, outips = sys.argv[1:4]
    orig = open(JP_BASE, 'rb').read()
    rom = bytearray(open(src, 'rb').read()); log = []
    f8 = Free(rom, FREE_BANK)

    # ---- nurse script (std bank $2F)
    expect(rom, fo(STD, 0x40FA), '0f 9d 00 75 fe 02 8a 0a 0f 1b 00 7e 00 00 15 00 0f 3e 00 8a 1e 0f 3d 00 75 fe 00 8a 0a 9c')
    expect(rom, fo(STD, 0x4137), '8a 0a 53 49 90')
    get_var = f8.put(bytes([0xFA]) + w16(OPTIONS2) + bytes([0xE6, 1 << HEAL_BIT, 0xEA]) + w16(SCRIPT_VAR) + b'\xC9')
    anim = bytes(rom[fo(STD, 0x40FD):fo(STD, 0x4117)])               # turnobject .. pause 10 (the healing machine)
    base = f8.addr()
    body_len = 4 + 3 + len(anim) + 4
    fast = base + body_len
    heal = (bytes([0x0E, FREE_BANK]) + w16(get_var) +                  # callasm get_var
            bytes([0x09]) + w16(fast) +                                # iftrue .fast
            anim + bytes([0x04, STD]) + w16(0x4117))                   # farsjump back
    assert len(heal) == body_len
    assert f8.put(heal) == base
    f8.put(bytes([0x0F, 0x1B, 0x00, 0x04, STD]) + w16(0x4117))         # .fast: special HealParty
    rom[fo(STD, 0x40FD):fo(STD, 0x40FD) + 4] = bytes([0x04, FREE_BANK]) + w16(base)
    end = f8.put(bytes([0x8A, 0x0A, 0x53, 0x49, 0x75, 0x00, 0x00, 0x90]))  # pause, waitbutton, closetext, face down, end
    rom[fo(STD, 0x4137):fo(STD, 0x4137) + 4] = bytes([0x04, FREE_BANK]) + w16(end)
    log.append('Nurse: heal %02X:%04X (skip if the option is set), end + face down %02X:%04X' % (FREE_BANK, base, FREE_BANK, end))

    # ---- options: the label and the handler
    old, new = e('プリントの　こさ'), e('かいふく　アニメ')
    assert len(old) == len(new)
    s0 = fo(OPT_BANK, 0x424A); i = rom.find(old, s0, s0 + 0x40); assert i > 0
    rom[i:i + len(old)] = new
    tb = fo(OPT_BANK, OPT_TABLE) + 2 * OPT_PRINT
    assert rom[tb:tb + 2] == w16(0x43E5), rom[tb:tb + 2].hex()
    f39 = Free(rom, OPT_BANK)
    s_on = f39.put(e('みる　　　') + b'\x50')
    s_off = f39.put(e('みない　　') + b'\x50')
    code = (bytes([0x21]) + w16(OPTIONS2) + bytes([0xF0, 0xA7, 0xE6, 0x30, 0x28, 0x04, 0x7E, 0xEE, 1 << HEAL_BIT, 0x77,
            0x11]) + w16(s_on) + bytes([0xCB, 0x46 | (HEAL_BIT << 3), 0x28, 0x03, 0x11]) + w16(s_off) +
            bytes([0x21, 0x5F, 0xC5, 0xCD, 0x57, 0x10, 0xA7, 0xC9]))
    h = f39.put(code)
    rom[tb:tb + 2] = w16(h)
    log.append('Options: 「かいふく アニメ」 (row 5) %02X:%04X' % (OPT_BANK, h))

    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
