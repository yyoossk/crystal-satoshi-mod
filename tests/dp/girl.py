import sys; sys.path.insert(0,'play'); from bot import *
ROM=sys.argv[1]; OUT=sys.argv[2]; drinks=[int(x,16) for x in sys.argv[3].split(',')]; pick=int(sys.argv[4])
ST=sys.argv[5] if len(sys.argv)>5 else SC+'/play/ng_p134.st'
make_test_rom(ROM)
b=Bot(state=ST, out=OUT)
b.ev(shots=False); b.bank1()
for d in drinks: b.giveitem(d,1)
b.warp((26,131),5,7); b.wait(60)
def girl():
    for i in range(1,13):
        s_=b.peek(0xD4C9+0x28*i,0x14)
        if s_[0] and s_[0]!=0xE2 and (s_[0x10]-4,s_[0x11]-4)!=(10,4): return (s_[0x10]-4,s_[0x11]-4)
for t in range(10):
    gx,gy=girl(); print('girl',gx,gy)
    if b.talk_to(gx,gy,n=0)!=-1 and b.textbox(): break
b.shot()
for i in range(40):
    if b.has('はい') and b.has('いいえ'): b.press('A',50); b.shot(); continue
    if b.has('どれを'):
        b.wait(30)
        for j in range(pick): b.press('D',20)
        b.shot(); b.press('A',50); b.shot(); continue
    if not b.textbox():
        b.wait(30); b.shot()
        if not b.textbox(): break
    b.press('A',50); b.shot()
print(b.where(), b.sheet('s',6)); b.g.save_state(OUT+'/end.st'); b.g.close()
