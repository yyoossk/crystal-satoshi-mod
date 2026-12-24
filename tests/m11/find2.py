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
b.script([0x5C,0x8F,100,0x5E,0x5F],200)
b.wait(300)
g=b.g
mem=bytes(g.peek(0xC000,0x1000)); print(len(mem))
pat=bytes([0x21,0x22,0x6e,0x96])
import re
print([hex(0xC000+m.start()) for m in re.finditer(re.escape(pat),mem)])
for bk in range(1,8):
    g.cmd('wpeek %xd000 4096'%bk); m2=bytes.fromhex(g.line().split(':')[1].replace(' ',''))
    print(bk,[hex(0xd000+m.start()) for m in re.finditer(re.escape(pat),m2)])
b.shot('x')
