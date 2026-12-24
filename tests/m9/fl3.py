import sys, numpy as np; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.giveitem(0x38); b.wait(30)
H.warp_to(b,'Route12',10,63); b.wait(60); print('at',b.where(),flush=True)
b.step('U'); b.wait(20)
b.g.rec('/tmp/m9/%s_a'%tag)
b.g.press('A',4,60); b.shot('t1')
for i in range(4): b.wait(60); b.shot('w%d'%i); print(i, b.g.pc(), [b.peek(0xC101+50*k,4) for k in range(8)], flush=True)
b.g.stop()
d=np.fromfile('/tmp/m9/%s_a.pcm'%tag,np.int16).reshape(-1,2)
seg=np.abs(d[:,0].astype(int)); w=800
e=[int(seg[i:i+w].mean()) for i in range(0,len(seg),w)]
print('energy',e)
