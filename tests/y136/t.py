import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; who=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/y136/'+who); b.fs=[]
FOR=(26,84)
ox,oy,wx,wy={'lass':(2,41,3,43),'bug':(13,17,18,17)}[who]
b.strong(); b.warp(FOR,wx,wy); b.wait(120); b.ev(shots=False); b.shot('arrive'); print('at',b.where())
if who=='bug':
    b.step('L'); b.wait(20)
    for i in range(30):
        if b.in_battle(): break
        b.press('A',30); b.shot('seen')
else:
    b.talk_to(ox,oy,n=8)
    for i in range(20):
        if b.in_battle(): break
        b.press('A',30); b.shot('seen')
print('battle',b.in_battle())
b.battle(); b.ev(shots=True); b.shot('after_battle')
b.talk_to(ox,oy,n=6); b.shot('after_talk')
print(b.where(), b.sheet('s',6), getattr(b,'log',None))
