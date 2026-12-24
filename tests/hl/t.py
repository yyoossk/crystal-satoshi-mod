import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; tag=sys.argv[2]; skip=int(sys.argv[3])
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/hl/'+tag); b.fs=[]
b.warp((23,9),3,6); b.wait(200); print(b.where())
b.goto(3,3); b.wait(60); print('at',b.where())
v=b.peek(0xCFC5)[0]; v=(v|8) if skip else (v&~8); b.g.poke(0xCFC5,v&0x7f)
b.g.poke(0xDCA5+0x22+1, 5)    # lead HP low
b.wait(10); b.shot('before')
b.face('U'); b.g.rec('/tmp/hl/%s_r'%tag)
b.press('A',40)
for i in range(24):
    if b.textbox(): b.press('A',40)
    else: b.wait(20)
b.wait(150); b.g.stop(); b.shot('after'); print('end',b.where(), hex(b.peek(0xCFC5)[0]), b.peek(0xDCA5+0x22,4))
