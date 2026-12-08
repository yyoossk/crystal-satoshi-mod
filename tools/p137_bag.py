"""Phase 137 part: the Pack's SELECT ordering (SwitchItemsInBag, 09:491A) shows the same hollow cursor ▷ as the move
screen's ordering, but moved the chosen item and slid the ones in between (an insertion, Crystal's own behaviour),
where the move screen exchanges the two moves (and Red, whose bag shows the same ▷, exchanges the two items too).
Two items of the same kind are still put together as before (.combine_stacks); otherwise the chosen item and the one
under the cursor now change places.  .below (09:4958) is overwritten by the exchange and .above (09:4988) jumps to it."""
from lib import fo

B = 0x09
BELOW, ABOVE = 0x4958, 0x4988
W_SWITCH, W_CURSOR = 0xD0A3, 0xCF6B
GET_NTH = 0x4A6A


def apply(rom, log):
    ob, oa = fo(B, BELOW), fo(B, ABOVE)
    assert rom[ob:ob + 4] == bytes([0xFA, 0xA3, 0xD0, 0xCD]) and rom[oa:oa + 4] == bytes([0xFA, 0xA3, 0xD0, 0xCD]), \
        (rom[ob:ob + 4].hex(), rom[oa:oa + 4].hex())
    lo, hi = W_SWITCH & 0xFF, W_SWITCH >> 8
    code = bytes([
        0xFA, lo, hi,                             # ld a, [wSwitchItem]     (the chosen one, 0-based)
        0xCD, GET_NTH & 0xFF, GET_NTH >> 8,       # call ItemSwitch_GetNthItem -> hl (bc = entry size)
        0xE5,                                     # push hl
        0xFA, W_CURSOR & 0xFF, W_CURSOR >> 8,     # ld a, [wScrollingMenuCursorPosition]
        0xCD, GET_NTH & 0xFF, GET_NTH >> 8,       # call ItemSwitch_GetNthItem
        0x54, 0x5D,                               # ld d, h / ld e, l
        0xE1,                                     # pop hl
        # .loop: exchange c bytes
        0x1A, 0xF5, 0x7E, 0x12, 0xF1, 0x22, 0x13, 0x0D, 0x20, 0xF6,
        0xAF, 0xEA, lo, hi, 0xC9,                 # xor a / ld [wSwitchItem], a / ret
    ])
    assert len(code) <= ABOVE - BELOW
    rom[ob:ob + len(code)] = code
    rom[oa:oa + 3] = bytes([0xC3, BELOW & 0xFF, BELOW >> 8])
    log.append('Pack SELECT ordering: the two items change places (09:%04X; .above -> .below)' % BELOW)
