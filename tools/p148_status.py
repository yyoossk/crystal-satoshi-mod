"""Phase 148 part: windows over the battle HUD garbled the player's status cells (report 2026-12-31).
 The kit's colored status glyphs of the player's HUD are tiles $7C-$7E in VRAM bank 1 (row 8, attribute $0E,
 phase 128).  Two ways a window over them came out wrong:
 1. ApplyTilemap (00:31E8): in battle the sprites are off, so it takes its "DMG" way: tiles only (hBGMapMode 1).
    A box drawn over the status cells (the yes/no of "わすれさせますか？", "ニックネームを つけますか？", ...)
    got new tiles but kept the bank-1 attribute there: 「はい」 was garbled.
 2. The forget-move list (01:673D Textbox (10,8)-(19,17), then StaticMenuJoypad 01:6783): its top border on
    row 8 was drawn over the status cells the same way; after it the tiles come back (tile map only), but
    wAttrmap still held the box's palette there.
 Now, in battle (wBattleMode $D25E; WRAM bank 0/1 selected), Sync first puts wAttrmap of row 8 x 10-19 right
 (any bank-1 cell -> 3, the HUD's plain attribute; the cells of the status glyphs $7C $7D $7E -> $0E), then sends the
 HUD status rows' cells whose attribute in VRAM differs from wAttrmap (phase 128's CopyEnemy / CopyPlayer,
 96:7E72 / 7E68), with the automatic BG map transfer held.  It runs in ApplyTilemap's tiles-only way and right after
 the forget-move list's Textbox.  No new flags."""
from lib import bank_free_tail

CODE_BANK = 0x8F
SITE = 0x31FA                       # ApplyTilemap's tiles-only way
W_BATTLE_MODE = 0xD25E
COPY_ENEMY, COPY_PLAYER = 0x7E72, 0x7E68
TM, AM = 0xC4A0, 0xCDCD
P_TM, P_AM = TM + 8 * 20 + 10, AM + 8 * 20 + 10


def _fc(bank, addr): return [0x3E, bank, 0x21, addr & 0xFF, addr >> 8, 0xCF]


def _sync(base):
    """Sync (ret at the end); base = its address"""
    c = []; L = {}; J = []
    def jr(op, lab): c.extend([op, 0]); J.append((len(c) - 1, lab))
    c += [0xF0, 0x70, 0xE6, 0x07, 0xFE, 0x02]; jr(0x30, 'ret')              # rSVBK 0/1 only
    c += [0xFA, W_BATTLE_MODE & 0xFF, W_BATTLE_MODE >> 8, 0xA7]; jr(0x28, 'ret')
    c += [0xF0, 0xD4, 0xF5, 0xAF, 0xE0, 0xD4]                               # hBGMapMode held
    c += [0x21, P_AM & 0xFF, P_AM >> 8, 0x06, 10]                           # row 8 x 10-19: bank 1 -> 3
    L['l'] = len(c)
    c += [0x7E, 0xCB, 0x5F]; jr(0x28, 'n')
    c += [0x36, 0x03]
    L['n'] = len(c)
    c += [0x23, 0x05]; jr(0x20, 'l')
    c += [0x21, P_TM & 0xFF, P_TM >> 8, 0x06, 8]                            # the glyphs 7C 7D 7E at x 10-17
    L['s'] = len(c)
    c += [0x7E, 0xFE, 0x7C]; jr(0x20, 'nx')
    c += [0x23, 0x7E, 0x2B, 0xFE, 0x7D]; jr(0x20, 'nx')
    c += [0x23, 0x23, 0x7E, 0x2B, 0x2B, 0xFE, 0x7E]; jr(0x28, 'f')
    L['nx'] = len(c)
    c += [0x23, 0x05]; jr(0x20, 's'); jr(0x18, 'copy')
    L['f'] = len(c)
    c += [0x11, (AM - TM) & 0xFF, (AM - TM) >> 8, 0x19, 0x3E, 0x0E, 0x22, 0x22, 0x77]
    L['copy'] = len(c)
    c += _fc(0x96, COPY_ENEMY) + _fc(0x96, COPY_PLAYER)
    c += [0xF1, 0xE0, 0xD4]
    L['ret'] = len(c)
    c += [0xC9]
    for at, lab in J:
        d = L[lab] - (at + 1); assert -128 <= d < 128; c[at] = d & 0xFF
    return c


def apply(rom, log):
    assert rom[0x31E8:0x31E8 + 4] == bytes.fromhex('f0e6a728')
    assert rom[SITE:SITE + 10] == bytes.fromhex('3e01e0d40e04cd6804c9')
    assert rom[0x673D:0x6747] == bytes.fromhex('214ac506080e08cdd20f')       # Textbox (10,8) 8x8
    s, n = bank_free_tail(rom, CODE_BANK); s += 16
    a = 0x4000 + s - CODE_BANK * 0x4000
    sync = _sync(a)
    tail = len(sync)                                                        # ApplyTilemap's way: Sync, then tiles
    code = sync[:-1] + [0x3E, 0x01, 0xE0, 0xD4, 0x0E, 0x04, 0xCD, 0x68, 0x04, 0xC9]
    # (the jumps to 'ret' land on the tiles-only code: same length up to there)
    code += sync                                                            # plain Sync (for the forget-move list)
    a_sync = a + len(code) - len(sync)
    assert len(code) + 16 <= n
    rom[s:s + len(code)] = bytes(code)
    rom[SITE:SITE + 10] = bytes([0x3E, CODE_BANK, 0x21, a & 0xFF, a >> 8, 0xC3, 0x08, 0x00, 0x00, 0x00])
    # 01:673D ld hl,(10,8) / lb bc,8,8 / call Textbox -> farcall Box (the same, then Sync); hl / bc are loaded anew after it
    a_box = a_sync + len(sync)
    box = [0x21, 0x4A, 0xC5, 0x01, 0x08, 0x08, 0xCD, 0xD2, 0x0F, 0xC3, a_sync & 0xFF, a_sync >> 8]
    assert len(code) + len(box) + 16 <= n
    o = s + len(code); rom[o:o + len(box)] = bytes(box)
    assert rom[0x6747:0x674A] == bytes.fromhex('2174c5')
    rom[0x673D:0x6747] = bytes(_fc(CODE_BANK, a_box) + [0x00] * 4)
    log.append('battle HUD status cells under windows: ApplyTilemap 00:%04X -> %02X:%04X, forget-move list '
               '01:673D -> %02X:%04X (Sync %02X:%04X)' % (SITE, CODE_BANK, a, CODE_BANK, a_box, CODE_BANK, a_sync))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log); fix_checksum(rom)
    open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
