import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/tmp/cc')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
doll=int(sys.argv[3])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
if doll: b.giveitem(0x25,1)
b.warp((26,146),4,5); b.wait(60)
print(bot._objpos(b))
