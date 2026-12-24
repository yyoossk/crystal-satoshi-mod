import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/st/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/st/o_%s'%tag)
b.wait(60)
b.giveitem(0x0D, 3)
b.bank1(); b.g.poke(0xDCA5+0x20, 0x40)
b.script([0x5C,0x13,30,0x5E,0x5F],200)
for i in range(40):
    b.wait(20)
    if b.has('たたかう'): break
    b.press('A',30)
b.g.rec('/tmp/st/r_%s'%tag)
b.press('R',10); b.press('A',60); b.press('D',20); b.press('A',30)
if b.has('つかう'): b.press('A',60)
b.shot('party'); b.press('A',30)
for k in range(40):
    b.wait(40)
    if b.has('たたかう'): break
    b.press('A',4)
b.wait(30); b.shot('back')
b.g.stop()
