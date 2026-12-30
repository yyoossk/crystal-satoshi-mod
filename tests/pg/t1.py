import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/pg/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/'+tag, rom=rom); b.fs=[]
b.bank1(); b.g.poke(0xD84B,255); b.g.poke(0xD84C,255)
b.setev(0x34A,0x34C,0x44)
for k,x,y,t in [((14,2),27,17,'pewter'),((6,8),9,8,'cinnabar'),((6,6),36,8,'route20')]:
    hon.warp_to(b,k,x,y); b.wait(60); print(t, b.where()); b.shot(t)
