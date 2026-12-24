import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
def mk(src, dst):
    r = bytearray(open(src,'rb').read()); o = 0x25*0x4000+0x6B4E-0x4000
    assert r[o:o+5]==bytes([0x3E,0x25,0x21,0x5F,0x6B])
    r[o:o+5]=bytes([0x3E,bot.SB,0x21,bot.SA&0xFF,bot.SA>>8]); r[bot.SOFF]=0x90
    open(dst,'wb').write(r); return dst
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
doll=int(sys.argv[3])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
print('flag9DA', b.flag(0x9DA) if hasattr(b,'flag') else None)
if doll: b.giveitem(0x25,1)
b.warp((26,146),4,5); b.wait(60); b.shot('in'); print(b.where())
for k in range(3):
    r=b.talk_to(4,3,n=80); b.shot('t%d'%k)
    for i in range(14):
        b.shot('a'); b.press('A',50)
    b.clear_text()
print('flag9DA', b.flag(0x9DA))
