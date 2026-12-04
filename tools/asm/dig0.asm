; Phase 134: line 0 in the SCY effects on the enemy's picture (Dig, Withdraw, Splash's bounce ... range from line 0).
; The LCD handler writes table[LY] in the h-blank of line LY, so entry n is seen from line n + 1; line 0 gets what is
; written in the VBlank: VBlank_CutsceneCGB sets rSCY = hSCY, but then requests the LCD interrupt itself (rIF) and
; enables it, so the handler runs at once with LY = 144-153 and writes table[144-153] (after the 144-byte table:
; padding and wMagnetTrain, 0).  A picture that reaches the top line (Nidoking's horn) left that line behind while it
; sank.  While such an effect runs, entries 144-153 of the live table (wLYOverrides + $90, not touched by the
; table copy) are given entry 0 of the frame's table (wLYOverridesBackup, sent at the same VBlank); they are set back
; to 0 when it is over (wMagnetTrain is set up anew by the Magnet Train scene).  hSCY is given the same value too
; (and 0 after; the animation's end zeroes it as well), for a frame whose VBlank does not request the interrupt.
; Called every animation frame before phase 133's VT_Hook (33:417E farcall).

DEF rSVBK        EQU $FF70
DEF hLCDCPointer EQU $FFC6
DEF hSCY         EQU $FFD0
DEF hLYOverStart EQU $FFC7
DEF wVBLines     EQU $D190          ; wLYOverrides + 144 (WRAM bank 5)
DEF wBackup      EQU $D200          ; wLYOverridesBackup (WRAM bank 5)
DEF wDZOn        EQU $D29E          ; WRAM bank 5 (vslide's padding): 1 = entries 144-153 are set by this code

SECTION "dig0", ROMX[CODEM], BANK[BANKM]

DZ_Hook::
	push af
	push bc
	push hl
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ldh a, [hLCDCPointer]
	cp $42                          ; LOW(rSCY)
	jr nz, .off
	ldh a, [hLYOverStart]
	and a
	jr nz, .off
	ld a, 1
	ld [wDZOn], a
	ld a, [wBackup]
	ldh [hSCY], a                   ; for a VBlank that does not request the LCD interrupt
	jr .fill
.off
	ld a, [wDZOn]
	and a
	jr z, .done
	xor a
	ld [wDZOn], a
	ldh [hSCY], a
.fill
	ld hl, wVBLines
	ld b, 10
.loop
	ld [hli], a
	dec b
	jr nz, .loop
.done
	pop af
	ldh [rSVBK], a
	pop hl
	pop bc
	pop af
	jp VT_HOOK
