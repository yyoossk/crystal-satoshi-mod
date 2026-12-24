import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
def run(k):
    G=bot.grid_of(b.db.r, b.db.maps[k]['hdr'])
    for x in range(len(G[0])):
        for y in range(len(G)-1, 4, -1):
            if all(G[y-i][x] in bot.WALK for i in range(5)): return x, y
def meas(k, n=110):
    x,y=run(k); b.warp(k, x, y); b.wait(80)
    g=b.g; g.down('U'); xs=[]
    for i in range(n):
        g.wait(1); yy,xx=g.peek(W_Y,2); xs.append(yy)
    g.up('U'); g.wait(30)
    ch=[i for i in range(1,n) if xs[i]!=xs[i-1]]
    return (x,y), xs[-1], ch, [ch[i+1]-ch[i] for i in range(len(ch)-1)]
ids=b.ids
for name in sys.argv[3:]:
    print(name, meas(ids[name]))
