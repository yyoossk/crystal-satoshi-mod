import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
for x,y in [(1,3),(2,3),(2,2),(1,4),(2,4)]:
    if hon.warp_to(b,(26,49),x,y): break
b.wait(40); print(b.where()); b.shot('in')
w=b.where()
if w[1:]!=(1,3):
    if w[1]==2 and w[2]==3: b.step('L')
    elif w[1]==2 and w[2]==2: b.step('D'); b.step('L')
    else: b.step('U')
print(b.where())
def snap(): return b.peek(0xC000,0x2000)
b.face('U'); b.wait(10); s0=snap()
b.press('A',30)
for i in range(8): b.wait(20); b.shot('t'); b.press('A',30)
b.wait(40); b.shot('e'); s1=snap()
d=[(hex(0xC000+i),s0[i],s1[i]) for i in range(len(s0)) if s0[i]!=s1[i] and 0xDB00<=0xC000+i<0xDE00]
print(len(d), d[:40])
