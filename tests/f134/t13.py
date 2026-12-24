import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(sav='/tmp/f134/old131.sav', out='/tmp/f134/r13'+tag, rom=rom); b.fs=[]
for i in range(30):
    b.wait(60)
    k=b.peek(0xDC7B,2)
    if b.has('つづきから'): break
    b.press('A',30)
b.shot('title')
b.press('A',90); b.shot('c1'); b.press('A',200); b.shot('c2')
b.wait(60); b.shot('in')
b.face('U'); b.press('A',30)
for i in range(6): b.wait(20); b.shot('t')
for i in range(3): b.press('A',40); b.shot('a')
print(b.where())
