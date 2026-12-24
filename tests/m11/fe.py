import os, sys
os.environ['GBREC']='/tmp/m11/gbrec_lt'
sys.path.insert(0,'/home/claude/w/play')
import bot; bot.TEST='/tmp/m11/test_FE.gbc'
import hon
from pt import *
make_test_rom('d133.gbc')
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/m11/o_FE'); b.fs=[]
b.givepoke(0x81, 30)
b.script([0x5C,0x5F,40,0x5E,0x5F],200)
for _ in range(40):
    if b.has('たたかう'): break
    b.g.cmd('press A 4'); b.g.cmd('wait 20'); b.g.sync()
g=b.g
mem=bytes(g.peek(0xC000,0x1000))+bytes(g.peek(0xD000,0x1000))
import re
for i in range(len(mem)-6):
    if mem[i]==0x5F and 0xC9 in mem[i+2:i+6]: print(hex(0xC000+i), mem[i:i+8].hex())
