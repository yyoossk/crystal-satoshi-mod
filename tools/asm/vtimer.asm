; Phase 133: battle effects that change SCY / SCX per line (hLCDCPointer: Splash's bounce, Withdraw, Dig, Tackle ...)
; showed a line at a picture's border with the last line's value for a frame now and then.  The LCD interrupt that
; writes the next line's value in the h-blank (00:0552) was held back past the start of that line, nearly always by
; the timer interrupt (00:0050 -> 00:3E20), which only does mobile-adapter work and nothing else while hFFE9 = 0.
; While such an effect runs in a battle animation (hLCDCPointer != 0) and the mobile adapter is not in use, the timer
; is stopped (rTAC bit 2: rIE cannot be used, the battle VBlank handler sets it to $0F every frame); it is started
; again when the effect is over.  Called every animation frame
; around phase 132's VY_Hook (33:417E farcall).

DEF rSVBK        EQU $FF70
DEF rTAC         EQU $FF07
DEF hLCDCPointer EQU $FFC6
DEF hMobile      EQU $FFE9
DEF wVTOff       EQU $D29D          ; WRAM bank 5 (vslide's padding): 1 = this code stopped the timer

SECTION "vtimer", ROMX[CODEM], BANK[BANKM]

VT_Hook::
	call VT_Check
	call VY_HOOK
VT_Check:
	push af
	push hl
	ldh a, [rSVBK]
	push af
	ld a, 5
	ldh [rSVBK], a
	ld hl, wVTOff
	ldh a, [hLCDCPointer]
	and a
	jr z, .off
	ldh a, [hMobile]
	and a
	jr nz, .done
	ldh a, [rTAC]
	bit 2, a
	jr z, .done
	res 2, a
	ldh [rTAC], a
	ld [hl], 1
	jr .done
.off
	ld a, [hl]
	and a
	jr z, .done
	ld [hl], 0
	ldh a, [rTAC]
	set 2, a
	ldh [rTAC], a
.done
	pop af
	ldh [rSVBK], a
	pop hl
	pop af
	ret
