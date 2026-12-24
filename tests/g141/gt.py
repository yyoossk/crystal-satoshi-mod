import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN, pt as P
rom=sys.argv[1]; mode=sys.argv[2]
make_test_rom(rom); b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/g141/'+mode); b.fs=[]
b.bank1()
b.g.poke(0xD84B, 0x01 if 'b' in mode else 0); b.wait(5)
b.clrev(0x34C); b.strong(150,100)
HN.warp_to(b,'Route22',8,6); b.go_warp('VictoryRoadGate'); print('in', b.where(), flush=True)
if mode=='s':
    b.goto(10,10); b.step('D'); 
    for i in range(10):
        b.wait(6); b.shot('s%d'%i)
        if b.textbox(): print('text, facing', b.peek(0xD203)[0] if False else '', flush=True); break
    for i in range(6):
        if b.textbox(): b.press('A',40)
    b.wait(60); b.shot('s_end'); print('south ->', b.where(), flush=True)
else:
    for k in range(2):
        b.goto(9,4); b.shot('n%d_a'%k)
        txt=0
        for i in range(6):
            b.step('U'); b.wait(20)
            if b.textbox(): txt+=1; b.shot('n%d_t%d'%(k,i)); b.press('A',40); b.press('A',40)
            if b.where()[0]!=b.where()[0]: break
            if b.where()[2]<=1: break
        print('pass',k,'texts',txt,'at',b.where(),flush=True)
        b.goto(9,4)
