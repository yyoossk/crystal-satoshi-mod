import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot
b=bot.Bot(state='/tmp/f134/inb.st', out='/tmp/f134/r12g', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.battle()
for i in range(40): b.wait(10); b.shot('y')
for i in range(6): b.press('A',40); b.shot('a')
print(b.where())
