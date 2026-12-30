"""Phase 149 part: Pokémon and eggs given to the player go to the box when the party is full (request 2026-12-31).
 Crystal's givepoke already sends a Pokémon to the box when the party is full (「〜は マサキの ところへ
 てんそうされた！」), but the scripts asked "readvar VAR_PARTYCOUNT / ifequal PARTY_LENGTH, .NoRoom" first and
 refused.  Now (asm/giftbox.asm, bank $8F):
 1. Those checks (Bill's gift 15:4B9C, the Goldenrod Game Corner's three 15:62BD..., Celadon's Crystal prize room
    1A:751B / 7544, Tyrogue 1B:5D8A, the Dragon Shrine's Dratini 1C:54E4, the Togepi egg 18:673C, the Kanto prize
    room of phase 59 47:7C91... x6) become "scall stub / iftrue .NoRoom": the stub (farsjump) runs GB_Full, which
    says "no room" only when the party AND the box are full.  Not changed: the mail Pokémon of the Goldenrod gate
    18:6D2C (it has to be carried to Route 31), Kirk's Shuckle (lent, not given) and the mobile rooms (15:6807 / 6880).
 2. The Togepi egg (giveegg 18:6742): with a full party the 6th Pokémon is put aside (wOTPartyMon1/2, battle-only RAM),
    giveegg puts the egg in slot 6, the egg goes to the box's end and the 6th Pokémon comes back; after the aide's
    「タマゴを もらった」 comes 「タマゴは マサキの ところへ てんそうされた！」.
 3. The Day-Care egg (05:70B2 "party full? / call DayCare_GiveEgg", 05:70D0 the wait after the jingle): with a full
    party the egg (wEggMon) goes to the box, and 「タマゴは マサキの ところへ てんそうされた！」 after the jingle;
    the party and the box both full: the Day-Care man's own "no room" as before.
 4. Gifts with no check before them, that lost the Pokémon when the party and the box were full:
    the Cinnabar fossils (phase 19, 63:44AA / 44C4 / 44DE: givepoke, then the fossil's flags were cleared) and the
    Celadon Mansion Eevee (phase 135, 94:6297) -> on "no room" 「てもちも ボックスも いっぱいで うけとれない！」, and
    the fossil / the Eevee stays for later.  The Celadon Eevee also had phase 57's bug again: "givepoke / iffalse"
    took the "not given" way when the Eevee went to the party (wScriptVar 0), so the ball stayed and gave another
    Eevee each time (and phase 135's script had left out phase 57's count of three: to the box, the ball went away
    after the first); now wScriptVar 2 is the only "not given", and a given Eevee goes on to phase 57's count
    (47:733C: the ball goes away after the third).
 5. Phases 57 / 58's result routine (47:736C, 47:75FC: Lapras, the Magikarp seller, the Dojo, the Kanto starters)
    shows the same 「てもちも ボックスも いっぱいで うけとれない！」 when the party and the box are full (it was silent).
 6. Prof. Elm's three balls (1B:6288 / 62CA / 6306; phase 61 gives all three starters at once): when the party and
    the box have no room for 3, Elm's 「おや もう もてない みたいだね / ボックスを あけて また おいで」 (6E:6F2E)
    and nothing is taken (the chosen one went to the party, the others to the box; a full box lost them).
 No new event flags."""
import os, sys, re, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import fo, bank_free_tail, Asm
from jpchar import encode
from build_phase52 import rgbds

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = 0x8F
B47 = 0x47
PRECHECK = [(0x15, 0x4B9C), (0x15, 0x62BD), (0x15, 0x62E6), (0x15, 0x630F), (0x1A, 0x751B), (0x1A, 0x7544),
            (0x1B, 0x5D8A), (0x1C, 0x54E4), (0x18, 0x673C)] + [(0x47, a) for a in (0x7C91, 0x7CBC, 0x7CE7, 0x7D2E,
                                                                                  0x7D59, 0x7D84)]
TOGEPI = (0x18, 0x6742)                      # giveegg TOGEPI, 5 / getstring 6784, 1 / scall 6788 / setevent
FOSSILS = [(0x63, 0x44AA), (0x63, 0x44C4), (0x63, 0x44DE)]
EEVEE = (0x94, 0x6297)                       # givepoke EEVEE, 25 / iffalse ev_f (62A6) / closetext (629F) ...
EEVEE_COUNT = (0x47, 0x733C)                 # phase 57's three Eevees: flags $A00 / $A01, then disappear 3 / setevent $9CC
RESULT = [(0x47, 0x736C), (0x47, 0x75FC)]
RESULT_BYTES = bytes.fromhex('faddc2fe023e0028013ceaddc2c9')
BALLS = [(0x1B, 0x6288), (0x1B, 0x62CA), (0x1B, 0x6306)]
BALL_HEAD = bytes.fromhex('311a0009826375')  # checkevent EVENT_GOT_A_POKEMON_FROM_ELM / iftrue 6382 / turnobject
ELM_FULL = (0x6E, 0x6F2E)
DAYCARE_GIVE = (0x05, 0x70B2)
DAYCARE_MSG = (0x05, 0x70D0)
ENDALL = 0x92


def T(s, end=0x57): return encode('{00}' + s).rstrip(b'\x50') + bytes([end])


def _w(v): return bytes([v & 0xFF, v >> 8])


def _asm(src, defs, rom_in):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/in.gbc', 'wb').write(rom_in)
        args = [rgbds('rgbasm'), '-I', os.path.join(HERE, 'asm')]
        for k, v in defs.items(): args += ['-D', '%s=$%X' % (k, v)]
        subprocess.run(args + ['-o', d + '/a.o', src], check=True)
        subprocess.run([rgbds('rgblink'), '-O', d + '/in.gbc', '-o', d + '/out.gbc', '-n', d + '/out.sym', d + '/a.o'],
                       check=True)
        new = open(d + '/out.gbc', 'rb').read()
        sym = {l.split()[1]: int(l.split()[0].split(':')[1], 16) for l in open(d + '/out.sym')
               if re.match(r'[0-9a-f]+:[0-9a-f]+ ', l)}
    return new, sym


def expect(rom, b, a, hexs):
    o = fo(b, a); want = bytes.fromhex(hexs)
    assert bytes(rom[o:o + len(want)]) == want, ('%02X:%04X' % (b, a), rom[o:o + len(want)].hex())


def apply(rom, log):
    # ---- checks of what is there
    for b, a in PRECHECK:
        o = fo(b, a); assert rom[o:o + 4] == bytes([0x1C, 0x01, 0x06, 0x06]), ('%02X:%04X' % (b, a), rom[o:o + 6].hex())
    expect(rom, *TOGEPI, '2eaf054484670100886733')
    expect(rom, 0x18, 0x6784, '8f9d0950'); expect(rom, 0x18, 0x6788, '0c300090')
    fossil_sp = []
    for b, a in FOSSILS:
        o = fo(b, a); assert rom[o] == 0x2D and rom[o + 2:o + 5] == bytes([30, 0, 0]) and rom[o + 5] == 0x32, rom[o:o + 8].hex()
        fossil_sp.append(rom[o + 1])
    expect(rom, *EEVEE, '2d8519000008a66249'); expect(rom, 0x94, 0x62A6, '4990')
    expect(rom, *EEVEE_COUNT, '31000a09467333000a9031010a09507333010a906d0333cc0990')
    for b, a in RESULT: expect(rom, b, a, RESULT_BYTES.hex())
    for b, a in BALLS: expect(rom, b, a, BALL_HEAD.hex())
    expect(rom, *ELM_FULL, '0082'); o = fo(*ELM_FULL); assert rom[o - 1] == 0x57
    expect(rom, *DAYCARE_GIVE, 'fa9ddcfe06302ccdac712189de')
    expect(rom, *DAYCARE_MSG, '0e78cd6804216d711803')

    # ---- bank $8F: texts, then the routines (asm/giftbox.asm), then the scripts
    s, n = bank_free_tail(rom, CODE); s += 16
    base = 0x4000 + s - CODE * 0x4000
    t_sent = T('タマゴは　マサキの　ところへ<LINE>てんそうされた！', 0x58)
    t_full = T('てもちも　ボックスも<LINE>いっぱいで　うけとれない！')
    a_sent, a_full = base, base + len(t_sent)
    rom[s:s + len(t_sent) + len(t_full)] = t_sent + t_full
    code_base = a_full + len(t_full)
    s47, n47 = bank_free_tail(rom, B47); s47 += 2
    b47 = 0x4000 + s47 - B47 * 0x4000
    t47 = T('てもちも　ボックスも<LINE>いっぱいで　うけとれない！', 0x58)
    rom[s47:s47 + len(t47)] = t47
    new, sym = _asm(os.path.join(HERE, 'asm', 'giftbox.asm'),
                    {'GB_BASE': code_base, 'GB47_BASE': b47 + len(t47), 'GB_EggSentText': a_sent, 'GB47_FullText': b47},
                    bytes(rom))
    rom[:] = new
    assert sym['GB_End'] - base + 16 <= n and sym['GB47_End'] - b47 + 2 <= n47
    a = Asm(sym['GB_End']); a.bank = CODE
    a.label('fc'); a.callasm(CODE, sym['GB_Full']); a.end()
    # Togepi egg
    tb, ta = TOGEPI
    a.label('egg'); a.callasm(CODE, sym['GB_EggPrep']); a.db(0x2E, 0xAF, 0x05); a.callasm(CODE, sym['GB_EggPost'])
    a.iftrue('egg_b'); a.farsjump(tb, ta + 3)
    a.label('egg_b'); a.db(0x44); a.dw('tama'); a.db(0x01)                 # getstring STRING_BUFFER_4, タマゴ
    a.db(0x0D, 0x30, 0x00)                                                   # callstd receivetogepiegg
    a.callasm(CODE, sym['GB_PrintEggSent']); a.farsjump(tb, ta + 10)
    a.label('tama'); a.raw(bytes.fromhex('8f9d0950'))
    # fossils
    for k, sp_ in enumerate(fossil_sp):
        a.label('fo%d' % k); a.givepoke(sp_, 30); a.ifequal(2, 'fof'); a.end()
    a.label('fof'); a.writetext('full'); a.waitbutton(); a.closetext(); a.db(ENDALL)
    # Celadon Mansion Eevee
    eb, ea = EEVEE
    a.label('eev'); a.givepoke(0x85, 25); a.ifequal(2, 'eevf'); a.closetext(); a.farsjump(*EEVEE_COUNT)
    a.label('eevf'); a.writetext('full'); a.waitbutton(); a.farsjump(eb, 0x62A6)
    # Elm's balls
    for k, (bb, ba) in enumerate(BALLS):
        a.label('ball%d' % k); a.checkevent(0x001A); a.iftrue('ballg')
        a.callasm(CODE, sym['GB_Room3']); a.iffalse('ballf'); a.farsjump(bb, ba + 6)
    a.label('ballg'); a.farsjump(0x1B, 0x6382)
    a.label('ballf'); a.opentext(); a.farwritetext(*ELM_FULL); a.waitbutton(); a.closetext(); a.end()
    a.label('full'); a.raw(t_full)
    blob = a.done(); o = fo(CODE, a.base)
    assert a.base + len(blob) - base + 16 <= n
    rom[o:o + len(blob)] = blob
    L = a.labels

    # ---- the sites
    stubs = {}
    for b in sorted({b for b, _ in PRECHECK} | {TOGEPI[0]}):
        f, nf = bank_free_tail(rom, b)
        if nf >= 4 + 2 + (4 if b == TOGEPI[0] else 0): f += 2
        sa = 0x4000 + f - b * 0x4000
        st = bytes([0x04, CODE]) + _w(L['fc'])
        if b == TOGEPI[0]: st += bytes([0x04, CODE]) + _w(L['egg'])
        assert f + len(st) <= (b + 1) * 0x4000, hex(b)
        rom[f:f + len(st)] = st
        stubs[b] = sa
    for b, ad in PRECHECK:
        o = fo(b, ad); rom[o:o + 3] = bytes([0x00]) + _w(stubs[b]); rom[o + 3] = 0x09    # scall stub / iftrue .NoRoom
    o = fo(*TOGEPI); rom[o:o + 3] = bytes([0x03]) + _w(stubs[TOGEPI[0]] + 4)              # sjump stub2
    for k, (b, ad) in enumerate(FOSSILS):
        o = fo(b, ad); rom[o:o + 5] = bytes([0x01, CODE]) + _w(L['fo%d' % k]) + bytes([0x85])   # farscall / waitsfx
    o = fo(*EEVEE); rom[o:o + 8] = bytes([0x04, CODE]) + _w(L['eev']) + bytes([0x85, 0x85, 0x85, 0x85])
    for b, ad in RESULT:
        o = fo(b, ad); rom[o:o + 3] = bytes([0xC3]) + _w(sym['GB47_Given'])
    for k, (b, ad) in enumerate(BALLS):
        o = fo(b, ad); rom[o:o + 4] = bytes([0x04, CODE]) + _w(L['ball%d' % k])
    o = fo(*DAYCARE_GIVE)
    rom[o:o + 10] = bytes([0x3E, CODE, 0x21]) + _w(sym['GB_DayCareGive']) + bytes([0xCF, 0x38, 0x2B, 0x00, 0x00])
    o = fo(*DAYCARE_MSG)
    rom[o:o + 8] = bytes([0x3E, CODE, 0x21]) + _w(sym['GB_DayCareMsg']) + bytes([0xCF, 0x00, 0x00])
    log.append('gifts to the box: %d party checks, Togepi / Day-Care eggs, fossils x3, Celadon Eevee, results x2, '
               'Elm balls x3; code %02X:%04X-%04X, %02X:%04X' % (len(PRECHECK), CODE, base, a.base + len(blob),
                                                                   B47, b47))
