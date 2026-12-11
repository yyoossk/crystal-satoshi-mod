; Phase 141: the move box of the battle menu (the kit's MovePower_Draw, 96:6200)
;  * the power line: Sonic Boom / Dragon Rage keep their damage (20 / 40) in the power byte -> "ー" as for the other fixed-damage moves
;  * the effectiveness: also for the damaging moves whose power byte is 1 (Magnitude, Present, Return, Frustration, Flail, Reversal,
;    Hidden Power - with the type from the battle Pokémon's DVs, and that type's name); fixed-damage / OHKO moves only "×0" when the foe is immune;
;    Counter / Mirror Coat / Bide nothing
; defs: CODE (address in bank BANKM), BANKM  (MV_Power is a 15-byte stub put in bank $96 by p141_moves.py)
DEF wMoveEffect  EQU $c610
DEF wMovePower   EQU $c611
DEF wMoveType    EQU $c612
DEF wBattleMonDVs EQU $c628
DEF wEnemyMonType1 EQU $d255
DEF wEnemyMonType2 EQU $d256
DEF TypeMatchups EQU $4bb1      ; bank $0d
DEF GetFarByte   EQU $3019
DEF PlaceString  EQU $1057
DEF Predef       EQU $2d55
DEF PREDEF_PRINTTYPE EQU $2b   ; the one after PrintMoveType ($2a)
DEF EFF_COORD    EQU $c4a0 + 14 * 20 + 15

SECTION "movefx", ROMX[CODE], BANK[BANKM]
MV_Eff::
	ld a, [wMoveEffect]
	ld hl, .NoneList
	call .InList
	ret c
	ld hl, .ImmuneList
	call .InList
	ld a, 2
	jr c, .mode
	ld a, [wMovePower]
	cp 2
	ld a, 1
	jr nc, .mode
	ld a, [wMoveEffect]
	ld hl, .VarList
	call .InList
	ret nc                  ; a status move
	ld a, 1
.mode
	push af                 ; the mode (1 = all, 2 = only ×0)
	ld a, [wMoveType]
	ld d, a
	ld a, [wMoveEffect]
	cp $87                  ; EFFECT_HIDDEN_POWER: the type from the DVs
	jr nz, .gottype
	ld a, [wBattleMonDVs]
	ld b, a
	and %0011
	ld c, a
	ld a, b
	and %0011 << 4
	swap a
	add a
	add a
	or c
	inc a
	cp 6                    ; BIRD
	jr c, .hpd
	inc a
	cp 10                   ; UNUSED_TYPES
	jr c, .hpd
	add 10                  ; UNUSED_TYPES_END - UNUSED_TYPES
.hpd
	ld d, a
	; the type's name too (the kit printed the move data's type, ノーマル): clear 13/14 rows x 10-14, predef PrintType
	push de
	ld hl, $c4a0 + 13 * 20 + 10
	ld a, $7f
	ld [hli], a
	ld [hli], a
	ld [hli], a
	ld [hli], a
	ld hl, $c4a0 + 14 * 20 + 10
	ld [hli], a
	ld [hli], a
	ld [hli], a
	ld [hli], a
	ld [hli], a
	ld b, d
	ld hl, $c4a0 + 14 * 20 + 10
	ld a, PREDEF_PRINTTYPE
	call Predef
	pop de
.gottype
	ld a, [wEnemyMonType1]
	ld b, a
	ld a, [wEnemyMonType2]
	ld c, a
	ld e, 4
	ld hl, TypeMatchups
.mloop
	call .Far
	cp $ff
	jr z, .mdone
	cp $fe
	jr z, .mloop
	cp d
	jr nz, .skip2
	call .Far
	cp b
	jr z, .match
	cp c
	jr z, .match
	inc hl
	jr .mloop
.skip2
	inc hl
	inc hl
	jr .mloop
.match
	call .Far
	and a
	jr nz, .not0
	ld e, a
	jr .mloop
.not0
	cp 10
	jr nc, .double
	srl e
	jr .mloop
.double
	sla e
	jr .mloop
.mdone
	pop af
	cp 2
	jr nz, .show
	ld a, e
	and a
	ret nz                  ; fixed damage: only "×0"
.show
	ld hl, .Eff0
	ld a, e
	and a
	jr z, .put
	ld hl, .Eff14
	dec a
	jr z, .put
	ld hl, .Eff12
	dec a
	jr z, .put
	ld hl, .Eff1
	cp 4 - 2
	jr z, .put
	ld hl, .Eff2
	cp 8 - 2
	jr z, .put
	ld hl, .Eff4
.put
	ld d, h
	ld e, l
	ld hl, EFF_COORD
	jp PlaceString

.Far
	ld a, $0d
	call GetFarByte
	inc hl
	ret

.InList                         ; carry if a is in the $ff-ended list at hl
	ld b, a
.il
	ld a, [hli]
	cp $ff
	jr z, .no
	cp b
	jr nz, .il
	scf
	ret
.no
	and a
	ld a, b
	ret

.NoneList   db $59, $90, $1a, $ff                 ; COUNTER, MIRROR_COAT, BIDE
.ImmuneList db $29, $57, $58, $28, $26, $ff       ; STATIC_DAMAGE, LEVEL_DAMAGE, PSYWAVE, SUPER_FANG, OHKO
.VarList    db $7e, $7a, $79, $7b, $63, $87, $ff  ; MAGNITUDE, PRESENT, RETURN, FRUSTRATION, REVERSAL, HIDDEN_POWER

.Eff0  db $f1, $f6, $50
.Eff14 db $f1, $f7, $f3, $fa, $50
.Eff12 db $f1, $f7, $f3, $f8, $50
.Eff1  db $f1, $f7, $50
.Eff2  db $f1, $f8, $50
.Eff4  db $f1, $fa, $50
