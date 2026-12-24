import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40); b.face('L'); b.wait(10)
def dump(t):
    o=b.g.oam()
    for i in range(40):
        y,x,tl,at=o[4*i:4*i+4]
        if 0<y<160 and x<40: print(t,i,y,x,hex(tl),hex(at))
    print(t,'OBP', b.g.pals().split('OB:')[1][:64])
dump('before')
b.press('A',30); b.wait(30); b.press('A',40); b.press('A',40); b.wait(30); b.press('A',40); b.wait(30)
dump('after')
