"""Phase 136 part: Giovanni in the Rocket Hideout (party 1) uses the Pikachu version's party: Onix 25, Rhyhorn 24, Persian 29
(Red: Kangaskhan 29).  The species byte is changed in place (same length), and his entry (71, 1) in phase 132's Kanto
trainer-move table (hook 7E:7D78 -> table bank) gets the Pikachu version's moves (pokeyellow learnsets; Yellow has no
special moves for this party)."""
from lib import *
import p132_tmoves as T

GIO, PARTY = 71, 1


def _party_offset(rom):
    tg = rom[T.TG_REF + 1] | rom[T.TG_REF + 2] << 8
    t = T.TR_BANK * 0x4000 + tg - 0x4000
    o = T.TR_BANK * 0x4000 + (rom[t + 2 * (GIO - 1)] | rom[t + 2 * (GIO - 1) + 1] << 8) - 0x4000
    o = rom.index(0x50, o) + 1          # name of party 1
    assert rom[o] == 0, rom[o]
    return o + 1


def apply(rom, log):
    MON = load_consts(PC + '/constants/pokemon_constants.asm')
    o = _party_offset(rom)
    want_old = bytes([25, MON['ONIX'], 24, MON['RHYHORN'], 29, MON['KANGASKHAN'], 0xFF])
    assert rom[o:o + 7] == want_old, rom[o:o + 7].hex()
    rom[o + 5] = MON['PERSIAN']
    # moves: phase 132's table
    g = fo(0x7E, 0x7D78)
    assert rom[g] == 0x3E and rom[g + 2] == 0x21 and rom[g + 5] == 0xCF, rom[g:g + 9].hex()
    bank, a0 = rom[g + 1], rom[g + 3] | rom[g + 4] << 8
    tab = fo(bank, a0 + 112)
    while rom[tab] and (rom[tab], rom[tab + 1]) != (GIO, PARTY): tab += 4
    assert rom[tab] == GIO, 'no table entry'
    d = fo(bank, rom[tab + 2] | rom[tab + 3] << 8)
    yel = T.Gen1(T.PY)
    mv = [yel.moves('ONIX', 25), yel.moves('RHYHORN', 24), yel.moves('PERSIAN', 29)]
    rom[d:d + 12] = bytes(sum((list(m) for m in mv), []))
    log.append('Rocket Hideout Giovanni: Onix 25 / Rhyhorn 24 / Persian 29 (Pikachu version), moves %s (%02X:%04X)'
               % (mv, bank, rom[tab + 2] | rom[tab + 3] << 8))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
