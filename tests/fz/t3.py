import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/fz/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fz/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(17,5),18,30); b.wait(60); print(b.where())
b.step('D',4); b.wait(60); print('r19', b.where()); b.shot('top1')
for i in range(3): b.step('D',1)
b.wait(30); print(b.where(), b.objpos()); b.shot('top2')
for y in (24,30,40):
    hon.warp_to(b,(6,5),10,y); b.wait(30); print(b.where(), b.objpos()); b.shot('y%d'%y)
