import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/fz/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fz/'+tag, rom=rom); b.fs=[]
# 1. Pokemon Center before the Johto League: walk in from Fuchsia City
b.clrev(0x44)
hon.warp_to(b,(17,10),4,6); b.wait(30)
b.step('D',2); b.wait(60); print('city', b.where())
b.step('U',2); b.wait(60); print('pc', b.where()); b.shot('pc_pre')
b.step('U',1); b.step('R',1); b.face('U'); b.press('A',60); b.shot('pc_pre_talk'); b.clear_text(20)
# 2. after the Johto League
b.setev(0x44)
b.step('D',4); b.wait(60); b.step('U',2); b.wait(60); print('pc2', b.where()); b.shot('pc_post')
# stand below her (5,4) facing up
b.step('U',1); x,y=b.where()[1],b.where()[2]
while b.where()[1]<5: b.step('R',1)
b.face('U'); b.g.rec('/tmp/fz/%s_imp'%tag); b.talk(16,'imp'); b.wait(60); b.talk(16,'imp2'); b.wait(60); b.g.stop(); b.shot('imp_end')
# 3. gym statue: Koga (E4 not beaten), badge set
b.clrev(0x44); b.setflag(0x27)
hon.warp_to(b,(17,8),3,16); b.wait(60); print('gym', b.where()); b.face('U'); b.talk(8,'stK')
b.setev(0x44)
hon.warp_to(b,(17,8),6,16); b.wait(60); b.face('U'); b.talk(8,'stJ')
# 4. Route 19
hon.warp_to(b,(6,5),9,6); b.wait(60); b.step('D',3); b.wait(30); b.shot('r19')
