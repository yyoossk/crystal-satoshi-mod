import sys
from PIL import Image
r=open(sys.argv[1],'rb').read(); out=sys.argv[2]; idxs=[int(x) for x in sys.argv[3].split(',')]
PB=0x24c000
def pal(sp):
    e=r[PB+sp*8:PB+sp*8+4]
    def c(v): return ((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8)
    return [None,c(e[2]|e[3]<<8),c(e[0]|e[1]<<8),(0,0,0)]
def frame(d):
    px=[[0]*16 for _ in range(16)]
    for k,(ox,oy) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        t=d[k*16:k*16+16]
        for y in range(8):
            for x in range(8): px[oy+y][ox+x]=((t[y*2]>>(7-x))&1)|(((t[y*2+1]>>(7-x))&1)<<1)
    return px
rows=[]
im=Image.new('RGB',(6*18,18*len(idxs)),(0,140,140))
for j,idx in enumerate(idxs):
    o=(0x80+idx//42)*0x4000+(idx%42)*384; m=(0x87+idx//42)*0x4000+(idx%42)*384
    P=pal(idx+1)
    for f in range(6):
        px=frame(r[o+f*64:o+f*64+64]); mk=frame(r[m+f*64:m+f*64+64])
        for y in range(16):
            for x in range(16):
                c=px[y][x]
                if c: im.putpixel((f*18+x,j*18+y),P[c])
                elif mk[y][x]: im.putpixel((f*18+x,j*18+y),(255,255,255))
im.resize((im.width*8,im.height*8),Image.NEAREST).save(out)
