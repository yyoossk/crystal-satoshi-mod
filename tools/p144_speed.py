"""Phase 144 part: rooms with many people (the Fighting Dojo, the Pokémon Fan Club ...) took 18 frames a step instead of 17.
The LCD STAT h-blank interrupt (rSTAT bit 3, set once at start-up) fired on all 144 lines of every frame, even when nothing used
it (hLCDCPointer = 0: the handler at 00:0552 only returns).  That ate about a fifth of every frame, so the heavy frame at the end of
a step ran over into one more frame when there were several people (and their sprites) to move.
Now the h-blank interrupt is on only while an effect uses it: at the end of every VBlank (all VBlank modes; the call to GameTimer
at 00:0299), rSTAT = 8 if hLCDCPointer != 0, else 0 (nothing else in the game writes rSTAT; only the start-up code sets it to 8).
An effect that sets hLCDCPointer is drawn from the next frame on, as before (its first partial frame is not shown).
It is done at the end of VBlank, not at the vector: Serve1bppRequest (00:16D5) only runs while LY is 144 or 145, and even a few
cycles more at the start of VBlank made it miss (the new game's Oak intro hung waiting for a 1bpp request).
The code sits in the unused rst $18 / rst $20 slots ($0016-$0021; both were only "rst $38")."""
from lib import fo

CALL = 0x0299        # call GameTimer, after the VBlank mode handler
STUB = 0x0016
CODE = bytes([0xF0, 0xC6,        # ldh a, [hLCDCPointer]
              0xA7,              # and a
              0x28, 0x02,        # jr z, .off   (a = 0)
              0x3E, 0x08,        # ld a, STATF_MODE00 (h-blank interrupt)
              0xE0, 0x41,        # .off: ldh [rSTAT], a
              0xC3, 0x61, 0x20]) # jp GameTimer


def apply(rom, log):
    assert rom[CALL:CALL + 3] == bytes([0xCD, 0x61, 0x20]), rom[CALL:CALL + 3].hex()
    assert rom[STUB:STUB + 2] == b'\0\0' and rom[0x18] == 0xFF and rom[0x19:0x20] == bytes(7)
    assert rom[0x20] == 0xFF and rom[0x21:0x28] == bytes(7)
    assert rom[0x0552:0x0558] == bytes([0xF5, 0xF0, 0xC6, 0xA7, 0x28, 0x0E])   # LCD: returns when hLCDCPointer = 0
    rom[STUB:STUB + len(CODE)] = CODE
    rom[CALL + 1:CALL + 3] = bytes([STUB & 0xFF, STUB >> 8])
    log.append('LCD h-blank interrupt only while hLCDCPointer != 0 (end of VBlank 00:0299 -> $%04X, rSTAT 8 / 0)' % STUB)
