import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.bank1(); b.g.poke(0xD84B,255)
b.setev(0xAF0); b.bank1(); print('DA5F before', b.peek(0xDA5F,1), 'DA5C', b.peek(0xDA5C,1))
H.warp_to(b,'Route23',7,138); b.wait(60); b.step('L'); b.wait(30); b.step('L'); b.wait(30)
b.bank1(); print('at',b.where(),'DA5F', b.peek(0xDA5F,1), 'DA5C', b.peek(0xDA5C,1),flush=True)
for i in range(3): b.step('U'); b.wait(40)
b.shot('guard'); print('at',b.where())
