import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
mode=sys.argv[1]
make_test_rom('/tmp/jt/g.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/jt/h'+mode); b.fs=[]
b.bank1(); b.g.poke(0xD84B, 0x01 if mode in ('s','t') else 0x00)
if mode=='t': b.setev(0x34A)
b.clrev(0x34C); b.wait(5)
HN.warp_to(b,'Route22',8,6); b.go_warp('VictoryRoadGate')
if mode=='n': b.goto(9,5); d='U'
else: b.goto(10,9); d='D'
for i in range(3):
    b.g.press(d,4,8)
    for j in range(14):
        b.wait(12)
        if b.textbox(): b.shot('txt'); b.press('A',30)
    print(i, b.where(), flush=True)
b.shot('end')
