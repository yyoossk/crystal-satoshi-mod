import sys, numpy as np; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.script([0x7E,0,0],60)
b.g.cmd('watch ff1a 5'); b.g.cmd('wmark start')
b.script([0x84,0x26,0x00,0x85],700)
b.g.cmd('wflush'); b.g.sync()
