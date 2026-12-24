import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
import os; os.chdir('/home/claude/w')
from bot import *
import pt
make_test_rom('/tmp/s144.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/sl144/m')
b.wait(60); b.clear_text(); b.fs=[]; pt.maxparty(b); pt.fast(b)
for m,(x,y) in (((26,29),(9,9)),((26,33),(10,9)),((26,35),(9,12))):
    b.warp(m,x,y); b.wait(80); print('map', b.where(), flush=True)
    got=pt.talk_map(b); print(' talked', got, b.where(), flush=True)
# Giovanni full flow
b.clrev(0x606); b.warp((26,35),7,13); b.wait(80); b.step('U')
for i in range(400):
    if b.in_battle(): b.battle(); 
    elif b.textbox(): b.press('A',20)
    else:
        b.wait(20)
        if i>60 and not b.textbox() and not b.in_battle(): break
b.shot('gio_end'); print('gio end', b.where(), flush=True)
b.objpos and print('objs', b.objpos())
