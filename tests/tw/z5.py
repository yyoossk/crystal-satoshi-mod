import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
rom=mk(sys.argv[1], '/tmp/tw/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/'+sys.argv[2], rom=rom); b.fs=[]
b.warp((26,18), 10, 11); b.wait(60)
b.g.rec('/tmp/tw/%s_z'%sys.argv[2])
b.step('U',1); b.step('U',1)
for i in range(16): b.wait(10); b.shot('z%d'%i)
b.clear_text(10)
b.step('D',1); b.step('U',1)       # re-arm by leaving, then again
for i in range(10): b.wait(10); b.shot('y%d'%i)
b.clear_text(10)
b.g.stop()
b.warp((26,18), 4, 13); b.wait(60); print(b.where()); b.shot('hi0')
b.step('U',1); b.press('A',60); b.shot('hi1'); b.press('A',60); b.shot('hi2'); b.clear_text(10)
b.bank1(); print('elixer flag', b.flag(0xAF0))
b.press('A',60); b.shot('hi3'); b.clear_text(5)
