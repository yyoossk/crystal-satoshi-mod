"""Phase 139 part: the following Pokémon (kit's follow, bank 99) in scripts.
 1. Pokémon Center with 「かいふく アニメ」 みる (phase 138): the follower vanished at once.  Phase 138's script called
    Fw_Update itself while the kit's ball animation ran, but the ball frames are set by the object's action
    (HandleMapObjects) and put on screen by UpdateSprites, neither of which runs during a script.  Its routine now calls
    the kit's per-frame step (25:7FE0 = HandleMapObjects + Fw_Update) and UpdateSprites ($1A9D): the follower goes
    back into its ball (open, half, closed) before the healing machine, and comes out of it at the first step as before.
 2. Pokémon Tower 2F Gary (phase 137) and 7F Jessie & James (phase 138) walk over the tiles next to the player; when the
    follower stood on their way, they walked over it.  Before they move, if the follower is on one of the tiles of
    their way, it goes back into its ball (the same sequence as 1) and comes out again after the script.
    FwOnTiles (8E): wScriptVar = 1 when the follower's object stands on one of the listed tiles.
"""
from lib import *
from portlib import parse_events

BANK = 0x8E
SB = 0x7B
SCRIPT_VAR = 0xC2DD
OBJ_STRUCTS, OBJ_LEN, FW_SPRITE = 0xD4C9, 0x28, 0xE2
F25_OBJECTS = (0x25, 0x7FE0)          # kit: call HandleMapObjects / farcall Fw_Update
OPTIONS2 = 0xCFC5
W_X = 0xDC7E
TOWER2F, TOWER7F = (26, 15), (26, 20)
EV_JJ = 0x5E1


def w16(v): return bytes([v & 0xFF, v >> 8])


def put(rom, bank, data, margin=2):
    o = bank_free_tail(rom, bank)[0] + margin
    assert o + len(data) <= (bank + 1) * 0x4000
    rom[o:o + len(data)] = data
    return 0x4000 + o - bank * 0x4000


def find1(rom, bank, pat):
    b = bytes(rom[bank * 0x4000:(bank + 1) * 0x4000])
    i = b.find(pat)
    assert i >= 0 and b.find(pat, i + 1) < 0, pat.hex()
    return 0x4000 + i


def map_attr(rom, gm):
    from build_phase17 import US
    G = US.get().groups()
    hd = G[gm[0] - 1] + 9 * (gm[1] - 1)
    at = fo(rom[hd], rom[hd + 3] | rom[hd + 4] << 8)
    assert rom[at + 6] == SB
    return at


def coord_scripts(rom, gm):
    """[(x, y, offset of the script pointer)] of the map's coord events"""
    at = map_attr(rom, gm)
    e = fo(SB, rom[at + 9] | rom[at + 10] << 8)
    nw = rom[e + 2]
    c = e + 3 + 5 * nw
    out = []
    for k in range(rom[c]):
        p = c + 1 + 8 * k
        out.append((rom[p + 2], rom[p + 1], p + 4))
    return out


def path(x, y, steps):
    t = []
    for d in steps:
        x += {'R': 1, 'L': -1}.get(d, 0); y += {'D': 1, 'U': -1}.get(d, 0)
        t.append((x, y))
    return t


def apply(rom, log):
    # ---- phase 138's routines
    upd = find1(rom, BANK, bytes([0x3E, 0x99, 0x21, 0x92, 0x45, 0xCF, 0xF0, 0x70, 0x47, 0x3E, 0x02, 0xE0, 0x70]))
    hide_on = find1(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xFE, 0xC3]) + w16(upd))
    hide_off = find1(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xBE, 0xC9]))
    # upd2: the kit's per-frame step and UpdateSprites, then phase 138's ball check
    # upd2: the kit's per-frame step (HandleMapObjects + Fw_Update); the ball frame (OBJECT_RANGE, as F1_Ball: 1 closed =
    # $08, 2 half = $04, 3 open = $00) into OBJECT_FACING, since object actions do not run in a script; _UpdateSprites
    # itself with wVramState ($D0AD) bit 0 set for the call (it returns at once while a text box is open); then phase 138's ball check
    code = bytes([0x3E, F25_OBJECTS[0], 0x21]) + w16(F25_OBJECTS[1]) + bytes([0xCF,
        0x21]) + w16(OBJ_STRUCTS + OBJ_LEN) + bytes([0x11]) + w16(OBJ_LEN) + bytes([0x06, 12,
        0x7E, 0xFE, FW_SPRITE, 0x28, 0x06,      # .l: ld a,[hl] / cp $e2 / jr z,.f
        0x19, 0x05, 0x20, 0xF7, 0x18, 0x1E,     # add hl,de / dec b / jr nz,.l / jr .upd
        0xE5, 0x11, 0x20, 0x00, 0x19, 0x7E, 0xE1, 0xA7, 0x28, 0x14,   # .f: OBJECT_RANGE / jr z,.upd
        0x1E, 0x08, 0x3D, 0x28, 0x07, 0x1E, 0x04, 0x3D, 0x28, 0x02, 0x1E, 0x00,
        0x7B, 0xE5, 0x11, 0x0D, 0x00, 0x19, 0x77, 0xE1,               # .s: OBJECT_FACING = e
        0x21, 0xAD, 0xD0, 0x7E, 0xF5, 0xCB, 0xC6,                     # .upd: wVramState bit 0 for the while
        0x3E, 0x01, 0x21, 0x20, 0x59, 0xCF,                           #  farcall _UpdateSprites
        0xF1, 0xEA, 0xAD, 0xD0,                                       #  wVramState back
        0xC3]) + w16(upd + 6)
    assert len(code) == 75, len(code)
    upd2 = put(rom, BANK, code)
    hide_on2 = put(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xFE, 0xC3]) + w16(upd2))
    # the heal script: callasm upd / callasm hide_on -> the new ones
    n = 0
    for old, new in ((upd, upd2), (hide_on, hide_on2)):
        pat = bytes([0x0E, BANK]) + w16(old)
        b = BANK * 0x4000
        i = rom.find(pat, b, b + 0x4000)
        while i >= 0:
            rom[i + 2:i + 4] = w16(new); n += 1
            i = rom.find(pat, i + 4, b + 0x4000)
    assert n == 2, n          # callasm hide_on, callasm upd (the loop)

    # FwOnTiles: hl = (x, y) list ($FF), wScriptVar = 1 if the follower stands on one
    chk = put(rom, BANK, bytes([
        0xE5,                                   # push hl
        0x11]) + w16(OBJ_LEN) + bytes([0x21]) + w16(OBJ_STRUCTS + OBJ_LEN) + bytes([0x06, 12,   # ld de / ld hl / ld b,12
        0x7E, 0xFE, FW_SPRITE, 0x28, 0x08,      # .l: ld a,[hl] / cp $e2 / jr z,.f
        0x19, 0x05, 0x20, 0xF7,                 # add hl,de / dec b / jr nz,.l
        0xE1, 0xAF, 0x18, 0x18,                 # pop hl / xor a / jr .set
        0x11, 0x10, 0x00, 0x19,                 # .f: ld de,$10 / add hl,de
        0x4E, 0x23, 0x46, 0xE1,                 # ld c,[hl] / inc hl / ld b,[hl] / pop hl
        0x2A, 0xFE, 0xFF, 0x28, 0x0B,           # .l2: ld a,[hli] / cp $ff / jr z,.no
        0xB9, 0x2A, 0x20, 0xF7,                 # cp c / ld a,[hli] / jr nz,.l2
        0xB8, 0x20, 0xF4,                       # cp b / jr nz,.l2
        0x3E, 0x01, 0x18, 0x01,                 # ld a,1 / jr .set
        0xAF,                                   # .no: xor a
        0xEA]) + w16(SCRIPT_VAR) + bytes([0xC9]))   # .set: ld [wScriptVar],a / ret

    def stub(tiles):
        lst = b''.join(bytes([x + 4, y + 4]) for x, y in tiles) + b'\xff'
        l = put(rom, BANK, lst, 0)
        return put(rom, BANK, bytes([0x21]) + w16(l) + bytes([0xC3]) + w16(chk), 0)

    # the tile lists (before the scripts take the free space)
    sR = stub(path(14, 5, 'RDDRDDRR'))
    sL = stub(path(14, 5, 'DDRRRRDD'))
    tiles = {10: path(10, 8, 'DDD') + path(11, 8, 'DDDD'), 11: path(10, 8, 'DDDD') + path(11, 8, 'DDD')}
    jst = {x: stub(t) for x, t in tiles.items()}

    # the scripts live in bank 8E (bank 7B is full); bank 7B gets 4-byte farjumps to them
    f, room = bank_free_tail(rom, BANK); f += 4
    a = Asm(0x4000 + f % 0x4000)
    fj = {}

    def far(t):                                # a label in 8E that farjumps back to 7B:t
        if t not in fj:
            fj[t] = 'fj%04X' % t
        return fj[t]

    def away(st, go):
        """callasm st / iffalse go / follower into its ball / go (7B)"""
        a.callasm(BANK, st); a.iffalse(far(go))
        a.callasm(BANK, hide_on2)
        lp = 'lp%d' % len(a.labels)
        a.label(lp); a.pause(1); a.callasm(BANK, upd2); a.iftrue(lp)
        a.callasm(BANK, hide_off)
        a.sjump(far(go))

    # ---- 2F Gary: after his battle (phase 137's block: readmem wXCoord / ifequal 15 .al / applymovement mr / ...)
    b0 = SB * 0x4000
    pat = bytes([0x19]) + w16(W_X) + bytes([0x06, 15])
    i = rom.find(pat, b0, b0 + 0x4000)
    assert i >= 0 and rom.find(pat, i + 1, b0 + 0x4000) < 0
    aft = 0x4000 + i - b0
    assert rom[i + 7] == 0x68 and rom[i + 8] == 2 and rom[i + 11] == 0x03
    al = rom[i + 5] | rom[i + 6] << 8
    a.label('gary')
    a.readmem(W_X); a.ifequal(15, 'gl')
    away(sR, aft + 7)                          # applymovement mr ...
    a.label('gl')
    away(sL, al)                               # .al: applymovement ml ...
    j = rom.find(bytes([0x03]) + w16(aft), b0, b0 + 0x4000)
    assert j >= 0 and rom.find(bytes([0x03]) + w16(aft), j + 1, b0 + 0x4000) < 0

    # ---- 7F Jessie & James: before they come down
    cs = coord_scripts(rom, TOWER7F)
    assert [(x, y) for x, y, _ in cs] == [(10, 12), (11, 12)], cs
    jj = []
    for x, y, p in cs:
        to = rom[p] | rom[p + 1] << 8
        st = jst[x]
        lab = 'jj%d' % x
        a.label(lab)
        a.checkevent(EV_JJ); a.iftrue(far(to))
        away(st, to)
        jj.append((p, lab))
    for t, lab in fj.items():
        a.label(lab); a.db(0x04, SB); a.dw(t)
    code = a.done()
    assert len(code) + 4 < room, (len(code), room)
    rom[f:f + len(code)] = code
    # bank 7B: farjumps to 8E
    tramp = {}
    for name in ['gary'] + [lab for _, lab in jj]:
        tramp[name] = put(rom, SB, bytes([0x04, BANK]) + w16(a.labels[name]), 1)
    rom[j + 1:j + 3] = w16(tramp['gary'])
    for p, lab in jj:
        rom[p:p + 2] = w16(tramp[lab])
    log.append('follower in scripts: Pokémon Center ball animation (8E:%04X = 25:7FE0 + UpdateSprites), '
               'Tower 2F Gary / 7F Jessie & James: the follower into its ball when on their way (FwOnTiles 8E:%04X, scripts 8E:%04X)'
               % (upd2, chk, a.base))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
