"""Phase 128 (report 2026-11-26), battle status colors (the kit's statuscolor):
 1. A wild Pokemon with a 3-letter name (Paras, Clefairy) paralyzed: "まひ" was not yellow; after the PKMN / PACK menu
    only "ひ" was.  The JP HUD puts the status right after the name (and gender sign): its cell depends on the name's
    length, but the kit took fixed cells (enemy 8-10 on row 1, player 16-18 on row 8) both to recognize the HUD and to
    color it.  Now any status cell on the HUD rows is recognized (enemy row 1 x 2-9, player row 8 x 10-17; the party
    menu's are at x 8 of even rows) and the color cells follow it (attribute map + VRAM bank 1; the battle layout finds them by
    scanning the tile map).
 2. Level-up while the battle Pokemon has a status: the stats box (9,0)-(19,10) covered the player's status cells,
    whose attributes still pointed at VRAM bank 1 (the kit's colored glyphs $7C-$7E): the box was drawn garbled there.
    Around the box (0F:7069 / 0F:708C, now far calls into bank $96) the HUD rows get plain attributes, and the status
    colors come back once the tile map is restored.
 VRAM is written directly only for the cells whose attribute changes (tile first, then attribute); the rest of a
 HUD row is left to the normal transfer (writing whole rows showed the player's name line ~5 frames before the
 rest of the HUD after the tackle animation).
"""
import os, re, subprocess, tempfile
from lib import fo, bank_free_tail
from build_phase52 import rgbds

BANK = 0x96
ASM = r'''
DEF TM  EQU $c4a0
DEF AM  EQU $cdcd
DEF SC_Kind       EQU $4600
DEF SC_SetColor3  EQU $461c
DEF SC_SetColor1  EQU $464b
DEF SC_WriteVRAM  EQU $46e2
DEF SC_String     EQU $473c
DEF SC_Strings    EQU $474a
DEF HUD_Update    EQU $47d1
DEF HUD_Party     EQU $47d6
DEF E_ROW   EQU TM + 1 * 20
DEF P_ROW   EQU TM + 8 * 20
DEF E_VRAM  EQU $9800 + 1 * 32
DEF P_VRAM  EQU $9800 + 8 * 32

SECTION "p128", ROMX[CODE_ADDR], BANK[CODE_BANK]

; HP box status (StatusColor_HUD, battle): bc = status cell, d = status
NewSide::
	; player: row 8, x 10..17, the HUD frame at (10, 9)
	ld a, b
	cp HIGH(P_ROW + 10)
	jr nz, .enemy
	ld a, c
	sub LOW(P_ROW + 10)
	cp 8
	jr nc, .enemy
	push bc
	ld a, d
	call SC_Kind
	push af
	ld de, $0106
	call SC_SetColor1
	pop af
	pop bc
	call PlayerAt
	jp HUD_Update
.enemy
	; enemy: row 1, x 2..9, the HUD frame at (1, 2)
	ld a, b
	cp HIGH(E_ROW + 2)
	jp nz, HUD_Party
	ld a, c
	sub LOW(E_ROW + 2)
	cp 8
	jp nc, HUD_Party
	push bc
	ld a, d
	call SC_Kind
	ld de, $0105
	call SC_SetColor3
	ld hl, AM + 1 * 20 + 2
	ld b, 9
	ld a, 2
	call Fill
	pop hl                          ; the status cell
	call EnemyCells
	jr CopyEnemy

; a = kind (0: none), bc = cell (row 8)
PlayerAt:
	push af
	call PlayerPlain
	pop af
	and a
	jr z, CopyPlayer
	push bc
	call SC_String
	ld hl, $9000 + $7c * 16
	call Glyphs
	pop hl
	ld a, $7c
	ld [hli], a
	inc a
	ld [hli], a
	inc a
	ld [hl], a
	dec hl
	dec hl
	call PlayerCells
	; fallthrough
CopyPlayer:
	ld hl, P_ROW + 10
	ld de, P_VRAM + 10
	ld b, 10
	jr CopyCells
CopyEnemy:
	ld hl, E_ROW
	ld de, E_VRAM
	ld b, 11
	; fallthrough

; wAttrmap -> VRAM bank 1 for b cells from wTilemap cell hl / VRAM de, but only the cells whose attribute in VRAM
;   differs (a status shown / gone / moved), each with its tile (bank 0) first.  Cells that do not change are left
;   to the normal BG map transfer: a HUD being redrawn (e.g. after the tackle animation) does not show up early.
;   (VRAM bank 1 is selected only inside di .. ei: the VBlank BG map update writes with the bank selected)
CopyCells:
.cell
	push bc
	push hl
	ld bc, AM - TM
	add hl, bc
	ld c, [hl]                      ; the attribute wanted
	call ReadV1
	cp c
	jr z, .same
	pop hl
	push hl
	ld a, [hl]                      ; its tile
	ld h, d
	ld l, e
	call SC_WriteVRAM
	dec hl
	ld a, c
	call WriteV1
.same
	pop hl
	pop bc
	inc hl
	inc de
	dec b
	jr nz, .cell
	ret

; a = [de] in VRAM bank 1
ReadV1:
	di
	ld a, 1
	ldh [$ff4f], a
.w
	ldh a, [$ff41]
	and %10
	jr nz, .w
	ld a, [de]
	push af
	xor a
	ldh [$ff4f], a
	pop af
	ei
	ret

; [hl+] = a in VRAM bank 1 (a kept)
WriteV1:
	push bc
	ld c, a
	di
	ld a, 1
	ldh [$ff4f], a
.w
	ldh a, [$ff41]
	and %10
	jr nz, .w
	ld [hl], c
	xor a
	ldh [$ff4f], a
	ei
	inc hl
	ld a, c
	pop bc
	ret

; a = [de] in VRAM bank 0
ReadV0:
	di
.w
	ldh a, [$ff41]
	and %10
	jr nz, .w
	ld a, [de]
	ei
	ret

; the kit's SC_MakeGlyphs, with VRAM bank 1 selected only inside di .. ei:
;   de = 3 characters, hl = their colour-1 copies in VRAM bank 1
Glyphs:
	ld b, 3
.char
	push bc
	ld a, [de]
	inc de
	push de
	push hl
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	add hl, hl
	bit 7, a
	ld de, $9000
	jr z, .low
	ld de, $8000
.low
	add hl, de
	ld d, h
	ld e, l
	pop hl
	ld b, 8
.row
	call ReadV0
	inc de
	inc de
	call WriteV1
	xor a
	call WriteV1
	dec b
	jr nz, .row
	pop de
	pop bc
	dec b
	jr nz, .char
	ret

; [hl .. hl+b-1] = a
Fill:
	push bc
.f
	ld [hli], a
	dec b
	jr nz, .f
	pop bc
	ret

PlayerPlain:                        ; attributes of row 8, x 10..19 = 3
	push bc
	ld hl, AM + 8 * 20 + 10
	ld b, 10
	ld a, 3
	call Fill
	pop bc
	ret

; hl = wTilemap cell (row 8) -> its 3 attributes = palette 6 + bank 1
PlayerCells:
	ld de, AM - TM
	add hl, de
	ld a, $0e
	ld [hli], a
	ld [hli], a
	ld [hl], a
	ret

; hl = wTilemap cell (row 1) -> its attributes (up to x 10) = palette 5
EnemyCells:
	ld de, AM - TM
	add hl, de
	ld a, l
	sub LOW(AM + 1 * 20)            ; x
	ld b, 11
	sub b
	cpl
	inc a                           ; 11 - x
	cp 4
	jr c, .n
	ld a, 3
.n
	ld b, a
	ld a, 5
	jr Fill

; battle layout (wAttrmap only)
LayoutEnemy::
	push bc
	push de
	ld hl, AM + 1 * 20 + 2
	ld b, 9
	ld a, 2
	call Fill
	; the status string: scan x = 8 .. 2 (it is right of the name)
	ld hl, E_ROW + 8
	ld c, 7
.x
	push hl
	ld de, SC_Strings
	ld b, 5
.s
	ld a, [de]
	cp [hl]
	jr nz, .no
	inc hl
	inc de
	ld a, [de]
	dec de
	cp [hl]
	dec hl
	jr z, .found
.no
	inc de
	inc de
	inc de
	dec b
	jr nz, .s
	pop hl
	dec hl
	dec c
	jr nz, .x
	jr .done
.found
	pop hl
	call EnemyCells
.done
	pop de
	pop bc
	ret

LayoutPlayer::
	push bc
	push de
	call PlayerPlain
	ld hl, P_ROW + 10
	ld b, 8
.x
	ld a, [hl]
	cp $7c
	jr z, .found
	inc hl
	dec b
	jr nz, .x
	jr .done
.found
	call PlayerCells
.done
	pop de
	pop bc
	ret

; level-up stats box (bank $0F: 7069-707B)
BoxPre::
	xor a
	ld [$cf53], a
	ld a, $1f
	call $2d55
	ld hl, TM + 9
	ld b, 10
	ld c, 9
	call $0fd2
	ld hl, AM + 1 * 20 + 2
	ld b, 9
	ld a, 2
	call Fill
	call PlayerPlain
	call CopyEnemy
	jp CopyPlayer

; (bank $0F: 708C-7091)
BoxPost::
	call $0a76
	call $3080
	call LayoutEnemy
	call LayoutPlayer
	call CopyEnemy
	jp CopyPlayer
'''


def _assemble(rom, bank):
    start = bank_free_tail(rom, bank)[0] + 2
    addr = 0x4000 + start - bank * 0x4000
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.asm', 'w').write(ASM)
        open(d + '/in.gbc', 'wb').write(rom)
        subprocess.run([rgbds('rgbasm'), '-D', 'CODE_BANK=$%X' % bank, '-D', 'CODE_ADDR=$%X' % addr,
                        '-o', d + '/a.o', d + '/a.asm'], check=True)
        subprocess.run([rgbds('rgblink'), '-O', d + '/in.gbc', '-o', d + '/out.gbc', '-n', d + '/out.sym', d + '/a.o'],
                       check=True)
        new = open(d + '/out.gbc', 'rb').read()
        sym = {l.split()[1]: int(l.split()[0].split(':')[1], 16) for l in open(d + '/out.sym')
               if re.match(r'[0-9a-f]+:[0-9a-f]+ ', l)}
    diff = [i for i in range(len(rom)) if rom[i] != new[i]]
    assert diff and min(diff) >= start and max(diff) < (bank + 1) * 0x4000, (hex(min(diff)), hex(max(diff)))
    rom[:] = new
    return sym, addr, max(diff) + 1 - start


def _expect(rom, bank, addr, hexs):
    o = fo(bank, addr); b = bytes.fromhex(hexs.replace(' ', ''))
    assert rom[o:o + len(b)] == b, ('%02X:%04X' % (bank, addr), rom[o:o + len(b)].hex(' '), hexs)
    return o


def _w(rom, bank, addr, data):
    o = fo(bank, addr); rom[o:o + len(data)] = bytes(data)


def _w16(v): return [v & 0xFF, v >> 8]


def apply(rom, log):
    # the kit's code this builds on
    _expect(rom, 0x96, 0x4600, '47 3e 01 cb 58 c0')
    _expect(rom, 0x96, 0x461C, 'd5 87')
    _expect(rom, 0x96, 0x464B, 'd5 87')
    _expect(rom, 0x96, 0x4697, '06 03 c5 e5 1a 13 d5 6f 26 00')
    _expect(rom, 0x96, 0x46E2, 'c5 4f f3 f0 41 e6 02 20 fa 71 fb 23 79 c1 c9')
    _expect(rom, 0x96, 0x473C, '3d 5f 87 83 5f 16 00 21 4a 47')
    _expect(rom, 0x96, 0x474A, '70 b8 7f d4 b9 70 ba b5 d8 cf cb 7f c8 d1 d8')
    _expect(rom, 0x96, 0x4759, '21 e9 cd 3e 05 22 22 77')
    _expect(rom, 0x96, 0x476B, 'fa 50 c5 fe 7c 3e 0e 28 02 3e 03 21 7d ce 22 22 77')
    _expect(rom, 0x96, 0x47A0, 'fa 5e d2 a7 28 30 21 50 c5 cd 0d 48 28 14 21 bc c4 cd 0d 48 20 20')
    _expect(rom, 0x96, 0x47D1, '3e 01 e0 e5 c9 21 2d 09')
    _expect(rom, 0x0F, 0x7069, 'af ea 53 cf 3e 1f cd 55 2d 21 a9 c4 06 0a 0e 09 cd d2 0f 21 d3 c4')
    _expect(rom, 0x0F, 0x7087, '0e 1e cd 68 04 cd 76 0a cd 80 30 af ea 53 cf')
    sym, addr, n = _assemble(rom, BANK)
    _w(rom, 0x96, 0x4759, [0xCD] + _w16(sym['LayoutEnemy']) + [0x00] * 5)
    _w(rom, 0x96, 0x476B, [0xCD] + _w16(sym['LayoutPlayer']) + [0x18, 0x0C] + [0x00] * 12)
    _w(rom, 0x96, 0x47A6, [0xC3] + _w16(sym['NewSide']))
    # 0F:7069-707B -> far call BoxPre (6 bytes) + jr 707C
    _w(rom, 0x0F, 0x7069, [0x3E, BANK, 0x21] + _w16(sym['BoxPre']) + [0xCF, 0x18, 0x0B] + [0x00] * 11)
    # 0F:708C-7091 -> far call BoxPost
    _w(rom, 0x0F, 0x708C, [0x3E, BANK, 0x21] + _w16(sym['BoxPost']) + [0xCF])
    log.append('battle status colors follow the HUD status cell, level-up box: %02X:%04X (%d bytes)' % (BANK, addr, n))


if __name__ == '__main__':
    import sys
    rom = bytearray(open(sys.argv[1], 'rb').read()); log = []
    apply(rom, log)
    from lib import fix_checksum
    fix_checksum(rom)
    open(sys.argv[2], 'wb').write(rom); print('\n'.join(log))
