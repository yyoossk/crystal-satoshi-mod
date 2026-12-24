import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12b', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.giveitem(0x38,1)
print(hon.warp_to(b,(18,2),10,63))
b.wait(60); b.shot('at')
b.face('U'); b.press('A',30)
for i in range(40): b.wait(20); b.shot('t')
for i in range(10): b.press('A',40); b.shot('a')
b.g.save_state('/tmp/f134/r12b.st')
