import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/fz/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fz/'+tag, rom=rom); b.fs=[]
b.setev(0x44)
hon.warp_to(b,(17,10),4,6); b.wait(30)
b.step('D',2); b.wait(60); b.step('U',2); b.wait(60); print('pc', b.where(), b.objpos())
for i in range(1,6):
    d=b.peek(0xD4C9+0x28*i,0x14); print(i, ['%02x'%v for v in d[:3]], d[0x10]-4, d[0x11]-4)
b.g.rec('/tmp/fz/%s_imp'%tag)
b.talk_to(5,3,400)
b.g.stop(); b.shot('end'); print(b.where())
