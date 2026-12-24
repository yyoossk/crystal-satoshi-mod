for j in range(4): b.press('B',30)
from kt import start_menu
start_menu(b,6); b.press('A',120)
for i in range(12):
    if b.has('はい'): b.press('A',90)
    else: b.press('A',40)
b.wait(300); b.g.bsave('/tmp/cr/'+sys.argv[6]+'.sav'); print('saved', sys.argv[6]); b.bank1(); print('DA5A..5E', b.peek(0xDA5A,5)); sys.exit()
