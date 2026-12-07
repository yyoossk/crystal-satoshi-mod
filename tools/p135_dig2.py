"""Phase 135 part: Dig on the player's side cut the top of the player's picture (Charmeleon's head) while it sank.
Phase 132's vslide (asm/vslide.asm) keeps row 6 (lines 48-55, shared by both pictures) out of the SCY range and
redraws the attacker's row-6 tiles each frame as SCY would show them.  But the lines below take their picture from
those same tiles when the picture moves down (line L shows BG line L + SCY): with the tiles redrawn (blank above the
sunk picture), the head was gone.  Dig (and Fly ...) first turns the other side's row-6 part into objects
(BattleAnim_TargetObj_2Row: BG cleared with $7F), so row 6 can be moved as a whole there, as in Crystal.
VY_Common's farcall VY_Setup (32:7EF5) -> VY_Gate (bank 8E): when the other side's row-6 tile in wTilemap is $7F
(enemy (12, 6) on the player's turn, player (2, 6) on the enemy's), vslide stays off (previous state put back) and
Crystal's range is used as it is; otherwise VY_Setup as before."""
from lib import fo, bank_free_tail

BANK = 0x8E
VY_COMMON_FAR = (0x32, 0x7EF5)          # 3E 8E 21 lo hi CF in VY_Common
W_TILEMAP = 0xC4A0


def apply(rom, log):
    o = fo(*VY_COMMON_FAR)
    assert rom[o] == 0x3E and rom[o + 1] == BANK and rom[o + 2] == 0x21 and rom[o + 5] == 0xCF, rom[o:o + 6].hex()
    setup = rom[o + 3] | rom[o + 4] << 8
    s = fo(BANK, setup)
    assert rom[s:s + 14] == bytes.fromhex('f070f53e05e070c5fae0d2e603c4'), rom[s:s + 16].hex()
    tt_restore = rom[s + 14] | rom[s + 15] << 8
    assert rom[s + 16:s + 21] == bytes.fromhex('fa98d2a7c4')
    vy_restore = rom[s + 21] | rom[s + 22] << 8
    enemy_r6 = W_TILEMAP + 6 * 20 + 12
    player_r6 = W_TILEMAP + 6 * 20 + 2
    f = bank_free_tail(rom, BANK)[0] + 16
    a = 0x4000 + f % 0x4000
    code = bytearray()
    code += bytes([0x78, 0xFE, 0x01])                                           # ld a, b ; cp 1
    code += bytes([0xFA, enemy_r6 & 0xFF, enemy_r6 >> 8, 0x28, 0x03])          # ld a, [enemy (12,6)] ; jr z, .chk
    code += bytes([0xFA, player_r6 & 0xFF, player_r6 >> 8])                    # ld a, [player (2,6)]
    code += bytes([0xFE, 0x7F, 0xC2, setup & 0xFF, setup >> 8])                 # .chk cp $7F ; jp nz, VY_Setup
    code += bytes([0xF0, 0x70, 0xF5, 0x3E, 0x05, 0xE0, 0x70])                  # rSVBK = 5
    code += bytes([0xFA, 0xE0, 0xD2, 0xE6, 0x03, 0xC4, tt_restore & 0xFF, tt_restore >> 8])
    code += bytes([0xFA, 0x98, 0xD2, 0xA7, 0xC4, vy_restore & 0xFF, vy_restore >> 8])
    code += bytes([0xAF, 0xEA, 0x98, 0xD2])                                    # wVYState = 0
    code += bytes([0xF1, 0xE0, 0x70, 0xC9])
    rom[f:f + len(code)] = code
    rom[o + 3] = a & 0xFF; rom[o + 4] = a >> 8
    log.append('vslide off while the other side\'s row 6 is objects (Dig ...): VY_Gate %X:%04X' % (BANK, a))
