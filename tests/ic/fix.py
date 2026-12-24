# compute fixed follow gfx/mask for all species; render before/after for affected
import sys
from PIL import Image
r=bytearray(open('/home/claude/w/build/p136.gbc','rb').read())
PB=0x24c000
def frame(d):
    px=[[0]*16 for _ in range(16)]
    for k,(ox,oy) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        t=d[k*16:k*16+16]
        for y in range(8):
            for x in range(8): px[oy+y][ox+x]=((t[y*2]>>(7-x))&1)|(((t[y*2+1]>>(7-x))&1)<<1)
    return px
def comps(px,val,mask=None):
    done=set(); out=[]
    for y in range(16):
        for x in range(16):
            if px[y][x]==val and (x,y) not in done:
                c=[];s=[(x,y)]
                while s:
                    p=s.pop()
                    if p in done: continue
                    done.add(p); c.append(p)
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        a,b=p[0]+dx,p[1]+dy
                        if 0<=a<16 and 0<=b<16 and px[b][a]==val and (a,b) not in done: s.append((a,b))
                out.append(c)
    return out
def eyes(px):
    res=[]
    for c in comps(px,1):
        if len(c)>2: continue
        if max(y for x,y in c)>=9: continue
        nb=set()
        for x,y in c:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                a,b=x+dx,y+dy
                if 0<=a<16 and 0<=b<16: nb.add(px[b][a])
        if 3 in nb and 2 in nb: res+=c
    return res
aff=[]
for idx in range(251):
    o=(0x80+idx//42)*0x4000+(idx%42)*384
    e=[(f,eyes(frame(r[o+f*64:o+f*64+64]))) for f in (2,5)]
    if any(v for f,v in e): aff.append(idx)
print(len(aff), [a+1 for a in aff])
open('/tmp/ic/aff.txt','w').write(','.join(map(str,aff)))

def pal(sp):
    e=r[PB+sp*8:PB+sp*8+4]
    def c(v): return ((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8)
    return [None,c(e[2]|e[3]<<8),c(e[0]|e[1]<<8),(0,0,0)]
def draw(im,X,Y,px,P,eyeset=()):
    for y in range(16):
        for x in range(16):
            c=px[y][x]
            if (x,y) in eyeset: im.putpixel((X+x,Y+y),(255,255,255))
            elif c: im.putpixel((X+x,Y+y),P[c])
sel=aff[int(sys.argv[1]):int(sys.argv[2])]
cols=4
im=Image.new('RGB',(cols*2*18*2+cols*4, ((len(sel)+cols-1)//cols)*18),(0,140,140))
for n,idx in enumerate(sel):
    o=(0x80+idx//42)*0x4000+(idx%42)*384; P=pal(idx+1)
    bx=(n%cols)*(4*18+4); by=(n//cols)*18
    for k,f in enumerate((2,5)):
        px=frame(r[o+f*64:o+f*64+64])
        draw(im,bx+k*18,by,px,P)
        draw(im,bx+36+k*18,by,px,P,set(eyes(px)))
im.resize((im.width*6,im.height*6),Image.NEAREST).save('/tmp/ic/eyes_%s.png'%sys.argv[1])
