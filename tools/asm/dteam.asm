; Phase 142: Double Team (and the other battle effects that set SCX per line) did not move the top of the player's
; back picture (its row 6, lines 48-55) or the enemy's feet (row 6) the same way as the rest: phase 128 redraws the
; attacker's row-6 tiles with one shift taken from one line, while Double Team shifts every other line the other way.
; Now each of the 8 pixel rows of the row-6 strip is shifted by its own amount: the value of the line 8 below
; (player; lines 56-63) / 8 above (enemy; lines 40-47), the same phase in Double Team's 2-line pattern, the same value
; in the one-shift effects (Tackle ...).  Called from phase 128's TT_Hook instead of its one-value redraw.

DEF wBackup      EQU $D200          ; wLYOverridesBackup (bank 5)
DEF wTTY         EQU $D199          ; (phase 128's wTTQBlank: only used by its TT_Update)
DEF wTTOut       EQU $D2D0
DEF wTTState     EQU $D2E0
DEF wTTLast      EQU $D2E1
DEF wTTR         EQU $D2E2
DEF wTTQ         EQU $D2E3
DEF wTTDir       EQU $D2E4
DEF wTTK         EQU $D2E5
DEF wTTPrevZ     EQU $D2FF

SECTION "dteam", ROMX[CODEM], BANK[BANKM]

; (WRAM bank 5 set by TT_Hook) -> nz and the redraw when the 8 rows' values changed
DT_Rows::
	call RowBase
	ld b, 0
	ld c, 8
.sum
	ld a, [hli]
	xor b
	rlca
	ld b, a
	dec c
	jr nz, .sum
	ld a, b
	ld hl, wTTLast
	cp [hl]
	ret z
	ld [hl], a
	; draw
	call WAITLY
	xor a
	ld [wTTK], a
	ld [wTTPrevZ], a                  ; every tile drawn: phase 128's restore must not skip any
.tile
	call SIDEINFO
	ld a, [wTTK]
	cp b
	ret nc
	xor a
	ld [wTTY], a
.row
	call RowShift
	ld a, [wTTQ]
	ld e, a
	ld a, [wTTDir]
	and a
	jr nz, .left
	ld a, [wTTK]
	sub e                             ; Q = k - q, P = k - q - 1
	jr .ptrs
.left
	ld a, [wTTK]
	add e                             ; P = k + q, Q = k + q + 1
	inc a
.ptrs
	push af
	call SIDEINFO
	pop af
	push af
	call SLOTPTR                      ; Q
	call AddRow
	ld b, h
	ld c, l
	pop af
	dec a
	push bc
	call SIDEINFO
	call SLOTPTR                      ; P
	call AddRow
	ld d, h
	ld e, l
	pop bc
	ld hl, wTTOut
	call AddRow
	call RowByte
	inc de
	inc bc
	inc hl
	call RowByte
	ld hl, wTTY
	inc [hl]
	ld a, [hl]
	cp 8
	jr c, .row
	call GETDEST
	call HDMAOUT
	ld hl, wTTK
	inc [hl]
	jr .tile

; -> hl = wBackup + the first line of the 8 used
RowBase:
	ld a, [wTTState]
	and 3
	cp 1
	ld hl, wBackup + $37              ; player: lines 56-63 (index = line - 1)
	ret z
	ld hl, wBackup + $27              ; enemy: lines 40-47
	ret

; hl += 2 * row
AddRow:
	ld a, [wTTY]
	add a
	add l
	ld l, a
	ret nc
	inc h
	ret

; the row's shift -> wTTR (r'), wTTQ (whole tiles), wTTDir (1: left)
RowShift:
	call RowBase
	ld a, [wTTY]
	add l
	ld l, a
	ld a, [hl]
	cpl
	inc a                             ; pixels to the right
	ld e, 0
	bit 7, a
	jr z, .pos
	cpl
	inc a
	ld e, 1
.pos
	ld c, a
	and 7
	ld b, a
	ld a, e
	and a
	ld a, b
	jr z, .rok
	ld a, 8
	sub b
.rok
	ld [wTTR], a
	ld a, c
	srl a
	srl a
	srl a
	ld [wTTQ], a
	ld a, e
	ld [wTTDir], a
	ret

; de = P's byte, bc = Q's byte -> [hl] = (P << (8 - r')) | (Q >> r'); bc, de, hl kept
RowByte:
	ld a, [wTTR]
	and a
	jr nz, .n0
	ld a, [bc]
	ld [hl], a
	ret
.n0
	cp 8
	jr nz, .mid
	ld a, [de]
	ld [hl], a
	ret
.mid
	push bc
	push de
	ld a, [de]
	ld d, a
	ld a, [bc]
	ld e, a
	ld a, [wTTR]
	ld b, a
.s1
	srl e
	dec b
	jr nz, .s1
	ld a, [wTTR]
	ld b, a
	ld a, 8
	sub b
	ld b, a
.s2
	sla d
	dec b
	jr nz, .s2
	ld a, d
	or e
	ld [hl], a
	pop de
	pop bc
	ret
