import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
import hon
from bot import *
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/p144/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p144/'+tag, rom=rom); b.fs=[]
k=None
for kk,v in b.db.maps.items() if hasattr(b.db,'maps') else []:
    pass
hon.warp_to(b,(17,5),8,19)
b.wait(60); print(b.where())
b.press('U',30); b.wait(30)
b.shot('lapras'); print(b.where())
