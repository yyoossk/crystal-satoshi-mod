# Snorlax: new game + old save, Route 12 & 16
import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
out='/tmp/f134/v1'
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out=out, rom='/tmp/f134/t134.gbc'); b.fs=[]
b.givepoke(4,20)
hon.warp_to(b,(18,2),10,64); b.wait(40); b.step('U'); b.wait(30); b.shot('r12new')
b.face('U'); b.press('A',30)
for i in range(6): b.wait(20)
b.shot('r12talk')
for i in range(3): b.press('A',40)
b.shot('r12after')
hon.warp_to(b,(21,2),26,11); b.wait(60); b.shot('r16')
hon.warp_to(b,(18,3),8,10); b.wait(60); b.shot('lavender')
b.g.close()
b=bot.Bot(sav='/tmp/f134/old131.sav', out=out, rom='/tmp/f134/t134.gbc'); b.fs=[]
for i in range(30):
    b.wait(60)
    if b.has('つづきから'): break
    b.press('A',30)
b.press('A',90); b.press('A',200); b.wait(60); b.shot('oldsave')
b.face('U'); b.press('A',30)
for i in range(6): b.wait(20)
b.shot('oldtalk')
for i in range(3): b.press('A',40)
b.shot('oldafter')
