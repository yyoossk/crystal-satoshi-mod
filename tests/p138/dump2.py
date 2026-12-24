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
print('queue', b.g.peek(0xD4C0,10))
b.g.down('L')
for i in range(40):
    b.g.wait(1)
    if i==20: b.g.up('L')
    s=b.g.peek(0xD4C9,0x28*4)
    for k in (0,3):
        o=s[k*0x28:(k+1)*0x28]
        print(i,k,'mvt',hex(o[3]),'act',hex(o[9]),'step',hex(o[10]),'walkdir',hex(o[7]),'dir',hex(o[8]),'face',o[0xd],'map',o[0x10],o[0x11],'spr',o[0x17],o[0x18],'q',b.g.peek(0xD4C3,6))
b.g.close()
