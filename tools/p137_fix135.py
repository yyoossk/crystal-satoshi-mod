"""Phase 137 part: phase 135's two fixes, again (Tyo's report on Ver.1.4.6).
 (a) Celadon hotel (26:125), the child on the bench: phase 135 moved his tiles ($25 / $35 of tileset 41) from BG palette
     7 to 3 and put his colors into tileset 41's palette hook (12:7CAE) -- but that hook chain is no longer run for this
     map: 12:53FE -> 12:7FF0 calls 6A:74AF first, which loads the indoor palettes (02:73D6, palette 3 = blue / white)
     plus palette 7 and returns carry.  His face was white before talking too.  Now 12:7FF0 calls a new routine
     (KidPal) instead: it calls 6A:74AF and, in tileset 41, writes his colors into palette 3 of wBGPals1 (WRAM bank 5,
     $D018): skin $471F (the people sprites' skin), the bench's pink $627F, brown $012E, black.
 (b) Rocket Hideout B2F / B3F and Viridian Gym spinner arrows: phase 135 put a turn_head before every slide_step; each
     turn_head stopped the slide for 3-4 frames (a stutter every tile) and the slide_step turned the player back at
     once, so he did not even spin.  Each (turn_head, slide_step dir) pair is now one turn_in dir ($24-$27, Crystal's
     TurningStep at walking speed -- the slide_step's speed -- with OBJECT_ACTION_SPIN), so the player spins while
     carried, without stops.  (turn_waterfall, $28-$2B, is the same at bike speed: 2 pixels a frame, uneven.)
     The spin action (01:453F, CounterclockwiseSpinAction) kept its timer and facing in OBJECT_STEP_FRAME, which the
     60 fps kit's stepping uses too: the step went 1 pixel / 0 / 2 pixels -- a judder.  The facing now comes from
     hVBlankCounter (every 4 frames: down, right, up, left), and OBJECT_STEP_FRAME is left alone.  (Teleport's spin and
     the other SPIN users go through the same routine and still spin.)"""
from lib import fo, bank_free_tail

KID_TS = 41
KID_PAL = bytes.fromhex('1f477f622e010000')
HOOK = (0x12, 0x7FF0)            # ld a, $6A ; ld hl, $74AF ; rst $08 ; ret c ; ld a, [wMapTileset] ; jp $5401
HOOK_BYTES = bytes.fromhex('3e6a21af74cfd8facad1c30154')
CODE_BANK = 0x8F
SPIN_BANK = 0xA0
SPIN = (0, 2, 1, 3)


def kid(rom, log):
    h = fo(*HOOK); assert bytes(rom[h:h + len(HOOK_BYTES)]) == HOOK_BYTES, rom[h:h + 16].hex()
    s = bank_free_tail(rom, CODE_BANK)[0] + 1
    a = 0x4000 + s % 0x4000
    pal = a + 0x28
    code = bytes([0x3E, 0x6A, 0x21, 0xAF, 0x74, 0xCF, 0xD0,            # farcall 6A:74AF ; ret nc
                  0xFA, 0xCA, 0xD1, 0xFE, KID_TS, 0x20, 0x18,          # ld a, [wMapTileset] ; cp 41 ; jr nz, .done
                  0xF0, 0x70, 0xF5, 0x3E, 0x05, 0xE0, 0x70,            # ldh a, [rSVBK] ; push af ; WRAM bank 5
                  0x21, pal & 0xFF, pal >> 8, 0x11, 0x18, 0xD0, 0x0E, 0x08,
                  0x2A, 0x12, 0x13, 0x0D, 0x20, 0xFA,                  # copy 8 bytes -> $D018 (palette 3)
                  0xF1, 0xE0, 0x70,                                    # pop af ; ldh [rSVBK], a
                  0x37, 0xC9])                                         # .done: scf ; ret
    assert len(code) == 0x28
    rom[s:s + len(code) + 8] = code + KID_PAL
    rom[h + 1] = CODE_BANK; rom[h + 3] = a & 0xFF; rom[h + 4] = a >> 8
    log.append('Celadon hotel bench child: 12:7FF0 -> %02X:%04X (6A:74AF, then palette 3 = his colors in tileset %d)'
               % (CODE_BANK, a, KID_TS))


def spinners(rom, log):
    b = SPIN_BANK * 0x4000; n = 0; steps = 0
    i = b
    while i < b + 0x4000 - 3:
        # a phase 135 spin movement: (turn_head SPIN[k % 4], slide_step d) * m, step_end
        k = 0; j = i
        while rom[j] == SPIN[k % 4] and 0x18 <= rom[j + 1] <= 0x1B: j += 2; k += 1
        if k and rom[j] == 0x47:
            new = bytes(0x24 + (rom[i + 2 * q + 1] - 0x18) for q in range(k)) + b'\x47'
            rom[i:j + 1] = new + bytes(j + 1 - i - len(new))
            n += 1; steps += k; i = j + 1
        else:
            i += 1
    assert n == 71, n
    log.append('spinner arrows (Rocket Hideout B2F / B3F, Viridian Gym): %d movements, %d steps -> turn_in (spinning steps at walking speed)' % (n, steps))


SPIN_ACTION = 0x453F             # bank 1: CounterclockwiseSpinAction (OBJECT_ACTION_SPIN / SPIN_FLICKER)
SPIN_OLD = bytes.fromhex('210c00097ee6f05f7e3ce60f57fe04380816007bc610e6305f7ab377cb331600216a45197e2108000977c9')
SPIN_NEW = bytes.fromhex('f09b1f1fe6035f1600216a45197e2108000977c9')    # facing = table[(hVBlankCounter >> 2) & 3]


def spin_action(rom, log):
    o = SPIN_ACTION
    assert bytes(rom[o:o + len(SPIN_OLD)]) == SPIN_OLD, rom[o:o + 43].hex()
    rom[o:o + len(SPIN_OLD)] = SPIN_NEW + bytes(len(SPIN_OLD) - len(SPIN_NEW))
    log.append('spin action (01:%04X): facing from hVBlankCounter, OBJECT_STEP_FRAME left alone' % o)


def apply(rom, log):
    kid(rom, log)
    spinners(rom, log)
    spin_action(rom, log)


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
