"""Phase 145 part: Blaine's rematch in Red's Cinnabar Gym (26:61) after the Johto Hall of Fame.
 Phase 50 hooked an old copy of the gym's script ($64:$4A19) and phase 87 Crystal's Seafoam Gym, but the Cinnabar
 Gym's Blaine runs Red's script in bank 63 ($63:$4F55: faceplayer ; opentext ; checkevent 863 ; iftrue $4FB4 ...),
 which never reaches either hook: after the Johto League he only said his after-the-badge line, and Crystal's Seafoam
 Gym is not on this MOD's map (the Seafoam Islands stay Red's), so he could not be fought again.
 Now "iftrue $4FB4" goes through a stub: after the Johto League (EVENT_BEAT_ELITE_FOUR $44) phase 87's rematch
 (first-time line once / "again?" line, yes/no, Crystal's team BLAINE 3) as in the other Kanto gyms; "no" or before
 the Johto League: Red's line ($63:$4FB4) as before.
 Phase 87's first rematch line was written for Crystal's Seafoam Gym ("the island's volcano erupted and the gym moved
 here"); in this MOD Cinnabar Island stays Red's town and Blaine is in his own gym, so that sentence is taken out.
 Phase 50's "Blaine" site $64:$4A19 (checkflag VOLCANOBADGE ; iftrue $4A2D) is Route 23's Volcano Badge guard: after the
 Johto League he started Blaine's rematch (lines and battle) instead of letting the player through.  Put back."""
from lib import fo, bank_free_tail, Asm
from jpchar import encode

SITE = (0x63, 0x4F55)
POST = 0x4FB4
EV_BEAT_E4 = 0x44
RB = 0x66                        # phase 87's Blaine rematch block ($66:$6EBB: checkevent $44 ... end)
BLOCK = 0x6EBB


def apply(rom, log):
    o = fo(*SITE)
    assert rom[o:o + 9] == bytes([0x6A, 0x47, 0x31, 0x63, 0x08, 0x09, POST & 0xFF, POST >> 8, 0x4C]), rom[o:o + 9].hex()
    # phase 87's block in bank 66: checkevent $44 ; iffalse Lp ; scall line ; yesorno ; iffalse Lp ; closetext ;
    #   winlosstext ; loadtrainer BLAINE, 3 ; startbattle ; reloadmapafterbattle ; opentext ; writetext ; waitbutton ;
    #   closetext ; end          (Lp = farsjump $64 post of the old copy)
    q = fo(RB, BLOCK)
    blk = bytearray(rom[q:q + 0x1F])
    assert blk[:3] == bytes([0x31, EV_BEAT_E4, 0x00]) and blk[3] == 0x08 and blk[10] == 0x08, blk.hex()
    assert blk[19:22] == bytes([0x5D, 0x2E, 0x03]) and blk[-1] == 0x90, blk.hex()
    lp = blk[4] | blk[5] << 8
    assert rom[fo(RB, lp)] == 0x04 and rom[fo(RB, lp) + 1] == 0x64
    # the copy in bank 66 with "no" -> Red's line in bank 63
    f = bank_free_tail(rom, RB)[0] + 16
    a = Asm(0x4000 + f % 0x4000); a.bank = RB
    a.label('blk'); a.raw(bytes(blk))
    a.label('red'); a.farsjump(SITE[0], POST)
    base = a.base; blob = bytearray(a.done())
    r = a.labels['red']
    for k in (4, 11):                                            # the two "iffalse Lp"
        assert blob[k - 1] == 0x08 and (blob[k] | blob[k + 1] << 8) == lp
        blob[k] = r & 0xFF; blob[k + 1] = r >> 8
    rom[f:f + len(blob)] = blob
    # bank 63: iftrue -> stub (farsjump to the copy)
    f3 = bank_free_tail(rom, SITE[0])[0] + 16
    s3 = 0x4000 + f3 % 0x4000
    rom[f3:f3 + 4] = bytes([0x04, RB, base & 0xFF, base >> 8])
    rom[o + 6] = s3 & 0xFF; rom[o + 7] = s3 >> 8
    # phase 87's first line: without the volcano sentence (same place, shorter)
    old = encode('{00}ウォーッ！　<PLAYER>か！<LINE>3ねんぶり　じゃのう！<PARA>しまの　かざんが　ふんかして<LINE>'
                 'ジムは　ここに　うつったんじゃ<PARA>ジョウトでも　チャンピオンか！<LINE>わしの　ほのおも<CONT>'
                 'まだまだ　もえて　おるぞ！<PARA>もういちど<LINE>しょうぶ　するか？') + b'\x57'
    new = encode('{00}ウォーッ！　<PLAYER>か！<LINE>3ねんぶり　じゃのう！<PARA>ジョウトでも　チャンピオンか！<LINE>'
                 'わしの　ほのおも<CONT>まだまだ　もえて　おるぞ！<PARA>もういちど<LINE>しょうぶ　するか？') + b'\x57'
    t = rom.find(old, RB * 0x4000, RB * 0x4000 + 0x4000)
    assert t > 0 and rom.find(old, t + 1, RB * 0x4000 + 0x4000) < 0 and len(new) < len(old)
    rom[t:t + len(old)] = new + bytes(len(old) - len(new))
    # Route 23's Volcano Badge guard: phase 50's farsjump into Blaine's rematch -> his own checkflag again
    g = fo(0x64, 0x4A19)
    assert rom[g:g + 6] == bytes([0x04, RB, 0xB1, 0x6E, 0x90, 0x90]), rom[g:g + 6].hex()
    assert rom[fo(RB, 0x6EB1):fo(RB, 0x6EB1) + 3] == bytes([0x34, 0x29, 0x00]) and rom[fo(RB, lp) + 2:fo(RB, lp) + 4] == bytes([0x2D, 0x4A])
    rom[g:g + 6] = bytes([0x34, 0x29, 0x00, 0x09, 0x2D, 0x4A])        # checkflag ENGINE_VOLCANOBADGE ; iftrue $4A2D
    log.append('Route 23: the Volcano Badge guard\'s own script again (64:4A19)')
    log.append('Cinnabar Gym: Blaine\'s rematch after the Johto League (%02X:%04X -> %02X:%04X)' % (SITE[0], s3, RB, base))
