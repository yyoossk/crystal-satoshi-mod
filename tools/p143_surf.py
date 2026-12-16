#!/usr/bin/env python3
"""Phase 143 part: the surfing sprite in blue.
 Crystal's SPRITE_SURF (the Lapras-like sprite) takes the player's object palette, so with Satoshi's red (PAL_NPC_RED)
 it looked like a red Lapras.  While the player state is PLAYER_SURF (4) the player's sprite is drawn with the blue
 object palette (PAL_NPC_BLUE = OBJ palette 1), the Lapras colour; on land (or the Surfing Pikachu, state 8) it is
 the red one as before.  The check is made where the OAM attributes of each object are built (_UpdateSprites,
 01:5A2E: ld hl, OBJECT_PALETTE / ... / ld d, a / call 01:7F00 (the kit) / 6 nops): the 6 nops become
 "ld a, BANK / ld hl, Surf_Pal / rst FarCall", and Surf_Pal changes the palette bits of d only for the player's
 object struct ($D4C9) while wPlayerState ($D950) is PLAYER_SURF.  Nothing is stored, so warps, Fly, Dig / Escape
 Rope, Whirlpool, Waterfall, saving and Continue need nothing: the colour always follows the player state.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

BANK = 0x8F
SITE = fo(0x01, 0x5A2E)
W_PLAYER_STRUCT = 0xD4C9
W_PLAYER_STATE = 0xD950
PLAYER_SURF = 4
PAL_BLUE = 1


def apply(rom, log):
    want = bytes.fromhex('21060009577EE607B257CD007F000000000000')
    assert rom[SITE:SITE + len(want)] == want, rom[SITE:SITE + len(want)].hex()
    o = bank_free_tail(rom, BANK)[0] + 4
    a = 0x4000 + o % 0x4000
    code = bytes([
        0x78, 0xFE, W_PLAYER_STRUCT >> 8, 0xC0,              # ld a, b / cp HIGH / ret nz
        0x79, 0xFE, W_PLAYER_STRUCT & 0xFF, 0xC0,            # ld a, c / cp LOW / ret nz
        0xFA, W_PLAYER_STATE & 0xFF, W_PLAYER_STATE >> 8,    # ld a, [wPlayerState]
        0xFE, PLAYER_SURF, 0xC0,                             # cp PLAYER_SURF / ret nz
        0x7A, 0xE6, 0xF8, 0xF6, PAL_BLUE, 0x57,              # ld a, d / and ~7 / or PAL_BLUE / ld d, a
        0xC9])
    assert all(x == 0 or x == 0xFF for x in rom[o:o + len(code)])
    rom[o:o + len(code)] = code
    p = SITE + 13                                            # the 6 nops after call 01:7F00
    rom[p:p + 6] = bytes([0x3E, BANK, 0x21, a & 0xFF, a >> 8, 0xCF])   # ld a, BANK / ld hl, Surf_Pal / rst FarCall
    log.append('Surfing sprite: the blue object palette while PLAYER_SURF (01:5A3B -> %02X:%04X)' % (BANK, a))
