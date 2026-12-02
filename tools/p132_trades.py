"""Phase 132 part: Kanto in-game trades.
 1. Route 2 trade house (map 26:82): its script (69:4309) used trade 11 = Route 11 gate's Nidorino -> Nidorina "テりー":
    phase 27 put Red's Abra -> Mr. Mime "バりバり" at entry 11 and phase 35 wrote Terry over it.  The NPC trade table
    (3F:7A53, 15 entries; the next 16 bytes are other data) moves to bank $3F free space with a 16th entry (15) for
    Abra -> Mr. Mime "バりバり" (Japanese Red's trade, nickname from Red's table 0x7204B), and the Route 2 script uses it.
    (The trade index is [wJumptableIndex? CF57] & $0F, so 16 entries fit.)
 2. Trade texts dropped the gender sign (「ニドランを もとめてる」「ボクの ニドランと」): GetTradeMonName (3F:4DE7)
    called GetBasePokemonName (00:33EC, which cuts the name at ♂/♀); it now calls GetPokemonName (00:3407), as Red
    names 「ニドラン♀」「ニドラン♂」.
 3. The trade animation's tube showed the Pokémon icon in the trade tube's fixed green: after SCGB_TRADE_TUBE
    (0A:5128 ld b,$1B / call GetSGBLayout) OBJ palette 0 (the icon and its bubble) gets the Pokémon's own icon colors
    (the kit's icon palettes, 93:4818 with d = wTempIconSpecies $D296, e = 0, hl = 0).
"""
from lib import *

NPC_TRADES_REF = 0xFCDCF          # 3F:4DCF ld hl, NPCTrades
ROUTE2_TRADE_ID = (0x69, 0x4309)  # trade 11 -> 15
ABRA, MR_MIME = 0x3F, 0x7A
GET_TRADE_NAME = (0x3F, 0x4DEB)   # call GetBasePokemonName -> GetPokemonName
TUBE_PALS = (0x0A, 0x5128)        # ld b, SCGB_TRADE_TUBE / call GetSGBLayout
ICON_PAL = 0x4818                 # bank $93: d = species, e = OBJ palette, hl = mon struct or 0
W_TEMP_ICON_SPECIES = 0xD296


def w16(v): return bytes([v & 0xFF, v >> 8])


def put_free(rom, bank, data, margin=2):
    o = bank_free_tail(rom, bank)[0] + margin
    assert o + len(data) <= (bank + 1) * 0x4000
    rom[o:o + len(data)] = data
    return 0x4000 + o % 0x4000


def apply(rom, log):
    from jpchar import encode
    # ---- 1. the table: 15 entries + Abra -> Mr. Mime
    assert rom[NPC_TRADES_REF] == 0x21
    old = fo(0x3F, rom[NPC_TRADES_REF + 1] | rom[NPC_TRADES_REF + 2] << 8)
    table = bytearray(rom[old:old + 16 * 15])
    assert table[16 * 11 + 1:16 * 11 + 3] == bytes([0x21, 0x1E]), table[16 * 11:16 * 11 + 16].hex(' ')   # Terry
    aka = open(os.path.join(ROOT, 'aka', [f for f in os.listdir(os.path.join(ROOT, 'aka')) if f.endswith('.gb')][0]),
               'rb').read()
    assert aka[0x7204B:0x7204D] == bytes([0x94, 0x2A])                 # Red: ABRA -> MR_MIME
    nick = aka[0x7204B + 3:0x7204B + 7]
    e = bytes([0x00, ABRA, MR_MIME]) + nick + bytes([0x96, 0x66, 0x00]) + (31415 + 1111 * 15).to_bytes(2, 'little') + \
        encode('ミツル').rstrip(b'\x50')[:3] + b'\x00'
    assert len(e) == 16
    table += e
    nt = put_free(rom, 0x3F, bytes(table))
    rom[NPC_TRADES_REF + 1:NPC_TRADES_REF + 3] = w16(nt)
    o = fo(*ROUTE2_TRADE_ID)
    assert rom[o - 1] == 0x95 and rom[o] == 11, rom[o - 3:o + 3].hex(' ')
    rom[o] = 15
    log.append('NPC trades: table 3F:%04X (16 entries), Route 2 house -> 15 (Abra -> Mr. Mime 「バりバり」)' % nt)
    # ---- 2. names with ♂ / ♀
    o = fo(*GET_TRADE_NAME)
    assert rom[o:o + 3] == bytes([0xCD, 0xEC, 0x33])
    rom[o + 1:o + 3] = w16(0x3407)
    log.append('trade texts: GetPokemonName (with ♂/♀), 3F:4DEB')
    # ---- 3. the icon's colors in the tube
    o = fo(*TUBE_PALS)
    assert rom[o:o + 5] == bytes([0x06, 0x1B, 0xCD, 0x0C, 0x33])
    ent = put_free(rom, 0x93, bytes([0xFA]) + w16(W_TEMP_ICON_SPECIES) + bytes([0x57, 0x1E, 0x00, 0x21, 0x00, 0x00,
                                                                                    0xC3]) + w16(ICON_PAL))
    hook = put_free(rom, 0x0A, bytes([0x06, 0x1B, 0xCD, 0x0C, 0x33, 0x3E, 0x93, 0x21]) + w16(ent) + bytes([0xCF, 0xC9]))
    rom[o:o + 5] = bytes([0xCD]) + w16(hook) + bytes([0x00, 0x00])
    log.append('trade tube: icon colors (0A:5128 -> 0A:%04X -> 93:%04X)' % (hook, ent))


import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if __name__ == '__main__':
    import sys
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom); open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
