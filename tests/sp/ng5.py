import sys; sys.path.insert(0,'play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/ng5')
b.wait(400)
for i in range(9): b.press('A',40)
b.wait(200)
g=b.g
g.cmd('untilpc 40')
ls=[]
while True:
    l=g.line(); ls.append(l)
    if l.startswith('END'): break
print(ls[-1]); print('\n'.join(ls[-6:-1]))
