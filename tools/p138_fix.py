"""Phase 138 part: two of the earlier fixes, again (Tyo's report on Ver.1.4.7).
 (a) Celadon Game Corner, Red's hidden coins (phase 135 added 9 of them; the 3 old ones are phase 12's): every bg event
     was BGEVENT_READ, and Crystal plays the "talk" click (PlayTalkObject, SFX 8) before running a READ event's script,
     so a coin already picked up still clicked (its script only does checkevent / iftrue end).  Each coin's bg event is
     now BGEVENT_IFNOTSET with the coin's own flag: once the flag is set, the spot does nothing at all (no sound), as in
     Red.  (12,15) stays BGEVENT_READ: from the side it is a slot machine (phase 135), from below Red's coin.
 (b) Spinner arrows (Rocket Hideout B2F / B3F, Viridian Gym): the follower replays the player's steps one step late
     (Crystal's follow queue).  When a carry ended, the follower stood on the last arrow behind the player and its
     queued step was the player's last turn_in (a spinning step), so on the player's next step it spun once more,
     like still riding the arrows.  Every spinner script (applymovement PLAYER, ... ; end) now goes on to a small
     routine (callasm) after the carry: a turn_in left in the follow queue becomes a plain step in the same
     direction, so the follower walks off the arrow normally right behind the player (and it faces that way while
     it waits)."""
from lib import fo, bank_free_tail, attrs, hdr_index, parse_events

GC_COINS = [(0, 8), (1, 16), (3, 11), (3, 14), (4, 12), (9, 12), (9, 15), (16, 14), (10, 16), (11, 7), (15, 8)]
SPIN_BANK = 0xA0
QUEUE = 0xD4C4                   # wFollowMovementQueue (5 bytes)


def r16(rom, o): return rom[o] | rom[o + 1] << 8


def coins(rom, log):
    a = attrs(rom, hdr_index('CeladonGameCorner')); sb = a['scbank']
    ev = parse_events(rom, sb, a['events'])
    # the IFNOTSET data blocks (flag, script) go into the map's script bank
    f = bank_free_tail(rom, sb)[0] + 16
    n = 0
    for o, b in ev['bgs']:
        y, x, t = b[0], b[1], b[2]
        if (x, y) not in GC_COINS: continue
        assert t == 0, (x, y, t)
        p = b[3] | b[4] << 8
        q = fo(sb, p)
        s = q
        if rom[q] == 0x04: s = fo(rom[q + 1], r16(rom, q + 2))       # farsjump stub (the old coins)
        assert rom[s] == 0x31 and rom[s + 3] == 0x09, rom[s:s + 6].hex()   # checkevent flag ; iftrue
        flag = r16(rom, s + 1)
        d = 0x4000 + f % 0x4000
        rom[f:f + 4] = bytes([flag & 0xFF, flag >> 8, p & 0xFF, p >> 8]); f += 4
        rom[o + 2] = 6                                                  # BGEVENT_IFNOTSET
        rom[o + 3] = d & 0xFF; rom[o + 4] = d >> 8
        n += 1
    assert n == 11, n
    log.append('Game Corner: %d hidden coins -> BGEVENT_IFNOTSET (no click after picking up; data %02X:%04X)'
               % (n, sb, 0x4000 + (f - 4 * n) % 0x4000))


def spinners(rom, log):
    b = SPIN_BANK * 0x4000
    f = bank_free_tail(rom, SPIN_BANK)[0] + 16
    base = 0x4000 + f % 0x4000
    # the routine: a turn_in ($24-$27) in the follow queue -> step ($0C-$0F)
    code = bytes([0x21, QUEUE & 0xFF, QUEUE >> 8, 0x06, 0x05,       # ld hl, queue ; ld b, 5
                  0x7E, 0xD6, 0x24, 0xFE, 0x04, 0x30, 0x03,          # .l: ld a,[hl] ; sub $24 ; cp 4 ; jr nc, .n
                  0xC6, 0x0C, 0x77,                                  # add $0C ; ld [hl], a
                  0x23, 0x05, 0x20, 0xF2,                            # .n: inc hl ; dec b ; jr nz, .l
                  # the follower faces the way of its next step (the carry's way): its OBJECT_DIRECTION
                  0xFA, QUEUE & 0xFF, QUEUE >> 8, 0xD6, 0x0C, 0xFE, 0x04, 0xD0,   # ld a, [queue] ; sub $0C ; cp 4 ; ret nc
                  0x87, 0x87, 0x5F,                                  # add a ; add a ; ld e, a
                  0xFA, 0xC1, 0xD4, 0x21, 0xD1, 0xD4, 0x01, 0x28, 0x00,   # ld a, [wObjectFollow_Follower] ; ld hl, wObjectStructs + 8 ; ld bc, $28
                  0xA7, 0x28, 0x04, 0x09, 0x3D, 0x18, 0xF9,          # .m: and a ; jr z, .w ; add hl, bc ; dec a ; jr .m
                  0x73, 0xC9])                                       # .w: ld [hl], e ; ret
    common = base + len(code)
    tail = bytes([0x0E, SPIN_BANK, base & 0xFF, base >> 8, 0x90])    # callasm ; end
    out = bytearray(code + tail)
    n = 0
    i = b
    while i < b + 0x4000 - 5:
        if rom[i] == 0x68 and rom[i + 1] == 0x00 and rom[i + 4] == 0x90:
            m = fo(SPIN_BANK, r16(rom, i + 2))
            mv = rom[m:m + 64]
            k = 0
            while 0x24 <= mv[k] <= 0x27: k += 1
            if k and mv[k] == 0x47:
                s = base + len(out)
                out += bytes([0x68, 0x00, rom[i + 2], rom[i + 3], 0x03, common & 0xFF, common >> 8])
                rom[i:i + 5] = bytes([0x03, s & 0xFF, s >> 8, 0x90, 0x90])  # sjump new ; (end)
                n += 1; i += 5; continue
        i += 1
    assert n == 71, n
    rom[f:f + len(out)] = out
    log.append('spinner arrows: %d scripts -> applymovement, then the follow queue\'s turn_in -> step (%02X:%04X)'
               % (n, SPIN_BANK, base))


def apply(rom, log):
    coins(rom, log)
    spinners(rom, log)
