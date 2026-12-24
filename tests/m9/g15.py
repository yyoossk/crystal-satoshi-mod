import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
H.warp_to(b,(26,109),1,4); b.wait(60); print('at',b.where(),flush=True)
b.step('U'); b.wait(20); print('at',b.where(),flush=True)
b.g.press('U',2,20)
for i in range(5): b.g.press('A',4,50); b.shot('b%d'%i)
b.wait(60)
# aide: count ok? talk
b.step('R'); b.step('R'); b.step('R'); b.wait(20); print('at',b.where())
b.g.press('U',2,20)
for i in range(8): b.g.press('A',4,50); b.shot('a%d'%i)
