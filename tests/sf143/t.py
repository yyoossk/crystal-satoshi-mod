import sys,os; sys.path.insert(0,'play')
rom=sys.argv[1]; tag=sys.argv[2]
import bot
import hon as Hn
bot.TEST='/tmp/sf143/test_%s.gbc'%tag; bot.make_test_rom(rom)
from bot import grid_of
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf143/'+tag); b.fs=[]
b.wait(200)
for i in range(4): b.press('B',20)
b.bank1(); b.g.poke(0xD84A,255); b.g.poke(0xD84B,255)
b.g.poke(0xDCA7,0x39); b.g.poke(0xDCA7+0x15,15)
n=[0]
def sh(t):
    b.g.shot('/tmp/sf143/%s_%02d_%s.png'%(tag,n[0],t)); n[0]+=1
def find_tile(k, coll):
    G=grid_of(b.db.r,b.db.maps[k]['hdr'])
    for y in range(1,len(G)-1):
        for x in range(1,len(G[0])-1):
            if G[y][x] in coll:
                for d,(dx,dy) in (('U',(0,-1)),('D',(0,1)),('L',(-1,0)),('R',(1,0))):
                    if G[y-dy][x-dx] in bot.WALK and G[y-dy][x-dx] not in (0x29,):
                        return (x-dx,y-dy,d)
k=(13,2); a=find_tile(k,{0x29}); print('surf at',a, flush=True)
Hn.warp_to(b,k,a[0],a[1]); b.face(a[2]); b.wait(20); sh('shore')
b.press('A',40)
for i in range(6): b.press('A',40)
b.wait(80); b.bank1(); print('state',b.peek(0xD950)[0], b.where(), flush=True); sh('surf')
b.step(a[2]); b.wait(20); sh('surf2')
p=b.g.pals(); ob=p.split('OB:')[1].strip()
def col(i):
    out=[]
    for j in range(4):
        h=ob[i*16+j*4:i*16+j*4+4]; v=int(h[2:4]+h[0:2],16); out.append((v&31,(v>>5)&31,v>>10))
    return out
print('OB0',col(0)); print('OB1',col(1))
oam=b.g.oam(); print('oam attrs', [hex(oam[i*4+3]) for i in range(8)])
# back to land
d={'U':'D','D':'U','L':'R','R':'L'}[a[2]]
b.step(d); b.wait(40); b.step(d); b.wait(40); b.bank1(); print('state after land',b.peek(0xD950)[0], flush=True); sh('land')
oam=b.g.oam(); print('oam attrs', [hex(oam[i*4+3]) for i in range(8)])
