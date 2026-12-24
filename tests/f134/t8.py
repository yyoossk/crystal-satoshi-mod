import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
from collections import deque
b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r12h', rom='/tmp/f134/t133.gbc'); b.fs=[]
b.givepoke(4,20)
db=bot.DB('/tmp/f134/t133.gbc'); G=bot.grid_of(db.r, db.maps[(18,2)]['hdr'])
print(hon.warp_to(b,(18,2),11,71))
def path(s,t):
    P={s:None}; q=deque([s])
    while q:
        c=q.popleft()
        if c==t: break
        for d,(dx,dy) in {'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}.items():
            n=(c[0]+dx,c[1]+dy)
            if 0<=n[1]<len(G) and 0<=n[0]<len(G[0]) and G[n[1]][n[0]]==0 and n not in P: P[n]=(c,d); q.append(n)
    out=[]; c=t
    while P[c]: c,d=P[c]; out.append(d)
    return out[::-1]
k,x,y=b.where()
for d in path((x,y),(10,63)):
    b.step(d); k,x,y=b.where()
    if y<=72: b.shot('w')
print(b.where())
b.face('U'); b.press('A',30)
for i in range(6): b.wait(20); b.shot('t')
for i in range(3): b.press('A',40); b.shot('a')
