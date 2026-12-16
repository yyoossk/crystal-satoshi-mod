"""Phase 143 part: before the player has reached Johto (EV_ARRIVED $34C), a Pokémon doesn't evolve into a Johto one
(species 152 and up): the Lv37 evolutions that stand for the trade ones (phase 62: Scyther, Onix, Seadra, Poliwhirl,
Porygon, Slowpoke + King's Rock), happiness (Golbat, Chansey, Eevee), stones (Gloom + Sun Stone) and so on.
All of them go through Crystal's EvolveAfterBattle_MasterLoop (10:63xx), so one hook at its .proceed (10:646B) does it:
when the new species is 152 or more and the flag is clear, it goes on as .dont_evolve_3 (10:6568: the next candidate is
still looked at, so Eevee's stones and Gloom's Leaf Stone keep working).  Nothing is shown when one is skipped.
The same flag as phase 142's Pokédex check (p142_dex.py)."""
from lib import fo, bank_free_tail

BANK = 0x10
PROCEED = 0x646B                 # ld a,[wTempMonLevel] / ld [wCurPartyLevel],a / ld a,1 / ld [wMonTriedToEvolve],a / push hl / ld a,[hl]
DONT3 = 0x6568                   # .dont_evolve_3: inc hl / jp .loop
TEMPLV = 0xD0ED                  # wTempMonLevel
EV_ARRIVED = 0x34C
FLAG = 0xDA65 + EV_ARRIVED // 8
MASK = 1 << (EV_ARRIVED % 8)


def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    o = fo(BANK, PROCEED)
    assert rom[o:o + 3] == b'\xfa' + w16(TEMPLV) and rom[o + 11:o + 13] == b'\xe5\x7e', rom[o:o + 14].hex()
    assert rom[fo(BANK, DONT3):fo(BANK, DONT3) + 2] == b'\x23\xc3'
    s, n = bank_free_tail(rom, BANK)
    s += 16
    at = 0x4000 + s % 0x4000
    code = (b'\x7e\xfe\x98\x38\x0b'                                  # ld a,[hl] / cp 152 / jr c,.ok
            + b'\xfa' + w16(FLAG) + bytes([0xE6, MASK]) + b'\x20\x04'  # ld a,[flag] / and mask / jr nz,.ok
            + b'\xf1\xc3' + w16(DONT3)                               # pop af / jp .dont_evolve_3
            + b'\xfa' + w16(TEMPLV) + b'\xc9')                       # .ok: ld a,[wTempMonLevel] / ret
    assert len(code) + 16 <= n and set(rom[s:s + len(code)]) <= {0, 0xFF}
    rom[s:s + len(code)] = code
    rom[o:o + 3] = b'\xcd' + w16(at)
    log.append('Johto evolutions held back until $34C: hook 10:%04X -> 10:%04X (skip to .dont_evolve_3)' % (PROCEED, at))
