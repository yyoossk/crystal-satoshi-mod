"""Phase 139 part (Tyo's report on Ver.1.4.8):
 (a) The Poké Flute was silent.  Crystal's SFX_POKEFLUTE (channel 7, toggle_sfx) sounds only its first note here (then the
     wave channel stays quiet while the script waits ~10 s), and in battle Crystal plays nothing at all.  Now the flute
     plays the radio's Poké Flute tune (MUSIC_POKE_FLUTE_CHANNEL, $40) for 3 seconds, then the music that was playing
     (map or battle) starts again: routine 8F:FL_PLAY.
     - Route 12 / 16 Snorlax scripts (phases 35 / 36): playsound SFX_POKEFLUTE / waitsfx -> callasm 8F:FL_PLAY.
     - The item (PokeFluteEffect, bank 3): 「ポケモンのふえを ふいてみた」 (with the tune) is shown every time, before
       「すべての ポケモンが めをさました！」 (someone woke up) or 「うーん！ すばらしい ねいろだ！」 (nobody); the tune
       plays in battle too.
 (b) Route 15 gate 2F: the left binoculars (Red: hidden event at (1, 2), Route15GateLeftBinoculars) - Red's text (a big
     bird flying to the sea), then Articuno's picture and cry (as Red: text, cry, the picture in a box).
 (c) Route 15 gate 2F, Oak's aide: the Exp. Share text was Red's Exp. All (all party Pokémon share, put it in the PC
     to turn it off); now Crystal's: the holder gets experience without battling, shared with the ones that fought.
 (d) Route 23's badge guards did not talk: phase 138's hidden Elixer flag in the Pokémon Tower 5F ($AF0) is past the
     extended flags (DA01-DA5E) - it is bit 0 of DA5F, Route 23's scene byte (phase 24).  Picking the Elixer up set the
     scene to 1 and Route 23's scene script (the guards) stopped running.  The Elixer now uses the free flag $ADD, and a
     game that already set $AF0 is mended on entering Route 23 or the Tower 5F (new map callbacks: $AF0 set -> set $ADD,
     clear $AF0).
"""
from lib import *


def w16(v): return bytes([v & 0xFF, v >> 8])

FL_BANK = 0x8F
PLAY_MUSIC2 = 0x3B49                  # home: stop the music, then play de
DELAY_FRAMES = 0x0468
CH1_MUSIC = 0xC101                    # channel 1's music id (lo, hi)
MUSIC_FLUTE = 0x40                    # MUSIC_POKE_FLUTE_CHANNEL
FLUTE_FRAMES = 180

SNORLAX_SFX = [(0x5B, 0x58B1), (0x73, 0x55D6)]      # playsound SFX_POKEFLUTE / waitsfx (Route 12 / 16)

ITEM_BANK = 3
EFFECT_TEXTS = 0x78A9                 # ld a,[wPokeFluteCuredSleep] / and a / ld hl,.PlayedFluteText / jp z,PrintText / ld hl,.PlayedTheFlute / call PrintText
PLAYED_FLUTE_TEXT = 0x78DE
PLAYED_THE_FLUTE_ASM = 0x7920         # .PlayedTheFlute's text_asm

G15_BANK = 0x73
G15_ATTR = 0x1CF5C7                   # Route 15 gate 2F map attributes (phase 35)
G15_EVENTS = 0x74DE
G15_AIDE_AFTER = 0x59CD               # writetext (Red's Exp. All text)
ARTICUNO = 144
RED_BINOC_LEFT = (0x17, 0x7925)       # JP Red: _Route15UpstairsBinocularsText

TOWER5F = (26, 18)
ROUTE23 = (16, 1)
EV_OLD, EV_NEW = 0xAF0, 0xADD
ELIXER = 0x41


def put(rom, bank, blob, gap=2):
    s = bank_free_tail(rom, bank)[0] + gap
    assert s + len(blob) <= (bank + 1) * 0x4000, (hex(bank), len(blob))
    rom[s:s + len(blob)] = blob
    return 0x4000 + s % 0x4000


def flute(rom, log):
    a = 0x4000 + (bank_free_tail(rom, FL_BANK)[0] + 2) % 0x4000
    code = bytes([0xFA]) + w16(CH1_MUSIC) + bytes([0x5F, 0xFA]) + w16(CH1_MUSIC + 1) + bytes([0x57, 0xD5,
                  0x11]) + w16(MUSIC_FLUTE) + bytes([0xCD]) + w16(PLAY_MUSIC2) + \
        bytes([0x0E, FLUTE_FRAMES, 0xCD]) + w16(DELAY_FRAMES) + bytes([0xD1, 0xCD]) + w16(PLAY_MUSIC2) + bytes([0xC9])
    assert put(rom, FL_BANK, code) == a
    for b, s in SNORLAX_SFX:
        o = fo(b, s); assert rom[o:o + 4] == bytes([0x84, 0x26, 0x00, 0x85]), rom[o:o + 4].hex(' ')
        rom[o:o + 4] = bytes([0x0E, FL_BANK]) + w16(a)                                  # callasm
    # the item
    o = fo(ITEM_BANK, EFFECT_TEXTS)
    old = bytes.fromhex('fa 02 d0 a7 21 de 78 ca 41 10 21 0d 79 cd 41 10')
    assert rom[o:o + 16] == old, rom[o:o + 16].hex(' ')
    rom[o:o + 16] = bytes.fromhex('21 0d 79 cd 41 10 fa 02 d0 a7 21 de 78 ca 41 10')
    o = fo(ITEM_BANK, PLAYED_FLUTE_TEXT)
    assert rom[o:o + 16] == bytes.fromhex('00 54 c9 cc b4 dd 7f cc b2 c0 e7 51 b3 e3 de e7')
    t = bytes.fromhex('00 b3 e3 de e7 4f bd 3a d7 bc b2 7f c8 b2 db 30 e7 58')     # うーん！ / すばらしい ねいろだ！
    assert rom[o + 11:o + 29] == bytes([0x51]) + t[1:]
    rom[o:o + len(t)] = t
    o = fo(ITEM_BANK, PLAYED_THE_FLUTE_ASM)
    assert rom[o:o + 20] == bytes.fromhex('fa 5e d2 a7 20 0b d5 11 26 00 cd db 3b cd e2 3b d1 c3 01 14')
    rom[o:o + 17] = bytes([0xD5, 0x3E, FL_BANK, 0x21]) + w16(a) + bytes([0xCF, 0xD1]) + bytes(9)   # farcall
    log.append('Poké Flute: the radio tune 3 s, then the music again (8F:%04X); Snorlax scripts 5B:58B1 / 73:55D6, '
               'the item (in battle too)' % a)


def route15(rom, log):
    import redmap as RM
    at = rom[G15_ATTR:G15_ATTR + 12]
    assert at[6] == G15_BANK and (at[9] | at[10] << 8) == G15_EVENTS
    ev = parse_events(rom, G15_BANK, G15_EVENTS)
    assert len(ev['bgs']) == 1 and ev['bgs'][0][1][:3] == bytes([2, 6, 1])
    # (c) the aide's Exp. Share text
    o = fo(G15_BANK, G15_AIDE_AFTER); assert rom[o:o + 3] == bytes([0x4C, 0x2A, 0x70])
    from jpchar import encode
    aide = b'\x00' + encode('がくしゅうそうちを<LINE>もたせた　<POKEMON>は<CONT>たたかわなくても<CONT>けいけんちが　もらえます'
                            '<PARA>でも　たたかった　<POKEMON>と<LINE>わけあうので<CONT>1ぴき　あたりの　わけまえは'
                            '<CONT>すくなく　なります<DONE>')
    ta = put(rom, G15_BANK, aide)
    rom[o + 1:o + 3] = w16(ta)
    # (b) the left binoculars: text, cry, picture
    txt = RM.crystal_text(*RED_BINOC_LEFT); assert txt[-1] == 0x57
    t = put(rom, G15_BANK, txt + b'\x00\x57')
    empty = t + len(txt)
    sc = bytes([0x47, 0x4C]) + w16(t) + bytes([0x53, 0x4C]) + w16(empty) + bytes([0x83]) + w16(ARTICUNO) + \
        bytes([0x55, ARTICUNO, 0x53, 0x56, 0x49, 0x90])
    s = put(rom, G15_BANK, sc, gap=0)
    # events: the new bg event first (y 2, x 1, BGEVENT_UP)
    p = ev['bgs'][0][0] - 1
    new = bytes(rom[ev['start']:p]) + bytes([2]) + bytes([2, 1, 1]) + w16(s) + bytes(rom[p + 1:ev['end']])
    e = put(rom, G15_BANK, new)
    rom[G15_ATTR + 9:G15_ATTR + 11] = w16(e)
    log.append('Route 15 gate 2F: left binoculars (Articuno: text, cry, picture) %02X:%04X, events %02X:%04X; '
               "Oak's aide: Crystal's Exp. Share text %02X:%04X" % (G15_BANK, s, G15_BANK, e, G15_BANK, ta))


def map_attr(rom, gm):
    from build_phase17 import US
    G = US.get().groups()
    hd = G[gm[0] - 1] + 9 * (gm[1] - 1)
    return fo(rom[hd], rom[hd + 3] | rom[hd + 4] << 8)


def elixer_flag(rom, log):
    # the hidden Elixer's data (Tower 5F)
    at5 = map_attr(rom, TOWER5F); bank5 = rom[at5 + 6]
    ev5 = parse_events(rom, bank5, rom[at5 + 9] | rom[at5 + 10] << 8)
    hits = [b for _, b in ev5['bgs'] if b[2] == 7]
    assert len(hits) == 1
    d = fo(bank5, hits[0][3] | hits[0][4] << 8)
    assert rom[d:d + 3] == bytes([EV_OLD & 0xFF, EV_OLD >> 8, ELIXER]), rom[d:d + 3].hex(' ')
    rom[d:d + 2] = w16(EV_NEW)
    # mend: $AF0 set -> $ADD set, $AF0 clear
    def mend(a, then):
        a.checkevent(EV_OLD); a.iffalse(then); a.setevent(EV_NEW); a.clearevent(EV_OLD)
    # Tower 5F: no scenes, one new callback (MAPCALLBACK_NEWMAP)
    ms5 = rom[at5 + 7] | rom[at5 + 8] << 8
    assert rom[fo(bank5, ms5):fo(bank5, ms5) + 2] == b'\x00\x00'
    s = bank_free_tail(rom, bank5)[0] + 2
    a = Asm(0x4000 + s % 0x4000)
    a.db(0, 1, 5); a.dw('cb')
    a.label('cb'); mend(a, 'e'); a.label('e'); a.endcallback()
    blob = a.done(); assert s + len(blob) <= (bank5 + 1) * 0x4000
    rom[s:s + len(blob)] = blob
    rom[at5 + 7:at5 + 9] = w16(a.base)
    # Route 23: its scene + its NEWMAP callback (the Victory Road boulders), mend first
    at23 = map_attr(rom, ROUTE23); b23 = rom[at23 + 6]
    ms = fo(b23, rom[at23 + 7] | rom[at23 + 8] << 8)
    assert rom[ms] == 1 and rom[ms + 3:ms + 6] == bytes([0, 0, 1]) and rom[ms + 6] == 5
    scene0 = rom[ms + 1] | rom[ms + 2] << 8; cb = rom[ms + 7] | rom[ms + 8] << 8
    s = bank_free_tail(rom, b23)[0] + 2
    a = Asm(0x4000 + s % 0x4000)
    a.db(1); a.dw(scene0); a.dw(0); a.db(1, 5); a.dw('cb')
    a.label('cb'); mend(a, 'o'); a.label('o'); a.sjump(cb)
    blob = a.done(); assert s + len(blob) <= (b23 + 1) * 0x4000
    rom[s:s + len(blob)] = blob
    rom[at23 + 7:at23 + 9] = w16(a.base)
    log.append('Tower 5F hidden Elixer: flag $AF0 (= Route 23 scene byte DA5F bit 0) -> $ADD; old games mended on '
               'entering Route 23 (%02X:%04X) / Tower 5F (%02X:%04X)' % (b23, rom[at23 + 7] | rom[at23 + 8] << 8,
                                                                       bank5, rom[at5 + 7] | rom[at5 + 8] << 8))


def apply(rom, log):
    flute(rom, log)
    route15(rom, log)
    elixer_flag(rom, log)


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
