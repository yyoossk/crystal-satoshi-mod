import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12', rom='/tmp/f134/t133.gbc')
b.fs=[]
print(hon.warp_to(b,(18,2),10,63))
b.wait(60); b.shot('at'); print(b.where())
b.face('U'); b.press('A',60); b.shot('t1')
for i in range(8): b.press('A',60); b.shot('t%d'%(i+2))
