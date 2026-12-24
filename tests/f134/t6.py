import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12f', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.givepoke(4,50); b.giveitem(0x38,1)
print(hon.warp_to(b,(18,2),10,64))
b.wait(60); b.step('U'); b.wait(30)
b.face('U'); b.press('A',30)
for i in range(60):
    if b.has('おそってきた'): break
    b.wait(20)
b.shot('x')
b.press('A',4)
for i in range(40): b.wait(8); b.shot('y')
b.press('A',4)
for i in range(30): b.wait(6); b.shot('z')
b.press('A',4)
for i in range(60): b.wait(6); b.shot('w')
b.g.save_state('/tmp/f134/inb.st'); print(b.in_battle())
