import sys; sys.path.insert(0,'play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/ng3_'+sys.argv[2])
b.wait(400)
for i in range(16):
    b.shot('a%02d'%i); b.press('A',40)
print(b.pc())
