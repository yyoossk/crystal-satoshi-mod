"""Phase 132 part: trainer battle pictures (report: でんきやのオヤジ's belt is skin-coloured and looks like a third arm).

The Red-ported classes (phase 10: カンナ, キクコ, サカキ, ガールスカウト, もうじゅうつかい, ボーイスカウト, でんきやのオヤジ,
スキンへッズ, ギャンブラー, でんきグループ) were compared in battle with the Red full-color hack: all ten are pixel-identical
(same picture, same palette).  The engineer's belt uses the picture's light colour (skin) in the hack too, which with a
4-colour Crystal picture reads as a third arm.  Here only the belt (rows 29-34 of the 56x56 picture, left of the
toolbox arm) is redrawn with the black of the outline, so it reads as a belt; the rest of the picture and the palette
stay as in the hack.  The new picture replaces the old one in bank $74 (in place if it fits, otherwise in the bank's
free tail with the class's picture pointer, stored bank $2B = bank $74, re-pointed)."""
import os, re, subprocess, tempfile
from lib import *
import build_phase10 as P10

PIC_BANK = 0x74            # P10.PICBANK2
STORED_BANK = 0x12 + 25    # P10.PICS_FIX_BASE + 25 -> FixPicBank table entry 25 = $74
TABLE_BANK = 0x7C          # P10.NEWBANK (TrainerPicPointers copy)


def _decode(raw):
    img = [[0] * 56 for _ in range(56)]
    for ty in range(7):
        for tx in range(7):
            t = raw[(ty * 7 + tx) * 16:(ty * 7 + tx) * 16 + 16]
            for r in range(8):
                lo, hi = t[2 * r], t[2 * r + 1]
                for c in range(8):
                    img[ty * 8 + r][tx * 8 + c] = ((lo >> (7 - c)) & 1) | (((hi >> (7 - c)) & 1) << 1)
    return img


def _encode_colmajor(img):
    out = bytearray()
    for tx in range(7):
        for ty in range(7):
            for r in range(8):
                lo = hi = 0
                for c in range(8):
                    v = img[ty * 8 + r][tx * 8 + c]
                    lo |= (v & 1) << (7 - c); hi |= ((v >> 1) & 1) << (7 - c)
                out += bytes([lo, hi])
    return bytes(out)


def apply(rom, log):
    pk = open(P10.PKFC, 'rb').read()
    old_lz, raw = P10.gen1_pic_to_crystal(pk, 0x13, P10.PKFC_PICS['ENGINEER'])
    at = rom.find(old_lz)
    assert at >= 0 and rom.find(old_lz, at + 1) < 0 and at // 0x4000 == PIC_BANK, hex(at)
    a_old = 0x4000 + at % 0x4000
    entry = bytes([STORED_BANK, a_old & 0xFF, a_old >> 8])
    tb = rom[TABLE_BANK * 0x4000:(TABLE_BANK + 1) * 0x4000]
    hits = [m.start() for m in re.finditer(re.escape(entry), tb)]
    assert len(hits) == 1, hits
    ent = TABLE_BANK * 0x4000 + hits[0]

    img = _decode(raw)
    n = 0
    for y in range(29, 35):
        for x in range(5, 36):
            if img[y][x] == 1:
                img[y][x] = 3; n += 1
    assert n == 47, n
    with tempfile.TemporaryDirectory() as d:
        open(d + '/c.2bpp', 'wb').write(_encode_colmajor(img))
        subprocess.run([P10.LZ, d + '/c.2bpp', d + '/c.lz'], check=True, stdout=subprocess.DEVNULL)
        new_lz = open(d + '/c.lz', 'rb').read()
    if len(new_lz) <= len(old_lz):
        rom[at:at + len(new_lz)] = new_lz
        where = a_old
    else:
        fo_, room = bank_free_tail(rom, PIC_BANK)
        fo_ += 2
        assert room - 2 >= len(new_lz), (room, len(new_lz))
        rom[fo_:fo_ + len(new_lz)] = new_lz
        where = 0x4000 + fo_ % 0x4000
        rom[ent + 1] = where & 0xFF; rom[ent + 2] = where >> 8
    log.append('Engineer battle picture: belt redrawn black (%d px), %d bytes @%02X:%04X (pointer %02X:%04X)'
               % (n, len(new_lz), PIC_BANK, where, TABLE_BANK, 0x4000 + hits[0]))


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
