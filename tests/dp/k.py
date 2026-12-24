import sys; sys.path.insert(0,'play'); from bot import *
# k.py ROM OUT map ox,oy mon drinks keys   keys: string of A B U D L R w(wait) .
ROM,OUT,MAPN,OXY,MON,DR,KEYS=sys.argv[1:8]
make_test_rom(ROM)
b=Bot(state=SC+'/play/pt_s11a.st', out=OUT)
b.ev(shots=False); b.bank1()
if MON!='0':
    print('party', b.peek(0xDC9D,4), b.peek(0xDCA5,3))
    b.g.poke(0xDC9E,int(MON)); b.g.poke(0xDCA5,int(MON))
if DR!='-':
    for d in DR.split(','): b.giveitem(int(d,16),1)
b.script([0x22,0,0x00,0x4E,0x20],30)
ox,oy=map(int,OXY.split(','))
b.warp((26,int(MAPN)),ox,oy+2); b.wait(60)
def pos_of():
    best=None
    for i in range(1,13):
        s_=b.peek(0xD4C9+0x28*i,0x14)
        if s_[0] and s_[0]!=0xE2:
            p=(s_[0x10]-4,s_[0x11]-4); d=abs(p[0]-ox)+abs(p[1]-oy)
            if best is None or d<best[0]: best=(d,p)
    return best[1]
if MAPN in ('127','130'):
    b.face('U'); b.wait(10); b.press('A',40)
else:
  for t in range(8):
    gx,gy=pos_of()
    if b.talk_to(gx,gy,n=0)!=-1 and b.textbox(): break
b.n=1000; b.shot()
for c in KEYS:
    if c=='w': b.wait(60)
    else: b.press(c,45)
    b.shot()
print(OUT, b.sheet('s',8)); b.g.close()
