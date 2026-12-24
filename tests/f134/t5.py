import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12e', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.givepoke(4,20)
print(hon.warp_to(b,(18,3),8,15))
b.wait(60); b.shot('at'); print(b.where())
for i in range(60):
    k,x,y=b.where()
    if k==(18,2) and y>=61: break
    if k==(18,2) and y>=40 and x!=10:
        b.step('R' if x<10 else 'L'); continue
    if not b.step('D'):
        print('blocked',b.where()); break
print(b.where()); b.shot('st')
b.face('D'); b.press('A',30)
for i in range(8): b.wait(20); b.shot('t')
for i in range(4): b.press('A',40); b.shot('a')
