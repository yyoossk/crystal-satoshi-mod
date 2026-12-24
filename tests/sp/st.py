import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/sp/st.gbc')
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/sp/st')
b.wait(100); b.clear_text()
g=b.g
for i in range(4):
    g.cmd('peek ff41 1'); s=g.line(); g.cmd('peek ffff 1'); e=g.line(); g.cmd('peek ff45 1'); y=g.line(); print(s,e,y); g.wait(7)
