import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f135/sv133', rom='/tmp/f135/t133.gbc'); b.fs=[]
b.givepoke(4,20)
hon.warp_to(b,(18,2),10,64); b.wait(30); b.step('U'); b.wait(30)
b.press('S',40)
for i in range(4): b.press('D',15)
b.shot('sel'); b.press('A',60)
for i in range(12):
    b.shot('r'); b.press('A',80)
b.wait(200); b.g.bsave('/tmp/f135/old133.sav'); b.shot('end')
