from PIL import Image
import numpy as np, sys
sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gbtools import frames
def uq(p):
    fr=frames(p); u=[]
    for f in fr:
        c=f[0:96]
        if not u or np.abs(c.astype(int)-u[-1].astype(int)).sum()>0: u.append(c)
    return u
tag=sys.argv[1]; turns=int(sys.argv[2])
for t in range(turns):
    for R in ('p132_vslide','p131'):
        uu=uq('/tmp/m7/rec_%s_%s_%d.rgb'%(tag,R,t))
        W=12; n=len(uu)
        sh=Image.new('RGB',(160*W,96*((n+W-1)//W)),(255,0,255))
        for i,c in enumerate(uu): sh.paste(Image.fromarray(c),((i%W)*160,(i//W)*96))
        sh.save('/tmp/m7v/crop_%s_%s_%d.png'%(tag,R,t)); print(R,t,n)
