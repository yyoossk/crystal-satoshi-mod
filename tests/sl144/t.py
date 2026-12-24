import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
import os; os.chdir('/home/claude/w')
from bot import *
make_test_rom('/tmp/s144.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/sl144/o')
b.wait(60); b.clear_text()
def fl(n):
    b.bank1(); a=0xD901+(n>>3); return (b.peek(a)[0]>>(n&7))&1
def mus():
    b.bank1(); return hex(b.peek(0xC29D)[0]), hex(b.peek(0xC29F)[0])
# 5F hidden item
b.warp((26,29),12,4); b.wait(60); print('5F', b.where(), mus(), flush=True)
b.face('U'); print('A43 before', fl(0xA43)); b.press('A',60); b.shot('5f_item'); b.mash(4,40,tag='5f'); print('A43 after', fl(0xA43))
b.press('A',60); b.shot('5f_again'); b.mash(2,40,tag='5fa')
# 9F
b.warp((26,33),2,16); b.wait(60); b.face('U'); print('A44 before', fl(0xA44)); b.press('A',60); b.shot('9f_item'); b.mash(4,40,tag='9f'); print('A44 after', fl(0xA44))
# 11F PC
b.warp((26,35),10,13); b.wait(60); print('11F', b.where(), mus()); b.face('U'); b.press('A',90); b.shot('11f_pc'); b.wait(60); b.shot('11f_pc2')
for i in range(6): b.press('B',40)
b.shot('11f_pc_end')
# power plant
b.warp(b.mapk('PowerPlant') if isinstance(b.mapk('PowerPlant'),tuple) else 'PowerPlant',4,33); b.wait(120); print('plant', b.where(), mus(), flush=True); b.shot('plant')
