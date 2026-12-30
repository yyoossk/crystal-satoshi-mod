import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/pg/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/'+tag, rom=rom); b.fs=[]
b.bank1(); b.g.poke(0xD84B,255); b.g.poke(0xD84C,255)
b.setev(0x34A,0x34C,0x44); b.setflag(0x29); b.strong()
hon.warp_to(b,(26,61),3,5); b.wait(60); print(b.where()); b.shot('gym')
b.step('U',1); b.face('U'); b.press('A',60)
for i in range(8): b.shot('t%d'%i); b.press('A',50)
print(b.where(), b.in_battle())
