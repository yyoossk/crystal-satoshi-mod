import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
out='/tmp/f134/v3'
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out=out, rom='/tmp/f134/t134.gbc'); b.fs=[]
b.givepoke(4,20)
hon.warp_to(b,(26,49),1,4); b.wait(40); b.step('U'); b.shot('before')
b.face('U'); b.press('A',30)
for i in range(12):
    b.wait(15)
    if b.has('だった'): break
b.shot('g')
for i in range(5):
    b.press('A',60); b.shot('g')
b.wait(60); b.shot('gend'); b.step('R'); b.step('D'); b.shot('walk'); print('walk after', b.where())
