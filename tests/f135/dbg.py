import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot
rom=sys.argv[1]; tag=sys.argv[2]; sav=sys.argv[3]
b=bot.Bot(sav=sav, out='/tmp/f135/'+tag, rom=rom); b.fs=[]
for i in range(30):
    b.wait(60)
    if b.has('つづきから'): break
    b.press('A',30)
b.press('A',90); b.press('A',200); b.wait(60)
print(b.where())
print('used', ' '.join('%02x'%v for v in b.peek(0xD184,0x42)))
