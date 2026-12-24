import os, sys
sys.path.insert(0,'/home/claude/w/play')
import bot; bot.TEST='/tmp/m11/test_find.gbc'
import hon
from pt import *
make_test_rom('/tmp/m11/p133_vline.gbc')
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/m11/o_find'); b.fs=[]
b.givepoke(0x8F, 100); b.bank1()
base=0xDCA5
for i,m in enumerate([0x21,0x22,0x6E,0x96]): b.g.poke(base+2+i,m); b.g.poke(base+0x17+i,30)
b.script([0x5C,0x07,12,0x5E,0x5F],200)
b.wait(200)
g=b.g
g.cmd('wpeek 1d000 4096'); l=g.line(); mem=bytes.fromhex(l.split(':')[1].replace(' ',''))
for sp in (0x07,0x8F):
    for i in range(len(mem)-6):
        if mem[i]==sp and all(x<0xFC for x in mem[i+2:i+6]):
            ms=mem[i+2:i+6]
            if sp==0x07 and 0x21 in ms and 0x6E in ms: print('enemy?',hex(0xd000+i),mem[i:i+12].hex())
            if sp==0x8F and list(ms)==[0x21,0x22,0x6E,0x96]: print('player?',hex(0xd000+i),mem[i:i+12].hex())
