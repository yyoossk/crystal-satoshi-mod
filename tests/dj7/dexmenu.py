import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
g=GR(sys.argv[1], state='/home/claude/w/play/pt_s11a.st')
g.wait(30); g.press('S',4,40); g.shot('/tmp/dj7/m0.png')
g.press('A',4,120); g.shot('/tmp/dj7/m1.png')
g.press('A',4,150); g.shot('/tmp/dj7/m2.png')
g.press('A',4,60); g.shot('/tmp/dj7/m3.png')
g.close()
