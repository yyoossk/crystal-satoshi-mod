import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/g141/'+tag); b.fs=[]
b.bank1(); b.g.poke(0xD84B, 0xFF); b.wait(5); b.clrev(0x34C); b.strong(150,100)
HN.warp_to(b,'Route22',8,6); b.go_warp('VictoryRoadGate')
b.goto(9,2); print('gate', b.where(), flush=True)
for i in range(3):
    if b.textbox(): b.press('A',40)
b.g.cmd('watch ffd2 1'); b.g.cmd('wmark start'); b.g.rec('/tmp/g141/%s_r'%tag)
for i in range(12):
    b.g.down('U'); b.wait(18); b.g.up('U'); b.wait(2)
    if b.textbox(): break
print('text at', b.where(), flush=True)
for i in range(20):
    if b.textbox(): b.press('A',30)
    else: break
b.g.cmd('wmark aftertext'); b.wait(90); b.g.cmd('wflush'); b.g.stop(); print('end', b.where(), flush=True)
