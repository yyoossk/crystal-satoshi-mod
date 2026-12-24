import os, sys
sys.path.insert(0,'/home/claude/w/play')
import bot
from pt import *
make_test_rom('/tmp/d142.gbc')
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/ic3/fe'); b.fs=[]
b.givepoke(6, 50); b.bank1()
b.script([0x5C,0x10,30,0x5E,0x5F],200)
for i in range(40):
    b.wait(30)
    if b.has('たたかう'): break
g=b.g
mem=bytes(g.peek(0xC000,0x1000))+bytes(g.peek(0xD000,0x1000))
for i in range(len(mem)-6):
    if mem[i]==0x10 and 0x12 in mem[i+2:i+6]: print(hex(0xC000+i), mem[i:i+8].hex())
