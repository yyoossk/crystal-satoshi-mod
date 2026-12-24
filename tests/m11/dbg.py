import os, sys
os.environ['GBREC']='/tmp/m11/gbrec_lt'
sys.path.insert(0,'/home/claude/w/play')
import bot; bot.TEST='/tmp/m11/test_dbg.gbc'
import hon
from pt import *
make_test_rom('/tmp/m11/p133_vline.gbc')
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/m11/o_dbg'); b.fs=[]
b.givepoke(0x81, 30); b.bank1()
g=b.g
g.cmd('xon')
b.script([0x5C,0x81,5,0x5E,0x5F],10)
prev=None
for k in range(400):
    g.cmd('wait 2'); p=g.pc(); sp=int(p.split('sp=')[1],16)
    if sp<0xc000 or sp>0xe000 or sp<0xc040:
        print('k',k,p); g.cmd('ring'); r=g.line().split('|'); print('\n'.join(r[-128:])); break
    prev=p
else: print('no crash', p)
