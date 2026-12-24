import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
if len(sys.argv)>3: b.setev(0xAF0)
H.warp_to(b,(26,18),4,13); b.wait(60); print('at',b.where(),flush=True)
b.bank1(); print('DA5F',b.peek(0xDA5F,1),'DA5C',b.peek(0xDA5C,1))
b.g.press('U',2,20)
for i in range(3): b.g.press('A',4,60); b.shot('h%d'%i)
b.bank1(); print('after DA5F',b.peek(0xDA5F,1),'DA5C',b.peek(0xDA5C,1))
