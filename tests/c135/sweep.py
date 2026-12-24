import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; m=sys.argv[2]; x=int(sys.argv[3]); y=int(sys.argv[4]); d=sys.argv[5]; n=int(sys.argv[6])
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/sw'); b.fs=[]
H.warp_to(b,m,x,y); b.wait(60)
def roofcount():
    scy,scx=b.peek(0xFF42,2); lcdc=b.peek(0xFF40)[0]
    base=0x9C00 if lcdc&8 else 0x9800
    at=b.g.vpeek(1,base,1024)
    c=0
    for ry in range(18):
        for rx in range(20):
            i=((scy//8+ry)%32)*32+(scx//8+rx)%32
            if at[i]&7==6 and not at[i]&8: c+=1
    return c
out=[]
for i in range(n):
    out.append((b.where(), roofcount()))
    b.PRE=None; b.step(d); b.wait(6)
for o in out: print(o)
