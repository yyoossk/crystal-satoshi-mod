import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
rom=make_test_rom(sys.argv[1]); what=sys.argv[2]; out='/tmp/sl/'+sys.argv[3]
import shutil; shutil.rmtree(out, ignore_errors=True)
b=Bot(state=SC+'/play/pt_s11a.st', out=out); b.fs=[]
b.wait(200); b.clear_text(shots=False)
def W(): return b.where()
if what in ('gate','gateb'):
    if what=='gateb': b.setflag(0x23)
    hon.warp_to(b,(b.mapk('VictoryRoadGate')),10,5); print('at',W())
    b.shot('s'); b.step('U'); print('r4',W()); b.step('U'); print('r3',W()); b.shot('r3')
    b.step('U'); print('r2',W()); b.wait(30); b.shot('r2a'); print('text',b.textbox())
    b.ev(shots=True); print('after',W())
    b.step('U'); print('again',W()); b.step('D'); b.step('D'); b.step('U'); b.step('U'); print('2nd',W(), b.textbox()); b.shot('2nd')
elif what=='stairs':
    for (k,x,y,dirs) in ([((26,36),1,2,'D'),((26,27),24,1,'U'),((26,34),14,1,'U')] if len(sys.argv)>4 else [((26,26),26,1,'U'),((26,26),25,1,'U'),((26,26),20,1,'U'),((26,31),16,1,'U'),((26,35),9,1,'U'),((25,10),26,1,'U'),((25,10),25,1,'U')]):
        hon.warp_to(b,k,x,y); b.clear_text(shots=False); p=W()
        b.step(dirs); b.wait(80); q=W(); b.shot('%d_%d_%d'%(k[1],x,y))
        print(k,(x,y),'start',p,'after',q, flush=True)
elif what=='nurse':
    hon.warp_to(b,(26,33),3,15); b.clear_text(shots=False); print(W())
    b.face('U'); b.shot('f')
    b.g.rec(out+'_rec')
    for i in range(14):
        b.press('A',50); b.shot('n')
    b.g.stop()
    print('end',W())
elif what=='report':
    hon.warp_to(b,(26,29),24,7); b.clear_text(shots=False); print(W())
    b.face('U')
    for i in range(5): b.press('A',60); b.shot('r')
elif what.startswith('rival'):
    yy=int(what[5:6]); fromleft = what.endswith('L')
    b.strong()
    b.bank1(); print('rival flag', b.flag(0x62D)); b.clrev(0x62D); b.setev(0x343)
    hon.warp_to(b,(26,31),4,yy); b.clear_text(shots=False); print(W())
    # follower position
    b.step('L')
    done=False
    for i in range(300):
        if b.in_battle():
            b.battle(); done=True; b.g.rec(out+'_r'); continue
        if b.textbox():
            b.press('A',40)
            b.shot('x' if done else 'p')
            att=bytes(b.g.vpeek(1,0x9800,1024)); scy=b.peek(0xFF42)[0]; scx=b.peek(0xFF43)[0]
            pri=[(c,r) for r in range(18) for c in range(20) if att[((r+scy//8)%32)*32+(c+scx//8)%32]&0x80]
            print('PRI', scx, scy, pri, 'LCDC %02x'%b.peek(0xFF40)[0], 'WY',b.peek(0xFF4A,2), 'pals', b.g.pals()[-130:], flush=True)
            print('vram1', bytes(b.g.vpeek(1,0x8000+28*16,64)).hex()[:64], bytes(b.g.vpeek(0,0x8000+28*16,64)).hex()[:64]); o=b.g.oam(); print('oam',[ (o[i],o[i+1],o[i+2],o[i+3]) for i in range(0,160,4) if o[i]]); b.bank1(); print('objs', [(k, b.peek(0xD4C9+0x28*k,1)[0], b.peek(0xD4C9+0x28*k+0x10,2)) for k in range(13) if b.peek(0xD4C9+0x28*k,1)[0]], flush=True)
        else:
            b.wait(20)
            if done: b.shot('y'); break
    for i in range(40):
        b.wait(8); b.shot('w')
        if b.textbox(): b.press('A',30)
    b.g.stop()
    print('after',W(), 'objs', b.objpos() if hasattr(b,'objpos') else '')
print(b.sheet('sheet', cols=8))
