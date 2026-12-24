import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]; st=sys.argv[3]
make_test_rom(rom)
b=Bot(state=st, out='/tmp/m9/'+tag); b.fs=[]
b.bank1(); b.g.poke(0xD84B,255)
print('flags', b.peek(0xDA19,2))
H.warp_to(b,'VictoryRoadGate',10,3); b.wait(60); print('at',b.where(),flush=True)
for i in range(12):
    b.step('U'); b.wait(30); w=b.where(); print(i,w,flush=True)
    if i>3: b.shot('u%d'%i)
