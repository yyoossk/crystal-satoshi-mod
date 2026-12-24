import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/tl'); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40)
lcdc=b.peek(0xFF40)[0]
for t in (0x24,0x25,0x34,0x35):
    base=0x9000+((t^0x80)-0x80)*16 if not (lcdc&0x10) else 0x8000+t*16
    d=b.g.vpeek(0,base,16)
    print(hex(t))
    for y in range(8):
        lo,hi=d[2*y],d[2*y+1]
        print(''.join(str(((lo>>(7-x))&1)|(((hi>>(7-x))&1)<<1)) for x in range(8)))
print(b.g.pals())
