import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; m=eval(sys.argv[2]); x=int(sys.argv[3]); y=int(sys.argv[4]); r0,r1,c0,c1=map(int,sys.argv[5:9])
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/vr'); b.fs=[]
H.warp_to(b,m,x,y); b.wait(90); print(b.where()); b.shot('v')
scy,scx=b.peek(0xFF42,2); lc=b.peek(0xFF40)[0]; base=0x9C00 if lc&8 else 0x9800
tm=b.g.vpeek(0,base,1024); at=b.g.vpeek(1,base,1024)
for ry in range(r0,r1):
    print(ry, ' '.join('%02x/%x%s'%(tm[((scy//8+ry)%32)*32+(scx//8+rx)%32], at[((scy//8+ry)%32)*32+(scx//8+rx)%32]&7, 'b' if at[((scy//8+ry)%32)*32+(scx//8+rx)%32]&8 else ' ') for rx in range(c0,c1)))
print(b.g.pals()[:200])
b.bank1(); print('tileset', b.peek(0xD199 if False else 0xDC7B,3))
