import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.setev(0x953)
H.warp_to(b,(26,109),4,3); b.wait(60); print('at',b.where(),flush=True)
b.g.press('U',2,20)
for i in range(4): b.g.press('A',4,60); b.shot('a%d'%i)
