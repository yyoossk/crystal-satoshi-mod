import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
b=bot.Bot(state=sys.argv[2], out='/tmp/f135/hbw', rom=sys.argv[1]); b.fs=[]
print(b.where())
print(hon.warp_to(b,(26,125),1,4), b.where())
b.shot('w')
