import sys; sys.path.insert(0,'play')
import bot as _b
from bot import *
_b.TEST = SC + '/build/test_zlug_%s.gbc' % sys.argv[2]
make_test_rom(SC+'/build/%s.gbc'%sys.argv[1])
b=Bot(rom=_b.TEST, state=SC+'/play/ng_b.st', out=SC+'/run/zlug_'+sys.argv[2])
if sys.argv[2]=='wing': b.giveitem(0x47)
k=b.ids['WhirlIslandLugiaChamber']; ob=b.db.objs(k); print('chamber',k,[(o[0],o[1]-4,o[2]-4) for o in ob])
b.warp(k, 9, 13); b.wait(60); print(b.where())
s=bytes(b.g.wpeek(1,0xd4c9,13*0x28)); print([(i,s[i*0x28],s[i*0x28+0x10]-4,s[i*0x28+0x11]-4) for i in range(13) if s[i*0x28]])
b.shot('c')
