"""Phase 137 part: Lavender Town and the Pokémon Tower as in Red.
 * Music: the maps used Crystal's MUSIC_LAVENDER_TOWN ($0E), whose intro is Red's but whose rest is Gold/Silver's
   calmer tune; the tower (phase 11) played the same song.  Red's Music_Lavender (bank 2) and Music_PokemonTower
   (bank 1F) are converted to Crystal's sound engine (tools/gen1audio.py, as phases 53 / 102 did, so Crystal's sound
   effects still play): Music_Lavender replaces song $0E (Lavender Town and its houses), Music_PokemonTower takes song
   $53 (MUSIC_GS_OPENING_2: phase 53's converted intro, which phase 68 plays with Red's own engine instead), set as
   the music of the tower's seven floors (26:14-20).  Red's drum 7 = Crystal's drum kit 0 entry 7 (Triangle2).
   Both songs' channel 3 use Red's wave 5, which is no wave of its own: the 16 bytes after wave 4 in each audio bank
   (other data), whose odd sound is part of these songs; Crystal's wave 5 is another wave.  Crystal reads wave
   (index & 15) * 16 from WaveSamples (3A:4DB2), so 10-15 read other data: "ld de, WaveSamples / add hl, de" at
   3A:4275 now calls WaveSel, put in the place of the unused music command $EE (MusicEE, 3A:483E, 53 bytes, used by
   no song), which reads waves 10 / 11 from two copies of Red's bank 2 / bank 1F wave 5 there; the songs' wave 5 ->
   10 (Lavender) / 11 (tower).

 * Pokémon Tower 2F: Shigeru (object 2 at (14,5), phase 11) only battled when talked to.  As in Red, stepping on
   (15,5) or (14,6) starts his scene: the player turns to him (left / up), he to the player, then his talk script
   (phase 98's music, text, battle).  After the battle he walks away as in Red (down-then-right when the player stood
   on his right, right-then-down otherwise) before he disappears.  2F's event table gets the two coord events (moved to
   bank 7B's free space).
"""
import os
from lib import *
from gen1audio import Song

FC = SC + '/akafc/akafc.gbc'
MUSIC_TABLE = 0x506E                 # bank 3A, 3 bytes per song
AUD_BANK = 0x20
MUS_LAVENDER, MUS_TOWER = 0x0E, 0x53
RED1_HEADERS, RED3_HEADERS = 0x6F2E, 0x6EBF       # Red's bank 2 / bank 1F sound headers
RED_LAVENDER, RED_TOWER = 0xD4, 0xF0
TOWER_MAPS = [(26, m) for m in range(14, 21)]
WAVE_LD = 0x4275                     # bank 3A: ld de, WaveSamples / add hl, de
WAVES = 0x4DB2
MUSIC_EE, MUSIC_EE_LEN = 0x483E, 0x35
RED_WAVE0 = {0x02: 0x72A1, 0x1F: 0x7232}          # Red's wave 0 in bank 2 / 1F; wave 5 = + 80
WAVE_ID = {0x02: 10, 0x1F: 11}


def waves(rom, F, log):
    o = fo(0x3A, WAVE_LD)
    assert rom[o:o + 4] == bytes([0x11, WAVES & 0xFF, WAVES >> 8, 0x19]), rom[o:o + 4].hex()
    e = fo(0x3A, MUSIC_EE)
    assert rom[e:e + 6] == bytes.fromhex('fa99c2e6035f'), rom[e:e + 6].hex()
    t = 0x3A * 0x4000
    assert bytes(rom[t:t + 0x4000]).count(bytes([MUSIC_EE & 0xFF, MUSIC_EE >> 8])) == 1   # only the command table
    cw = MUSIC_EE + 15
    code = bytes([0x7D, 0xFE, 0xA0, 0x30, 0x05,                       # ld a, l / cp $A0 / jr nc, .custom
                  0x11, WAVES & 0xFF, WAVES >> 8, 0x19, 0xC9,         # ld de, WaveSamples / add hl, de / ret
                  0x11, (cw - 0xA0) & 0xFF, (cw - 0xA0) >> 8, 0x19, 0xC9])   # .custom: ld de, waves - $A0 / ...
    data = b''
    for b in (0x02, 0x1F):
        w = fcb_(F, b, RED_WAVE0[b])
        assert F[w:w + 8] == bytes([0x02, 0x46, 0x8A, 0xCE, 0xFF, 0xFE, 0xED, 0xDC])
        data += F[w + 80:w + 96]
    blob = code + data
    assert len(blob) <= MUSIC_EE_LEN
    rom[e:e + len(blob)] = blob
    rom[e + len(blob):e + MUSIC_EE_LEN] = bytes(MUSIC_EE_LEN - len(blob))
    rom[o:o + 4] = bytes([0xCD, MUSIC_EE & 0xFF, MUSIC_EE >> 8, 0x00])
    log.append("waves 10 / 11 = Red's wave 5 of bank 2 / 1F (WaveSel at 3A:%04X, in the unused command $EE)" % MUSIC_EE)


def fcb_(F, b, a): return b * 0x4000 + a - 0x4000


def red_wave5(song, bank):
    """channel 3's note_type with wave 5 -> this bank's copy"""
    n = 0
    for a, (ch, raw, k) in list(song.ins.items()):
        if ch == 2 and k == 'notetype' and raw[1] & 15 == 5:
            song.ins[a] = (ch, bytes([raw[0], raw[1] & 0xF0 | WAVE_ID[bank]]) + raw[2:], k); n += 1
    return n


def music(rom, log):
    F = open(FC, 'rb').read()
    songs = [(MUS_LAVENDER, 'Music_Lavender', Song(F, 0x02, RED1_HEADERS + 3 * RED_LAVENDER, {7: 7}, 0)),
             (MUS_TOWER, 'Music_PokemonTower', Song(F, 0x1F, RED3_HEADERS + 3 * RED_TOWER, {}, 0))]
    waves(rom, F, log)
    for (mid, name, s_), b in zip(songs, (0x02, 0x1F)):
        log.append('%s: wave 5 -> %d (%d places)' % (name, WAVE_ID[b], red_wave5(s_, b)))
    f, n = bank_free_tail(rom, AUD_BANK); f += 16
    for mid, name, s in songs:
        base = 0x4000 + f % 0x4000
        h, data = s.build(base)
        assert len(data) + 32 < n, (len(data), n)
        rom[f:f + len(data)] = data
        t = fo(0x3A, MUSIC_TABLE) + 3 * mid
        rom[t:t + 3] = bytes([AUD_BANK, h & 0xFF, h >> 8])
        log.append('%s -> music $%02X (%02X:%04X, %d bytes)' % (name, mid, AUD_BANK, h, len(data)))
        f += len(data) + 1; n -= len(data) + 1
    from build_phase17 import US
    G = US.get().groups()
    for g, m in TOWER_MAPS:
        hd = G[g - 1] + 9 * (m - 1)
        assert rom[hd + 6] == MUS_LAVENDER, (g, m, rom[hd + 6])
        rom[hd + 6] = MUS_TOWER
    log.append('Pokémon Tower 1F-7F (26:14-20): music $%02X' % MUS_TOWER)


TOWER2F = (26, 15)
SB = 0x7B
RIVAL_OBJ, RIVAL_FLAG, RIVAL_TALK = 2, 0x05CC, 0x7377
AFTER = 0x7E65                       # phase 98's block after his battle
W_X = 0xDC7E
DOWN, UP, LEFT, RIGHT = 0, 1, 2, 3
STEP = {DOWN: 0x0C, UP: 0x0D, LEFT: 0x0E, RIGHT: 0x0F}


def rival(rom, log):
    from build_phase17 import US
    G = US.get().groups()
    hd = G[TOWER2F[0] - 1] + 9 * (TOWER2F[1] - 1)
    at = fo(rom[hd], rom[hd + 3] | rom[hd + 4] << 8)
    assert rom[at + 6] == SB
    ev_a = rom[at + 9] | rom[at + 10] << 8
    ev = parse_events(rom, SB, ev_a)
    assert ev['coords'] == [] and len(ev['objs']) == 2
    ob = ev['objs'][0][1]
    assert ob[1] == 5 + 4 and ob[2] == 14 + 4 and (ob[9] | ob[10] << 8) == RIVAL_TALK and (ob[11] | ob[12] << 8) == RIVAL_FLAG, ob.hex()
    o = fo(SB, AFTER)
    tail = bytes([0x6D, RIVAL_OBJ, 0x33, RIVAL_FLAG & 0xFF, RIVAL_FLAG >> 8, 0x81, 0x90])
    assert rom[o:o + 11] == bytes([0x7E, 0xF1, 0x00, 0x47, 0x4B, SB]) + bytes(rom[o + 6:o + 8]) + b'\x53\x49\x6d' and \
        rom[o + 10:o + 17] == tail, rom[o:o + 17].hex()
    f, n = bank_free_tail(rom, SB); f += 4
    a = Asm(0x4000 + f % 0x4000)
    for lab, pdir, rdir in (('c1', LEFT, RIGHT), ('c2', UP, DOWN)):
        a.label(lab)
        a.checkevent(RIVAL_FLAG); a.iftrue('ce')
        a.turnobject(0, pdir); a.turnobject(RIVAL_OBJ, rdir)
        a.db(0x67, RIVAL_OBJ)                      # setlasttalked (his talk script starts with faceplayer)
        a.sjump(RIVAL_TALK)
    a.label('ce'); a.end()
    a.label('aft')                                  # after the battle: walk away, then as before
    a.readmem(W_X); a.ifequal(15, 'al')
    a.applymovement(RIVAL_OBJ, 'mr'); a.sjump('ad')
    a.label('al'); a.applymovement(RIVAL_OBJ, 'ml')
    a.label('ad'); a.raw(tail)
    a.label('ml'); a.db(*[STEP[d] for d in (DOWN, DOWN, RIGHT, RIGHT, RIGHT, RIGHT, DOWN, DOWN)], 0x47)
    a.label('mr'); a.db(*[STEP[d] for d in (RIGHT, DOWN, DOWN, RIGHT, DOWN, DOWN, RIGHT, RIGHT)], 0x47)
    # the event table, with the two coord events
    a.label('events')
    st, en = ev['start'], ev['end']
    raw = bytes(rom[st:en])
    nw = len(ev['warps'])
    cpos = 2 + 1 + 5 * nw                           # the coord count
    assert raw[cpos] == 0
    a.raw(raw[:cpos]); a.db(2)
    for (x, y, lab) in ((15, 5, 'c1'), (14, 6, 'c2')):
        a.db(0xFF, y, x, 0); a.dw(lab); a.db(0, 0)
    a.raw(raw[cpos + 1:])
    code = a.done()
    assert len(code) + 8 < n, (len(code), n)
    rom[f:f + len(code)] = code
    e = a.labels['events']
    rom[at + 9] = e & 0xFF; rom[at + 10] = e >> 8
    ad = a.labels['aft']
    rom[o + 10:o + 13] = bytes([0x03, ad & 0xFF, ad >> 8])
    log.append('Pokémon Tower 2F: Shigeru comes at (15,5) / (14,6) (coord events, %02X:%04X), walks away after the battle'
               % (SB, a.base))


def apply(rom, log):
    music(rom, log)
    rival(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
