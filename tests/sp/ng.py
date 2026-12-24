import sys; sys.path.insert(0,'play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/ng_'+sys.argv[2])
b.wait(400)
r=b.until_text('サトシ'); b.shot('m1'); print('r',r, b.pc())
