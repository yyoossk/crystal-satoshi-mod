import sys; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
from PIL import Image
rom=open(sys.argv[1],'rb').read(); lo,hi=int(sys.argv[3]),int(sys.argv[4])
def c15(v): return ((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8)
def pal(tab,sp):
    p=0x9B*0x4000+tab-0x4000+sp*8
    return {0:(90,170,90),1:c15(rom[p]|rom[p+1]<<8),2:c15(rom[p+2]|rom[p+3]<<8),3:(0,0,0)}
sps=list(range(lo,hi+1)); cols=6
W=3*17+4
im=Image.new('RGB',(W*cols,17*((len(sps)+cols-1)//cols)),(90,170,90))
for k,sp in enumerate(sps):
    idx=sp-1; X=(k%cols)*W; Y=(k//cols)*17
    for j,f in enumerate((0,1,2)):
        col=pal(0x6000 if f==0 else 0x67E0, sp)
        o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64; m=(0x87+idx//42)*0x4000+(idx%42)*384+f*64
        px=unpack(rom[o:o+64]); mk=unpack(rom[m:m+64])
        for y in range(16):
            for x in range(16):
                c=col[px[y][x]]
                if px[y][x]==0 and mk[y][x]: c=(255,255,255)
                im.putpixel((X+j*17+x,Y+y),c)
im.resize((im.width*3,im.height*3),Image.NEAREST).save(sys.argv[2])
