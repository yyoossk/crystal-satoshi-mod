import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
from bot import *
from lib import load_consts, PC
COIN_CASE=load_consts(PC+'/constants/item_constants.asm')['COIN_CASE']
rom=sys.argv[1]; out=sys.argv[2]; only=sys.argv[3:]
make_test_rom(rom)
def new(tag):
    b=Bot(state=SC+'/play/ng_p134.st', out=out+'/'+tag); b.ev(shots=False); return b
def at(b,m,x,y,d):
    b.warp(m,x,y); b.wait(90); b.face(d); b.wait(10)
def talk(b,n=14,yn='B'):
    for i in range(n):
        b.press('A',50); b.shot()
        if b.has('はい') and b.has('いいえ'): b.press(yn,50); b.shot()
        if not b.textbox() and i>0: break
R=(26,137)
if not only or 'roof' in only:
    b=new('roof')
    at(b,R,3,1,'U'); b.press('A',60); b.shot('bb0')
    for k in range(3): b.press('A',50); b.shot('bb')
    b.press('A',50); b.shot('m1')
    for k in range(3): b.press('A',50); b.shot()
    b.wait(60); b.press('D',30); b.wait(20); b.shot('cur'); b.press('A',50); b.shot('col')
    b.press('A',50); b.shot()
    b.press('B',40); b.shot('exit'); b.wait(40); b.shot()
    at(b,R,3,5,'U'); talk(b)
    at(b,R,4,4,'U'); talk(b)
    print('roof',b.sheet('s',6)); b.g.close()
if not only or 'hotel' in only:
    b=new('hotel'); at(b,(26,125),13,4,'U'); b.press('A',60); b.shot('pc'); b.wait(60); b.shot()
    print('hotel',b.sheet('s',6)); b.g.close()
if not only or 'gc' in only:
    b=new('gc'); gc=b.ids['CeladonGameCorner']; b.giveitem(COIN_CASE,1)
    for (x,y,d) in [(15,9,'U'),(15,9,'U'),(12,16,'U'),(11,15,'R'),(1,16,'U'),(2,15,'L'),(3,15,'U'),(10,15,'D')]:
        at(b,gc,x,y,d); b.press('A',60); b.shot('%d_%d%s'%(x,y,d))
        for i in range(6):
            if not b.textbox(): break
            b.press('B',40); b.shot()
        b.wait(60)
    b.bank1(); print('coins', b.peek(0xD855,2) if False else '')
    at(b,gc,8,15,'U'); talk(b)
    b.setflag(0x26); at(b,gc,8,15,'U'); talk(b)
    print('gc',b.sheet('s',6)); b.g.close()
if not only or 'gym' in only:
    b=new('gym'); b.setflag(*range(0x23,0x2B))
    at(b,'CeladonGym',4,15,'U'); b.wait(30); b.shot('celgym')
    k=b.ids['PewterGym']; print(b.objs_of(k)); o=[o for o in b.objs_of(k) if 0x48 in o][0]
    at(b,k,o[1],o[2]+1,'U'); talk(b)
    print('gym',b.sheet('s',6)); b.g.close()
