import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon, os
rom=sys.argv[1]; tag=sys.argv[2]; pre=sys.argv[3:]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state=os.environ.get('ST','/home/claude/w/play/pt_s11a.st'), out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
ok=False
for x,y in [tuple(map(int,os.environ.get('XY','4,2').split(',')))]:
    if hon.warp_to(b,(25,3),x,y): ok=True; break
b.wait(60); print(b.where(), flush=True); b.shot('a')
import os
for st in os.environ.get('PATH_STEPS','').split():
    b.step(st[0], int(st[1:])); b.wait(10)
print(b.where(), flush=True)
b.face('U'); b.wait(10); b.shot('b')
for i in range(10):
    b.press('A',40); b.shot('t%d'%i)
