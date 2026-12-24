import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag = sys.argv[1], sys.argv[2]
rom=mk(src, '/tmp/fz/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fz/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(6,5),10,10); b.wait(60); print(b.where(), b.objpos()); b.shot('mid')
