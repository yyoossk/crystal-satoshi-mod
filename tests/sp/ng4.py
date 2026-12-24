import sys; sys.path.insert(0,'play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/ng4')
b.wait(400)
for i in range(9): b.press('A',40)
b.wait(200)
g=b.g
for k in range(3):
    print(b.pc()); g.cmd('peek c0d0 32'); print(g.line())
    g.cmd('peek ffc6 1'); print('lcdc ptr', g.line()); g.cmd('peek ff41 1'); print(g.line()); g.cmd('peek ffff 1'); print(g.line())
    g.cmd('prof 20000')
    from collections import Counter
    c=Counter()
    while True:
        l=g.line()
        if l.startswith('END'): break
        _,bk,ad,v=l.split(); c[bk+':'+ad]+=int(v)
    print(c.most_common(12))
