"""Phase 144 part: the Copycat's house 2F (phase 44's map, 26:146) as in Red.
 * Red's hidden Nugget at (1,1) was missing: a BGEVENT_ITEM (flag ACE = $DA5A bit 6, unused; the events block is
   rebuilt in bank 59's free tail).
 * The Poké Doll: phase 44 gave Crystal's TM31 (Mud-Slap, not Red's Mimic) without a word and skipped her greeting.
   Now she greets as in Red, the player is asked whether to give the doll, and for it she teaches Mimic on the spot
   (this MOD's way for TMs whose Crystal contents differ).  The flag stays phase 42's 9DA, so phase 122's
   "teach again" (59:71BB) goes on afterwards.  Without the doll: Red's greeting, as before."""
from lib import fo, bank_free_tail, Asm
from portlib import parse_events, attrs
from jpchar import encode
import mapdb_jp as MJ
import portmaps as PM

MAP = (26, 146)
COPYCAT_AT = (4, 3)
GOT_TM31 = 0x09DA                 # phase 42 / 44
HIDDEN_FLAG = 0xACE               # $DA5A bit 6 (AC8-ACD: phase 141; $DA5C-$DA5F are not flags)
MIMIC = 0x66
SPECIAL_MOVE_TUTOR = 131


def T(s): return b'\x00' + encode(s + '<DONE>')


def apply(rom, log):
    POKE_DOLL, NUGGET = PM.item_id('POKE_DOLL'), PM.item_id('NUGGET')
    at = attrs(rom, MJ.header(rom, *MAP)); sb = at['scbank']
    ev = parse_events(rom, sb, at['events'])

    # ---- the doll branch of phase 44's script (reached through phase 122's farsjump)
    pat = bytes([0x54, 0x9D, 0xDF, 0x01, 0x08])
    o = rom.find(pat, sb * 0x4000, sb * 0x4000 + 0x4000)
    assert o > 0 and rom.find(pat, o + 1, sb * 0x4000 + 0x4000) < 0
    d = o - 3                                                     # writetext cc_doll ; promptbutton ; verbosegiveitem ...
    assert rom[d] == 0x4C
    assert rom[o + 7:o + 15] == bytes([0x20, POKE_DOLL, 0x01, 0x33, GOT_TM31 & 0xFF, GOT_TM31 >> 8, 0x49, 0x90])
    # the greeting (the no-doll path just before: checkitem POKE_DOLL ; iftrue cc_d ; writetext hi ; waitbutton ...)
    a16 = 0x4000 + d % 0x4000
    q = rom.find(bytes([0x21, POKE_DOLL, 0x09, a16 & 0xFF, a16 >> 8, 0x4C]), sb * 0x4000, d)
    assert q > 0
    hi = rom[q + 6] | rom[q + 7] << 8

    f = bank_free_tail(rom, sb)[0] + 16
    a = Asm(0x4000 + f % 0x4000)
    a.label('doll'); a.writetext(hi); a.promptbutton()
    a.writetext('ask'); a.yesorno(); a.iffalse('keep')
    a.db(0x20, POKE_DOLL, 0x01); a.setevent(GOT_TM31)                 # takeitem
    a.writetext('thx'); a.yesorno(); a.iffalse('t_no')
    a.db(0x15, MIMIC); a.special(SPECIAL_MOVE_TUTOR); a.ifequal(0, 't_ok')
    a.label('t_no'); a.writetext('no'); a.waitbutton(); a.closetext(); a.end()
    a.label('t_ok'); a.writetext('ok'); a.waitbutton(); a.closetext(); a.end()
    a.label('keep'); a.writetext('keep_t'); a.waitbutton(); a.closetext(); a.end()
    texts = {
        'ask': T('ピッピにんぎょうを<LINE>あげますか？'),
        'thx': T('わあー！<LINE>ピッピにんぎょう　くれるのー！<PARA>うれしーい！<PARA>……じゃあねー！<LINE>おれいに　あたしの　だいすきな<PARA>ものまねを<LINE>おしえて　あげるー！<PARA>ものまねを<LINE>おぼえさせる？'),
        'ok': T('ものまねって<LINE>たのしいよねー！<PARA>また　いつでも<LINE>おしえて　あげるー！'),
        'no': T('そっかー<……><PARA>おぼえさせたく　なったら<LINE>いつでも　はなしかけてね！'),
        'keep_t': T('そっかー<……><LINE>ざんねーん！')}
    for k, v in texts.items(): a.label(k); a.raw(v)

    # ---- the events block with the hidden Nugget
    s, e = ev['start'], ev['end']
    blk = bytearray(rom[s:e])
    bgc = ev['obj_count_off'] - 5 * len(ev['bgs']) - 1 - s
    assert blk[bgc] == len(ev['bgs'])
    assert not any(b[0] == 1 and b[1] == 1 for _, b in ev['bgs'])
    a.label('events')
    a.raw(bytes(blk[:bgc]) + bytes([blk[bgc] + 1]) + bytes(blk[bgc + 1:bgc + 1 + 5 * blk[bgc]]))
    a.db(1, 1, 7); a.dw('nugget')                                       # y, x, BGEVENT_ITEM
    a.raw(bytes(blk[bgc + 1 + 5 * blk[bgc]:]))
    a.label('nugget'); a.dw(HIDDEN_FLAG); a.db(NUGGET)
    blob = a.done()
    assert f + len(blob) <= sb * 0x4000 + 0x4000
    rom[f:f + len(blob)] = blob
    rom[d:d + 3] = bytes([0x03, a.labels['doll'] & 0xFF, a.labels['doll'] >> 8])   # sjump (the old bytes after stay unreachable)
    ea = a.labels['events']
    rom[at['attr_off'] + 9] = ea & 0xFF; rom[at['attr_off'] + 10] = ea >> 8
    log.append("Copycat's house 2F: the Poké Doll asked for, Mimic taught on the spot (%02X:%04X); hidden Nugget (1,1) flag %03X; "
               'events %02X:%04X' % (sb, a.labels['doll'], HIDDEN_FLAG, sb, ea))
