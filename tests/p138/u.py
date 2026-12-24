import sys,os; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/w'); b.fs=[]
b.warp((21,19),15,9); b.wait(60)
b.script([0x1F,0x36,1,0x33,0xDA,0x0A, 0x7E,0,0],60)
b.face('U'); b.wait(120)
b.g.down('A'); b.g.cmd('untilpc 3bb0')
lines=[]
while True:
    l=b.g.line(); lines.append(l)
    if l.startswith('END'): break
b.g.up('A')
seen=[]
for l in lines:
    p=l.split()
    if len(p)==4 and (p[1],p[2]) not in [(s[0],s[1]) for s in seen[-1:]]: seen.append((p[1],p[2]))
print(' '.join('%s:%s'%(bk,pc) for pc,bk in seen[-120:]))
print(lines[-1])
b.g.close()
