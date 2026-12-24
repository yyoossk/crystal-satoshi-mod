import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40); b.face('L'); b.wait(10)
def dump(t):
    scx=b.peek(0xFF43)[0]; scy=b.peek(0xFF42)[0]; lcdc=b.peek(0xFF40)[0]
    base=0x9C00 if lcdc&8 else 0x9800
    print(t,'scx',scx,'scy',scy,hex(base))
    for row in range(6,12):
        ty=((scy//8)+row)%32
        tl=[]; at=[]
        for col in range(0,4):
            tx=((scx//8)+col)%32; a=base+ty*32+tx
            tl.append(b.g.vpeek(0,a,1)[0]); at.append(b.g.vpeek(1,a,1)[0])
        print(t,row,' '.join('%02x'%v for v in tl),'|',' '.join('%02x'%v for v in at))
    print(t,'BGP',b.g.pals().split(' OB:')[0][3:])
dump('before')
b.press('A',30); b.wait(30); b.press('A',40); b.press('A',40); b.wait(30); b.press('A',40); b.wait(30)
dump('after')
