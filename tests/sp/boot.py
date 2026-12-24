import sys; sys.path.insert(0,'/home/claude/w/play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/boot_'+sys.argv[2])
for i in range(8):
    b.wait(150); b.shot('b%d'%i); print(b.pc())
