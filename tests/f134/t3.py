import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12c', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.givepoke(4,20)
print(hon.warp_to(b,(18,2),10,64))
b.wait(60); b.shot('at'); b.step('U'); b.wait(30); b.shot('st')
b.face('U'); b.g.rec('/tmp/f134/r12c/v'); b.press('A',30)
for i in range(12): b.wait(20); b.shot('t')
b.press('A',40); b.shot('a'); b.press('A',40); b.shot('a')
b.g.stop()
