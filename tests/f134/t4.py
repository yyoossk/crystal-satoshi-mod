import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12d', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.givepoke(4,20)
print(hon.warp_to(b,(18,2),10,59))
b.wait(60); b.shot('at'); b.step('D'); b.step('D'); b.wait(30); b.shot('st'); print(b.where())
b.face('D'); b.press('A',30)
for i in range(8): b.wait(20); b.shot('t')
for i in range(4): b.press('A',40); b.shot('a')
