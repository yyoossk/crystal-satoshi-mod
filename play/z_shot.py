import sys; sys.path.insert(0,'play')
from bot import *
g,m,x,y=map(int,sys.argv[1:5]); tag=sys.argv[5]
make_test_rom(SC+'/build/p144.gbc')
b=Bot(state=SC+'/play/ng_a.st', out=SC+'/run/z_'+tag)
b.warp((g,m),x,y); b.wait(60); print(b.where()); print(b.shot('w'))
