import sys, numpy as np; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.giveitem(0x38); b.wait(30)
H.warp_to(b,'Route12',10,63); b.wait(60); print('at',b.where(),flush=True)
b.step('U'); b.wait(20)
import os; os.environ['x']='1'; b.g.cmd('watch ff1a 5'); b.g.cmd('wmark start')
b.g.press('A',4,60); b.shot('t1')
b.wait(120); b.g.cmd('wflush'); b.g.sync()
