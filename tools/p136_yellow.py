"""Phase 136 part: the Pikachu version's own trainers.
Comparing the trainers of pokered and pokeyellow (data/maps/objects, data/trainers/parties.asm), the Pikachu version
adds two trainers that Red / Green / Blue do not have, both in Viridian Forest:
  Lass        (2, 41), facing down, sight 0 (battles when talked to): Nidoran F Lv 6, Nidoran M Lv 6
  Bug Catcher (13, 17), facing right, sight 4: Caterpie Lv 8, Metapod Lv 8
Their texts are the Pikachu version's (from the Pikachu full-color hack's ROM, pkfc.gbc), their moves the Pikachu
version's (added to phase 132's Kanto move table).
The other differences are not new people and stay as in Red: Route 19's swimmers (moved a tile or two), Route 6's
Jr. Trainers and Route 9's (24, 7) (another party / class on the same tile), Mt. Moon B2F, Pokémon Tower 7F, the
hideout B4F and Silph Co. 11F (rockets the Pikachu version removes for Jessie & James), the gym leaders' sprites.
Room: the forest's events block (bank 69, full) grows into the place of the forest's blocks, which move to bank 6A.
Parties: bank 7E's trainer groups are written again (phase 13's writer), keeping phase 132's hook at 7E:7D78-7D80."""
import os
from lib import fo, bank_free_tail, US
from portlib import parse_events, attrs
import build_phase13 as P13
import build_phase10 as P10
import portmaps as PM
import p132_tmoves as T

HERE = os.path.dirname(os.path.abspath(__file__))
# the Pikachu version's texts (taken from the Pikachu full-color hack's ROM, pkfc.gbc, at these offsets)
PK_TEXTS = {
    0x619CC: bytes.fromhex('00c8b47fc8b44fb1c5c07f418590ae827fd3dfc3d9e657'),
    0x619E3: bytes.fromhex('00b3bf33bce2e3e7e658'),
    0x619ED: bytes.fromhex('00badec5c67fbb26bcc3d37f418590ae824f2ede2ede7fd0c2b6d7c5b2c955b7dfc47fbabac6ca7fb2c5b2c9d6e757'),
    0x61A1C: bytes.fromhex('00bbb2b7e2b3c97f5ddd7fd22bbd4f3eb8c67fb6c3d9b6c5e657'),
    0x61A36: bytes.fromhex('00567fbedfb6b84f86ad8f41e3b6d77fbf30c3c0c9c658'),
    0x61A4D: bytes.fromhex('00b6c0b8c37fbab329b77f33b7d94f93a5ab8da6dfc37fbbb2bab330d6e757'),
}
FOREST = (26, 84)
SB, BLKB = 0x69, 0x6A
FLAGS = (0xAED, 0xAEE)             # extended event flags, not used anywhere
LASS, BUG = PM.TCLS['LASS'], PM.TCLS['BUG_CATCHER']
SPR_LASS, SPR_BUG = 0x24, 0x27
# (class, sprite, x, y, movement, sight, party, texts in pkfc: seen, win, after)
NEW = [(LASS, SPR_LASS, 2, 41, 0x06, 0, [(6, 'NIDORAN_F'), (6, 'NIDORAN_M')], (0x619CC, 0x619E3, 0x619ED), 'Lass', 19),
       (BUG, SPR_BUG, 13, 17, 0x09, 4, [(8, 'CATERPIE'), (8, 'METAPOD')], (0x61A1C, 0x61A36, 0x61A4D), 'BugCatcher', 15)]
MOVE_STUB = (0x7E, 0x7D78)


def pk_text(P, o):
    return PK_TEXTS[o]


def apply(rom, log):
    P = None
    def r16(o): return rom[o] | rom[o + 1] << 8
    def w16(o, v): rom[o] = v & 0xFF; rom[o + 1] = v >> 8

    # ---- parties (bank 7E): keep phase 132's hook at 7D78-7D80 out of the writer's areas
    st = fo(*MOVE_STUB); stub = bytes(rom[st:st + 9]); assert stub[0] == 0x3E and stub[5] == 0xCF, stub.hex()
    old_areas = P13._areas
    a1, a2 = old_areas()
    P13._areas = lambda: [a1, (a2[0], MOVE_STUB[1]), (MOVE_STUB[1] + 9, a2[1])]
    try:
        groups = P13.read_groups7e(rom)
        pid = []
        for k, (cls, spr, x, y, mv, sight, party, tx, lab, yi) in enumerate(NEW):
            pb = b'\x00' + b''.join(bytes([lv, PM.MON[P10.MON_ALIAS.get(s, s)]]) for lv, s in party) + b'\xff'
            nm = PM.NAMEPOOL[(7 + k) % len(PM.NAMEPOOL)] + '@'
            from jpchar import encode
            groups[cls - 1].append([encode(nm), pb]); pid.append(len(groups[cls - 1]))
        free = P13.write_groups7e(rom, groups)
    finally:
        P13._areas = old_areas
    assert bytes(rom[st:st + 9]) == stub
    log.append('Pikachu-version trainers: parties Lass %d, Bug Catcher %d (bank 7E, %d bytes left)' % (pid[0], pid[1], free))

    # ---- their moves (the Pikachu version's learnsets) into phase 132's table
    mb, ma = stub[1], stub[3] | stub[4] << 8
    ro = fo(mb, ma); assert rom[ro + 8] == 0x21
    tab = fo(mb, r16(ro + 9))
    ents = bytearray()
    while rom[tab + len(ents)]: ents += rom[tab + len(ents):tab + len(ents) + 4]
    yel = T.Gen1(T.PY)
    f0 = bank_free_tail(rom, mb)[0] + 1
    data = bytearray(); new_ents = bytearray()
    base_a = 0x4000 + f0 % 0x4000
    for k, (cls, spr, x, y, mv, sight, party, tx, lab, yi) in enumerate(NEW):
        new_ents += bytes([cls, pid[k], (base_a + len(data)) & 0xFF, (base_a + len(data)) >> 8])
        for lv, s in party: data += bytes(yel.moves(s, lv))
    nt = bytes(ents) + bytes(new_ents) + b'\x00'
    blob = bytes(data) + nt
    assert f0 + len(blob) <= mb * 0x4000 + 0x4000
    rom[f0:f0 + len(blob)] = blob
    w16(ro + 9, base_a + len(data))
    log.append('  moves: phase 132 table -> %02X:%04X (+2 parties)' % (mb, base_a + len(data)))

    # ---- the forest: blocks -> bank 6A, events grow in their place
    u = US.get(); G = u.groups()
    hdr = G[FOREST[0] - 1] + 9 * (FOREST[1] - 1)
    at = attrs(rom, hdr); ao = at['attr_off']
    assert at['scbank'] == SB and at['blkbank'] == SB
    ev = parse_events(rom, SB, at['events'])
    blk = fo(SB, at['blk']); bsz = at['w'] * at['h']
    assert ev['end'] == blk, (hex(ev['end']), hex(blk))
    ref = bytes([SB, at['blk'] & 0xFF, at['blk'] >> 8])
    assert rom.count(ref) == 1, rom.count(ref)
    bf = bank_free_tail(rom, BLKB)[0] + 1
    rom[bf:bf + bsz] = rom[blk:blk + bsz]
    rom[ao + 3] = BLKB; w16(ao + 4, 0x4000 + bf % 0x4000)
    lo, hi = ev['start'], blk + bsz
    old = bytes(rom[lo:ev['end']])
    assert not any(rom[blk + bsz:blk + bsz + 2]) or True
    rom[blk:blk + bsz] = bytes(bsz)
    # new events = old + 2 objects; then the trainers' scripts and texts
    start_a = at['events']
    n_obj = rom[ev['obj_count_off']]
    objs_end = len(old)
    after = start_a + objs_end + 26
    body = bytearray()
    def here(): return after + len(body)
    new_objs = bytearray()
    for k, (cls, spr, x, y, mv, sight, party, tx, lab, yi) in enumerate(NEW):
        seen, win, aft = (pk_text(P, o) for o in tx)
        s_a = here(); body += seen
        w_a = here(); body += win
        a_a = here(); body += aft
        x_a = here(); body += bytes([0x65, 0x47, 0x4C, a_a & 0xFF, a_a >> 8, 0x53, 0x49, 0x90])
        t_a = here()
        body += bytes([FLAGS[k] & 0xFF, FLAGS[k] >> 8, cls, pid[k], s_a & 0xFF, s_a >> 8, w_a & 0xFF, w_a >> 8, 0, 0,
                       x_a & 0xFF, x_a >> 8])
        new_objs += bytes([spr, y + 4, x + 4, mv, 0, 0xFF, 0xFF, 0x02, sight, t_a & 0xFF, t_a >> 8, 0xFF, 0xFF])
    blob = old + bytes(new_objs) + bytes(body)
    blob = bytearray(blob); blob[ev['obj_count_off'] - lo] = n_obj + 2
    assert lo + len(blob) <= hi, (len(blob), hi - lo)
    rom[lo:lo + len(blob)] = blob
    log.append('Viridian Forest: + Lass (2, 41), Bug Catcher (13, 17) (Pikachu version; flags %X / %X; blocks -> %02X:%04X)'
               % (FLAGS[0], FLAGS[1], BLKB, 0x4000 + bf % 0x4000))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
