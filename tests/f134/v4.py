import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/v4', rom='/tmp/f134/t134.gbc'); b.fs=[]
print(hon.warp_to(b,(21,2),27,10)); b.wait(60); print(b.where()); b.shot('r16')
b.face('L'); b.press('A',30)
for i in range(6): b.wait(20)
b.shot('r16t')
