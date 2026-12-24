import sys, numpy as np; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.script([0x7E,0,0],60)
b.g.rec('/tmp/m9/%s_a'%tag)
b.script([0x7E,0x40,0x00,0x8A,240],300)
b.g.stop()
d=np.fromfile('/tmp/m9/%s_a.pcm'%tag,np.int16).reshape(-1,2)
seg=np.abs(d[:,0].astype(int)); w=4800
print('energy',[int(seg[i:i+w].mean()) for i in range(0,len(seg),w)])
