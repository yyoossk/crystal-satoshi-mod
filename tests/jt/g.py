import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN, pt as P
mode=sys.argv[1]
make_test_rom('/tmp/jt/g.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/jt/g'+mode); b.fs=[]
b.bank1()
badge = 0x01 if 'b' in mode else 0x00
b.g.poke(0xD84B, badge); b.wait(5)
if 'j' in mode: b.setev(0x34C)
else: b.clrev(0x34C)
b.strong(150,100)
HN.warp_to(b,'Route22',8,6); b.go_warp('VictoryRoadGate'); print('in', b.where(), flush=True)
def tryto(x,y,tag):
    k0=b.where()
    b.goto(x,y); b.shot(tag+'_a')
    for i in range(8):
        if b.textbox(): b.shot(tag+'_t%d'%i); b.press('A',40)
    b.wait(60); b.shot(tag+'_b'); print(tag, 'target',(x,y),'->', b.where(), flush=True)
if mode in ('n','b'):
    tryto(9,1,'north')
    if mode=='b':
        b.step('U'); b.wait(80); print('after north', b.where(), flush=True)
        r=P.tour(b,(16,1),visit=False); print('r23',b.where())
        for i in range(30):
            b.step('U'); b.wait(10)
            if b.textbox(): b.shot('r23guard'); print('guard text at', b.where()); break
else:
    tryto(10,16,'south'); 
    b.goto(10,6); tryto(2,6,'west')
