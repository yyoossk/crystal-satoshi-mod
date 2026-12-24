import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot
b=bot.Bot(state='/tmp/f134/inb.st', out='/tmp/f134/r10', rom='/tmp/f134/t133.gbc'); b.fs=[]
for i in range(40):
    if b.has('たたかう'): break
    b.press('A',30)
b.shot('menu')
for t in range(10):
    
    for i in range(20):
        if b.has('にげる') and b.has('たたかう'): break
        b.press('B',30)
    b.press('R',10); b.press('D',10); b.shot('cur'); b.press('A',60); b.shot('run')
    for i in range(6):
        if not b.in_battle(): break
        if b.has('にげる') and b.has('たたかう'): break
        b.press('A',40)
    if not b.in_battle(): break
for i in range(30): b.wait(10); b.shot('y')
for i in range(4): b.press('A',40); b.shot('a')
print(b.where(), b.in_battle())
