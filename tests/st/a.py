# python3 a.py ROM TAG  -- wild battle, statuses set, throw a ball from the PACK, shots every few frames
import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/st/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/st/o_%s'%tag)
b.wait(60); b.clear_text() if hasattr(b,'clear_text') else None
b.giveitem(0x05, 20); b.giveitem(0x01, 2)
b.bank1(); print('party', b.peek(0xDC9D,7))
b.g.poke(0xDCA5+0x20, 0x40)   # party 1: paralysis
sp=int(os.environ.get('SP','13'),16); lv=int(os.environ.get('LV','30'))
b.script([0x5C,sp,lv,0x5E,0x5F],200)
print('battle', b.in_battle())
for i in range(40):
    b.wait(20)
    if b.has('たたかう'): break
    b.press('A',30)
b.shot('menu')
b.bank1(); print('enemy', b.peek(0xD237,16))
es = int(os.environ.get('ES','0'),16)
if es: b.g.poke(0xD237+14, es)
if es:
    b.press('D',10); b.press('A',90); b.press('B',90)
    for i in range(20):
        b.wait(20)
        if b.has('たたかう'): break
    b.press('U',10); b.shot('pre')
b.g.rec('/tmp/st/r_%s'%tag)
b.press('R',10); b.press('A',60)
b.press('R',30)
ball = int(os.environ.get('BALL','0'))
for k in range(ball): b.press('D',20)
b.shot('ball'); b.press('A',30); b.shot('sub')
if b.has('つかう'): b.press('A',10)
for k in range(40):
    b.wait(40)
    if b.has('たたかう'): break
    b.press('A',4) if b.textbox() and not b.has('たたかう') else None
b.wait(30); b.shot('back')
b.g.stop()
