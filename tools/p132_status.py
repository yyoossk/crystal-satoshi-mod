"""Phase 132 part: battle status colors (on top of p128_status, bank $96) and the enemy level.
 (a) A move that darkens the screen (Night Shade, Confuse Ray, Mean Look ...: BattleAnim_SetBGPals remaps the BG
     palettes by rBGP): the status palettes (5: enemy, colour 3 = status colour; 6: player, colour 1) were remapped
     too, so the status cells turned into blocks of the status colour.  While rBGP is not the normal $E4, palette 5
     is now remapped from the enemy HUD palette (2) and palette 6 from the player HUD palette (3, its colour 3 standing
     for colour 1): the status cells darken like the rest of the HUD.  33:4923 -> far call into bank $8E.
 (b) A status given in battle: the enemy's colour came only when something else asked for a palette transfer (after
     the message): the enemy path of the HUD hook now asks for it (HUD_Update, as the player path does).
 (c) The battle screen redrawn (back from the PACK, e.g. throwing a ball): the layout gave the status cells their
     attributes but palette 5 was reloaded without the status colour until the next HUD update.  LayoutEnemy now
     sets the colour of the status it found and sends row 1's attributes to VRAM (96:7F67 -> 96:7E36, far call
     into bank $8E).  The colour is written straight into the CGB palette RAM: a full palette transfer there
     would send the palette buffers, which still hold the PACK's palettes.  Back from the PACK only the tiles are
     sent (WaitBGMap, unchanged): sending wAttrmap too (WaitBGMap2) gave the player's Pokémon the PACK's palette 7
     (blue until the next message).
 (e) The move menu leaves palette 6 (PP colour) on its PP cells (row 13, x 14..18); a darkening move turned a blank
     cell there into a black square in the text box.  DimPals gives them palette 7 again (VRAM always: wAttrmap
     can already be 7 there while VRAM still has 6).
 (d) The enemy level flickered (HP bar going down, HUD redrawn): with no status the hook gave the 3 cells after the
     name (the level) palette 5, the battle layout gave them palette 2; each redraw changed the attribute and copied the
     cell's tile at that moment (blank while the HUD is being redrawn).  With no status they keep palette 2 now, so
     their attribute no longer changes and nothing is copied early.
"""
import os, re, subprocess, tempfile
from lib import fo, bank_free_tail
from build_phase52 import rgbds

ASM96 = r'''
SECTION "p132_96", ROMX[ADDR96], BANK[$96]
; NewSide's enemy path, from 96:7E33: a = kind, (sp) = the status cell
EnemyNew::
	push af
	ld de, $0105
	call $461c                  ; SC_SetColor3
	ld hl, $cde3                ; attributes row 1, x 2..10 = 2
	ld b, 9
	ld a, 2
	call $7f02                  ; Fill
	pop af
	pop hl
	and a
	call nz, $7f20              ; EnemyCells (only with a status)
	call $7e72                  ; CopyEnemy (cells whose attribute changes: tile + attribute)
	jp $47d1                    ; HUD_Update: palette transfer

'''

ASM8E = r'''
SECTION "p132_8e", ROMX[ADDR8E], BANK[$8E]
; BattleAnim_SetBGPals (33:4923, WRAM bank 5 selected): BG palettes 0-6, then OB palettes 0-1
DimPals::
	ld hl, $d080
	ld de, $d000
	ldh a, [$ff47]
	ld b, a
	ld c, 7
	call $0d3a                  ; CopyPals
	ldh a, [$ff47]
	cp $e4
	jr z, .ob
	; the move menu's PP cells (row 13, x 14..18) keep palette 6 (PP colour) after the menu: in the text box
	; (palette 7, not darkened) a blank cell there turned into a black square.  Back to palette 7.
	ld hl, $cedf
	ld de, $99ae
	ld c, 5
.pp
	ld a, [hl]
	cp 6
	jr nz, .pv
	ld a, 7
	ld [hl], a
.pv                             ; VRAM too, even where wAttrmap was already 7 (it can be reset before VRAM)
	di
	ld a, 1
	ldh [$ff4f], a
.pw
	ldh a, [$ff41]
	and %10
	jr nz, .pw
	ld a, 7
	ld [de], a
.pr
	ldh a, [$ff41]              ; read back: a write that hit mode 3 is lost, try again
	and %10
	jr nz, .pr
	ld a, [de]
	cp 7
	jr nz, .pw
	xor a
	ldh [$ff4f], a
	ei
	inc hl
	inc de
	dec c
	jr nz, .pp
	ldh a, [$ff47]
	ld b, a
	ld hl, $d080 + 5 * 8        ; palette 5 <- the enemy HUD palette 2
	ld de, $d000 + 2 * 8
	ld c, 1
	call $0d3a
	ldh a, [$ff47]
	ld b, a
	ld hl, $d080 + 6 * 8        ; palette 6 <- the player HUD palette 3, colour 1 read as colour 3
	ld de, $d000 + 3 * 8
	ld c, 4
.c
	ld a, b
	and 3
	cp 1
	jr nz, .k
	ld a, 3
.k
	push de
	add a
	add e
	ld e, a
	jr nc, .n
	inc d
.n
	ld a, [de]
	ld [hli], a
	inc de
	ld a, [de]
	ld [hli], a
	pop de
	srl b
	srl b
	dec c
	jr nz, .c
.ob
	ld hl, $d0c0
	ld de, $d040
	ldh a, [$ff47]
	ld b, a
	ld c, 2
	jp $0d3a

; LayoutEnemy found the enemy's status string (the battle screen redrawn, e.g. after the PACK): e = kind 1..5,
;   bc = the status cell (wTilemap).  The status colour into palette 5 colour 3 (both palette buffers), a palette
;   transfer, the status cells' attributes (as EnemyCells), and the attributes of row 1 into VRAM bank 1 (the layout
;   comes after the attribute map was sent).
SetEnemyColor::
	push bc
	ld a, e
	add a
	ld c, a
	ld b, 0
	ld hl, .colors
	add hl, bc
	ld a, [hli]
	ld c, a
	ld b, [hl]
	ldh a, [$ff70]
	push af
	ld a, 5
	ldh [$ff70], a
	ld hl, $d000 + 5 * 8 + 6
	ld [hl], c
	inc hl
	ld [hl], b
	ld hl, $d080 + 5 * 8 + 6
	ld [hl], c
	inc hl
	ld [hl], b
	; the colour straight into the CGB palette RAM (palette 5, colour 3).  No full palette transfer here: back from
	; the PACK the palette buffers still hold the PACK's palettes (the player's Pokémon turned blue).
	di
.v3
	ldh a, [$ff41]
	and 3
	cp 3
	jr nz, .v3
.v0
	ldh a, [$ff41]
	and 3
	cp 3
	jr z, .v0
	ld a, $80 | (5 * 8 + 6)
	ldh [$ff68], a
	ld a, c
	ldh [$ff69], a
	ld a, b
	ldh [$ff69], a
	ei
	pop af
	ldh [$ff70], a
	pop hl                          ; the status cell -> its attributes (up to x 10) = palette 5
	ld de, $cdcd - $c4a0
	add hl, de
	ld a, l
	sub LOW($cdcd + 20)
	ld b, a
	ld a, 11
	sub b
	cp 4
	jr c, .n
	ld a, 3
.n
	ld b, a
	ld a, 5
.f
	ld [hli], a
	dec b
	jr nz, .f
	; wAttrmap row 1 (x 0..10) -> VRAM bank 1, the cells that differ
	ld hl, $cde1
	ld de, $9820
	ld b, 11
.c
	ld c, [hl]
	di
	ld a, 1
	ldh [$ff4f], a
.w
	ldh a, [$ff41]
	and %10
	jr nz, .w
	ld a, [de]
	cp c
	jr z, .s
	ld a, c
	ld [de], a
.s
	xor a
	ldh [$ff4f], a
	ei
	inc hl
	inc de
	dec b
	jr nz, .c
	ret
.colors                             ; the kit's table (96:468B)
	db $00, $00, $92, $58, $9c, $08, $46, $7e, $9a, $02, $ce, $39
'''


def _assemble(rom, asm, defs):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.asm', 'w').write(asm)
        open(d + '/in.gbc', 'wb').write(rom)
        args = [rgbds('rgbasm')]
        for k, v in defs.items(): args += ['-D', '%s=$%X' % (k, v)]
        subprocess.run(args + ['-o', d + '/a.o', d + '/a.asm'], check=True)
        subprocess.run([rgbds('rgblink'), '-O', d + '/in.gbc', '-o', d + '/out.gbc', '-n', d + '/out.sym', d + '/a.o'],
                       check=True)
        new = open(d + '/out.gbc', 'rb').read()
        sym = {l.split()[1]: int(l.split()[0].split(':')[1], 16) for l in open(d + '/out.sym')
               if re.match(r'[0-9a-f]+:[0-9a-f]+ ', l)}
    diff = [i for i in range(len(rom)) if rom[i] != new[i]]
    rom[:] = new
    return sym, diff


def _expect(rom, bank, addr, hexs):
    o = fo(bank, addr); b = bytes.fromhex(hexs.replace(' ', ''))
    assert rom[o:o + len(b)] == b, ('%02X:%04X' % (bank, addr), rom[o:o + len(b)].hex(' '), hexs)
    return o


def apply(rom, log):
    # p128_status's enemy path and helpers (96:7E2E..)
    _expect(rom, 0x96, 0x7E2E, 'c5 7a cd 00 46 11 05 01 cd 1c 46 21 e3 cd 06 09 3e 02 cd 02 7f e1 cd 20 7f 18 29')
    _expect(rom, 0x96, 0x7E9C, 'f3 3e 01 e0 4f')
    _expect(rom, 0x96, 0x7EAF, 'c5 4f f3 3e 01')
    _expect(rom, 0x96, 0x7F02, 'c5 22 05 20 fc c1 c9')
    _expect(rom, 0x96, 0x7F20, '11 2d 09 19')
    _expect(rom, 0x96, 0x47D1, '3e 01 e0 e5 c9')
    _expect(rom, 0x33, 0x4918, '21 80 d0 11 00 d0 f0 47 47 0e 07 cd 3a 0d 21 c0 d0 11 40 d0 f0 47 47 0e 02 cd 3a 0d f1 e0 70')
    t96, n96 = bank_free_tail(rom, 0x96)
    a96 = 0x4000 + t96 % 0x4000
    sym, diff = _assemble(rom, ASM96, {'ADDR96': a96})
    assert min(diff) >= t96 and max(diff) < 0x97 * 0x4000, (hex(min(diff)), hex(max(diff)))
    used96 = max(diff) + 1 - t96
    o = fo(0x96, 0x7E33)                         # after push bc / ld a, d / call SC_Kind
    rom[o:o + 3] = bytes([0xC3, sym['EnemyNew'] & 0xFF, sym['EnemyNew'] >> 8])
    rom[o + 3:o + 22] = bytes(19)
    t8e, _ = bank_free_tail(rom, 0x8E)
    a8e = 0x4000 + (t8e + 2) % 0x4000
    sym2, diff2 = _assemble(rom, ASM8E, {'ADDR8E': a8e})
    assert min(diff2) >= t8e and max(diff2) < 0x8F * 0x4000
    _expect(rom, 0x96, 0x7F67, 'e1 cd 20 7f d1 c1 c9')
    assert rom[fo(0x96, 0x7E36):fo(0x96, 0x7E49)] == bytes(19)
    c = sym2['SetEnemyColor']
    blk = bytes([0xE1, 0x3E, 0x06, 0x90, 0x5F, 0x44, 0x4D, 0x3E, 0x8E, 0x21, c & 0xFF, c >> 8, 0xCF, 0xD1, 0xC1, 0xC9])
    rom[fo(0x96, 0x7E36):fo(0x96, 0x7E36) + len(blk)] = blk
    rom[fo(0x96, 0x7F67):fo(0x96, 0x7F6A)] = bytes([0xC3, 0x36, 0x7E])
    _expect(rom, 0x09, 0x74DF, 'cd e2 1b cd 39 1d cd c2 31 c3 c5 32')
    o = fo(0x33, 0x4923)                         # call CopyPals / OB palettes -> far call DimPals
    d = sym2['DimPals']
    rom[o:o + 17] = bytes([0x3E, 0x8E, 0x21, d & 0xFF, d >> 8, 0xCF, 0x18, 0x09]) + bytes(9)
    log.append('battle status colors: enemy path 96:%04X (%d bytes, palette request, level keeps palette 2), '
               'darkening moves 33:4923 -> 8E:%04X, layout colour 96:7E36 -> 8E:%04X' % (a96, used96, d, c))


if __name__ == '__main__':
    import sys
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log)
    from lib import fix_checksum
    fix_checksum(rom)
    open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
