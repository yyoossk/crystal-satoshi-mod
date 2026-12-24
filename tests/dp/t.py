import sys; sys.path.insert(0,'play'); from bot import *
# t.py ROM OUT mapnum objx,objy mon drinks(hex,|-) seq
# seq: comma list: Y=yes on yes/no, N=no, Dn=down n then A (menus), P=party pick first (A)
ROM,OUT,MAPN,OXY,MON,DR,SEQ=sys.argv[1:8]
make_test_rom(ROM)
b=Bot(state=SC+'/play/ng_p134.st', out=OUT)
b.ev(shots=False); b.bank1()
if MON!='0': b.givepoke(int(MON),20); b.swap01()
if DR!='-':
    for d in DR.split(','): b.giveitem(int(d,16),1)
b.script([0x22,0,0x00,0x4E,0x20])   # +20000 yen
ox,oy=map(int,OXY.split(','))
mp=(26,int(MAPN))
b.warp(mp,ox,oy+2 if MAPN!='127' else oy+1); b.wait(60)
def pos_of():
    best=None
    for i in range(1,13):
        s_=b.peek(0xD4C9+0x28*i,0x14)
        if s_[0] and s_[0]!=0xE2:
            p=(s_[0x10]-4,s_[0x11]-4); d=abs(p[0]-ox)+abs(p[1]-oy)
            if best is None or d<best[0]: best=(d,p)
    return best[1]
mon0=b.peek(0xDCA5,8)
for t in range(8):
    gx,gy=pos_of()
    if b.talk_to(gx,gy,n=0)!=-1 and b.textbox(): break
b.shot('start')
seq=SEQ.split(',') if SEQ!='-' else []
for i in range(60):
    b.wait(20)
    yn=b.has('はい') and b.has('いいえ')
    menu=b.tilemap()[0] in (0x79,) and not yn
    if yn or (seq and seq[0].startswith('D') and b.tilemap()[0]==0x79):
        if not seq: break
        c=seq.pop(0); b.shot('q')
        if c=='Y': b.press('A',60)
        elif c=='N': b.press('B',60)
        elif c.startswith('D'):
            for j in range(int(c[1:])): b.press('D',15)
            b.shot('m'); b.press('A',60)
        b.shot(); continue
    if seq and seq[0]=='P' and not b.textbox():
        seq.pop(0); b.wait(60); b.shot('party'); b.press('A',80); b.shot(); continue
    if not b.textbox():
        b.wait(40); b.shot()
        if not b.textbox() and not seq: break
        if not b.textbox() and seq and seq[0]=='P': continue
        if not b.textbox(): b.press('A',40); continue
    b.press('A',50); b.shot()
print(OUT, b.where(), 'money', b.peek(0xD84E,3) if False else '', b.sheet('s',6)); b.g.close()
