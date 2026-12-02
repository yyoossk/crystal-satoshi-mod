; Phase 132: battle effects that move one side's picture up / down with SCY (BattleBGEffect_SetLCDStatCustoms1 / 2 with
; a = LOW(rSCY): Withdraw, Acid Armor, Dig, Night Shade, Bounce Down (Splash, Body Slam ...)).  The two pictures share
; tile row 6 (lines 48-55: the enemy's feet, the top of the player's back picture), and SCY moves a whole line: phase 126
; cut the overlap out of the range, so the attacker's part there (Squirtle's feet, Magikarp's crest) stayed behind while
; the rest moved.
; Now the range is Crystal's again (enemy 0-$36, player $2F / $2D-$5E), but the lines of row 6 (and, on the player's
; turn, the row-5 lines in the range) are given SCY 0 on screen: before the frame's LY table is sent (PushLYOverrides,
; copied at the next VBlank), their values are kept aside and zeroed in wLYOverridesBackup, and put back after that
; VBlank (the effects read their own table the next frame: Acid Armor, Night Shade shift it).  The attacker's row-6
; tiles are redrawn every frame as SCY would have shown them: line L shows the BG line L + SCY(L) of the same column
; (its own row-6 tiles from their original copies, other rows from VRAM; below the map: blank).  The other side's row 6
; does not move.  Everything is put back when the effect ends (hLCDCPointer no longer rSCY) or the animation stops.
; The frame delay (BattleAnimDelayFrame, 33:4184) is done from VY_Hook so the zeroed values are only seen by that copy.

DEF hLCDCPointer  EQU $FFC6
DEF hLYOverStart  EQU $FFC7
DEF hLYOverEnd    EQU $FFC8
DEF rLCDC         EQU $FF40
DEF rSTAT         EQU $FF41
DEF rSCY_         EQU $FF42
DEF rLY           EQU $FF44
DEF rVBK          EQU $FF4F
DEF rSVBK         EQU $FF70
DEF rIF           EQU $FF0F
DEF wRequested2bppSize EQU $CF5B  ; the VBlank copy request (PushLYOverrides: 9 tiles)
DEF wLYOverrides  EQU $D100          ; bank 5
DEF wTilemap      EQU $C4A0
DEF wAttrmap      EQU $CDCD
DEF wBackup       EQU $D200          ; wLYOverridesBackup (bank 5)
DEF wAnimFlags    EQU $D40F          ; bit 0: stop
DEF CheckTurn     EQU $4FC8          ; bank $32: nz = the player's side
DEF wTTState      EQU $D2E0          ; phase 128 (SCX): its state
DEF wTTOut        EQU $D2D0          ; phase 128: its 16-byte output buffer (free while its state is 0)
DEF wTTDest       EQU $D2E6          ; phase 128: 8 x VRAM address (free while its state is 0)
DEF wTTBank       EQU $D2F6          ; phase 128: 8 x VRAM bank

; WRAM bank 5, $D290-$D29F (padding after wLYOverridesBackup)
DEF wVYLast       EQU $D290          ; 8: the row-6 SCY values last drawn
DEF wVYState      EQU $D298          ; 0: off, 1: the player's picture, 2: the enemy's
DEF wVYFresh      EQU $D299          ; 1: draw even if unchanged
DEF wVYK          EQU $D29A
DEF wVYCol        EQU $D29B
DEF wVYJ          EQU $D29C
DEF wVYSave       EQU $D2C0          ; 11: table entries $2C-$36 (lines $2D-$37) (phase 128's spill save, free while it is off)

SECTION "vslide 32", ROMX[CODE32], BANK[$32]

VY_Customs1::
	cp LOW(rSCY_)
	jp nz, OLD1
	ld e, $2f
	jr VY_Common
VY_Customs2::
	cp LOW(rSCY_)
	jp nz, OLD2
	ld e, $2d
VY_Common:
	ldh [hLCDCPointer], a
	push bc
	push de
	call CheckTurn
	pop de
	jr nz, .player
	xor a
	ldh [hLYOverStart], a
	ld a, $36
	ldh [hLYOverEnd], a
	ld b, 2
	jr .setup
.player
	ld a, e
	ldh [hLYOverStart], a
	ld a, $5e
	ldh [hLYOverEnd], a
	ld b, 1
.setup
	ld a, BANKM
	ld hl, VY_Setup
	rst $08
	pop bc
	call CheckTurn
	ldh a, [hLYOverEnd]
	ret

SECTION "vslide main", ROMX[CODEM], BANK[BANKM]

; b = 1 (player) / 2 (enemy)
VY_Setup::
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	push bc
	ld a, [wTTState]
	and 3
	call nz, TT_RESTORE
	ld a, [wVYState]
	and a
	call nz, VY_Restore
	pop bc
	ld a, b
	ld [wVYState], a
	ld a, 1
	ld [wVYFresh], a
	; keep the attacker's row-6 tiles
	xor a
	ld [wVYK], a
.loop
	call VYSide                       ; b = tiles, d = first column
	ld a, [wVYK]
	cp b
	jr nc, .done
	add d
	call RowTile                      ; a = column -> hl = VRAM tile of (6, column), a = bank
	call VYSetDest
	ld a, [wVYK]
	call VYSlot
	ld d, h
	ld e, l
	call VYGetDest
	call ReadTile16
	ld hl, wVYK
	inc [hl]
	jr .loop
.done
	pop af
	ldh [rSVBK], a
	ret

; every animation frame, instead of "farcall TT_Hook / call BattleAnimDelayFrame"
VY_Hook::
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ld a, [wVYState]
	and a
	jr z, .pre
	ldh a, [hLCDCPointer]
	cp LOW(rSCY_)
	jr nz, .restore
	ld a, [wAnimFlags]
	bit 0, a
	jr nz, .restore
	; the LCD handler writes table[LY] in the h-blank of line LY: entry n is seen by line n + 1.
	; keep entries $2C-$36 aside; zero those of row 6 ($2F-$36; on the player's turn also $2C-$2E)
	ld hl, wBackup + $2c
	ld de, wVYSave
	ld c, 11
.save
	ld a, [hli]
	ld [de], a
	inc de
	dec c
	jr nz, .save
	ld a, [wVYState]
	cp 1
	ld hl, wBackup + $2c
	ld c, 11
	jr z, .zero
	ld hl, wBackup + $2f
	ld c, 8
.zero
	xor a
.z
	ld [hli], a
	dec c
	jr nz, .z
	jr .pre
.restore
	call VY_Restore
.pre
	pop af
	ldh [rSVBK], a
	call TT_HOOK                      ; PushLYOverrides, phase 128's SCX work, BattleAnimRequestPals
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ld a, [wVYState]
	and a
	call nz, VY_Draw
	pop af
	ldh [rSVBK], a
	ld a, $33
	ld hl, DELAY_FRAME
	rst $08                           ; the table copy happens at this VBlank
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ld a, [wVYState]
	and a
	jr z, .end
	; the copy is skipped in a VBlank that sends the palettes (BattleAnimRequestPals): wait until it has been done
	; with the zeroed values, or it would be done later with the real ones (row 6 moving for a frame)
	ld a, 4
	ld [wVYJ], a
.copied
	ld a, [wRequested2bppSize]
	and a
	jr z, .put0
	ld hl, wVYJ
	dec [hl]
	jr z, .put0
	pop af
	ldh [rSVBK], a
	push af
	ld a, $33
	ld hl, DELAY_FRAME
	rst $08
	ld a, 5
	ldh [rSVBK], a
	jr .copied
.put0
	ld hl, wVYSave
	ld de, wBackup + $2c
	ld c, 11
.put
	ld a, [hli]
	ld [de], a
	inc de
	dec c
	jr nz, .put
.end
	pop af
	ldh [rSVBK], a
	ret

VY_Restore:
	xor a
	ld [wVYK], a
.loop
	call VYSide
	ld a, [wVYK]
	cp b
	jr nc, .done
	call VYSlot
	ld de, wTTOut
	ld c, 16
.copy
	ld a, [hli]
	ld [de], a
	inc de
	dec c
	jr nz, .copy
	call VYGetDest
	call HDMA_OUT
	ld hl, wVYK
	inc [hl]
	jr .loop
.done
	xor a
	ld [wVYState], a
	ret

; redraw the attacker's row-6 tiles for the SCY of lines $30-$37 (entries $2F-$36 = wVYSave + 3)
VY_Draw:
	ld a, [wVYFresh]
	and a
	jr nz, .changed
	ld hl, wVYSave + 3
	ld de, wVYLast
	ld c, 8
.cmp
	ld a, [de]
	cp [hl]
	jr nz, .changed
	inc hl
	inc de
	dec c
	jr nz, .cmp
	ret
.changed
	xor a
	ld [wVYFresh], a
	ld hl, wVYSave + 3
	ld de, wVYLast
	ld c, 8
.keep
	ld a, [hli]
	ld [de], a
	inc de
	dec c
	jr nz, .keep
	call WAIT_LY                      ; row 6 of this frame drawn: the new tiles show with the new table
	xor a
	ld [wVYK], a
.tile
	call VYSide
	ld a, [wVYK]
	cp b
	ret nc
	add d
	ld [wVYCol], a
	xor a
	ld [wVYJ], a
.line
	ld a, [wVYJ]
	ld e, a
	ld d, 0
	ld hl, wVYSave + 3
	add hl, de
	ld a, [hl]                        ; SCY of line $30 + j
	add $30
	add e                             ; S = $30 + j + SCY
	ld c, a
	ld hl, wTTOut
	add hl, de
	add hl, de                        ; the output line
	ld a, c
	cp 144
	jr c, .inmap
	xor a
	ld [hli], a
	ld [hl], a
	jr .nextline
.inmap
	push hl
	and 7
	add a
	ld b, a                           ; 2 x the line in the tile
	ld a, c
	srl a
	srl a
	srl a                             ; the row
	cp 6
	jr nz, .vram
	ld a, [wVYK]
	call VYSlot
	ld e, b
	ld d, 0
	add hl, de
	ld a, [hli]
	ld c, [hl]
	pop hl
	ld [hli], a
	ld [hl], c
	jr .nextline
.vram
	ld c, a
	ld a, [wVYCol]
	call MapTile                      ; (row c, column a) -> hl = VRAM tile, a = bank
	ld e, b
	ld d, 0
	add hl, de
	call ReadPair                     ; -> d, e
	pop hl
	ld a, d
	ld [hli], a
	ld [hl], e
.nextline
	ld hl, wVYJ
	inc [hl]
	ld a, [hl]
	cp 8
	jr c, .line
	call VYGetDest
	call HDMA_OUT
	ld hl, wVYK
	inc [hl]
	jp .tile

; -> b = the picture's columns in row 6, d = the first one (a, c, e, hl kept)
VYSide:
	push af
	ld a, [wVYState]
	cp 1
	jr nz, .enemy
	ld b, 6
	ld d, 2
	pop af
	ret
.enemy
	ld b, 7
	ld d, 12
	pop af
	ret

; a = k -> hl = its slot (phase 128's: k < 6: $D1A0 + 16k, else $D240 + 16k); bc, de kept
VYSlot:
	cp 6
	ld hl, $d1a0
	jr c, .lo
	ld hl, $d240
.lo
	swap a
	add l
	ld l, a
	ret

; a = column -> hl = VRAM tile of (row 6, column), a = bank; bc, de kept
RowTile:
	push bc
	ld c, 6
	call MapTile
	pop bc
	ret

; c = row (0-17), a = column -> hl = VRAM tile, a = bank; bc, de kept
MapTile:
	push de
	push bc
	ld e, a
	ld d, 0
	ld hl, wTilemap
	add hl, de
	ld a, c
	and a
	jr z, .rowok
	ld de, 20
.row
	add hl, de
	dec c
	jr nz, .row
.rowok
	ld a, [hl]
	push af
	ld de, wAttrmap - wTilemap
	add hl, de
	ld a, [hl]
	and 8
	rrca
	rrca
	rrca
	ld e, a
	pop af
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	add hl, hl
	ld a, h
	cp 8
	jr nc, .high
	add $90
	jr .set
.high
	add $80
.set
	ld h, a
	ld a, e
	pop bc
	pop de
	ret

; hl = VRAM, a = bank -> the entry of wVYK; bc, de, hl, a kept
VYSetDest:
	push de
	push af
	ld a, [wVYK]
	add a
	add LOW(wTTDest)
	ld e, a
	ld d, HIGH(wTTDest)
	ld a, l
	ld [de], a
	inc de
	ld a, h
	ld [de], a
	ld a, [wVYK]
	add LOW(wTTBank)
	ld e, a
	pop af
	ld [de], a
	pop de
	ret

; the entry of wVYK -> hl = VRAM, a = bank; bc, de kept
VYGetDest:
	push de
	ld a, [wVYK]
	add a
	add LOW(wTTDest)
	ld e, a
	ld d, HIGH(wTTDest)
	ld a, [de]
	ld l, a
	inc de
	ld a, [de]
	ld h, a
	ld a, [wVYK]
	add LOW(wTTBank)
	ld e, a
	ld a, [de]
	pop de
	ret

; hl = VRAM, a = bank, de = destination: 16 bytes; bc kept
ReadTile16:
	push bc
	ld b, 8
.loop
	push af
	push de
	call ReadPair
	ld a, d
	ld c, e
	pop de
	ld [de], a
	inc de
	ld a, c
	ld [de], a
	inc de
	pop af
	dec b
	jr nz, .loop
	pop bc
	ret

; hl = VRAM, a = bank -> d, e = the two bytes, hl += 2; bc kept
ReadPair:
	; VRAM is read in the h-blank with interrupts off.  The LCD handler (which writes the next line's value of the
	; table in that h-blank, WRAM bank 5 assumed) would be held back past the start of the next line: so its write is
	; done here, right after the read, and its request taken away.
	push bc
	ld b, a
	di
	ldh a, [rVBK]
	ld c, a
	ld a, b
	ldh [rVBK], a
	ldh a, [rLCDC]
	bit 7, a
	jr z, .read
.wait
	ldh a, [rSTAT]
	and 2
	jr nz, .wait
.read
	ld a, [hli]
	ld d, a
	ld a, [hli]
	ld e, a
	ld a, c
	ldh [rVBK], a
	ldh a, [hLCDCPointer]
	and a
	jr z, .done
	ldh a, [rLY]
	cp 144
	jr nc, .done
	push hl
	ld l, a
	ld h, HIGH(wLYOverrides)
	ldh a, [hLCDCPointer]
	ld c, a
	ld a, [hl]
	ldh [c], a
	pop hl
.done
	ldh a, [rIF]
	res 1, a
	ldh [rIF], a
	ei
	pop bc
	ret
