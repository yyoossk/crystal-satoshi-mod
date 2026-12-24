import sys; sys.path.insert(0,'play')
from t64a import *
make_test_rom(sys.argv[1])
b=Bot(out='/tmp/sp/ng6')
b.wait(400)
for i in range(9): b.press('A',40)
b.wait(200)
g=b.g
for a in ('cf60 6','ff9e 2','ffd3 2','ffe9 1','ffd4 1','ffd8 1','ffde 1'):
    g.cmd('peek '+a); print(g.line())
g.cmd('untilpc 40'); 
while not g.line().startswith('END'): pass
g.cmd('untilpc 467')
ls=[]
while True:
    l=g.line(); ls.append(l)
    if l.startswith('END'): break
pcs=[l.split()[1]+':'+l.split()[2] for l in ls if l.startswith('T')]
# compress
out=[]; 
for p in pcs:
    if not out or out[-1]!=p: out.append(p)
print(' '.join(out[-400:]))
