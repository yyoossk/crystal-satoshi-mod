import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
def mk(src, dst):
    r = bytearray(open(src, 'rb').read())
    o = 0x25 * 0x4000 + 0x6B4E - 0x4000
    assert r[o:o + 5] == bytes([0x3E, 0x25, 0x21, 0x5F, 0x6B])
    r[o:o + 5] = bytes([0x3E, bot.SB, 0x21, bot.SA & 0xFF, bot.SA >> 8]); r[bot.SOFF] = 0x90
    open(dst, 'wb').write(r); return dst
