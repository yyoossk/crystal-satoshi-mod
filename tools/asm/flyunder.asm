; Phase 142: the Fly map's and the flying scene's Pokémon icon (the party mini icon) draws white as see-through
; (the party screen's background is white).  On the town map and over the field the eyes and other white parts
; showed the background.  As the follower does (the follow kit's Fw_Underlay), a white underlay is put behind it:
; the follower's front masks (the same pictures: enclosed see-through pixels) are loaded next to the icon tiles, and
; after the sprites are drawn each frame, every OAM entry of the icon is copied after them with the underlay tile and
; OBJ palette UPAL (made white).

DEF rSVBK             EQU $FF70
DEF hCGBPalUpdate     EQU $FFE5
DEF wOBPals1          EQU $D040     ; WRAM bank 5
DEF wOBPals2          EQU $D0C0
DEF wTempIconSpecies  EQU $D296
DEF wCurSpriteOAMAddr EQU $C3B5
DEF wShadowOAM        EQU $C400
DEF Request2bpp       EQU $0EA4
DEF FW_MASK           EQU $87
DEF UPAL              EQU 7

SECTION "flyunder", ROMX[CODEM], BANK[BANKM]

; FlyFunction_InitGFX's farcall (23:4BBD) -> here: phase 135's routine (icon + its colors), then the underlay tiles
FU_FlyInit::
	ld a, BANK_P135
	ld hl, P135_FLY
	rst $08
	ld hl, $8000 + $8C * 16          ; vTiles0 tile $8C (icon at $84)
	jr FU_Load

; TownMapMon's tail (24:60C7) -> here: phase 135's routine (the icon's palette field), then the underlay tiles
FU_MapInit::
	push bc
	ld a, BANK_P135
	ld hl, P135_MAP
	rst $08
	ld hl, $8000 + $18 * 16          ; vTiles0 tile $18 (icon at $08, the player's icon at $10)
	call FU_Load
	pop bc
	ret

FU_Load:
	ld a, [wTempIconSpecies]
	and a
	ret z
	cp 252
	ret nc
	dec a
	ld e, 0
.div
	cp 42
	jr c, .got
	sub 42
	inc e
	jr .div
.got
	push hl                          ; destination
	push de                          ; e = mask bank offset
	ld l, a
	ld h, 0
rept 7
	add hl, hl
endr
	ld d, h
	ld e, l                          ; r * 128
	add hl, hl                       ; r * 256
	add hl, de                       ; r * 384
	ld de, $4000
	add hl, de
	ld d, h
	ld e, l                          ; de = the follower's masks (front standing = frame 0)
	pop bc
	ld a, FW_MASK
	add c
	ld b, a
	pop hl
	push bc
	push de
	push hl
	ld c, 4
	call Request2bpp                 ; standing: icon frame 0
	pop hl
	ld de, 4 * 16
	add hl, de
	pop de
	ld a, e
	add 3 * 64
	ld e, a
	jr nc, .nc
	inc d
.nc
	pop bc
	ld c, 4
	jp Request2bpp                   ; walking (frame 3): icon frame 1

; _FlyMap's loop: farcall PlaySpriteAnimations -> here
FU_MapFrame::
	ld a, $23
	ld hl, PLAY_ANIMS
	rst $08
	ld de, ($08 << 8) | $10
	jr FU_Frame

; FlyFromAnim's / FlyToAnim's loops: farcall DoNextFrameForAllSprites -> here
FU_FlyFrame::
	ld a, $23
	ld hl, NEXT_FRAME
	rst $08
	ld de, ($84 << 8) | $08
FU_Frame:
	call FU_Pal
	ld a, [wCurSpriteOAMAddr]
	ld c, a                          ; the drawn entries end here
	ld b, a                          ; the copies go from here
	ld hl, wShadowOAM
.loop
	ld a, l
	cp c
	jr nc, .done
	push hl
	inc hl
	inc hl
	ld a, [hl]                       ; tile
	sub d
	cp 8
	jr nc, .next
	ld a, b
	cp 40 * 4
	jr nc, .next
	pop hl
	push hl
	push de
	ld e, b
	ld d, HIGH(wShadowOAM)
	ld a, [hli]                      ; y
	ld [de], a
	inc de
	ld a, [hli]                      ; x
	ld [de], a
	inc de
	ld a, [hli]                      ; tile
	pop bc                           ; c = tile offset (b = icon tile, not needed)
	push bc
	add c
	ld [de], a
	inc de
	ld a, [hl]                       ; attributes: flips / priority kept, VRAM bank 0, palette UPAL
	and $F0
	or UPAL
	ld [de], a
	inc de
	pop bc
	ld a, e                          ; next copy
	ld e, c
	ld d, b                          ; de = (icon tile, offset) again
	ld b, a
	ld a, [wCurSpriteOAMAddr]
	ld c, a
.next
	pop hl
	ld a, l
	add 4
	ld l, a
	jr .loop
.done
	ld a, b
	ld [wCurSpriteOAMAddr], a
	ret

; OBJ palette UPAL: all white (written again whenever something else put its own colors there)
FU_Pal:
	push de
	push bc
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ld hl, wOBPals2 + UPAL * 8 + 2
	ld a, [hli]
	and [hl]
	inc a                            ; $FF and $7F = $7F; $7F + 1 = $80
	cp $80
	jr z, .ok
	ld hl, wOBPals1 + UPAL * 8
	call .white
	ld hl, wOBPals2 + UPAL * 8
	call .white
	ld a, 1
	ldh [hCGBPalUpdate], a
.ok
	pop af
	ldh [rSVBK], a
	pop bc
	pop de
	ret
.white
	ld b, 4
.w
	ld a, $FF
	ld [hli], a
	ld a, $7F
	ld [hli], a
	dec b
	jr nz, .w
	ret
