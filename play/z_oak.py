import sys; sys.path.insert(0,'play')
import bot as _b
from bot import *
_b.TEST = SC + '/build/test_zoak.gbc'
make_test_rom(SC+'/build/%s.gbc'%sys.argv[1])
b=Bot(rom=_b.TEST, state=SC+'/play/ng_b.st', out=SC+'/run/zoak')
b.wait(30); b.bank1()
m0=bytes(b.peek(0xD000,0x1000)); b.setev(0x7F0, 0x7E1, 0x7D2); b.bank1(); m1=bytes(b.peek(0xD000,0x1000))
base=None
for a in range(0xD000,0xE000-0x100):
    if all((m1[a-0xD000+(f>>3)]>>(f&7))&1 and not (m0[a-0xD000+(f>>3)]>>(f&7))&1 for f in (0x7F0,0x7E1,0x7D2)): base=a; break
print('wEventFlags',hex(base))
def ev(f): b.bank1(); return (b.peek(base+(f>>3))[0]>>(f&7))&1
b.givepoke(0xF9,100); b.setflag(*range(0x1B,0x2B)); b.setev(0x44); b.clrev(0x90A)
k=b.ids['OaksLab']; print([ (o[0],o[2]-4,o[1]-4) for o in b.db.objs(k)])
oak=[o for o in b.db.objs(k) if o[0]==5][0]; ox,oy=oak[2]-4,oak[1]-4
b.warp(k, ox, oy+2); b.wait(40); b.step('U'); b.face('U'); print(b.where(), 'before', ev(0x74F))
for i in range(25): b.press('A',50); b.shot('o')
print('after', ev(0x74F))
