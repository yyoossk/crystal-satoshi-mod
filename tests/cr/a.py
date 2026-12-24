import sys; sys.path.insert(0,'play')
from bot import *
from kt import start_menu
make_test_rom(SC+'/build/'+sys.argv[1]+'.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cr/a')
b.strong()
b.warp('FuchsiaGym',4,17); b.wait(300); b.clear_text(); b.wait(100)
b.shot('gym'); print(b.where())
if len(sys.argv)>2: b.bank1(); b.g.poke(0xDA5E,int(sys.argv[2],16)); print('DA5E',b.peek(0xDA5E))
start_menu(b,6); b.press('A',120); b.shot('menu')
for i in range(12):
    if b.has('はい'): b.press('A',90)
    else: b.press('A',40)
    b.shot('sv')
b.wait(300); b.g.bsave('/tmp/cr/'+sys.argv[1]+(sys.argv[2] if len(sys.argv)>2 else '')+'.sav'); print('saved')
