import sys; sys.path.insert(0,'play')
import bot as _b
from bot import *
_b.TEST = SC + '/build/test_zr23_%s.gbc' % sys.argv[1]
make_test_rom(SC+'/build/%s.gbc'%sys.argv[1])
b=Bot(rom=_b.TEST, state=SC+'/play/ng_b.st', out=SC+'/run/zr23_'+sys.argv[1])
b.setflag(*range(0x1B,0x2B)); b.setev(0x44)
k=(16,1); obs=b.db.objs(k)
g=[o for o in obs if (o[9]|o[10]<<8)==0x4A0E][0]; gx,gy=g[2]-4,g[1]-4; print('guard',gx,gy)
b.warp(k,gx-1,gy); b.wait(40); b.face('R'); print(b.where())
fs=[]
for i in range(10): b.press('A',50); fs.append(b.shot('t'))
