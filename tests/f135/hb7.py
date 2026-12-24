import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/'+tag); b.fs=[]
if len(sys.argv)>3: b.bank1(); b.g.poke(0xD4B6 if False else 0xFF00,0)
print(hon.warp_to(b,(26,125),1,4)); b.wait(40); b.face('L'); b.wait(10)
b.shot('in'); print(b.g.pals().split(' OB:')[0][3:])
b.press('A',30); b.wait(30); b.shot('talk'); b.press('A',40); b.press('A',40); b.wait(30); b.press('A',40); b.wait(30); b.shot('after')
