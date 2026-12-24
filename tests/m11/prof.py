import os, sys, collections
os.environ['GBREC']='/tmp/m11/gbrec_lt'
sys.path.insert(0,'/home/claude/w/play')
rom=sys.argv[1]; tag=sys.argv[2]
import bot; bot.TEST='/tmp/m11/test_prof_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/m11/o_prof'); b.fs=[]
b.givepoke(0x81, 30); b.bank1()
for i,m in enumerate([0x96,0,0,0]): b.g.poke(0xDCA5+2+i,m)
b.script([0x5C,0x81,5,0x5E,0x5F],200)
g=b.g
for k in range(200):
    if b.has('たたかう'): break
    b.press('A',10)
b.press('A',20); b.press('A',10)
g.cmd('wait 30')
g.cmd('prof 1500000')
c=collections.Counter()
while True:
    l=g.line()
    if l=='END': break
    _,bk,a,n=l.split(); c[(bk,a)]=int(n)
tot=sum(c.values())
for (bk,a),n in c.most_common(25): print(bk,a,n,'%.1f%%'%(100*n/tot))
