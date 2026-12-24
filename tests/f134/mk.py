import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
def mk(src,dst):
    r = bytearray(open(src, 'rb').read())
    o = 0x25 * 0x4000 + 0x6B4E - 0x4000
    assert r[o:o + 5] == bytes([0x3E, 0x25, 0x21, 0x5F, 0x6B])
    r[o:o + 5] = bytes([0x3E, SB, 0x21, SA & 0xFF, SA >> 8]); r[SOFF] = 0x90
    open(dst, 'wb').write(r)
mk(sys.argv[1],sys.argv[2])
