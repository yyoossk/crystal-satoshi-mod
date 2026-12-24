import sys; sys.path.insert(0,'play'); from bot import *
import bot as _b
ROM=sys.argv[1]; OUT=sys.argv[2]; ONLY=sys.argv[3:] 
make_test_rom(ROM)
L=[('brock','PewterGym',0x9F7,0),('misty','CeruleanGym',0x9F8,1),('surge','VermilionGym',0x9F9,0),('erika','CeladonGym',0x9FA,0),('sabrina','SaffronGym',0x9FB,0)]
for who,g,f,oi in L:
  if ONLY and who not in ONLY: continue
  for got in (0,1):
    b=Bot(state=SC+'/play/ng_p132.st', out=OUT+'/'+who+str(got))
    b.ev(shots=False); b.bank1(); b.setflag(*range(0x23,0x2B))
    (b.setev if got else b.clrev)(f)
    if who=='misty': b.clrev(0x44)
    k=b.ids[g]; o=b.objs_of(k)[oi]
    b.warp(k,o[1],o[2]+1); b.wait(90); b.face('U'); b.wait(10)
    if who=='misty':
        b.ev(shots=False); b.wait(60); print('after scene',b.where()); b.warp(k,o[1],o[2]+1); b.wait(90); b.face('U'); b.wait(10)
    for i in range(16):
        b.press('A',50); b.shot()
        if b.has('はい') and b.has('いいえ'): b.press('B',50); b.shot()
        if not b.textbox() and i>1: break
    print(who,got,b.where(),b.sheet('s',5)); b.g.close()
