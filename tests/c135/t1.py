import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/'+tag); b.fs=[]
for m in ['LavenderTown','Route10South','SaffronCity']:
    print(m, b.ids.get(m), b.db.maps.get(b.ids.get(m),{}).get('size') if isinstance(b.db.maps.get(b.ids.get(m)),dict) else '')
H.warp_to(b,'LavenderTown',10,3); print(b.where()); b.shot('lav_in')
for i in range(4):
    b.press('U',20); print(b.where()); b.shot('up%d'%i)
for i in range(4):
    b.press('D',20); print(b.where()); b.shot('dn%d'%i)
