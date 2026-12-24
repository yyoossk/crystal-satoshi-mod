import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/'+tag); b.fs=[]
m=(26,22) if len(sys.argv)<4 else eval(sys.argv[3]); x,y=(4,8) if len(sys.argv)<5 else eval(sys.argv[4])
b.warp(m, x, y); b.wait(60); print('at', b.where())
b.g.rec('/tmp/f135/%s_sp'%tag); b.g.down('L'); 
log=[]
for i in range(160):
    b.g.wait(1)
    if i==30: b.g.up('L')
    o=b.g.oam()
    # player = sprites near screen centre (x 72-88, y 64-88)
    ps=[(o[k*4],o[k*4+1],o[k*4+2],o[k*4+3]) for k in range(40) if 60<=o[k*4+1]<=96 and 70<=o[k*4]<=100]
    log.append((i,b.g.peek(0xFF42)[0],b.g.peek(0xFF43)[0],ps[:2]))
b.g.stop(); print('after', b.where())
for l in log: print(l)
