import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]; m=sys.argv[3]; x=int(sys.argv[4]); y=int(sys.argv[5]); seq=sys.argv[6]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/'+tag); b.fs=[]
H.warp_to(b,m,x,y); b.wait(60); print(b.where()); b.shot('0')
for i,d in enumerate(seq):
    b.step(d); b.wait(10); print(d,b.where()); b.shot('%02d%s'%(i+1,d))
