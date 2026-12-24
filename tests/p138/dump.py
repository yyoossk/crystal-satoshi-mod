import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/d'); b.fs=[]
b.warp((26,22), 4, 8); b.wait(90)
b.g.down('D')
for i in range(200):
    b.g.wait(1)
    if i==6: b.g.up('D')
    if i in (30,60,100,150,199):
        b.bank1() if False else None
        s=b.g.peek(0xD4C9,0x28*5)
        for k in (0,3,4):
            o=s[k*0x28:(k+1)*0x28]
            print(i,k,'spr',hex(o[0]),'mo',o[1],'mvt',hex(o[3]),'act',hex(o[9]),'step',hex(o[10]),'walkdir',hex(o[7]),'dir',hex(o[8]),'sf',o[0xc],'map',o[0x10],o[0x11],'prev',o[0x12],o[0x13],'spr_xy',o[0x17],o[0x18],'1a',o[0x1a],o[0x1b],o[0x1c],'dur',o[0x0b])
print(b.g.peek(0xD4C0,10))
b.g.close()
