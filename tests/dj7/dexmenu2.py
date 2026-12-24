import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
g=GR(sys.argv[1], state='/home/claude/w/play/pt_s11a.st')
g.wait(30); g.press('S',4,40); g.press('A',4,120)
for i in range(6): g.press('D',4,10)
g.wait(30); g.press('A',4,150); g.shot('/tmp/dj7/n1.png')
g.press('A',4,60); g.shot('/tmp/dj7/n2.png')
g.close()
