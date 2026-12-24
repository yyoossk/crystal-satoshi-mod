import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/'+tag); b.fs=[]
for m,x,y in [(eval(a.split(':')[0]) if a[0]=='(' else a.split(':')[0],int(a.split(':')[1]),int(a.split(':')[2])) for a in sys.argv[3:]]:
    H.warp_to(b,m,x,y); b.wait(90); print(m,b.where()); b.shot(str(m).replace(' ','').replace('(','').replace(')','').replace(',','_'))
