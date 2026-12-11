"""Phase 141 part: the Safari Zone (phase 28)
 1. 「502/500」 just after going in: the game started with 502 steps (Red counts the 2 steps the gate walks you up; ours does not
    count them, the gate is not a Safari map) -> 500.
 2. The start menu's steps / balls box was blue for a few frames: the box hook (09:4BF6) drew the whole box with its text before
    LoadFonts, so the text showed in the overworld font tiles' colours until the fonts were loaded.  The box hook now draws
    only the frame (Textbox at hlcoord 0,0, 3x7); the numbers come with the print hook (09:4C01) as for the Bug-Catching Contest.
 3. Time's up with 1 step left (the PA as the count went to 0): Red counts down and ends the game at the next step taken
    with 0 left.  The step routine now marks that step ($FFFF in wSafariSteps) and the game-over scene waits for the mark.
 4. Back in the gate after the game (or leaving early) the player walks 3 steps down by script and the follower stayed
    behind: it goes into its ball first (phase 139's routines in 8E) and comes out again at the next step.  The same when
    the player turns down the ¥500 at the counter (1 step down).
"""
import sys
from lib import fo, bank_free_tail

SAF, GATE_BANK, FW_BANK = 0x6E, 0x6C, 0x8E
W_STEPS = 0xDC40
OPTIONS2 = 0xCFC5


def w16(v): return bytes([v & 0xFF, v >> 8])


def find1(rom, bank, pat, lo=0, hi=0x4000):
    b = bytes(rom[bank * 0x4000 + lo:bank * 0x4000 + hi])
    i = b.find(pat)
    assert i >= 0 and b.find(pat, i + 1) < 0, pat.hex()
    return 0x4000 + lo + i


def put(rom, bank, data, margin=4):
    o = bank_free_tail(rom, bank)[0] + margin
    assert o + len(data) <= (bank + 1) * 0x4000
    rom[o:o + len(data)] = data
    return 0x4000 + o - bank * 0x4000


def apply(rom, log):
    # ---- 1. 502 -> 500 steps
    a = find1(rom, SAF, bytes.fromhex('3e01ea40dc3ef6ea41dc'))
    rom[fo(SAF, a) + 6] = 0xF4
    # ---- 3. the step at 0 left ends the game
    st = find1(rom, SAF, bytes.fromhex('2140dc2ab6c87ed601327ede0077c9'))
    new_step = put(rom, SAF, bytes([
        0x7E, 0x3C, 0xC8,                       # ld a,[hl] / inc a / ret z      (already marked)
        0x2A, 0xB6, 0x28, 0x09,                 # ld a,[hli] / or [hl] / jr z,.zero
        0x7E, 0xD6, 0x01, 0x32, 0x7E, 0xDE, 0x00, 0x77, 0xC9,   # 16-bit (big endian) -1
        0x3E, 0xFF, 0x32, 0x77, 0xC9]))         # .zero: ld a,$ff / ld [hld],a / ld [hl],a / ret
    o = fo(SAF, st) + 3
    rom[o:o + 3] = bytes([0xC3]) + w16(new_step)
    ov = find1(rom, SAF, bytes.fromhex('2140dc2ab6c0'))
    o = fo(SAF, ov)
    rom[o:o + 6] = bytes([0xFA]) + w16(W_STEPS) + bytes([0xFE, 0xFF, 0xC0])   # ld a,[steps] / cp $ff / ret nz
    # ---- 2. the box hook: the frame only
    box_hook = rom[0x24BF7] | rom[0x24BF8] << 8
    p = fo(0x09, box_hook)
    assert rom[p:p + 18] == bytes.fromhex('fa40d8cb4f200421a0c4c9e13e6e210078cf'), rom[p:p + 18].hex()
    frame = put(rom, SAF, bytes([0xCD, 0x40, 0x71, 0xD0,          # call InSafari / ret nc
                                 0x21, 0xA0, 0xC4, 0x01, 0x07, 0x03, 0xC3, 0xD2, 0x0F]))   # hlcoord 0,0 / lb bc,3,7 / jp Textbox
    rom[p + 15:p + 17] = w16(frame)
    # ---- 4. the follower into its ball before the gate's scripted steps down
    upd2 = find1(rom, FW_BANK, bytes([0x3E, 0x25, 0x21, 0xE0, 0x7F, 0xCF, 0x21]))
    hide_on2 = find1(rom, FW_BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xFE, 0xC3]) + w16(upd2))
    hide_off = find1(rom, FW_BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xBE, 0xC9]))
    mv_ddd = find1(rom, GATE_BANK, bytes([0x0F, 0x47, 0x0C, 0x47, 0x0D, 0x0D, 0x47, 0x0C, 0x0C, 0x0C, 0x47])) + 7
    mv_d = mv_ddd - 5
    gb = GATE_BANK * 0x4000
    n = 0
    for mv, tail in ((mv_ddd, bytes([0x14, 0x00, 0x90])), (mv_d, bytes([0x90]))):
        pat = bytes([0x68, 0x00]) + w16(mv) + tail
        hits = []
        i = rom.find(pat, gb, gb + 0x4000)
        while i >= 0:
            hits.append(i); i = rom.find(pat, i + 4, gb + 0x4000)
        for i in hits:
            body = (bytes([0x0E, FW_BANK]) + w16(hide_on2))
            lp = None
            # the script: callasm hide_on2 / .lp pause 1 / callasm upd2 / iftrue .lp / callasm hide_off / applymovement / tail
            s0 = bank_free_tail(rom, GATE_BANK)[0] + 4
            base = 0x4000 + s0 - gb
            lp = base + 4
            sc = (body + bytes([0x8A, 0x01, 0x0E, FW_BANK]) + w16(upd2) + bytes([0x09]) + w16(lp) +
                  bytes([0x0E, FW_BANK]) + w16(hide_off) + bytes([0x68, 0x00]) + w16(mv) + tail)
            assert s0 + len(sc) <= gb + 0x4000, (hex(s0), len(sc), hex(gb))
            rom[s0:s0 + len(sc)] = sc
            rom[i:i + 4] = bytes([0x03]) + w16(base) + bytes([0x90])        # sjump / end
            n += 1
    assert n == 3, n
    log.append('Safari Zone: 500 steps (6E:%04X); game over at the step taken with 0 left ($FFFF mark, step 6E:%04X); '
               'start menu box frame only at 09:4BF6 (6E:%04X); the follower into its ball before the gate\'s steps down (%d scripts)'
               % (a, new_step, frame, n))


if __name__ == '__main__':
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
