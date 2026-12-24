import sys, os; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fw9/'+tag); b.fs=[]
b.warp((23,9),3,6); b.wait(200); b.goto(3,3); b.wait(60)
b.g.poke(0xCFC5,b.peek(0xCFC5)[0]&0x77)
b.face('U')
b.g.rec('/tmp/fw9/%s_r'%tag)
b.press('A',40)
for i in range(24):
    if b.textbox(): b.press('A',40)
    else: b.wait(20)
b.wait(30); b.step('L'); b.wait(60)
b.g.stop(); print('done', b.where())
