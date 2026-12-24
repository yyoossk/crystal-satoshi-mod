import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read()); exec(open('/tmp/cc/talk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
b.setev(0x9DA)
b.warp((26,146),4,5); b.wait(60)
talk_obj(b); b.shot('again')
for i in range(6): b.press('A',50); b.shot('a')
for i in range(10):
    b.press('B',40)
    if not b.textbox(): break
b.clear_text()
b.goto(1,2); print(b.where()); b.face('U'); b.wait(4); b.press('A',60); b.shot('nug')
for i in range(5): b.press('A',50); b.shot('n')
b.clear_text(); b.press('A',60); b.shot('nug2'); b.clear_text()
print('ACE', b.flag(0xACE))
