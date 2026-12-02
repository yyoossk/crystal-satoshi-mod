"""第133弾: レベルアップの能力値の箱が閉じるとき、「まひ」などの色つき状態が箱の文字（とくぼう）と重なる

原因: 箱を閉じる処理（96:7FAF BoxPost）は $3080 で画面の文字配置を戻したあと、すぐに状態の色の欄
  （VRAM バンク1 のタイル $7C-$7E）をじかに VRAM に書いていた。画面の文字配置そのものは VBlank ごとに
  3分の1ずつしか送られないので、3〜4コマのあいだ、箱の文字の中に「まひ」だけが先に出ていた。
直し: 0F:708C の呼び先を新しい処理に変える。
  1) 画面を戻す（$0a76, $3080）、状態の欄の色を決める（LayoutEnemy / LayoutPlayer）
  2) 1〜8行目で VRAM バンク1 を使うマス（色つき状態）だけ、文字配置を空白 $7F にしておく
  3) WaitBGMap（$31C2: 4コマ）で画面全体を送り終える → 箱は消え、状態の欄は空白
  4) 自動転送を止めて（hBGMapMode=0）文字配置を戻し直し（$308B）、状態の欄をタイル＋色ごと VRAM へ
     （CopyEnemy / CopyPlayer）、自動転送を戻す
  → 箱の文字と状態が同じコマに出ることがない。バンク0 のタイル $7C（枠の絵）が一瞬出ることもない。
"""
from lib import *

CODE_BANK = 0x8F
LAYOUT_ENEMY, LAYOUT_PLAYER = 0x7F37, 0x7F6E
COPY_ENEMY, COPY_PLAYER = 0x7E72, 0x7E68


def _fc(addr):          # farcall 96:addr
    return [0x3E, 0x96, 0x21, addr & 0xFF, addr >> 8, 0xCF]


def apply(rom, log):
    fo = lambda b, a: b * 0x4000 + a - 0x4000
    # 0F:708C farcall 96:7FAF (BoxPost) / BoxPost の中身を確かめる
    o = fo(0x0F, 0x708C)
    assert rom[o:o + 6] == bytes.fromhex('3e9621af7fcf'), rom[o:o + 6].hex()
    p = fo(0x96, 0x7FAF)
    assert rom[p:p + 18] == bytes.fromhex('cd760acd8030cd377fcd6e7fcd727ec3687e'), rom[p:p + 18].hex()

    code = [0xCD, 0x76, 0x0A, 0xCD, 0x80, 0x30]
    code += _fc(LAYOUT_ENEMY) + _fc(LAYOUT_PLAYER)
    # 1..8 行目: 色つき状態（属性 bit3 = VRAM バンク1）のマスを空白に
    code += [0x21, 0xB4, 0xC4,          # ld hl, $C4B4 (wTilemap 1行目)
             0x11, 0xE1, 0xCD,          # ld de, $CDE1 (wAttrmap 1行目)
             0x0E, 160,                 # ld c, 160
             0x1A,                      # .l ld a,[de]
             0xCB, 0x5F,                # bit 3,a
             0x28, 0x02,                # jr z,.n
             0x36, 0x7F,                # ld [hl],$7F
             0x23, 0x13, 0x0D,          # .n inc hl / inc de / dec c
             0x20, 0xF4]                # jr nz,.l
    code += [0xCD, 0xC2, 0x31]          # call WaitBGMap
    code += [0xAF, 0xE0, 0xD4,          # hBGMapMode = 0
             0xCD, 0x8B, 0x30]          # 文字配置を戻し直す
    code += _fc(COPY_ENEMY) + _fc(COPY_PLAYER)
    code += [0x3E, 0x01, 0xE0, 0xD4, 0xC9]
    s, n = bank_free_tail(rom, CODE_BANK)
    s += 16
    assert n > len(code) + 32
    rom[s:s + len(code)] = bytes(code)
    addr = 0x4000 + s - CODE_BANK * 0x4000
    rom[o:o + 6] = bytes([0x3E, CODE_BANK, 0x21, addr & 0xFF, addr >> 8, 0xCF])
    log.append('lvbox: 0F:708C -> %02X:%04X (%d bytes)' % (CODE_BANK, addr, len(code)))
