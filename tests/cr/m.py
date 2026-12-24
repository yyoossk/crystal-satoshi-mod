import sys; sys.path.insert(0,'play')
from bot import *
make_test_rom(SC+'/build/p138.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cr/m')
b.wait(200); b.clear_text(); b.press('S',60); b.shot('m')
