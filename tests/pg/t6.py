import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag, which = sys.argv[1], sys.argv[2], sys.argv[3]
rom=mk(src, '/tmp/pg/%s.gbc'%tag)
T={'silph':((25,10),7,12,'U'),'pewpc':((14,6),7,3,'U'),'r14':((17,2),14,46,'U'),'r10pc':((7,8),7,3,'U'),
   'verm':((12,3),14,22,'U'),'daycare':((26,150),5,4,'R'),'r2h':((26,82),5,4,'R'),'roof':((26,137),5,2,'R'),
   'fan':((12,7),3,2,'U'),'pewpc_red':((14,6),6,6,'R'),'verm_red':((12,3),14,7,'U'),'dc_red':((26,150),2,4,'U'),'r2_red':((26,82),2,5,'U'),'silph_red':((25,10),4,3,'U')}
for w in which.split(','):
    pre = w.endswith('_pre'); k = w[:-4] if pre else w
    b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/%s_%s'%(tag,w), rom=rom); b.fs=[]
    if pre: b.clrev(0x34C)
    else: b.setev(0x34A,0x34C,0x44,0x341)
    m,x,y,d=T[k]
    hon.warp_to(b,m,x,y); b.wait(90); b.face(d); b.wait(20); b.shot('a0')
    b.press('A',60)
    for i in range(14):
        b.shot('t%02d'%i)
        if not b.textbox() and i>2: break
        b.press('A',60)
    print(w, b.where())
