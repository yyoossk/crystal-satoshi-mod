"""Phase 138 part: healing at a Pokémon Center (the nurse's script of phase 130, 8E).
 1. With 「かいふく アニメ」 みる the following Pokémon (kit's follow, bank 99) stayed out while the party was healed.
    Now it goes back into its ball before the healing machine and comes out again after the talk: the script sets
    wOptions2 ($CFC5) bit 7 for the while, and Fw_Desired (99:4412, call Fw_Index) goes through a hook that says
    "not following" while the bit is set.  Fw_Update does not run during scripts, so the script calls it itself
    (callasm upd, pause 1, again while the kit's ball animation runs) to put it away; the bit is cleared after the
    talk and the follower comes back out of its ball at the first step (as after fainting).
 2. With みない the party was healed without any sound: now SFX_FULL_HEAL is played (and waited for).
 2F:40FD (farjump 8E:<phase 130's script>) -> the new script below."""
from lib import fo, bank_free_tail

STD = 0x2F
BANK = 0x8E
FW_BANK = 0x99
FW_DESIRED = 0x4412           # call Fw_Index (cd 00 40)
OPTIONS2, HIDE_BIT = 0xCFC5, 7
SFX_FULL_HEAL = 0x05
FW_UPDATE = 0x4592
W_FW_BALL = 0xDFBB          # WRAM bank 2
SCRIPT_VAR = 0xC2DD


def w16(v): return bytes([v & 0xFF, v >> 8])


def put(rom, bank, data, margin=2):
    o = bank_free_tail(rom, bank)[0] + margin
    assert o + len(data) <= (bank + 1) * 0x4000
    rom[o:o + len(data)] = data
    return 0x4000 + o - bank * 0x4000


def apply(rom, log):
    j = fo(STD, 0x40FD)
    assert rom[j] == 0x04 and rom[j + 1] == BANK, rom[j:j + 4].hex()
    old = rom[j + 2] | rom[j + 3] << 8
    s = fo(BANK, old)
    # phase 130: callasm get_var / iftrue .fast / turnobject LAST_TALKED, LEFT / pause 10 / special HealParty /
    # playmusic 0 / setval 0 / special HealMachineAnim / pause 30 / special $3D / turnobject LAST_TALKED, DOWN /
    # pause 10 / farjump 2F:4117
    assert rom[s] == 0x0E and rom[s + 1] == BANK and rom[s + 4] == 0x09, rom[s:s + 8].hex()
    get_var = rom[s + 2] | rom[s + 3] << 8
    anim = bytes(rom[s + 7:s + 7 + 30])
    assert anim[:3] == bytes([0x75, 0xFE, 0x02]) and anim[-4:] == bytes([0x04, STD, 0x17, 0x41]), anim.hex()
    body = anim[:-4]                                    # .. pause 10 (before the farjump)
    i_turn = body.rfind(bytes([0x75, 0xFE, 0x00]))
    assert i_turn > 0

    # the hide bit
    # upd: farcall Fw_Update (it does not run during scripts), wScriptVar = 1 while the ball animation runs
    upd = put(rom, BANK, bytes([0x3E, FW_BANK, 0x21]) + w16(FW_UPDATE) + bytes([0xCF,      # ld a, $99 / ld hl, Fw_Update / rst FarCall
                                0xF0, 0x70, 0x47, 0x3E, 0x02, 0xE0, 0x70,                    # ldh a,[rSVBK] / ld b,a / ld a,2 / ldh [rSVBK],a
                                0xFA]) + w16(W_FW_BALL) + bytes([0x4F, 0x78, 0xE0, 0x70,     # ld a,[wFwBall] / ld c,a / ld a,b / ldh [rSVBK],a
                                0x79, 0x3D, 0xFE, 0x02, 0x9F, 0xE6, 0x01,                    # ld a,c / dec a / cp 2 / sbc a / and 1
                                0xEA]) + w16(SCRIPT_VAR) + bytes([0xC9]))
    hide_on = put(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0xC6 | HIDE_BIT << 3,         # set 7,[hl]
                                                                    0xC3]) + w16(upd))                  # jp upd
    hide_off = put(rom, BANK, bytes([0x21]) + w16(OPTIONS2) + bytes([0xCB, 0x86 | HIDE_BIT << 3, 0xC9]))  # res 7,[hl]

    # Fw_Desired's hook (bank 99)
    f = fo(FW_BANK, FW_DESIRED)
    assert rom[f:f + 5] == bytes([0xCD, 0x00, 0x40, 0x38, 0x16]), rom[f:f + 5].hex()
    hook = put(rom, FW_BANK, bytes([0xFA]) + w16(OPTIONS2) + bytes([0xCB, 0x47 | HIDE_BIT << 3, 0x28, 0x02, 0x37, 0xC9,
                                                                    0xC3, 0x00, 0x40]))
    rom[f + 1:f + 3] = w16(hook)

    # the new script
    o = bank_free_tail(rom, BANK)[0] + 2
    base = 0x4000 + o - BANK * 0x4000
    def build(fast):
        return (bytes([0x0E, BANK]) + w16(get_var) + bytes([0x09]) + w16(fast) +
                bytes([0x0E, BANK]) + w16(hide_on) +              # into the ball:
                bytes([0x8A, 0x01, 0x0E, BANK]) + w16(upd) +      #  .loop: pause 1 / callasm upd
                bytes([0x09]) + w16(base + 11) +                  #  iftrue .loop
                body[:i_turn] +                                   # turn left .. special $3D
                bytes([0x0E, BANK]) + w16(hide_off) +             # out again after the talk
                body[i_turn:] + bytes([0x04, STD, 0x17, 0x41]))
    n = len(build(0))
    fast = base + n
    scr = build(fast) + (bytes([0x0F, 0x1B, 0x00,                 # .fast: special HealParty
                                0x84]) + w16(SFX_FULL_HEAL) +     # playsound SFX_FULL_HEAL
                         bytes([0x85, 0x04, STD, 0x17, 0x41]))    # waitsfx / farjump 2F:4117
    assert o + len(scr) <= (BANK + 1) * 0x4000
    rom[o:o + len(scr)] = scr
    rom[j + 2:j + 4] = w16(base)
    log.append('Pokémon Center heal: follower into its ball while the machine runs ($CFC5 bit 7, Fw_Desired hook 99:%04X), '
               'SFX_FULL_HEAL with no animation (script 8E:%04X)' % (hook, base))
