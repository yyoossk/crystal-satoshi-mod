import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; m=eval(sys.argv[2]); x=int(sys.argv[3]); y=int(sys.argv[4])
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/vr'); b.fs=[]
H.warp_to(b,m,x,y); b.wait(90)
import pickle
t0=bytes(b.g.vpeek(0,0x8800,0x1000)); t1=bytes(b.g.vpeek(1,0x8800,0x1000))
pickle.dump((t0,t1),open('/tmp/c135/tiles_%s.pkl'%sys.argv[5],'wb'))
