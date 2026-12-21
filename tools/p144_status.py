"""Phase 144 part: the status cells after a ball is thrown from the PACK (report 2026-12-20).
 (a) Throwing a ball (_ReturnToBattle_UseBall, 09:74C0..74EA): GetMemSGBLayout sends the battle layout's attribute map
     (the HUD rows plain, palette 3 / 2), then CloseWindow puts back the tile map and wAttrmap with the status cells
     (VRAM bank 1 glyphs $7C-$7E, palette 6 / 5) but WaitBGMap sends only the tiles: VRAM kept the plain attributes,
     so the player's status showed the bank-0 tiles $7C-$7E (the HP bar's pieces) and the enemy's status, whose colour
     is set again only by the layout, was black.  After WaitBGMap / SetDefaultBGPAndOBP the status layout is done
     again (LayoutEnemy / LayoutPlayer: wAttrmap and the enemy's colour) and the status cells are sent with their tiles
     and attributes (CopyEnemy / CopyPlayer), with the automatic BG map transfer stopped, as in phase 133's level box.
(b) The party menu (_CGB_PartyMenu's end, the kit's StatusColor_Party, then ApplyAttrmap): the status cells' new
     attributes reach VRAM a few frames before the new tiles (WaitBGMap): after a status was cured (Parlyz Heal ...)
     the old status tiles showed for 2-3 frames with the other VRAM bank - garbled glyphs.  Before ApplyAttrmap the
     status cells whose attribute changes get the blank tile $7F in VRAM (asm/partycells.asm); the kit's stub at
     02:7C00 now goes on through a small stub at the end of bank 2.
"""
import os
from lib import *
from p132_vslide import _asm

HERE = os.path.dirname(os.path.abspath(__file__))

CODE_BANK = 0x8F
LAYOUT_ENEMY, LAYOUT_PLAYER = 0x7F37, 0x7F6E
COPY_ENEMY, COPY_PLAYER = 0x7E72, 0x7E68


def _fc(addr):          # farcall 96:addr
    return [0x3E, 0x96, 0x21, addr & 0xFF, addr >> 8, 0xCF]


def _put(rom, code):
    s, n = bank_free_tail(rom, CODE_BANK)
    s += 16
    assert n > len(code) + 32
    rom[s:s + len(code)] = bytes(code)
    return 0x4000 + s - CODE_BANK * 0x4000


def _status_fix():
    code = _fc(LAYOUT_ENEMY) + _fc(LAYOUT_PLAYER)
    code += [0xF0, 0xD4, 0xF5,          # ldh a,[hBGMapMode] / push af
             0xAF, 0xE0, 0xD4]          # hBGMapMode = 0
    code += _fc(COPY_ENEMY) + _fc(COPY_PLAYER)
    code += [0xF1, 0xE0, 0xD4, 0xC9]    # pop af / ldh [hBGMapMode],a / ret
    return code


def apply(rom, log):
    fo = lambda b, a: b * 0x4000 + a - 0x4000
    o = fo(0x09, 0x74DF)
    assert rom[o:o + 12] == bytes.fromhex('cde21bcd391dcdc231c3c532'), rom[o:o + 12].hex()
    code = [0xCD, 0x39, 0x1D,           # LoadStandardMenuHeader
            0xCD, 0xC2, 0x31,           # WaitBGMap
            0xCD, 0xC5, 0x32]           # SetDefaultBGPAndOBP
    code += _status_fix()
    a = _put(rom, code)
    rom[o + 3:o + 12] = bytes([0x3E, CODE_BANK, 0x21, a & 0xFF, a >> 8, 0xCF, 0xC9, 0x00, 0x00])
    log.append('ball from the PACK: the status cells sent again (09:74E2 -> %02X:%04X)' % (CODE_BANK, a))

    # (b) the party menu's status cells
    p = fo(0x02, 0x7C00)
    assert rom[p:p + 9] == bytes.fromhex('3e96216648cfc37056'), rom[p:p + 9].hex()
    s, n = bank_free_tail(rom, CODE_BANK)
    s += 16
    code = 0x4000 + s - CODE_BANK * 0x4000
    new, sym = _asm(os.path.join(HERE, 'asm', 'partycells.asm'), {'CODEM': code, 'BANKM': CODE_BANK}, bytes(rom))
    size = 0x100
    assert n > size + 32 and all(x == 0 for x in new[s + size:s + size + 16])
    rom[s:s + size] = new[s:s + size]
    pc = sym['PartyCells']
    t, n2 = bank_free_tail(rom, 0x02)
    t += 8
    assert n2 >= 8 + 9
    st = 0x4000 + t - 0x02 * 0x4000
    rom[t:t + 9] = bytes([0x3E, CODE_BANK, 0x21, pc & 0xFF, pc >> 8, 0xCF, 0xC3, 0x70, 0x56])
    rom[p + 6:p + 9] = bytes([0xC3, st & 0xFF, st >> 8])
    log.append('party menu: status cells blanked before ApplyAttrmap (02:7C06 -> 02:%04X -> %02X:%04X)' % (st, CODE_BANK, pc))
