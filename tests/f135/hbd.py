import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/hbd'); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40)
scx=b.peek(0xFF43)[0]; scy=b.peek(0xFF42)[0]; lcdc=b.peek(0xFF40)[0]
base=0x9C00 if lcdc&8 else 0x9800
for row in range(6,11):
    ty=((scy//8)+row)%32; tl=[];at=[]
    for col in range(3,9):
        a=base+ty*32+((scx//8)+col)%32
        tl.append(b.g.vpeek(0,a,1)[0]); at.append(b.g.vpeek(1,a,1)[0])
    print(row,' '.join('%02x'%v for v in tl),'|',' '.join('%02x'%v for v in at))
b.shot('d')
