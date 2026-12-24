import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/z6', rom='/tmp/tw/z1.gbc'); b.fs=[]
b.warp((26,18), 10, 11); b.wait(60)
b.step('U',2); b.wait(200); b.clear_text(10); print(b.where(), 'zone', b.flag(0x5E2))
for d in 'DDU': b.step(d,1); print(b.where(), 'zone', b.flag(0x5E2))
b.step('U',1); b.wait(150); b.shot('again'); print(b.where(), 'zone', b.flag(0x5E2)); b.clear_text(10)
# right side exit
b.step('R',1); b.step('R',1); print(b.where(), 'zone', b.flag(0x5E2))
b.step('L',1); b.wait(260); b.shot('again2'); print(b.where(), 'zone', b.flag(0x5E2))
