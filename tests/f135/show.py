import sys
from PIL import Image
r=open(sys.argv[1],'rb').read(); sps=[int(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]
def tile(b):
    return [[((b[2*y]>>(7-x))&1)|(((b[2*y+1]>>(7-x))&1)<<1) for x in range(8)] for y in range(8)]
pal=[(255,255,255),(170,170,170),(85,85,85),(0,0,0)]
im=Image.new('RGB',(6*18,len(sps)*18),(255,0,255))
for k,sp in enumerate(sps):
    o=(0x80+sp//42)*0x4000+(sp%42)*384
    for f in range(6):
        for q in range(4):
            t=f*4+q; dx=(q%2)*8; dy=(q//2)*8
            for y,row in enumerate(tile(r[o+16*t:o+16*t+16])):
                for x,c in enumerate(row): im.putpixel((f*18+dx+x,k*18+dy+y),pal[c])
im.resize((im.width*5,im.height*5),Image.NEAREST).save(out)
