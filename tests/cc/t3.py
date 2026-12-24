import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
doll=int(sys.argv[3]); times=int(sys.argv[4]) if len(sys.argv)>4 else 2
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
if doll: b.giveitem(0x25,1)
b.warp((26,146),4,5); b.wait(60)
exec(open("/tmp/cc/talk.py").read())
for k in range(times):
    talk_obj(b); b.shot("t%d"%k)
    for t in range(0):
        op=bot._objpos(b)
        if (4,4) in op: break
        b.wait(20)

    for i in range(16):
        b.press('A',50); b.shot('a')
        if not b.textbox(): break
    b.clear_text()
print('9DA', b.flag(0x9DA), 'doll', b.g.peek(0xD892,1))
