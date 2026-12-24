import sys, numpy as np; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.giveitem(0x38); b.wait(30)
H.warp_to(b,'Route12',10,63); b.wait(60); print('at',b.where(),flush=True)
b.step('U'); b.wait(20)
b.g.press('A',4,40); b.shot('a1')
for i in range(8):
    b.wait(30); print(i, 'music', b.peek(0xC101,2), flush=True); b.shot('m%d'%i)
for i in range(6): b.g.press('A',4,40); b.shot('p%d'%i); print('p',i,'music',b.peek(0xC101,2),'battle',b.in_battle(),flush=True)
