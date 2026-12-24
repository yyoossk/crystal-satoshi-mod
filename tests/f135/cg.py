import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/ng_p134.st', out=out); b.ev(shots=False); b.setflag(*range(0x23,0x2B))
k=b.ids['CeladonGym']; b.warp(k,5,17); b.wait(120); b.shot('in'); print(b.objs_of(k))
b.step('U'); b.step('U'); b.shot('in2')
b.g.close()
