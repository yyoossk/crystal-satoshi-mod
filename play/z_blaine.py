import sys; sys.path.insert(0,'play')
from bot import *
make_test_rom(SC+'/build/p144.gbc')
b=Bot(state=SC+'/play/ng_a.st', out=SC+'/run/z_blaine')
k=b.ids.get('CinnabarGym'); print('gym',k)
for o in b.db.objs(k): print(o)
print(b.db.warps(k))
