"""Phase 137 part: Bill's PC "move Pokémon" (MovePKMNWithoutMail) lost track of the follower (the kit's wFwSlot $D833:
0 / 1-6 = the party slot that walks behind Satoshi, $FF = none).  The kit follows the party menu's switch
(_SwitchPartyMons -> Fw_SwapSlots) and every removal (RemoveMonFromPartyOrBox -> Fw_RemoveSlot: the removed one -> slot 1,
a later one -> one up), but not InsertPokemonIntoParty, which the PC's party -> party and box -> party moves end with:
after moving the follower it was slot 1, and after an insertion in front of it the slot pointed at its neighbour.
The two jumptable entries (38:7A35 BoxToParty, 38:7A3C PartyToParty) now farcall wrappers that keep the slot before
the move and set it again after it: party -> party, the follower itself -> its new place; another one -> one up if the
moved one came from in front of it, one down if it went in front of it (or to its place); box -> party -> one down if it
went in front of it (or to its place)."""
from lib import fo, bank_free_tail

B = 0x38
BOX_TO_PARTY, PARTY_TO_PARTY = 0x7A35, 0x7A3C
COPY_FROM_BOX, COPY_FROM_PARTY, CHECK_TRIVIAL, COPY_TO_PARTY = 0x7A68, 0x7ACE, 0x7A46, 0x7AFE
W_FW_SLOT = 0xD833
W_CUR, W_SCR = 0xCB2B, 0xCB2A                 # wBillsPC_CursorPosition / ScrollPosition
W_BCUR, W_BSCR = 0xCB30, 0xCB2F               # wBillsPC_BackupCursorPosition / BackupScrollPosition
MY_BANK = 0x8F


def _far(b, a): return bytes([0x3E, b, 0x21, a & 0xFF, a >> 8, 0xCF])
def _lda(a): return bytes([0xFA, a & 0xFF, a >> 8])
def _sta(a): return bytes([0xEA, a & 0xFF, a >> 8])
def _ldhl(a): return bytes([0x21, a & 0xFF, a >> 8])


def _tail_index():
    # pop af (the slot before) -> c = its 0-based index, or ret if nobody walks
    return bytes([0xF1, 0xFE, 0xFF, 0xC8, 0xA7, 0x28, 0x01, 0x3D, 0x4F])


def apply(rom, log):
    o1, o2 = fo(B, BOX_TO_PARTY), fo(B, PARTY_TO_PARTY)
    assert rom[o1:o1 + 7] == bytes([0xCD, 0x68, 0x7A, 0xCD, 0xFE, 0x7A, 0xC9]), rom[o1:o1 + 7].hex()
    assert rom[o2:o2 + 10] == bytes([0xCD, 0xCE, 0x7A, 0xCD, 0x46, 0x7A, 0xCD, 0xFE, 0x7A, 0xC9]), rom[o2:o2 + 10].hex()
    f = fo(MY_BANK, 0x4000) + 0
    s = bank_free_tail(rom, MY_BANK)[0] + 1
    base = 0x4000 + s % 0x4000

    # ---- party -> party
    p = bytearray()
    p += _lda(W_FW_SLOT) + bytes([0xF5])                                   # push the slot before
    p += _far(B, COPY_FROM_PARTY) + _far(B, CHECK_TRIVIAL) + _far(B, COPY_TO_PARTY)
    p += _tail_index()                                                     # c = follower's index before
    p += _lda(W_BCUR) + _ldhl(W_BSCR) + bytes([0x86, 0x47])                # b = from
    p += _lda(W_CUR) + _ldhl(W_SCR) + bytes([0x86, 0x5F])                  # e = to
    p += bytes([0x79, 0xB8, 0x20, 0x03, 0x7B, 0x18, 0x09])                 # follower moved: a = to -> .set
    p += bytes([0x38, 0x01, 0x3D])                                         # from in front of it: one up
    p += bytes([0xBB, 0x38, 0x01, 0x3C])                                   # to at / in front of it: one down
    p += bytes([0x3C]) + _sta(W_FW_SLOT) + bytes([0xC9])                   # .set: 1-based
    # fix the .set jump: "jr .set" lands on the final inc a
    i_jr = p.index(bytes([0x7B, 0x18, 0x09])) + 2
    p[i_jr] = (len(p) - 5) - (i_jr + 1)
    p2p = base

    # ---- box -> party
    q = bytearray()
    q += _lda(W_FW_SLOT) + bytes([0xF5])
    q += _far(B, COPY_FROM_BOX) + _far(B, COPY_TO_PARTY)
    q += _tail_index()
    q += _lda(W_CUR) + _ldhl(W_SCR) + bytes([0x86, 0x5F])                  # e = to
    q += bytes([0x79, 0xBB, 0x38, 0x01, 0x3C])                             # to at / in front of it: one down
    q += bytes([0x3C]) + _sta(W_FW_SLOT) + bytes([0xC9])
    b2p = base + len(p)
    code = bytes(p) + bytes(q)
    assert s + len(code) <= fo(MY_BANK, 0x8000) - 1 if False else len(code) < bank_free_tail(rom, MY_BANK)[1]
    rom[s:s + len(code)] = code
    rom[o1:o1 + 7] = _far(MY_BANK, b2p) + bytes([0xC9])
    rom[o2:o2 + 10] = _far(MY_BANK, p2p) + bytes([0xC9, 0x00, 0x00, 0x00])
    log.append("Bill's PC move: the follower's slot kept (party->party %02X:%04X, box->party %02X:%04X)" % (MY_BANK, p2p, MY_BANK, b2p))
