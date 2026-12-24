import sys
sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import numpy as np
from gbtools import frames
from PIL import Image
tag,t,y0,y1,x0,x1=sys.argv[1],int(sys.argv[2]),*map(int,sys.argv[3:7])
W=int(sys.argv[7]) if len(sys.argv)>7 else 16
rows=[]
for R in ('p132_vslide','p131'):
    fr=frames('/tmp/m7/rec_%s_%s_%d.rgb'%(tag,R,t))
    u=[]
    for f in fr:
        c=f[y0:y1,x0:x1]
        if not u or np.abs(c.astype(int)-u[-1].astype(int)).sum()>0: u.append(c)
    rows.append(u)
h=y1-y0; w=x1-x0
n=max(len(r) for r in rows)
sh=Image.new('RGB',(w*W*1, (h+4)*((n+W-1)//W)*2+8),(255,0,255))
for k,u in enumerate(rows):
    base=k*((h+4)*((n+W-1)//W)+8)
    for i,c in enumerate(u): sh.paste(Image.fromarray(c),((i%W)*w, base+(i//W)*(h+4)))
sh=sh.resize((sh.width*2,sh.height*2),Image.NEAREST)
sh.save('/tmp/m7v/zone_%s_%d.png'%(tag,t)); print(len(rows[0]),len(rows[1]), sh.size)
