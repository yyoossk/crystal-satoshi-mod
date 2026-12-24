# S.S. Anne 3F stairs and 2F gentleman
import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
out='/tmp/f134/v2'
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out=out, rom='/tmp/f134/t134.gbc'); b.fs=[]
b.givepoke(4,20)
# 3F: from (17,3) walk right: step onto 18 then 19 (stairs)
hon.warp_to(b,(26,43),16,3); b.wait(40); print('start',b.where())
b.step('R'); b.shot('3f_a'); print(b.where())
b.step('R'); b.wait(60); print('after stairs', b.where()); b.shot('3f_b')
# come back up: 2F stairs to 3F
k,x,y=b.where(); print('2F pos',k,x,y)
# 3F wall test: stand at (18,3)? no wall right of stairs is map edge; try walking to (19,3) from below/above (walls)
hon.warp_to(b,(26,43),18,3); b.wait(40); b.face('U'); b.step('U'); print('push up at 18,3', b.where())
b.step('D'); print('push down', b.where())
# return from 2F stairs to 3F
hon.warp_to(b,(26,42),2,11); b.wait(40); print('2F', b.where()); b.step('D'); b.wait(60); print('2F->', b.where()); b.shot('3f_arrive')
b.step('L'); print('left from arrival', b.where()); b.step('R'); b.wait(60); print('back onto stairs', b.where())
hon.warp_to(b,(26,43),19,4) if False else None
# old bug: pushing right on (18,3)? stairs at 19; right of stairs is the map edge: from 19,3 push R
hon.warp_to(b,(26,42),2,11); b.wait(40); b.step('D'); b.wait(60); print('on 3F stairs', b.where())
b.face('R'); b.step('R'); b.wait(60); print('push right on stairs', b.where())
