#!/usr/bin/env python3
"""Phase 142 part (report on Ver.1.4.11):
 * Fighting Dojo: the master's words after his defeat ended 「どうか！ すきな ほうを えらんで くれい！」 (Red: one of the
   two), but both can be taken (phase 57, like the fossils): 「ふたつとも もって いって くれい！」 (65:6B6F, in place).
 * Celadon City old man (Red: TM41 = Softboiled): phase 40 gave Crystal's TM41 (Thunderpunch) while saying it holds
   Softboiled, and phase 122 then taught Softboiled.  Like the Mart 3F clerk (p135_dept) he now teaches Softboiled at
   once and gives no TM: phase 122's wrapper (59:6F9B) sends "TM not given yet" (flag 9C4 clear) to a new script that
   sets 9C4 and offers the move; later talks keep phase 122's offer.
 * Safari Zone (Center / East / North / West, 26:88/90/92/94): never dark at night.  Their headers had palette DAY (1)
   -> AUTO (0); and phase 97's morning / night palettes (6A) were only for towns and routes (environment 1 / 2) and
   their tilesets, while the Safari areas are environment GATE with Red's forest tileset $31.  Phase 97's routine now
   takes these four maps as a route (a 6A helper in place of ld a,[wEnvironment]) and its table gets a morning and a
   night set for tileset $31, made from its day set as phase 97 made the others (Viridian Forest, also $31, stays).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from portlib import Space
from jpchar import encode

NEW = 0x8F
FL_TM41 = 0x09C4
SPECIAL_MOVE_TUTOR = 131
WRAP_NOT_GIVEN = (0x59, 0x6FBF)                 # phase 122: faceplayer / opentext / checkevent 9C4 / farsjump 69:644D
DOJO_TEXT = (0x65, 0x6B6F)
SAFARI = [(26, 88), (26, 90), (26, 92), (26, 94)]


def T(s): return b'\x00' + encode(s + '<DONE>')
def w16(v): return bytes([v & 0xFF, v >> 8])


def apply(rom, log):
    import build_phase122 as P122
    MV = P122.move_ids()
    # ---- Dojo master
    o = fo(*DOJO_TEXT)
    old = encode('どうか！<LINE>すきな　ほうを　えらんで　くれい！') + b'\x57'
    i = rom.find(old, o, o + 0x80); assert i > o, 'dojo text'
    new = encode('ふたつとも<LINE>もって　いって　くれい！') + b'\x57'
    assert len(new) <= len(old)
    rom[i:i + len(old)] = new + b'\x50' * (len(old) - len(new))
    log.append('Dojo master: 「ふたつとも もって いって くれい！」 (%02X:%04X)' % (DOJO_TEXT[0], 0x4000 + i % 0x4000))

    # ---- Celadon old man: teach Softboiled, no TM
    h = fo(*WRAP_NOT_GIVEN)
    assert rom[h:h + 9] == bytes.fromhex('6a4731c409 04694d64'.replace(' ', '')), rom[h:h + 9].hex()
    sp = Space(rom)
    f, n = bank_free_tail(rom, NEW); sp.set_area(NEW, f + 16, NEW * 0x4000 + 0x4000)
    a = Asm(sp.here(NEW)); a.bank = NEW; tx = {}
    a.label('om'); a.faceplayer(); a.opentext(); a.writetext('om_a'); a.setevent(FL_TM41)
    a.writetext('om_q'); a.yesorno(); a.iffalse('om_no')
    a.db(0x15, MV['SOFTBOILED']); a.special(SPECIAL_MOVE_TUTOR); a.ifnotequal(0, 'om_no')
    a.writetext('om_ok'); a.waitbutton(); a.closetext(); a.end()
    a.label('om_no'); a.writetext('om_later'); a.waitbutton(); a.closetext(); a.end()
    tx['om_a'] = T('やあ　やあ！<PARA>わたしは　いつも　きみが<LINE>そこを　とおるのを　みてたが<CONT>やっと　あう　ことが　できた！'
                   '<PARA>それでは　とっておきの<LINE>わざを　きみに　おしえよう！<PARA>その　わざは<LINE>タマゴうみ　である！'
                   '<PARA>これを　つかえる　ポケモンは<LINE>1しゅるい　だけ　である！<PARA>そういう　ポケモンは<LINE>ラッキー　である！')
    tx['om_q'] = T('タマゴうみを<LINE>おぼえさせるかね？')
    tx['om_ok'] = T('うむ！<LINE>たいせつに　つかうのだぞ！')
    tx['om_later'] = T('そうか<……><PARA>おぼえさせたく　なったら<LINE>いつでも　はなしかけてね！')
    for k, v in tx.items(): a.label(k); a.raw(v)
    base = a.base; blob = a.done(); assert sp.put(NEW, blob) == base
    rom[h:h + 4] = bytes([0x04, NEW]) + w16(a.labels['om'])
    log.append('Celadon old man: Softboiled taught at once, no TM (%02X:%04X, %d bytes; hook 59:6FBF)' % (NEW, base, len(blob)))

    # ---- Safari Zone: time-of-day palettes
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'play'))
    from mapdb import DB
    import tempfile
    tmp = tempfile.NamedTemporaryFile(suffix='.gbc', delete=False); tmp.write(bytes(rom)); tmp.close()
    db = DB(tmp.name); os.unlink(tmp.name)
    for k in SAFARI:
        hd = db.maps[k]['hdr']
        assert rom[hd + 2] == 0x06 and rom[hd + 7] & 0x0F == 0x01, (k, rom[hd:hd + 9].hex())
        rom[hd + 7] &= 0xF0
    log.append('Safari Zone areas %s: palette DAY -> AUTO' % SAFARI)
    import build_phase97 as P97
    PB = 0x6A
    seg = bytes(rom[PB * 0x4000:PB * 0x4000 + 0x4000])
    pat = bytes.fromhex('cde96ed0facbd13dfe0230')
    i = seg.find(pat); assert i >= 0 and seg.find(pat, i + 1) < 0
    j = seg.find(bytes.fromhex('facad14721'), i); assert 0 < j - i < 40
    tab = seg[j + 5] | seg[j + 6] << 8
    t = fo(PB, tab); ents = b''
    while rom[t] != 0xFF: ents += bytes(rom[t:t + 5]); t += 5
    assert not any(ents[k] == 0x31 for k in range(0, len(ents), 5))
    q = fo(PB, 0x6FEB)                                     # tileset $31's day set (6A's table)
    cols = [P97.unpack(rom[q + 2 * k] | rom[q + 2 * k + 1] << 8) for k in range(28)]
    sets = [b''.join(P97.pack(fn(k // 4, k % 4, c)).to_bytes(2, 'little') for k, c in enumerate(cols))
            for fn in (P97.morning, P97.night)]
    f6, n6 = bank_free_tail(rom, PB); f6 += 16
    base = 0x4000 + f6 % 0x4000
    helper = (b'\xfa\x7b\xdc\xfe\x1a\x20\x0f'                     # ld a,[wMapGroup] / cp 26 / jr nz env
              + b'\xfa\x7c\xdc\xd6\x58\x38\x08\xfe\x07\x30\x04'   # ld a,[wMapNumber] / sub 88 / jr c / cp 7 / jr nc
              + b'\xe6\x01\x28\x04'                                 # and 1 / jr z route
              + b'\xfa\xcb\xd1\xc9'                                 # env: ld a,[wEnvironment] / ret
              + b'\x3e\x02\xc9')                                     # route: ld a,2 / ret
    am = base + len(helper); an = am + 56; nt = an + 56
    blob = helper + sets[0] + sets[1] + ents + bytes([0x31]) + w16(am) + w16(an) + b'\xff'
    assert len(blob) + 16 < n6 and set(rom[f6:f6 + len(blob)]) <= {0, 0xFF}
    rom[f6:f6 + len(blob)] = blob
    o = PB * 0x4000 + i + 4; rom[o:o + 3] = b'\xcd' + w16(base)
    o = PB * 0x4000 + j + 5; rom[o:o + 2] = w16(nt)
    log.append('Safari Zone: morning / night palettes (6A:%04X, tileset $31 sets %04X / %04X, table %04X)' % (base, am, an, nt))
