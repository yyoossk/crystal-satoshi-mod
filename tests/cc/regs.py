import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/r.gbc')
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/regs')
b.wait(100); b.clear_text(); b.warp(b.ids['FightingDojo'],1,6); b.wait(120)
for i in range(3):
    print('IE',b.peek(0xFFFF,1),'STAT',b.peek(0xFF41,1),'LYC',b.peek(0xFF45,1),'FFC0..',b.peek(0xFFC0,16))
    b.wait(7)
