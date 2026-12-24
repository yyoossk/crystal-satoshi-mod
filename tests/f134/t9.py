import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p131.st', out='/tmp/f134/r9a', rom='/tmp/f134/t131.gbc'); b.fs=[]
b.givepoke(4,20)
print(hon.warp_to(b,(18,2),10,63)); b.wait(60); b.shot('old')
b.g.save_state('/tmp/f134/old131.st'); b.g.close()
b=bot.Bot(state='/tmp/f134/old131.st', out='/tmp/f134/r9a', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.wait(30); b.shot('new')
b.face('U'); b.press('A',30)
for i in range(6): b.wait(20); b.shot('t')
for i in range(3): b.press('A',40); b.shot('a')
