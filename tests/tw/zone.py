import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
rom=mk(sys.argv[1], '/tmp/tw/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/'+sys.argv[2], rom=rom); b.fs=[]
b.warp((26,18), 10, 11); b.wait(60); print(b.where())
b.bank1(); hp=b.peek(0xDA4C if False else 0xDCDF,2); print('hp?',hp)
b.g.rec('/tmp/tw/%s_z'%sys.argv[2])
b.step('U',1); b.shot('a'); b.step('U',1); 
for i in range(8): b.wait(15); b.shot('z%d'%i)
for i in range(4): b.press('A',40); b.shot('t%d'%i)
b.g.stop(); print(b.where())
