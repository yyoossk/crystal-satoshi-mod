import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]; cx,cy=int(sys.argv[3]),int(sys.argv[4])
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/'+tag); b.fs=[]
GC=(21,19)
b.warp(GC,cx,cy+1); b.wait(60); print('at',b.where())
b.script([0x1F,0x36,1, 0x7E,0,0],60)
b.face('U'); b.wait(120)
def prof(nm):
    d=np.fromfile(nm+'.pcm',dtype=np.int16).astype(float).reshape(-1,2)[:,0]
    return [int(np.abs(d[i*800:(i+1)*800]).mean()) for i in range(len(d)//800)]
for t in range(3):
    nm='/tmp/p138/%s_%d'%(tag,t)
    b.g.rec(nm); b.wait(20); b.g.press('A',4,90); b.shot('t%d'%t)
    for i in range(4): b.g.press('A',4,40)
    b.wait(60); b.g.stop()
    p=prof(nm); print(t,'loud chunks (60/s):',[i for i,v in enumerate(p) if v>200])
b.g.close()
