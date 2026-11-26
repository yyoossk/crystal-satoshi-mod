#!/usr/bin/env python3
"""Phase 128 (report 2026-11-26):
 1. Pokégear, calling Mom in Kanto: 「ウツギはかせが よんでいたんじゃ なかったかしら？」 (Crystal's text for "no Pokémon
    from Elm yet", which is always the case in Kanto).  The text (29:59F6) now fits Satoshi's journey.
 2. A caught Pokémon sent to the PC (party full) said 「マサキの ところへ てんそうされた！」 also before the player met
    Bill.  Before Bill (event $835) it now says 「だれかの パソコンへ」 (as Red's "someone's PC"); 03:6E79 -> bank $8E.
 3. Gym statues of the Kanto gyms (Pewter ... Viridian; Cinnabar's statue added, as in Red at (17,13)): as in Red, the
    winning trainers list Shigeru (<GREEN>) before the badge, Shigeru and the player after.
 4. Pewter, the Nidoran house: the Nidoran turned to the player when talked to (faceplayer added).
 5. The player's room, the console: 「ファミコンを してる！」 (Red's text) -> 「ロクヨンを してる！」 (Crystal's: it is an N64).
 + the parts made in parallel (p128_*.py): museum fossils, status colors, Mt. Moon items / Magikarp, tackle.
usage: build_phase128.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
import evedit
from evedit import MapEvents
from jpchar import encode

FREE_BANK = 0x8E
EVENT_MET_BILL = 0x0835
EFA = 0x2E41                       # EventFlagAction (de = flag, b = 2: check -> c)
PRINT_TEXT = 0x1041
GREEN = 0x39                       # <GREEN>: Shigeru's name


def expect(rom, o, hexs):
    b = bytes.fromhex(hexs.replace(' ', ''))
    assert rom[o:o + len(b)] == b, (hex(o), rom[o:o + len(b)].hex(' '), hexs)
    return b


def w16(v): return bytes([v & 0xFF, v >> 8])


class Free:
    def __init__(s, rom, bank, margin=2):
        s.rom, s.bank = rom, bank
        s.o = bank_free_tail(rom, bank)[0] + margin
        s.end = (bank + 1) * 0x4000
    def addr(s): return 0x4000 + s.o - s.bank * 0x4000
    def put(s, data):
        assert s.o + len(data) <= s.end, (hex(s.bank), len(data))
        a = s.addr(); s.rom[s.o:s.o + len(data)] = data; s.o += len(data); return a


def t(s): return encode(s)


def mom_call(rom, log):
    o = fo(0x29, 0x59F6)
    expect(rom, o, '00 d3 bc d3 bc 75 51 b1 d7 7f 52 4f 82 91 06 ca b6 be 4a')
    old = rom[o:rom.index(0x57, o) + 1]
    new = bytes(old[:12]) + t('げんき？<PARA>からだに　きをつけて<LINE>がんばってね！<DONE>')
    assert len(new) <= len(old)
    rom[o:o + len(new)] = new
    log.append('Mom on the phone (no Elm Pokémon yet): 29:59F6 rewritten')


def bill_transfer(rom, log):
    at = fo(3, 0x6E79)
    expect(rom, at, '21 d9 70 cd 41 10')
    src = fo(3, 0x70D9)
    orig = evedit.copy_text(rom, src)
    masaki = t('は　マサキの　ところへ').rstrip(b'\x50')
    assert masaki in orig
    someone = orig.replace(masaki, t('は　だれかの　パソコンへ').rstrip(b'\x50'))
    f = Free(rom, FREE_BANK)
    tb = f.put(orig); ts = f.put(someone)
    code = bytes([0x11]) + w16(EVENT_MET_BILL) + bytes([0x06, 0x02, 0xCD]) + w16(EFA) + \
        bytes([0x79, 0xA7, 0x21]) + w16(tb) + bytes([0x20, 0x03, 0x21]) + w16(ts) + \
        bytes([0xCD]) + w16(PRINT_TEXT) + bytes([0xC9])
    r = f.put(code)
    rom[at:at + 6] = bytes([0x3E, FREE_BANK, 0x21]) + w16(r) + bytes([0xCF])
    log.append('Sent to the PC: before Bill 「だれかの パソコンへ」, 03:6E79 -> %02X:%04X' % (FREE_BANK, r))


# Kanto gym statue scripts: (bank, addr) of "checkflag BADGE / iftrue .beaten / jumpstd GymStatue1"
STATUES = [(0x76, 0x7AF3), (0x77, 0x5ECF), (0x79, 0x6030), (0x77, 0x7781), (0x77, 0x5A13), (0x77, 0x6D40),
           (0x77, 0x69C3)]
CITY_GYM_TEXT = (0x2F, 0x51CF)


def gym_statues(rom, log):
    expect(rom, fo(*CITY_GYM_TEXT), '01 71 d0 00 7f 54 0b 9f 57')
    sp = Space(rom)
    fo_, n_ = bank_free_tail(rom, FREE_BANK); sp.set_area(FREE_BANK, fo_ + 2, FREE_BANK * 0x4000 + 0x4000)
    a = Asm(sp.here(FREE_BANK)); a.bank = FREE_BANK
    head = t('{00}　にんてい　{5D}！<LINE>').rstrip(b'\x50')
    for k, tail in (('1', bytes([GREEN])), ('2', bytes([GREEN, 0x7F, 0x52]))):
        a.label('k' + k); a.db(0x42, 0x00); a.opentext(); a.farwritetext(*CITY_GYM_TEXT); a.promptbutton()
        a.writetext('t' + k); a.waitbutton(); a.closetext(); a.end()
        a.label('t' + k); a.raw(bytes([0x01, 0x7C, 0xD0]) + head[:-1] + head[-1:] + tail + b'\x57')
    stubs = []
    for b, p in STATUES:
        o = fo(b, p)
        assert rom[o] == 0x34 and rom[o + 3] == 0x09 and rom[o + 6] == 0x0C, (hex(b), hex(p), rom[o:o + 9].hex(' '))
        flag = rom[o + 1] | rom[o + 2] << 8
        bt = fo(b, rom[o + 4] | rom[o + 5] << 8)
        assert rom[bt] == 0x43 and rom[bt + 4] == 0x0C, rom[bt:bt + 7].hex(' ')
        stubs.append((b, p, flag, bytes(rom[bt + 1:bt + 3])))
    stubs.append(('cinnabar', None, 0x29, bytes([0x2E, 0x02])))       # Volcano Badge, Blaine
    for i, (b, p, flag, ci) in enumerate(stubs):
        a.label('s%d' % i); a.db(0x43, ci[0], ci[1], 0x01)             # gettrainername class, id, STRING_BUFFER_4
        a.checkflag(flag); a.iftrue('k2'); a.sjump('k1')
    base = a.base; blob = a.done(); assert sp.put(FREE_BANK, blob) == base
    for i, (b, p, flag, ci) in enumerate(stubs):
        if b == 'cinnabar': continue
        o = fo(b, p); rom[o:o + 4] = bytes([0x04, FREE_BANK]) + w16(a.labels['s%d' % i])
    # Cinnabar Gym (Red's map, phase 19): the statue at (17, 13), read facing up
    G = US.get().groups(); h = G[25] + 60 * 9
    assert attrs(rom, h)['w'] == 10 and attrs(rom, h)['h'] == 9
    save = evedit.hdr_index; evedit.hdr_index = lambda n: h
    try: me = MapEvents(rom, 'CinnabarGym')
    finally: evedit.hdr_index = save
    assert not any((y, x) == (13, 17) for y, x, _, _ in me.bgs)
    me.bgs.append((13, 17, 1, ('far', FREE_BANK, a.labels['s%d' % (len(stubs) - 1)])))
    sb = me.sb
    sp2 = Space(rom); fo2, n2 = bank_free_tail(rom, sb)
    need = 400
    if n2 >= need:
        sp2.set_area(sb, fo2 + 2, sb * 0x4000 + 0x4000); bank = sb
    else:
        fo2, n2 = bank_free_tail(rom, FREE_BANK); sp2.set_area(FREE_BANK, fo2 + 2, FREE_BANK * 0x4000 + 0x4000)
        bank = FREE_BANK
    a2 = Asm(sp2.here(bank)); a2.bank = bank
    me.write(a2, sp2)
    base2 = a2.base; blob2 = a2.done(); assert sp2.put(bank, blob2) == base2
    me.install(a2)
    log.append('Gym statues: Shigeru (+ the player) as in Red, code %02X:%04X; Cinnabar statue, events %02X:%04X'
               % (FREE_BANK, base, bank, base2))


def nidoran_face(rom, log):
    me = MapEvents(rom, 'PewterNidoranSpeechHouse')
    obj = [o for o in me.objs if o[0][0] == 0xE3]
    assert len(obj) == 1
    o, ref = obj[0]; assert ref == ('far', 0x26, 0x7A49), ref
    expect(rom, fo(0x26, 0x7A49), '47 4c 5d 7a 83 20 00 53 49 90')
    f = Free(rom, 0x26)
    new = f.put(bytes([0x6A, 0x03]) + w16(0x7A49))                     # faceplayer ; sjump the old script
    ev = parse_events(rom, me.sb, me.a['events'])
    for off, ob in ev['objs']:
        if ob[0] == 0xE3: rom[off + 9:off + 11] = w16(new)
    log.append('Pewter Nidoran: faceplayer (26:%04X)' % new)


def console_text(rom, log):
    old = t('{00}<PLAYER>は<LINE>ファミコンを　してる！').rstrip(b'\x50')
    i = rom.find(old); assert i >= 0 and rom.find(old, i + 1) < 0
    e = rom.index(0x57, i)
    body = rom[i:e + 1]
    new = body.replace(t('ファミコン').rstrip(b'\x50'), t('ロクヨン').rstrip(b'\x50'))
    rom[i:i + len(new)] = new
    log.append('Room console: ロクヨン (%02X:%04X)' % (i // 0x4000, 0x4000 + i % 0x4000))


PARTS = ['p128_fossil', 'p128_status', 'p128_mtmoon', 'p128_tackle']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P128_ONLY')
    orig = open(JP_BASE, 'rb').read()
    rom = bytearray(open(src, 'rb').read()); log = []
    if not only or 'mine' in only:
        mom_call(rom, log)
        bill_transfer(rom, log)
        gym_statues(rom, log)
        nidoran_face(rom, log)
        console_text(rom, log)
    for p in PARTS:
        if only and p not in only: continue
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), p + '.py')):
            importlib.import_module(p).apply(rom, log)
    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
