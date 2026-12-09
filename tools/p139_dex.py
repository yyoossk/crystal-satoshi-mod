"""Phase 139 part: the Pokédex page shown from a script (the Fuchsia City signs of phase 38, the Fighting Dojo's balls of
phases 42 / 137 / 138, Crystal's own one in bank 3) (Tyo's report on Ver.1.4.8).
 (a) The page is drawn at the BG map's top left ($9800) and shown with hSCY / hSCX as the overworld left them: standing
     where the map had scrolled sideways (hSCX = 16 at the dojo's right ball), the page sat 16 pixels left.  Phase 138
     only moved it down (hSCY = -4: rows 0-16, row 17 blank).
 (b) hSCX was left 0 after the page (the overworld had 16): the screen looked right, but the rows / columns the map draws
     next while walking went to the wrong places of the BG map (Fuchsia City: broken blocks until the next map).
 (b') ExitAllMenus leaves hBGMapMode on (WaitBGMap): where the script has no closetext after the page (the Fuchsia
     signs: text, closetext, page, end), every VBlank kept copying the old screen's tilemap into the BG map while the map
     scrolled, so the map looked broken until the next map.  Now hBGMapMode = 0 at the end, as CloseText does.
 (c) Closing: ExitAllMenus calls UpdateSprites before EnableSpriteUpdates (FadeToMenu turned them off), so the map faded
     in without its people and Poké Balls for some 15 frames.
 One routine for all of them (free space of bank 8F): FadeToMenu, hSCX / hSCY saved, the page with hSCX = 0 and
 hSCY = -4 (BG row 31, seen above the page, blank), hSCX / hSCY put back, then ExitAllMenus' own steps with
 EnableSpriteUpdates before UpdateSprites.  Each caller's "call FadeToMenu ... farcall 3E:7A09 ... call ExitAllMenus"
 becomes a farcall of it (the callers' SetSeenMon before stays).
"""
from lib import fo, bank_free_tail

BANK = 0x8F
W_SCRIPT_VAR, W_DEX_MON = 0xC2DD, 0xD296
H_SCX, H_SCY, H_BGMAPMODE = 0xCF, 0xD0, 0xD4
FADE_TO_MENU = 0x2AFB
CLEAR_BG_PALS, CALL_EXIT_MENU, RELOAD_TS, ENABLE_SPR, UPDATE_SPR, X0D7A = 0x31BF, 0x1D48, 0x2B80, 0x2EB6, 0x1A9D, 0x0D7A
GET_SGB_LAYOUT, WAIT_BGMAP2 = 0x330C, 0x31CC
OLD = bytes([0xCD, 0xFB, 0x2A, 0xFA, 0xDD, 0xC2, 0xEA, 0x96, 0xD2, 0x3E, 0x3E, 0x21, 0x09, 0x7A, 0xCF, 0xCD, 0x1F, 0x2B, 0xC9])
EXIT_ALL = bytes([0xCD, 0xBF, 0x31, 0xCD, 0x48, 0x1D, 0xCD, 0x80, 0x2B, 0xCD, 0x9D, 0x1A, 0xCD, 0x7A, 0x0D, 0x06, 0x09,
                  0xCD, 0x0C, 0x33, 0x3E, 0x12, 0x21, 0x5B, 0x53, 0xCF, 0xCD, 0xCC, 0x31, 0x3E, 0x23, 0x21, 0x79, 0x40,
                  0xCF, 0xCD, 0xB6, 0x2E, 0xC9])


def c(a): return [0xCD, a & 0xFF, a >> 8]


def routine():
    b = []
    b += c(FADE_TO_MENU)
    b += [0xF0, H_SCX, 0xF5, 0xF0, H_SCY, 0xF5]                      # ldh a, [hSCX] ; push af ; ldh a, [hSCY] ; push af
    b += [0x21, 0xE0, 0x9B, 0x0E, 0x20]                              # ld hl, $9BE0 (BG row 31) ; ld c, 32
    # .t: di ; mode 0 / 1? (else ei, again) ; ld a, $7F ; ld [hli], a ; ei ; dec c ; jr nz, .t
    #     (an interrupt between the check and the write could leave mode 3: the write lost)
    b += [0xF3, 0xF0, 0x41, 0xE6, 0x02, 0x28, 0x03, 0xFB, 0x18, 0xF6,
          0x3E, 0x7F, 0x22, 0xFB, 0x0D, 0x20, 0xEF]
    b += [0x3E, 0x01, 0xE0, 0x4F, 0x21, 0xE0, 0x9B, 0x0E, 0x20]      # VRAM bank 1, same row
    b += [0xF3, 0xF0, 0x41, 0xE6, 0x02, 0x28, 0x03, 0xFB, 0x18, 0xF6,
          0xAF, 0x22, 0xFB, 0x0D, 0x20, 0xF0]                        #     xor a ; ld [hli], a ...
    b += [0xAF, 0xE0, 0x4F]                                          # VRAM bank 0
    b += [0xAF, 0xE0, H_SCX, 0x3E, 0xFC, 0xE0, H_SCY]                # hSCX = 0 ; hSCY = -4
    b += [0xFA, W_SCRIPT_VAR & 0xFF, W_SCRIPT_VAR >> 8, 0xEA, W_DEX_MON & 0xFF, W_DEX_MON >> 8]
    b += [0x3E, 0x3E, 0x21, 0x09, 0x7A, 0xCF]                        # farcall 3E:7A09 (the page)
    b += [0xF1, 0xE0, H_SCY, 0xF1, 0xE0, H_SCX]                      # hSCY / hSCX back
    # ExitAllMenus with EnableSpriteUpdates before UpdateSprites
    b += c(CLEAR_BG_PALS) + c(CALL_EXIT_MENU) + c(RELOAD_TS) + c(ENABLE_SPR) + c(UPDATE_SPR) + c(X0D7A)
    b += [0x06, 0x09] + c(GET_SGB_LAYOUT) + [0x3E, 0x12, 0x21, 0x5B, 0x53, 0xCF] + c(WAIT_BGMAP2)
    b += [0x3E, 0x23, 0x21, 0x79, 0x40, 0xCF] + c(ENABLE_SPR)
    b += [0xAF, 0xE0, H_BGMAPMODE, 0xC9]                              # hBGMapMode = 0 (as CloseText)
    return bytes(b)


def apply(rom, log):
    assert rom[0x2B1F:0x2B1F + len(EXIT_ALL)] == EXIT_ALL, rom[0x2B1F:0x2B1F + 40].hex()
    body = routine()
    s = bank_free_tail(rom, BANK)[0] + 1
    assert rom[s:s + len(body)] == bytes(len(body))
    rom[s:s + len(body)] = body
    addr = 0x4000 + s % 0x4000
    far = bytes([0x3E, BANK, 0x21, addr & 0xFF, addr >> 8, 0xCF, 0xC9])
    done = []
    # the callers with Crystal's way (bank 3's special, phase 42's dojo page 65:6A1C, phase 38's Fuchsia signs)
    i = 0
    while True:
        i = rom.find(OLD, i)
        if i < 0: break
        rom[i:i + len(OLD)] = far + bytes(len(OLD) - len(far))
        done.append('%02X:%04X' % (i // 0x4000, 0x4000 + i % 0x4000 if i >= 0x4000 else i)); i += len(OLD)
    # phase 138's dojo page (65:78xx): FadeToMenu, its own hSCY -4 ..., ExitAllMenus
    head = bytes([0xCD, 0xFB, 0x2A, 0xF0, H_SCY, 0xF5, 0x21, 0xE0, 0x9B])
    tail = bytes([0xF1, 0xE0, H_SCY, 0xCD, 0x1F, 0x2B, 0xC9])
    lo, hi = fo(0x65, 0x4000), fo(0x65, 0x7FFF)
    j = rom.find(head, lo, hi); assert j > 0
    k = rom.find(tail, j, j + 80); assert k > 0
    n = k + len(tail) - j
    rom[j:j + n] = far + bytes(n - len(far))
    done.append('65:%04X' % (0x4000 + j % 0x4000))
    assert len(done) >= 4, done
    log.append('Pokédex page from scripts: %02X:%04X (hSCX 0 / hSCY -4 while shown, both put back; sprites back with the map); '
               'callers %s' % (BANK, addr, ', '.join(done)))


if __name__ == '__main__':
    import sys
    from lib import fix_checksum
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
