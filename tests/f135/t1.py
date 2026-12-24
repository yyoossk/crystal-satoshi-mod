import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
print(hon.warp_to(b,(18,2),10,64)); b.wait(40); print(b.where()); b.step('U'); b.step('L'); b.step('U'); print(b.where())
b.shot('pre')
b.face('R'); b.press('A',30)
for i in range(6): b.wait(15); b.shot('t')
for i in range(3): b.press('A',40); b.shot('a')
b.wait(30); b.shot('end'); print(b.where())
b.sheet('s')
