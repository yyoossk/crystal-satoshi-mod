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
ids=b.ids
for name in sys.argv[3:]:
    k=ids[name]; x,y=run(k); b.warp(k,x,y); b.wait(80)
    g=b.g; g.down('U'); g.wait(5)
    g.cmd('prof 600000')
    tot={}; s=0
    while True:
        l=g.line()
        if l.startswith('END'): break
        _,bk,ad,n=l.split(); n=int(n); s+=n
        tot[(bk,ad)]=n
    g.up('U'); g.wait(20)
    import collections
    bb=collections.Counter()
    for (bk,ad),v in tot.items(): bb[bk if bk!='00' else '00:'+ad[:2]]+=v
    print(name, s, bb.most_common(14))
    rng=collections.Counter()
    for (bk,ad),v in tot.items():
        if bk not in ('00',): rng['%s:%s'%(bk,ad[:3])]+=v
    print('   ', rng.most_common(12))
