import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
rom=mk('/home/claude/w/build/p144.gbc','/tmp/pg/t7o.gbc')
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/t7o', rom=rom); b.fs=[]
b.setev(0x34A,0x34C,0x44)
x,y=int(sys.argv[1]),int(sys.argv[2])
hon.warp_to(b,(12,3),x,y+1); b.wait(90); b.face('U'); b.press('A',60)
for i in range(4): b.shot('s%d'%i); b.press('A',50)
hon.warp_to(b,(14,6),3,6); b.wait(60); b.step('D',2); b.wait(120); b.shot('out'); print(b.where())
