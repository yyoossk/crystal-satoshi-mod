import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from bot import *
rom=sys.argv[1]; tag=sys.argv[2]
m=eval(sys.argv[3]) if len(sys.argv)>3 else (26,22); x,y=eval(sys.argv[4]) if len(sys.argv)>4 else (4,8)
key=sys.argv[5] if len(sys.argv)>5 else 'D'
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/'+tag); b.fs=[]
b.warp(m, x, y); b.wait(90); print('at', b.where())
b.g.rec('/tmp/p138/%s_sp'%tag); b.g.down(key)
for i in range(200):
    b.g.wait(1)
    if i==6: b.g.up(key)
b.wait(60)
# then walk one step in the same direction as the last carry? walk away: try each dir once
b.g.down('L'); b.wait(20); b.g.up('L'); b.wait(60)
b.g.stop(); print('after', b.where())
from gbtools import unique_sheet
unique_sheet('/tmp/p138/%s_sp.rgb'%tag,'/tmp/p138/%s_sheet.png'%tag,cols=12)
