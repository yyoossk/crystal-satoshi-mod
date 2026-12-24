import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
for x,y in [(5,9),(4,9),(5,8),(4,10)]:
    if hon.warp_to(b,(25,3),x,y): break
b.wait(60); print(b.where()); b.shot('d')
