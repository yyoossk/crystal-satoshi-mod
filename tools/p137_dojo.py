"""Phase 137 part: the Saffron Fighting Dojo (Tyo's report on Ver.1.4.6).
 (a) Hitmonlee / Hitmonchan could be taken without beating the Karate Master (phase 42 checked only "got one",
     phase 57 turned that check into a no-op so both can be taken).  The balls' first command now checks the master's
     "beaten" event (phase 42: 9D2): not yet -> 「からておうに かたないと　もらえない　みたいだ！」.  Both can still be
     taken after the master (phase 57).
 (b) The Pokédex page shown when a ball is checked had only its upper part (height / weight ???, the lower half dark,
     Crystal's page for a Pokémon only seen); Red shows the whole entry.  While the page is shown the Pokémon's
     "caught" bit is set, then cleared again if it was not set before (taking the ball sets it for good), so the
     Pokédex's counts are not changed.  (The people and the balls are gone for about 15 frames after the page, as in
     Crystal's other FadeToMenu scenes: left as it is.)
"""
import os
from lib import fo, bank_free_tail, Asm
from jpchar import encode

DOJO_BANK = 0x65
BEAT_MASTER, GOT_HITMON = 0x9D2, 0x9D3
DEX = 0x6A1C                       # phase 42's DisplayPokedex routine (bank 65)
W_SCRIPT_VAR, W_DEX_CAUGHT = 0xC2DD, 0xDE2D
ENABLE_SPRITE_UPDATES, UPDATE_SPRITES = 0x2EB8, 0x1D48
SPRITE_FIX = []                    # (EnableSpriteUpdates + UpdateSprites here broke the next text: left out)
MSG = 'からておうに　かたないと\nもらえない　みたいだ！'


def _text(s):
    lines = s.split('\n'); b = b'\x00' + encode(lines[0])
    for l in lines[1:]: b += b'\x4F' + encode(l)
    return b + b'\x57'


def apply(rom, log):
    def r16(o): return rom[o] | rom[o + 1] << 8
    # ---- (a) the balls
    s = bank_free_tail(rom, DOJO_BANK)[0] + 1
    A = Asm(0x4000 + s % 0x4000)
    A.label('notyet'); A.jumptext('t')
    A.label('t'); A.raw(_text(MSG))
    # the caught byte of the Pokémon: kept, the bit set for the page, the byte put back
    A.label('dex2'); A.raw(bytes([0xFA, W_SCRIPT_VAR & 0xFF, W_SCRIPT_VAR >> 8, 0x3D, 0x4F,   # ld a, [wScriptVar] ; dec a ; ld c, a
                                  0xCB, 0x3F, 0xCB, 0x3F, 0xCB, 0x3F,                          # srl a x3
                                  0x5F, 0x16, 0x00, 0x21, W_DEX_CAUGHT & 0xFF, W_DEX_CAUGHT >> 8, 0x19,
                                  0x7E, 0xF5, 0xE5,                                            # ld a, [hl] ; push af ; push hl
                                  0x79, 0xE6, 0x07, 0x47, 0x3E, 0x01, 0x04, 0x18, 0x01, 0x87, 0x05, 0x20, 0xFC,   # a = 1 << (c & 7)
                                  0xB6, 0x77,                                                  # or [hl] ; ld [hl], a
                                  0xCD, DEX & 0xFF, DEX >> 8,
                                  *SPRITE_FIX,
                                  0xE1, 0xF1, 0x77, 0xC9]))                                    # pop hl ; pop af ; ld [hl], a
    blob = A.done(); assert rom[s:s + len(blob)] == bytes(len(blob)); rom[s:s + len(blob)] = blob
    nt = A.labels['notyet']
    from evedit import MapEvents
    me = MapEvents(rom, 'FightingDojo'); nb = 0
    for o, ref in me.objs:
        if o[0] != 0x79 or ref[0] != 'far': continue          # the dojo's Poké Balls (phase 93: sprite $79)
        assert ref[1] == DOJO_BANK
        q = fo(DOJO_BANK, ref[2])
        assert rom[q] == 0x31 and r16(q + 1) == GOT_HITMON and rom[q + 3] == 0x09 and r16(q + 4) == ref[2] + 6, rom[q:q + 8].hex()
        rom[q:q + 6] = bytes([0x31, BEAT_MASTER & 0xFF, BEAT_MASTER >> 8, 0x08, nt & 0xFF, nt >> 8])   # checkevent / iffalse
        assert rom[q + 10:q + 14] == bytes([0x0E, DOJO_BANK, DEX & 0xFF, DEX >> 8]), rom[q + 6:q + 14].hex()   # callasm DisplayPokedex
        d2 = A.labels['dex2']; rom[q + 12:q + 14] = bytes([d2 & 0xFF, d2 >> 8])
        nb += 1
    assert nb == 2, nb
    log.append('Fighting Dojo: the balls need the Karate Master beaten (event %X), else %02X:%04X; Pokédex page with the caught bit for the while, %02X:%04X' % (BEAT_MASTER, DOJO_BANK, nt, DOJO_BANK, A.labels['dex2']))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
